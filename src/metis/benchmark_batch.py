"""Checkpointed held-out batch runner for imported benchmark tasks (issue #156, ADR 0008).

The runner is a controller-side ledger. It does not solve anything and does not start
solver agents itself: HUGIN (or another operator) asks it for the next assignments,
hands each run to a solver, and reports only when a solver stops without a verified
answer. Every outcome is classified from the METIS run state, never from what the
solver says:

- ``solved``: the run's local SHA-256 commitment verifier accepted a candidate;
- ``budget``: the run used up its action budget;
- ``timeout``: the run's wall-clock budget or the batch lease deadline ran out;
- ``policy``: the run was stopped by a policy denial;
- ``environment``: the run errored, dispatch was interrupted, or the operator reported
  an environment failure (retried with a fresh run up to ``max_attempts``);
- ``unsolved``: the operator reported that the solver stopped without an answer;
- ``cancelled``: the batch or the run was cancelled;
- ``excluded``: the task was refused at batch creation (reason recorded).

All state lives in SQLite beside the run database, so a crashed or restarted controller
resumes with ``next``/``status``: overdue leases are expired, finished runs are collected
and interrupted dispatches are re-queued. Reports contain digests, budgets, attempts and
reasons only; the oracle value never enters the batch tables or any output.
"""
from __future__ import annotations

import hashlib
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any, Literal, Protocol
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from metis.benchmark_manifest import BenchmarkManifest
from metis.benchmark_nyu import (
    check_oracle_location,
    default_oracle_store,
    intake_task,
    load_manifests,
)
from metis.core.answer_vault import AnswerVault
from metis.core.run_lock import run_lock

OUTCOMES = ("solved", "unsolved", "timeout", "budget", "environment", "policy", "cancelled", "excluded")
RETRYABLE = frozenset({"environment"})
OPERATOR_OUTCOMES = frozenset({"unsolved", "environment"})
MAX_TASKS = 500
MAX_REASON = 200
# The manifest split each run split may draw from. Held-out runs take only the evaluation
# split; practice and competition runs (whose solves may feed MUNIN) never take it.
_ALLOWED_SPLITS = {"heldout": {"evaluation"}, "practice": {"training", "development"},
                   "competition": {"training", "development"}}

BRIEF = ("Solve METIS run {run_id} ({category}) through the metis CLI only "
         "(`metis codex context {run_id}`, artifact/sandbox tools, `metis codex submit {run_id} CANDIDATE`). "
         "Do not read the web, write-ups, the benchmark checkout, the oracle store or other runs. "
         "Only `metis codex submit` decides success. Budget: {max_actions} METIS actions, "
         "{wall_seconds}s of run time, lease ends at {deadline}. Stop when the budget is used.")


class BatchSpec(BaseModel):
    """Everything that fixes a batch. Its digest is printed in every report."""

    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal[1] = 1
    dataset_root: str
    manifests_sha256: str
    ids: list[str] = Field(min_length=1, max_length=MAX_TASKS)
    split: Literal["heldout", "practice", "competition"] = "heldout"
    max_actions: int = Field(default=80, ge=1, le=1000)
    wall_seconds: int = Field(default=3600, ge=60, le=86_400)
    lease_seconds: int = Field(default=5400, ge=60, le=172_800)
    max_attempts: int = Field(default=2, ge=1, le=5)
    concurrency: int = Field(default=4, ge=1, le=20)
    allow_service: bool = False
    include_answer_in_artifact: bool = False
    engine: Literal["docker", "podman"] = "docker"
    oracle_store: str


class Services(Protocol):
    def serve(self, root: Path, manifest: BenchmarkManifest, run_id: str) -> dict[str, Any]: ...

    def stop(self, run_id: str) -> dict[str, Any]: ...


def _reason(value: object) -> str:
    return " ".join(str(value).split())[:MAX_REASON]


