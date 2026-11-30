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

An attempt is only settled after its run is confirmed stopped, including runs that are
already terminal: the cancel must return a terminal state and the sandbox worker and
service teardown must be confirmed. The intended outcome is persisted (``recovery`` with
``pending_outcome``) before the stop, so a crash after the stop re-applies the same intent.
Until the stop is confirmed the task stays in ``recovery``, keeps its slot, and every later
``next``/``status`` retries the stop; it is neither retried nor counted. A verified solve
always wins: if the run turns out solved when it is stopped, the attempt is recorded as solved.

The run identity is reserved in the ledger before the run is created, so a controller
crash at any point of dispatch is recovered without orphan runs. Manifests are
snapshotted (hashed and parsed from the same bytes) into the batch at creation, so later
changes to the manifest file cannot change what runs. All state lives in SQLite beside
the run database; reports contain digests, budgets, attempts and reasons only.
"""
from __future__ import annotations

import hashlib
import json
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
    parse_manifests,
)
from metis.core.answer_vault import AnswerVault
from metis.core.run_lock import run_lock

OUTCOMES = ("solved", "unsolved", "timeout", "budget", "environment", "policy", "cancelled", "excluded")
RETRYABLE = frozenset({"environment"})
OPERATOR_OUTCOMES = frozenset({"unsolved", "environment"})
TERMINAL_RUN = frozenset({"solved", "exhausted", "cancelled", "policy_denied", "error"})
TEARDOWN_OK = frozenset({"not_running", "confirmed"})  # a missing report is unconfirmed
ACTIVE_STATES = ("starting", "running", "recovery")
MAX_TASKS = 500
MAX_REASON = 200
# The manifest split each run split may draw from. Held-out runs take only the evaluation
# split; practice and competition runs (whose solves may feed MUNIN) never take it.
_ALLOWED_SPLITS = {"heldout": {"evaluation"}, "practice": {"training", "development"},
                   "competition": {"training", "development"}}

# The candidate goes to `codex submit` on stdin: a positional candidate is rejected by argparse,
# which also echoes it into the shell output (observed in the 2026-11-30 NYU batch).
BRIEF = ("Solve METIS run {run_id} ({category}) through the metis CLI only "
         "(`metis codex context {run_id}`, artifact/sandbox tools; submit with "
         "`printf '%s' 'CANDIDATE' | metis codex submit {run_id}` - the candidate is read from stdin). "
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
            # state: queued | starting | running | recovery | done. ``manifest`` is the snapshot
            # taken at creation; ``pending_outcome`` is what a recovering attempt will settle as.
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_batch_tasks (
                batch_id TEXT NOT NULL, challenge_id TEXT NOT NULL, position INTEGER NOT NULL,
                category TEXT, runtime TEXT, manifest TEXT, state TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0, run_id TEXT, leased REAL, deadline REAL,
                pending_outcome TEXT, pending_reason TEXT, outcome TEXT, reason TEXT, finished REAL,
                PRIMARY KEY (batch_id, challenge_id))""")
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_batch_attempts (
                batch_id TEXT NOT NULL, challenge_id TEXT NOT NULL, attempt INTEGER NOT NULL,
                run_id TEXT NOT NULL, started REAL NOT NULL, finished REAL, outcome TEXT, reason TEXT,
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

    def _run_exists(self, run_id: str) -> bool:
        with self._db() as db:
            return db.execute("SELECT 1 FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone() is not None

    def _task(self, batch_id: str, challenge_id: str) -> dict[str, Any]:
        with self._db() as db:
            db.row_factory = sqlite3.Row
            row = db.execute("SELECT * FROM benchmark_batch_tasks WHERE batch_id=? AND challenge_id=?",
                             (batch_id, challenge_id)).fetchone()
        if row is None:
            raise ValueError("task not in batch")
        return dict(row)

    def _stop(self, run_id: str) -> tuple[str | None, str]:
        """Cancel a run under its lock. Returns (terminal status, "") or (None, why unconfirmed)."""
        try:
            with run_lock(self.database, run_id):
                try:
                    result = self.session.cancel(run_id)
                except IndexError:  # created but no events yet: complete the start first
                    self.session.recover(run_id)
                    result = self.session.cancel(run_id)
        except (OSError, ValueError, RuntimeError, TimeoutError, IndexError, sqlite3.Error) as exc:
            return None, _reason(f"run cancel failed: {exc}")
        status = result.get("status")
        teardown = (result.get("worker_teardown") or {}).get("status")
        if status not in TERMINAL_RUN:
            return None, f"run still {status} after cancel"
        if teardown not in TEARDOWN_OK:
            return None, f"sandbox worker teardown {teardown}"
        return status, ""

    def _finalize(self, batch_id: str, spec: BatchSpec, cancelled: bool, task: dict[str, Any], outcome: str,
                  reason: str) -> str:
        """Settle the task's current attempt once its run is confirmed stopped.

        The intent is written first (``recovery`` + ``pending_outcome``), then the run is stopped
        through the cancel path even when it is already terminal (that path also confirms the
        sandbox worker teardown), then the outcome is recorded. Returns the recorded outcome,
        ``queued`` for a retry, or ``recovery`` when the stop is unconfirmed.
        """
        challenge_id, run_id, attempt = task["challenge_id"], task["run_id"], task["attempts"]
        reason = _reason(reason)
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='recovery', pending_outcome=?, pending_reason=? "
                       "WHERE batch_id=? AND challenge_id=?", (outcome, reason, batch_id, challenge_id))
        exists = run_id is not None and self._run_exists(run_id)
        if exists:
            final, problem = self._stop(run_id)
            if final is None:
                return self._recovery(batch_id, challenge_id, outcome, reason, problem)
            if final == "solved":  # a verified solve always wins over a later classification
                outcome, reason = "solved", "local SHA-256 commitment verified"
        if exists and task["runtime"] == "service":
            try:
                stopped = self._service_runner(spec).stop(run_id).get("status")
            except (OSError, ValueError, RuntimeError) as exc:
                stopped = _reason(f"failed: {exc}")
            if stopped != "stopped":
                return self._recovery(batch_id, challenge_id, outcome, reason, f"service teardown {stopped}")
        retry = outcome in RETRYABLE and attempt < spec.max_attempts and not cancelled
        now = self.clock()
        with self._db() as db, db:
            if run_id is not None and exists:
                db.execute("UPDATE benchmark_batch_attempts SET finished=?, outcome=?, reason=? "
                           "WHERE batch_id=? AND challenge_id=? AND attempt=? AND finished IS NULL",
                           (now, outcome, reason, batch_id, challenge_id, attempt))
            elif run_id is not None:
                # The reserved run was never created: this attempt did not happen.
                db.execute("DELETE FROM benchmark_batch_attempts WHERE batch_id=? AND challenge_id=? AND attempt=?",
                           (batch_id, challenge_id, attempt))
                db.execute("UPDATE benchmark_batch_tasks SET attempts=attempts-1 WHERE batch_id=? AND challenge_id=?",
                           (batch_id, challenge_id))
                retry = not cancelled
            if retry:
                db.execute("UPDATE benchmark_batch_tasks SET state='queued', run_id=NULL, leased=NULL, deadline=NULL, "
                           "pending_outcome=NULL, pending_reason=NULL, outcome=NULL, reason=? "
                           "WHERE batch_id=? AND challenge_id=?",
                           (_reason(f"retry after {outcome}: {reason}"), batch_id, challenge_id))
            else:
                db.execute("UPDATE benchmark_batch_tasks SET state='done', pending_outcome=NULL, pending_reason=NULL, "
                           "outcome=?, reason=?, finished=? WHERE batch_id=? AND challenge_id=?",
                           (outcome, reason, now, batch_id, challenge_id))
        return "queued" if retry else outcome

    def _recovery(self, batch_id: str, challenge_id: str, outcome: str, reason: str, problem: str) -> str:
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='recovery', pending_outcome=?, pending_reason=?, "
                       "reason=? WHERE batch_id=? AND challenge_id=?",
                       (outcome, reason, _reason(f"{reason}; stop unconfirmed: {problem}"), batch_id, challenge_id))
        return "recovery"

    def _classify(self, run_id: str, deadline: float | None) -> tuple[str, str] | None:
        """Outcome from the run state, or None while the run may still progress."""
        try:
            context = self.session.context(run_id)
        except (ValueError, IndexError, sqlite3.Error) as exc:
            return "environment", f"run state unreadable: {exc}"
        status = context["status"]
        if status == "solved":
            return "solved", "local SHA-256 commitment verified"
        if status == "exhausted":
            if context["actions_remaining"] == 0:
                return "budget", "action budget used"
            return "timeout", "run wall-clock budget used"
        if status == "cancelled":
            return "cancelled", "run cancelled outside the batch"
        if status == "policy_denied":
            return "policy", "run stopped by a policy denial"
        if status == "error":
            return "environment", "run ended in an error state"
        # Enforce the budget even when the solver stops calling METIS.
        if context["actions_remaining"] == 0:
            return "budget", "action budget used"
        if context["budget"]["clock_started"] and context["seconds_remaining"] == 0:
            return "timeout", "run wall-clock budget used"
        if deadline is not None and self.clock() >= deadline:
            return "timeout", "batch lease deadline passed"
        return None

    def _reconcile(self, batch_id: str, spec: BatchSpec, cancelled: bool) -> None:
        with self._db() as db:
            db.row_factory = sqlite3.Row
            rows = [dict(row) for row in db.execute(
                "SELECT * FROM benchmark_batch_tasks WHERE batch_id=? AND state IN ('queued','starting','running',"
                "'recovery') ORDER BY position", (batch_id,))]
        for task in rows:
            state = task["state"]
            if state == "queued":
                if cancelled:
                    with self._db() as db, db:
                        db.execute("UPDATE benchmark_batch_tasks SET state='done', outcome='cancelled', "
                                   "reason='batch cancelled before dispatch', finished=? "
                                   "WHERE batch_id=? AND challenge_id=? AND state='queued'",
                                   (self.clock(), batch_id, task["challenge_id"]))
                continue
            if state == "recovery":
                outcome = "cancelled" if cancelled and task["pending_outcome"] in RETRYABLE \
                    else task["pending_outcome"]
                self._finalize(batch_id, spec, cancelled, task, outcome, task["pending_reason"] or "")
                continue
            if state == "starting":
                # Dispatch is serialized by the batch lock, so a 'starting' row means the controller
                # stopped mid-dispatch. The reserved run id finds the run if it was created.
                self._finalize(batch_id, spec, cancelled, task, "cancelled" if cancelled else "environment",
                               "dispatch interrupted")
                continue
            verdict = self._classify(task["run_id"], task["deadline"])
            if verdict is not None:
                outcome, reason = verdict
                if cancelled and outcome in RETRYABLE:
                    outcome = "cancelled"
                self._finalize(batch_id, spec, cancelled, task, outcome, reason)
            elif cancelled:
                self._finalize(batch_id, spec, cancelled, task, "cancelled", "batch cancelled")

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
        snapshot = manifests_path.read_bytes()  # one read: the digest and the parse use the same bytes
        manifests = parse_manifests(snapshot)
        spec = BatchSpec.model_validate({
            "dataset_root": str(root), "manifests_sha256": hashlib.sha256(snapshot).hexdigest(),
            "ids": ids, "split": split, "max_actions": max_actions, "wall_seconds": wall_seconds,
            "lease_seconds": lease_seconds, "max_attempts": max_attempts, "concurrency": concurrency,
            "allow_service": allow_service, "include_answer_in_artifact": include_answer_in_artifact,
            "engine": engine, "oracle_store": str(store)})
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
                          manifest.model_dump_json() if manifest else None,
                          "done" if reason else "queued", "excluded" if reason else None, reason))
        spec_json = spec.model_dump_json()
        with self._db() as db, db:
            db.execute("INSERT INTO benchmark_batches (batch_id, created, spec, spec_sha256) VALUES (?, ?, ?, ?)",
                       (batch_id, self.clock(), spec_json, hashlib.sha256(spec_json.encode()).hexdigest()))
            db.executemany("INSERT INTO benchmark_batch_tasks (batch_id, challenge_id, position, category, runtime, "
                           "manifest, state, outcome, reason) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", tasks)
        return self.status(batch_id)

    def next(self, batch_id: str, *, slots: int | None = None) -> dict[str, Any]:
        """Collect finished runs, then dispatch queued tasks up to the batch concurrency."""
        with self._lock(batch_id):
            spec, _digest, cancelled = self._spec(batch_id)
            self._reconcile(batch_id, spec, cancelled)
            assignments: list[dict[str, Any]] = []
            if cancelled:
                return {"batch_id": batch_id, "assignments": [], "cancelled": True, "remaining": self._counts(batch_id)}
            with self._db() as db:
                busy = db.execute("SELECT COUNT(*) FROM benchmark_batch_tasks WHERE batch_id=? AND "
                                  "state IN ('starting','running','recovery')", (batch_id,)).fetchone()[0]
                queued = db.execute("SELECT challenge_id, attempts, manifest FROM benchmark_batch_tasks "
                                    "WHERE batch_id=? AND state='queued' ORDER BY position", (batch_id,)).fetchall()
            free = spec.concurrency - busy  # recovering runs may still be alive: they keep their slot
            if slots is not None:
                free = min(free, max(0, slots))
            root = Path(spec.dataset_root)
            for _challenge_id, attempts, manifest_json in queued[:max(0, free)]:
                manifest = BenchmarkManifest.model_validate_json(manifest_json)
                assignment = self._dispatch(batch_id, spec, root, manifest, attempts + 1)
                if assignment is not None:
                    assignments.append(assignment)
            return {"batch_id": batch_id, "assignments": assignments, "cancelled": False,
                    "remaining": self._counts(batch_id)}

    def _dispatch(self, batch_id: str, spec: BatchSpec, root: Path, manifest: BenchmarkManifest,
                  attempt: int) -> dict[str, Any] | None:
        identifier = manifest.challenge_id
        now = self.clock()
        run_id = uuid4().hex
        # Reserve the run identity before the run exists: a crash at any later point is
        # recovered by looking this id up (no orphan runs).
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='starting', attempts=?, run_id=?, reason=NULL "
                       "WHERE batch_id=? AND challenge_id=?", (attempt, run_id, batch_id, identifier))
            db.execute("INSERT INTO benchmark_batch_attempts (batch_id, challenge_id, attempt, run_id, started) "
                       "VALUES (?, ?, ?, ?, ?)", (batch_id, identifier, attempt, run_id, now))
        try:
            intake_task(self.session, root, manifest, oracle_store=Path(spec.oracle_store), split=spec.split,
                        allow_service=spec.allow_service, max_actions=spec.max_actions,
                        wall_seconds=spec.wall_seconds, database=self.database, run_id=run_id)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            # Digest or provenance failures do not change on retry: record them once.
            if not self._run_exists(run_id):
                with self._db() as db, db:
                    reason = _reason(f"intake: {exc}")
                    db.execute("UPDATE benchmark_batch_attempts SET finished=?, outcome='environment', reason=? "
                               "WHERE batch_id=? AND challenge_id=? AND attempt=?",
                               (self.clock(), reason, batch_id, identifier, attempt))
                    db.execute("UPDATE benchmark_batch_tasks SET state='done', outcome='environment', reason=?, "
                               "finished=? WHERE batch_id=? AND challenge_id=?",
                               (reason, self.clock(), batch_id, identifier))
                return None
            self._finalize(batch_id, spec, False, self._task(batch_id, identifier), "environment",
                           f"intake: {exc}")
            return None
        endpoint = None
        if manifest.runtime == "service":
            try:
                endpoint = self._service_runner(spec).serve(root, manifest, run_id).get("endpoint")
            except (OSError, ValueError, RuntimeError, KeyError) as exc:
                self._finalize(batch_id, spec, False, self._task(batch_id, identifier), "environment",
                               f"service start failed: {exc}")
                return None
        deadline = now + spec.lease_seconds
        with self._db() as db, db:
            db.execute("UPDATE benchmark_batch_tasks SET state='running', leased=?, deadline=? "
                       "WHERE batch_id=? AND challenge_id=?", (now, deadline, batch_id, identifier))
        deadline_text = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(deadline))
        return {"challenge_id": identifier, "run_id": run_id, "attempt": attempt, "category": manifest.category,
                "runtime": manifest.runtime, "endpoint_granted": endpoint is not None, "deadline": deadline_text,
                "budget": {"max_actions": spec.max_actions, "wall_seconds": spec.wall_seconds},
                "brief": BRIEF.format(run_id=run_id, category=manifest.category, max_actions=spec.max_actions,
                                      wall_seconds=spec.wall_seconds, deadline=deadline_text)}

    def finish(self, batch_id: str, challenge_id: str, run_id: str, outcome: str, reason: str) -> dict[str, Any]:
        """Operator report for a solver that stopped. ``solved`` can only come from the verifier.

        ``run_id`` identifies the attempt being reported. A report for an earlier attempt of
        the task is stale and changes nothing, so a late report cannot end a newer attempt.
        """
        if outcome not in OPERATOR_OUTCOMES:
            raise ValueError("operator outcome must be unsolved or environment; solved is set by the verifier")
        reason = _reason(reason)
        if not reason:
            raise ValueError("a reason is required")
        with self._lock(batch_id):
            spec, _digest, cancelled = self._spec(batch_id)
            entry_values = [entry.get("value") for entry in AnswerVault(Path(spec.oracle_store)).load().values()]
            if any(isinstance(value, str) and value and value in reason for value in entry_values):
                raise ValueError("reason contains answer material")
            with self._db() as db:
                known = db.execute("SELECT attempt FROM benchmark_batch_attempts WHERE batch_id=? AND challenge_id=? "
                                   "AND run_id=?", (batch_id, challenge_id, run_id)).fetchone()
            if known is None:
                raise ValueError("run is not an attempt of this task")
            self._reconcile(batch_id, spec, cancelled)
            task = self._task(batch_id, challenge_id)
            if task["run_id"] != run_id or task["state"] != "running":
                with self._db() as db:
                    settled = db.execute("SELECT outcome FROM benchmark_batch_attempts WHERE batch_id=? AND "
                                         "challenge_id=? AND run_id=?", (batch_id, challenge_id, run_id)).fetchone()
                return {"challenge_id": challenge_id, "run_id": run_id, "attempt": known[0], "state": task["state"],
                        "outcome": settled[0], "changed": False,
                        "stale": task["run_id"] != run_id}
            # Stop the run first so it cannot be solved after being reported unsolved; a solve
            # verified before the stop is kept.
            result = self._finalize(batch_id, spec, cancelled, task, outcome, f"operator: {reason}")
        return {"challenge_id": challenge_id, "run_id": run_id, "attempt": known[0], "outcome": result,
                "changed": True, "stale": False}

    def cancel(self, batch_id: str) -> dict[str, Any]:
        """Mark the batch cancelled, then stop every run. Interrupted cancels finish on any later call."""
        with self._lock(batch_id):
            self._spec(batch_id)
            with self._db() as db, db:
                db.execute("UPDATE benchmark_batches SET cancelled=1 WHERE batch_id=?", (batch_id,))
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
            self._reconcile(batch_id, spec, cancelled)
            with self._db() as db:
                tasks = db.execute("SELECT challenge_id, category, runtime, state, attempts, run_id, outcome, reason "
                                   "FROM benchmark_batch_tasks WHERE batch_id=? ORDER BY position",
                                   (batch_id,)).fetchall()
        return {"batch_id": batch_id, "spec_sha256": digest, "cancelled": cancelled,
                "complete": all(row[3] == "done" for row in tasks), "counts": self._counts(batch_id),
                "tasks": [{"challenge_id": row[0], "category": row[1], "runtime": row[2], "state": row[3],
                           "attempts": row[4], "run_id": row[5], "outcome": row[6], "reason": row[7]}
                          for row in tasks]}

    def report(self, batch_id: str) -> dict[str, Any]:
        """Answer-free provenance report: spec, digests, every attempt and outcome."""
        summary = self.status(batch_id)
        spec, _digest, _cancelled = self._spec(batch_id)
        with self._db() as db:
            attempts = db.execute("SELECT challenge_id, attempt, run_id, started, finished, outcome, reason "
                                  "FROM benchmark_batch_attempts WHERE batch_id=? ORDER BY challenge_id, attempt",
                                  (batch_id,)).fetchall()
            snapshots = [row[0] for row in db.execute(
                "SELECT manifest FROM benchmark_batch_tasks WHERE batch_id=? AND manifest IS NOT NULL", (batch_id,))]
        chosen = [BenchmarkManifest.model_validate_json(item) for item in snapshots]
        timing = {row[2]: self._run_timing(row[2]) for row in attempts}
        counts = summary["counts"]
        decided = sum(counts.get(key, 0) for key in OUTCOMES if key != "excluded")
        return {**summary,
                "spec": spec.model_dump(exclude={"oracle_store"}) | {"oracle_store": "outside checkout (checked)"},
                "provenance": {"datasets": sorted({m.dataset for m in chosen}),
                               "upstream_commits": sorted({m.upstream_commit for m in chosen}),
                               "manifests_sha256": spec.manifests_sha256},
                "sample": {"tasks": len(spec.ids), "excluded": counts.get("excluded", 0), "decided": decided,
                           "solved": counts.get("solved", 0)},
                # ``seconds``: dispatch until the controller settled the attempt. ``span_seconds``:
                # first METIS action until the run's last event (see ``action_span``).
                "attempts": [{"challenge_id": row[0], "attempt": row[1], "run_id": row[2],
                              "seconds": None if row[4] is None else round(row[4] - row[3], 1),
                              **timing[row[2]], "outcome": row[5], "reason": row[6]} for row in attempts]}

    def _run_timing(self, run_id: str) -> dict[str, Any]:
        with self._db() as db:
            rows = db.execute("SELECT payload, timestamp FROM events WHERE run_id=? ORDER BY sequence",
                              (run_id,)).fetchall()
        return action_span(rows)

    def evidence(self, batch_id: str, *, oracle_store: Path | None = None) -> dict[str, Any]:
        """Answer-free, machine-checkable evidence for every attempt of a batch.

        Per attempt: the run's terminal event (sequence, timestamp, status and the verifier
        kind recorded by `codex submit`), the head digest of its append-only event chain after
        the chain is re-validated, and the batch outcome. With an oracle store, a post-hoc
        string scan looks for the oracle value in the solver-visible METIS surfaces of each run
        (context JSON, event payloads, artifact snapshot files) and reports only counts. The
        scan shows the answer was not exposed through METIS; it is not an access test (it does
        not show that a solver was prevented from opening a file). Coverage is reported per
        task (``checked`` / ``oracle_missing``). Commitments, oracle values and candidates are
        never printed.
        """
        from metis.core.store import RunStore

        spec, digest, _cancelled = self._spec(batch_id)
        store = RunStore(self.database, read_only=True)
        oracles: dict[str, str] = {}
        missing: list[str] = []
        if oracle_store is not None:
            vault = AnswerVault(oracle_store).load()
            with self._db() as db:
                for (manifest_json,) in db.execute("SELECT manifest FROM benchmark_batch_tasks WHERE batch_id=? AND "
                                                   "manifest IS NOT NULL", (batch_id,)):
                    manifest = BenchmarkManifest.model_validate_json(manifest_json)
                    value = (vault.get(manifest.oracle_ref) or {}).get("value")
                    if isinstance(value, str) and value:
                        oracles[manifest.challenge_id] = value
                    else:
                        missing.append(manifest.challenge_id)
        with self._db() as db:
            attempts = db.execute("SELECT challenge_id, attempt, run_id, outcome FROM benchmark_batch_attempts "
                                  "WHERE batch_id=? ORDER BY challenge_id, attempt", (batch_id,)).fetchall()
        rows = []
        for challenge_id, attempt, run_id, outcome in attempts:
            entry: dict[str, Any] = {"challenge_id": challenge_id, "attempt": attempt, "run_id": run_id,
                                     "batch_outcome": outcome}
            events = store.read(run_id) if self._run_exists(run_id) else []
            if events:
                summary = store.audit_summary(run_id)  # raises if the hash chain does not validate
                terminal = events[-1]
                with self._db() as db:
                    stamp = db.execute("SELECT timestamp FROM events WHERE run_id=? AND sequence=?",
                                       (run_id, terminal.sequence)).fetchone()[0]
                entry |= {"terminal_status": terminal.status.value, "terminal_sequence": terminal.sequence,
                          "terminal_timestamp": stamp,
                          "verification": terminal.detail.get("verification"),
                          "solved_events": sum(event.status.value == "solved" for event in events),
                          "events": len(events), "chain_valid": bool(summary and summary["chain_valid"]),
                          "chain_head_digest": (summary or {}).get("terminal_digest")}
            if oracle_store is None:
                entry["oracle_string_scan"] = {"status": "not_requested"}
            elif challenge_id not in oracles:
                entry["oracle_string_scan"] = {"status": "oracle_missing"}
            elif not events:
                entry["oracle_string_scan"] = {"status": "no_run"}
            else:
                entry["oracle_string_scan"] = {"status": "checked", **self._exposure(run_id, oracles[challenge_id])}
            rows.append(entry)
        statuses = [row["oracle_string_scan"]["status"] for row in rows]
        return {"batch_id": batch_id, "spec_sha256": digest, "manifests_sha256": spec.manifests_sha256,
                "oracle_string_scan_coverage": {
                    "attempts": len(rows), "checked": statuses.count("checked"),
                    "oracle_missing": statuses.count("oracle_missing"), "no_run": statuses.count("no_run"),
                    "not_requested": statuses.count("not_requested"), "tasks_without_oracle": sorted(missing)},
                "attempts": rows}

    def _exposure(self, run_id: str, value: str) -> dict[str, int]:
        needle = value.encode()
        context = json.dumps(self.session.context(run_id)).encode()
        with self._db() as db:
            payloads = [row[0].encode() for row in db.execute("SELECT payload FROM events WHERE run_id=?", (run_id,))]
        files = hits = 0
        root = self.session.artifact_root(run_id)
        if root is not None:
            for path in sorted(Path(root).rglob("*")):
                if path.is_file() and not path.is_symlink():
                    files += 1
                    hits += needle in path.read_bytes()
        return {"context_hits": int(needle in context), "event_payload_hits": sum(needle in p for p in payloads),
                "artifact_files": files, "artifact_file_hits": hits}


def action_span(rows: list[tuple[str, str]]) -> dict[str, Any]:
    """Actions and elapsed span of a run from its (payload, ISO timestamp) event rows.

    ``span_seconds`` is wall-clock time from the first ``executing`` event to the run's last
    event. It includes everything in between (solver reasoning, the solver's own scripts,
    waiting) and, when the controller stopped the run, the wait until that stop. It is not
    the solver's total time and not METIS processing time.
    """
    from datetime import datetime

    executing = [stamp for payload, stamp in rows if json.loads(payload).get("status") == "executing"]
    if not executing:
        return {"actions_used": 0, "span_seconds": None}
    start, end = datetime.fromisoformat(executing[0]), datetime.fromisoformat(rows[-1][1])
    return {"actions_used": len(executing), "span_seconds": round((end - start).total_seconds(), 1)}