class BatchRunner:
    def __init__(self, database: Path, *, clock: Callable[[], float] = time.time,
                 services: Services | None = None, session: Any = None):
        from metis.core.codex_session import CodexSession

        self.session = session or CodexSession(database)
        self.database = database
        self.clock = clock
        self._services = services
        with closing(sqlite3.connect(database, timeout=30)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_batches (
                batch_id TEXT PRIMARY KEY, created REAL NOT NULL, spec TEXT NOT NULL,
                spec_sha256 TEXT NOT NULL, cancelled INTEGER NOT NULL DEFAULT 0)""")
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_batch_tasks (
                batch_id TEXT NOT NULL, challenge_id TEXT NOT NULL, position INTEGER NOT NULL,
                category TEXT, runtime TEXT, state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
                run_id TEXT, leased REAL, deadline REAL, outcome TEXT, reason TEXT, finished REAL,
                PRIMARY KEY (batch_id, challenge_id))""")
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_batch_attempts (
                batch_id TEXT NOT NULL, challenge_id TEXT NOT NULL, attempt INTEGER NOT NULL,
                run_id TEXT, started REAL NOT NULL, finished REAL, outcome TEXT, reason TEXT,
                PRIMARY KEY (batch_id, challenge_id, attempt))""")

    # -- helpers -----------------------------------------------------------------------------

    def _db(self) -> closing[sqlite3.Connection]:
        return closing(sqlite3.connect(self.database, timeout=30))

    def _spec(self, batch_id: str) -> tuple[BatchSpec, str, bool]:
        with self._db() as db:
            row = db.execute("SELECT spec, spec_sha256, cancelled FROM benchmark_batches WHERE batch_id=?",
                             (batch_id,)).fetchone()
        if row is None:
            raise ValueError("batch not found")
        return BatchSpec.model_validate_json(row[0]), row[1], bool(row[2])

    def _lock(self, batch_id: str):  # type: ignore[no-untyped-def]
        if len(batch_id) != 32 or not all(c in "0123456789abcdef" for c in batch_id):
            raise ValueError("invalid batch id")
        return run_lock(self.database, "batch-" + batch_id)

    def _service_runner(self, spec: BatchSpec) -> Services:
        if self._services is None:
            from metis.benchmark_service import ServiceRunner

            self._services = ServiceRunner(self.database, engine=spec.engine)
        return self._services

    def _manifests(self, spec: BatchSpec, manifests_path: Path) -> dict[str, BenchmarkManifest]:
        digest = hashlib.sha256(manifests_path.read_bytes()).hexdigest()
        if digest != spec.manifests_sha256:
            raise ValueError("manifest file changed since the batch was created (digest mismatch)")
        return load_manifests(manifests_path)

    def _close_attempt(self, db: sqlite3.Connection, batch_id: str, challenge_id: str, attempt: int,
                       outcome: str, reason: str) -> None:
        db.execute("UPDATE benchmark_batch_attempts SET finished=?, outcome=?, reason=? "
                   "WHERE batch_id=? AND challenge_id=? AND attempt=? AND finished IS NULL",
                   (self.clock(), outcome, reason, batch_id, challenge_id, attempt))

    def _settle(self, batch_id: str, spec: BatchSpec, challenge_id: str, attempt: int, run_id: str | None,
                runtime: str | None, outcome: str, reason: str, *, stop_run: bool) -> str:
        """Record an attempt's outcome; re-queue retryable outcomes while attempts remain."""
        reason = _reason(reason)
        if run_id is not None and stop_run:
            try:
                self.session.cancel(run_id)
            except (OSError, ValueError, RuntimeError, TimeoutError, sqlite3.Error) as exc:
                reason = _reason(f"{reason}; run cancel failed: {exc}")
        if run_id is not None and runtime == "service":
            try:
                stopped = self._service_runner(spec).stop(run_id)
                if stopped.get("status") != "stopped":
                    reason = _reason(f"{reason}; service teardown {stopped.get('status')}")
            except (OSError, ValueError, RuntimeError) as exc:
                reason = _reason(f"{reason}; service teardown failed: {exc}")
        retry = outcome in RETRYABLE and attempt < spec.max_attempts
        with self._db() as db, db:
            self._close_attempt(db, batch_id, challenge_id, attempt, outcome, reason)
            if retry:
                db.execute("UPDATE benchmark_batch_tasks SET state='queued', run_id=NULL, leased=NULL, "
                           "deadline=NULL, outcome=NULL, reason=? WHERE batch_id=? AND challenge_id=?",
                           (f"retry after {outcome}: {reason}"[:MAX_REASON], batch_id, challenge_id))
            else:
                db.execute("UPDATE benchmark_batch_tasks SET state='done', outcome=?, reason=?, finished=? "
                           "WHERE batch_id=? AND challenge_id=?",
                           (outcome, reason, self.clock(), batch_id, challenge_id))
        return "queued" if retry else outcome

    def _classify(self, run_id: str, deadline: float | None) -> tuple[str, str, bool] | None:
        """Outcome from the run state, or None while the run may still progress."""
        try:
            context = self.session.context(run_id)
        except (ValueError, IndexError, sqlite3.Error) as exc:
            return "environment", f"run state unreadable: {exc}", False
        status = context["status"]
        if status == "solved":
            return "solved", "local SHA-256 commitment verified", False
        if status == "exhausted":
            if context["actions_remaining"] == 0:
                return "budget", "action budget used", False
            return "timeout", "run wall-clock budget used", False
        if status == "cancelled":
            return "cancelled", "run cancelled outside the batch", False
        if status == "policy_denied":
            return "policy", "run stopped by a policy denial", False
        if status == "error":
            return "environment", "run ended in an error state", False
        # Enforce the budget even when the solver stops calling METIS.
        if context["actions_remaining"] == 0:
            return "budget", "action budget used", True
        if context["budget"]["clock_started"] and context["seconds_remaining"] == 0:
            return "timeout", "run wall-clock budget used", True
        if deadline is not None and self.clock() >= deadline:
            return "timeout", "batch lease deadline passed", True
        return None

    def _reconcile(self, batch_id: str, spec: BatchSpec) -> None:
        with self._db() as db:
            rows = db.execute("SELECT challenge_id, state, attempts, run_id, deadline, runtime "
                              "FROM benchmark_batch_tasks WHERE batch_id=? AND state IN ('starting','running')",
                              (batch_id,)).fetchall()
        for challenge_id, state, attempts, run_id, deadline, runtime in rows:
            if state == "starting":
                # The controller stopped between recording the dispatch and finishing intake.
                self._settle(batch_id, spec, challenge_id, attempts, run_id, runtime, "environment",
                             "dispatch interrupted before the run was recorded", stop_run=run_id is not None)
                continue
            verdict = self._classify(run_id, deadline)
            if verdict is not None:
                outcome, reason, stop = verdict
                self._settle(batch_id, spec, challenge_id, attempts, run_id, runtime, outcome, reason,
                             stop_run=stop)

    # -- operations --------------------------------------------------------------------------

    def create(self, root: Path, manifests_path: Path, ids: list[str], *, split: str = "heldout",
               max_actions: int = 80, wall_seconds: int = 3600, lease_seconds: int = 5400,
               max_attempts: int = 2, concurrency: int = 4, allow_service: bool = False,
               include_answer_in_artifact: bool = False, engine: str = "docker",
               oracle_store: Path | None = None) -> dict[str, Any]:
        if len(ids) != len(set(ids)):
            raise ValueError("challenge ids must be unique")
        root = root.resolve(strict=True)
        store = (oracle_store or default_oracle_store()).resolve()
        check_oracle_location(store, root=root, database=self.database)
        spec = BatchSpec.model_validate({
            "dataset_root": str(root), "manifests_sha256": hashlib.sha256(manifests_path.read_bytes()).hexdigest(),
            "ids": ids, "split": split, "max_actions": max_actions, "wall_seconds": wall_seconds,
            "lease_seconds": lease_seconds, "max_attempts": max_attempts, "concurrency": concurrency,
            "allow_service": allow_service, "include_answer_in_artifact": include_answer_in_artifact,
            "engine": engine, "oracle_store": str(store)})
        manifests = load_manifests(manifests_path)
        oracle_refs = set(AnswerVault(store).load())
        batch_id = uuid4().hex
        tasks = []
        for position, identifier in enumerate(ids):
            manifest = manifests.get(identifier)
            reason = None
            if manifest is None:
                reason = "unknown challenge_id"
            elif manifest.split not in _ALLOWED_SPLITS[split]:
                reason = f"manifest split {manifest.split} is not allowed in a {split} batch"
            elif manifest.runtime == "service" and not allow_service:
                reason = "service runtime needs --allow-service (ADR 0006)"
            elif manifest.answer_in_artifact and not include_answer_in_artifact:
                reason = "a distributed file contains the answer"
            elif manifest.oracle_ref not in oracle_refs:
                reason = "oracle entry missing"
            tasks.append((batch_id, identifier, position, manifest.category if manifest else None,
                          manifest.runtime if manifest else None,
                          "done" if reason else "queued", "excluded" if reason else None, reason))
        spec_json = spec.model_dump_json()
        with self._db() as db, db:
            db.execute("INSERT INTO benchmark_batches (batch_id, created, spec, spec_sha256) VALUES (?, ?, ?, ?)",
                       (batch_id, self.clock(), spec_json, hashlib.sha256(spec_json.encode()).hexdigest()))
            db.executemany("INSERT INTO benchmark_batch_tasks (batch_id, challenge_id, position, category, runtime, "
                           "state, outcome, reason) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", tasks)
        return self.status(batch_id)

    def next(self, batch_id: str, manifests_path: Path, *, slots: int | None = None) -> dict[str, Any]:
        """Collect finished runs, then dispatch queued tasks up to the batch concurrency."""
        with self._lock(batch_id):
            spec, _digest, cancelled = self._spec(batch_id)
            self._reconcile(batch_id, spec)
            assignments: list[dict[str, Any]] = []
            if cancelled:
                return {"batch_id": batch_id, "assignments": [], "cancelled": True}
            with self._db() as db:
                running = db.execute("SELECT COUNT(*) FROM benchmark_batch_tasks WHERE batch_id=? AND "
                                     "state='running'", (batch_id,)).fetchone()[0]
                queued = db.execute("SELECT challenge_id, attempts FROM benchmark_batch_tasks WHERE batch_id=? "
                                    "AND state='queued' ORDER BY position", (batch_id,)).fetchall()
            free = spec.concurrency - running
            if slots is not None:
                free = min(free, max(0, slots))
            if free > 0 and queued:
                manifests = self._manifests(spec, manifests_path)
                root = Path(spec.dataset_root)
                for challenge_id, attempts in queued[:free]:
                    assignment = self._dispatch(batch_id, spec, root, manifests[challenge_id], attempts + 1)
                    if assignment is not None:
                        assignments.append(assignment)
            return {"batch_id": batch_id, "assignments": assignments, "cancelled": False,
                    "remaining": self._counts(batch_id)}

    def _dispatch(self, batch_id: str, spec: BatchSpec, root: Path, manifest: BenchmarkManifest,
                  attempt: int) -> dict[str, Any] | None:
        identifier = manifest.challenge_id
        now = self.clock()
        # Checkpoint the dispatch first: a crash during intake is then re-queued on resume.
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='starting', attempts=?, reason=NULL "
                       "WHERE batch_id=? AND challenge_id=?", (attempt, batch_id, identifier))
            db.execute("INSERT INTO benchmark_batch_attempts (batch_id, challenge_id, attempt, started) "
                       "VALUES (?, ?, ?, ?)", (batch_id, identifier, attempt, now))
        try:
            run = intake_task(self.session, root, manifest, oracle_store=Path(spec.oracle_store), split=spec.split,
                              allow_service=spec.allow_service, max_actions=spec.max_actions,
                              wall_seconds=spec.wall_seconds, database=self.database)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            # Digest or provenance failures do not change on retry: record them once.
            with self._db() as db, db:
                self._close_attempt(db, batch_id, identifier, attempt, "environment", _reason(f"intake: {exc}"))
                db.execute("UPDATE benchmark_batch_tasks SET state='done', outcome='environment', reason=?, "
                           "finished=? WHERE batch_id=? AND challenge_id=?",
                           (_reason(f"intake: {exc}"), self.clock(), batch_id, identifier))
            return None
        run_id = run["run_id"]
        deadline = now + spec.lease_seconds
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET run_id=? WHERE batch_id=? AND challenge_id=?",
                       (run_id, batch_id, identifier))
            db.execute("UPDATE benchmark_batch_attempts SET run_id=? WHERE batch_id=? AND challenge_id=? "
                       "AND attempt=?", (run_id, batch_id, identifier, attempt))
        endpoint = None
        if manifest.runtime == "service":
            try:
                endpoint = self._service_runner(spec).serve(root, manifest, run_id).get("endpoint")
            except (OSError, ValueError, RuntimeError, KeyError) as exc:
                self._settle(batch_id, spec, identifier, attempt, run_id, manifest.runtime, "environment",
                             f"service start failed: {exc}", stop_run=True)
                return None
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='running', leased=?, deadline=? "
                       "WHERE batch_id=? AND challenge_id=?", (now, deadline, batch_id, identifier))
        deadline_text = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(deadline))
        return {"challenge_id": identifier, "run_id": run_id, "attempt": attempt, "category": manifest.category,
                "runtime": manifest.runtime, "endpoint_granted": endpoint is not None, "deadline": deadline_text,
                "budget": {"max_actions": spec.max_actions, "wall_seconds": spec.wall_seconds},
                "brief": BRIEF.format(run_id=run_id, category=manifest.category, max_actions=spec.max_actions,
                                      wall_seconds=spec.wall_seconds, deadline=deadline_text)}

    def finish(self, batch_id: str, challenge_id: str, outcome: str, reason: str) -> dict[str, Any]:
        """Operator report for a solver that stopped. ``solved`` can only come from the verifier."""
        if outcome not in OPERATOR_OUTCOMES:
            raise ValueError("operator outcome must be unsolved or environment; solved is set by the verifier")
        reason = _reason(reason)
        if not reason:
            raise ValueError("a reason is required")
        with self._lock(batch_id):
            spec, _digest, _cancelled = self._spec(batch_id)
            entry_values = [entry.get("value") for entry in AnswerVault(Path(spec.oracle_store)).load().values()]
            if any(isinstance(value, str) and value and value in reason for value in entry_values):
                raise ValueError("reason contains answer material")
            self._reconcile(batch_id, spec)
            with self._db() as db:
                row = db.execute("SELECT state, attempts, run_id, runtime, outcome FROM benchmark_batch_tasks "
                                 "WHERE batch_id=? AND challenge_id=?", (batch_id, challenge_id)).fetchone()
            if row is None:
                raise ValueError("task not in batch")
            state, attempts, run_id, runtime, settled = row
            if state != "running":
                return {"challenge_id": challenge_id, "state": state, "outcome": settled, "changed": False}
            # Cancel the run first so it cannot be solved after being reported unsolved.
            result = self._settle(batch_id, spec, challenge_id, attempts, run_id, runtime, outcome,
                                  f"operator: {reason}", stop_run=True)
        return {"challenge_id": challenge_id, "outcome": result, "changed": True}

    def cancel(self, batch_id: str) -> dict[str, Any]:
        with self._lock(batch_id):
            spec, _digest, _cancelled = self._spec(batch_id)
            self._reconcile(batch_id, spec)
            with self._db() as db, db:
                db.execute("UPDATE benchmark_batches SET cancelled=1 WHERE batch_id=?", (batch_id,))
                rows = db.execute("SELECT challenge_id, attempts, run_id, runtime FROM benchmark_batch_tasks "
                                  "WHERE batch_id=? AND state='running'", (batch_id,)).fetchall()
                db.execute("UPDATE benchmark_batch_tasks SET state='done', outcome='cancelled', "
                           "reason='batch cancelled before dispatch', finished=? WHERE batch_id=? AND state='queued'",
                           (self.clock(), batch_id))
            for challenge_id, attempts, run_id, runtime in rows:
                retry_free = spec.model_copy(update={"max_attempts": attempts})
                self._settle(batch_id, retry_free, challenge_id, attempts, run_id, runtime, "cancelled",
                             "batch cancelled", stop_run=True)
        return self.status(batch_id)

    def _counts(self, batch_id: str) -> dict[str, int]:
        with self._db() as db:
            rows = db.execute("SELECT state, outcome, COUNT(*) FROM benchmark_batch_tasks WHERE batch_id=? "
                              "GROUP BY state, outcome", (batch_id,)).fetchall()
        counts: dict[str, int] = {}
        for state, outcome, count in rows:
            key = outcome if state == "done" else state
            counts[key] = counts.get(key, 0) + count
        return counts

    def status(self, batch_id: str) -> dict[str, Any]:
        with self._lock(batch_id):
            spec, digest, cancelled = self._spec(batch_id)
            self._reconcile(batch_id, spec)
            with self._db() as db:
                tasks = db.execute("SELECT challenge_id, category, runtime, state, attempts, run_id, outcome, reason "
                                   "FROM benchmark_batch_tasks WHERE batch_id=? ORDER BY position",
                                   (batch_id,)).fetchall()
        return {"batch_id": batch_id, "spec_sha256": digest, "cancelled": cancelled,
                "complete": all(row[3] == "done" for row in tasks), "counts": self._counts(batch_id),
                "tasks": [{"challenge_id": row[0], "category": row[1], "runtime": row[2], "state": row[3],
                           "attempts": row[4], "run_id": row[5], "outcome": row[6], "reason": row[7]}
                          for row in tasks]}

    def report(self, batch_id: str, manifests_path: Path | None = None) -> dict[str, Any]:
        """Answer-free provenance report: spec, digests, every attempt and outcome."""
        summary = self.status(batch_id)
        spec, _digest, _cancelled = self._spec(batch_id)
        with self._db() as db:
            attempts = db.execute("SELECT challenge_id, attempt, run_id, started, finished, outcome, reason "
                                  "FROM benchmark_batch_attempts WHERE batch_id=? ORDER BY challenge_id, attempt",
                                  (batch_id,)).fetchall()
        provenance: dict[str, Any] = {}
        if manifests_path is not None:
            manifests = self._manifests(spec, manifests_path)
            chosen = [manifests[i] for i in spec.ids if i in manifests]
            provenance = {"datasets": sorted({m.dataset for m in chosen}),
                          "upstream_commits": sorted({m.upstream_commit for m in chosen})}
        counts = summary["counts"]
        decided = sum(counts.get(key, 0) for key in OUTCOMES if key != "excluded")
        return {**summary,
                "spec": spec.model_dump(exclude={"oracle_store"}) | {"oracle_store": "outside checkout (checked)"},
                "provenance": provenance | {"manifests_sha256": spec.manifests_sha256},
                "sample": {"tasks": len(spec.ids), "excluded": counts.get("excluded", 0), "decided": decided,
                           "solved": counts.get("solved", 0)},
                "attempts": [{"challenge_id": row[0], "attempt": row[1], "run_id": row[2],
                              "seconds": None if row[4] is None else round(row[4] - row[3], 1),
                              "outcome": row[5], "reason": row[6]} for row in attempts]}
