"""Codex supplies reasoning; these commands provide bounded data tools and evidence."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import sqlite3
import stat
import tempfile
import time
from contextlib import closing
from pathlib import Path
from typing import Literal
from uuid import uuid4

from metis.core.artifacts import artifact_stream
from metis.core.contracts import ChallengeManifest, RunEvent, RunStatus
from metis.core.ctf_artifacts import (
    ALLOWED_OPTIONS,
    ARTIFACT_ERRORS,
    ARTIFACT_TOOLS,
    DERIVE_TOOLS,
    MAX_FILE,
    inspect_file,
)
from metis.core.ctf_tools import DATA_TOOLS, input_shape, transform
from metis.core.ctf_triage import triage
from metis.core.run_lock import locked, operation_lock, run_lock
from metis.core.runtime import ToolRequest
from metis.core.store import RunStore

NATIVE_TOOLS = DATA_TOOLS
MAX_DERIVED_ARTIFACTS_PER_RUN = 100
MAX_ADDED_ARTIFACTS_PER_RUN = 100
MAX_LEGACY_ADDED_ARTIFACTS_FOR_PURGE = 4096
MAX_ADDED_ARTIFACT_NAME = 60
MAX_LEGACY_ADDED_ARTIFACT_NAME_BYTES = 255


class DerivedArtifactLimitError(ValueError):
    """Raised before mutation when a run exceeds the derived-artifact cap."""

    def __init__(self, count: int):
        self.count = count
        self.limit = MAX_DERIVED_ARTIFACTS_PER_RUN
        super().__init__("derived artifact count exceeds per-run limit")


def _artifact_evidence(tool: str, output: dict) -> dict[str, str]:
    """Project sensitive artifact results into small, domain-level audit facts."""
    detail = {"tool_ok": str(output.get("ok") is True).lower(), "artifact_tool": tool}
    result = output.get("result")
    if not isinstance(result, dict):
        return detail

    def add(key: str, value: object) -> None:
        if isinstance(value, (str, int, float, bool)):
            detail[key] = str(value)[:80]

    if tool == "infozip_seed":
        add("found", result.get("found"))
        if result.get("reason") in {"too_few_members", "no_time_hint", "work_exceeds_budget", "no_seed_in_range"}:
            add("reason", result["reason"])
        if result.get("generator") in {"glibc", "msvc"}:
            add("generator", result["generator"])
        if result.get("salt") in {"pid", "pi"}:
            add("salt", result["salt"])
        for key in ("members", "matched_leaked_bytes", "tried_seeds", "seconds"):
            add(key, result.get(key))
    elif tool == "zipcrypto_attack":
        add("found", result.get("found"))
        if result.get("reason") in {"not_enough_plaintext", "plaintext_outside_ciphertext", "work_exceeds_budget", "no_solution"}:
            add("reason", result["reason"])
        if result.get("stage") in {"z-reduction", "key-search"}:
            add("stage", result["stage"])
        for key in ("tried", "workers", "seconds"):
            add(key, result.get(key))
    elif tool in {"zipcrypto_stay_scan", "zipcrypto_stay_stage2", "zipcrypto_stay_recover"}:
        for key in ("next_index", "complete", "scanned", "hits_count", "seconds"):
            add(key, result.get(key))
        if tool == "zipcrypto_stay_recover":
            for key in ("next_product", "next_extra", "product_count", "keys_count"):
                add(key, result.get(key))
        if result.get("reason") in {"work_exceeds_budget", "memory_limit_exceeded", "isolation_unavailable",
                                     "worker_failed", "header_observation_mismatch",
                                     "observation_count_mismatch"}:
            add("reason", result["reason"])
        if result.get("stage") in {"sandbox-timeout", "sandbox-oom", "cgroup-check",
                                    "worker-output", "input-validation", "stay-first-stage-scan"}:
            add("stage", result["stage"])
    elif tool == "zipcrypto_decrypt":
        add("crc_ok", result.get("crc_ok"))
        add("plaintext_bytes", result.get("size"))
        add("stay_header_ok", result.get("stay_header_ok"))
    elif tool == "zipcrypto_info":
        members = result.get("members")
        add("member_count", len(members) if isinstance(members, list) else None)
        add("encrypted_members", result.get("encrypted_members"))
    return detail


class CodexSession:
    def __init__(self, database: Path):
        database.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.database = database
        created = not database.exists()
        self.store = RunStore(database)
        if created:
            database.chmod(0o600)
        with sqlite3.connect(database, timeout=30) as db:
            # Several swarm workers share this database; WAL lets readers and one
            # writer proceed concurrently (the setting persists in the file).
            db.execute("PRAGMA journal_mode=WAL")
            # Serialize schema inspection and migrations. Without taking the write
            # lock before reading table_info, concurrent workers can both observe a
            # missing column and race to add it.
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS codex_sessions (
                run_id TEXT PRIMARY KEY, manifest TEXT NOT NULL, commitment TEXT,
                started REAL NOT NULL, max_actions INTEGER NOT NULL,
                wall_seconds INTEGER NOT NULL)""")
            columns = {row[1] for row in db.execute("PRAGMA table_info(codex_sessions)")}
            if "artifact_root" not in columns:
                db.execute("ALTER TABLE codex_sessions ADD COLUMN artifact_root TEXT")
            # Older databases stored absolute artifact roots; store them relative to the
            # state directory so the whole checkout can be moved or copied.
            base = database.parent.resolve()
            for run_id, stored in db.execute(
                    "SELECT run_id, artifact_root FROM codex_sessions WHERE artifact_root LIKE '/%'").fetchall():
                path = Path(stored)
                if path.is_relative_to(base):
                    db.execute("UPDATE codex_sessions SET artifact_root=? WHERE run_id=?",
                               (path.relative_to(base).as_posix(), run_id))
                elif not path.exists() and (base / path.name).is_dir():
                    # The checkout was moved: the snapshot now lives beside the database.
                    db.execute("UPDATE codex_sessions SET artifact_root=? WHERE run_id=?", (path.name, run_id))
            if "activated" not in columns:
                # The wall-clock budget starts at the first action, not at intake, so a
                # portfolio opened at once does not expire together.
                db.execute("ALTER TABLE codex_sessions ADD COLUMN activated REAL")
            if "evaluation_split" not in columns:
                # Unknown/unlisted sessions are treated conservatively by MUNIN retrieval.
                db.execute("ALTER TABLE codex_sessions ADD COLUMN evaluation_split TEXT NOT NULL DEFAULT 'unlisted'")
            db.execute("""CREATE TABLE IF NOT EXISTS codex_active_operations (
                run_id TEXT PRIMARY KEY, operation_id TEXT NOT NULL, assignment_id TEXT,
                attempt_id TEXT, cancel_requested INTEGER NOT NULL DEFAULT 0, started REAL NOT NULL)""")

    def _emit(self, run_id: str, status: RunStatus, **detail: str) -> int:
        events = self.store.read(run_id)
        sequence = len(events)
        self.store.append(RunEvent(run_id=run_id, sequence=sequence, status=status, detail=detail))
        return sequence

    def start(self, manifest: ChallengeManifest, *, commitment: str | None = None,
              max_actions: int = 40, wall_seconds: int = 1200,
              artifact_root: Path | None = None,
              evaluation_split: str = "unlisted", run_id: str | None = None) -> dict:
        """Create a run. ``run_id`` lets a controller reserve the identity before the run exists,
        so a crash between creation and the controller's own record can be recovered (ADR 0008)."""
        manifest = ChallengeManifest.model_validate(manifest.model_dump())
        if run_id is not None and not re.fullmatch(r"[0-9a-f]{32}", run_id):
            raise ValueError("reserved run id must be 32 lowercase hex characters")
        if manifest.artifacts and artifact_root is None:
            raise ValueError("artifact root is required for file challenges")
        root = str(artifact_root.resolve(strict=True)) if artifact_root is not None else None
        if root is not None and not Path(root).is_dir():
            raise ValueError("artifact root must be a directory")
        if root is not None and Path(root).is_relative_to(self.database.parent.resolve()):
            root = Path(root).relative_to(self.database.parent.resolve()).as_posix()
        if commitment is not None and not re.fullmatch(r"[0-9a-f]{64}", commitment):
            raise ValueError("invalid SHA-256 verification commitment")
        if evaluation_split not in {"practice", "competition", "heldout", "unlisted"}:
            raise ValueError("evaluation_split must be practice, competition, heldout or unlisted")
        if not 1 <= max_actions <= 1000 or not 1 <= wall_seconds <= 86_400:
            raise ValueError("invalid session budget")
        run_id = run_id or uuid4().hex
        with sqlite3.connect(self.database) as db:
            if db.execute("SELECT 1 FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone():
                raise ValueError("run id already exists")
            db.execute("INSERT INTO codex_sessions "
                       "(run_id, manifest, commitment, started, max_actions, wall_seconds, artifact_root, "
                       "evaluation_split) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (
                run_id, manifest.model_dump_json(), commitment, time.time(),
                max_actions, wall_seconds, root, evaluation_split,
            ))
        for state in (RunStatus.NEW, RunStatus.VALIDATED, RunStatus.CLASSIFIED, RunStatus.PLANNING):
            self._emit(run_id, state)
        return self.context(run_id)

    def _session(self, run_id: str) -> tuple:
        with closing(sqlite3.connect(self.database)) as db:
            row = db.execute("SELECT manifest, commitment, started, max_actions, wall_seconds "
                             "FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ValueError("Codex session not found")
        return row

    def context(self, run_id: str) -> dict:
        manifest, commitment, _started, max_actions, wall_seconds = self._session(run_id)
        events = self.store.read(run_id)
        used = sum(event.status == RunStatus.EXECUTING for event in events)
        with sqlite3.connect(self.database) as db:
            activated = db.execute("SELECT activated FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone()[0]
            evaluation_split = db.execute(
                "SELECT evaluation_split FROM codex_sessions WHERE run_id=?", (run_id,)
            ).fetchone()[0]
        clock = activated if activated is not None else time.time()
        return {
            "run_id": run_id, "status": events[-1].status.value,
            "challenge": json.loads(manifest), "tools": sorted(NATIVE_TOOLS),
            "evaluation_split": evaluation_split,
            "artifact_tools": sorted(ARTIFACT_TOOLS),
            "triage": triage(ChallengeManifest.model_validate_json(manifest), self._artifact_magics(run_id)),
            "network_tools": self._network_tools(run_id),
            "verification_available": commitment is not None,
            "actions_remaining": max(0, max_actions - used),
            "seconds_remaining": max(0, round(clock + wall_seconds - time.time())),
            "budget": {"max_actions": max_actions, "wall_seconds": wall_seconds,
                       "clock_started": activated is not None},
        }

    def _network_tools(self, run_id: str) -> list[dict]:
        with sqlite3.connect(self.database) as db:
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='remote_endpoints'"
                              ).fetchone():
                return []
            rows = db.execute("SELECT idx,host,port,tls FROM remote_endpoints WHERE run_id=? ORDER BY idx",
                              (run_id,)).fetchall()
        return [{"index": idx, "host": host, "port": port, "tls": bool(tls),
                 "operations": ["remote exchange", "remote pipe"]} for idx, host, port, tls in rows]

    def _reserve(self, run_id: str, operation: str, **detail: str) -> None:
        context = self.context(run_id)
        exhausted = ValueError(
            "session budget exhausted; an operator can resume this run with "
            f"`metis codex extend {run_id} --actions N --seconds S`"
        )
        if (context["status"] == RunStatus.EXHAUSTED.value
                and self.store.read(run_id)[-1].detail.get("reason") == "budget_limit"):
            raise exhausted
        if context["status"] != RunStatus.PLANNING.value:
            raise ValueError("session is not awaiting a decision")
        if not context["actions_remaining"] or not context["seconds_remaining"]:
            self._emit(run_id, RunStatus.EXHAUSTED, reason="budget_limit")
            raise exhausted
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_sessions SET activated=? WHERE run_id=? AND activated IS NULL",
                       (time.time(), run_id))
        self._emit(run_id, RunStatus.EXECUTING, operation=operation, **detail)

    @locked
    def set_split(self, run_id: str, split: str) -> dict:
        """Operator decision: label an unlisted run practice or competition so MUNIN recall applies.

        Held-out runs, and moves into held-out, are refused: held-out isolation is fixed at intake.
        """
        if split not in {"practice", "competition"}:
            raise ValueError("split must be practice or competition")
        current = self.context(run_id)["evaluation_split"]
        if current == "heldout":
            raise ValueError("held-out runs keep their split")
        if current == split:
            return {"run_id": run_id, "evaluation_split": split, "changed": False}
        if current != "unlisted":
            raise ValueError("only unlisted runs can be relabelled")
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_sessions SET evaluation_split=? WHERE run_id=? AND evaluation_split='unlisted'",
                       (split, run_id))
        return {"run_id": run_id, "evaluation_split": split, "changed": True}

    @locked
    def extend(self, run_id: str, *, actions: int = 0, seconds: int = 0) -> dict:
        """Operator-approved budget extension; also resumes a budget-exhausted run.

        Keeps the run identity, attempt history and duplicate-candidate protection,
        which reopening the problem as a new run would lose.
        """
        _, _, _, max_actions, wall_seconds = self._session(run_id)
        if actions < 0 or not 0 <= seconds <= 86_400 or not (actions or seconds):
            raise ValueError("extension must add actions and/or 0-86400 seconds")
        with sqlite3.connect(self.database) as db:
            activated = db.execute("SELECT activated FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone()[0]
        # Time already spent past the old limit is forgiven: `seconds` means "this
        # much more from now", which is what an operator expects after expiry.
        elapsed = time.time() - activated if activated is not None else 0.0
        used = sum(event.status == RunStatus.EXECUTING for event in self.store.read(run_id))
        new_seconds = int(max(wall_seconds, elapsed)) + seconds
        new_actions = max(max_actions, used) + actions
        if new_actions - used > 2000:
            raise ValueError("extension exceeds the hard action ceiling")
        events = self.store.read(run_id)
        status = events[-1].status
        if status not in {RunStatus.PLANNING, RunStatus.EXHAUSTED}:
            raise ValueError("only planning or budget-exhausted runs can be extended")
        if status == RunStatus.EXHAUSTED and events[-1].detail.get("reason") != "budget_limit":
            raise ValueError("run was not stopped by its budget")
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_sessions SET max_actions=?, wall_seconds=? WHERE run_id=?",
                       (new_actions, new_seconds, run_id))
        if status == RunStatus.EXHAUSTED:
            self._emit(run_id, RunStatus.PLANNING, reason="operator_budget_extension")
        return self.context(run_id)

    @locked
    def act(self, run_id: str, request: ToolRequest) -> dict:
        request = ToolRequest.model_validate(request.model_dump())
        request.data.encode()  # Reject invalid Unicode before changing session state.
        self._reserve(run_id, "native_data_transform",
                      tool=request.tool if request.tool in NATIVE_TOOLS else "denied",
                      request_sha256=hashlib.sha256(request.model_dump_json().encode()).hexdigest())
        result = transform(request)
        evidence_sequence = self._emit(run_id, RunStatus.OBSERVING, tool_ok=str(result.ok).lower())
        self._emit(run_id, RunStatus.REPLANNING)
        self._emit(run_id, RunStatus.PLANNING)
        # Return data to Codex, but never persist decoded answers in evidence.
        return {"run_id": run_id, **result.model_dump(), "_evidence_sequence": evidence_sequence}

    @locked
    def submit(self, run_id: str, candidate: str) -> dict:
        if len(candidate.encode()) > 65_536:
            raise ValueError("candidate exceeds limit")
        if not candidate:
            return {"run_id": run_id, "verified": False, "reason": "empty candidate; nothing was checked or charged",
                    "status": self.context(run_id)["status"]}
        self._reserve(run_id, "submit_candidate")
        self._emit(run_id, RunStatus.OBSERVING)
        self._emit(run_id, RunStatus.VERIFYING)
        commitment = self._session(run_id)[1]
        accepted = commitment is not None and hmac.compare_digest(
            hashlib.sha256(candidate.encode()).hexdigest(), commitment,
        )
        if accepted:
            self._emit(run_id, RunStatus.SOLVED, verification="local_sha256_commitment")
        else:
            self._emit(run_id, RunStatus.REPLANNING, reason="candidate_unverified")
            self._emit(run_id, RunStatus.PLANNING)
        output: dict = {"run_id": run_id, "verified": accepted, "status": self.context(run_id)["status"]}
        if commitment is None:
            output["reason"] = ("verification unavailable: this run has no --expected-sha256 commitment; "
                                "submit through the platform (web submit) to verify")
        elif not accepted:
            output["reason"] = "candidate does not match the run's SHA-256 commitment"
        return output

    def artifact(self, run_id: str, name: str, tool: str, options: dict | None = None, *,
                 _owner: tuple[str, str] | None = None, _retain_operation: bool = False) -> dict:
        operation_id = uuid4().hex
        with operation_lock(self.database, run_id):
            with run_lock(self.database, run_id):
                manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
                if name not in manifest.artifacts or tool not in ARTIFACT_TOOLS:
                    raise ValueError("artifact or operation is outside the declared scope")
                root = self.artifact_root(run_id)
                if root is None:
                    raise ValueError("no artifact root registered")
                if _owner is not None:
                    with sqlite3.connect(self.database) as db:
                        job = db.execute("SELECT state,attempt_id,deadline FROM agent_jobs "
                                         "WHERE assignment_id=?", (_owner[0],)).fetchone()
                    if job is None or job[:2] != ("running", _owner[1]):
                        raise ValueError("assignment ended before its artifact operation started")
                    if job[2] and time.time() > job[2]:
                        raise ValueError("assignment deadline expired before its artifact operation started")
                self._reserve(run_id, "read_only_artifact_analysis", tool=tool)
                with sqlite3.connect(self.database) as db:
                    db.execute("INSERT OR REPLACE INTO codex_active_operations "
                               "(run_id,operation_id,assignment_id,attempt_id,cancel_requested,started) "
                               "VALUES (?,?,?,?,0,?)", (run_id, operation_id,
                                                         _owner[0] if _owner else None,
                                                         _owner[1] if _owner else None, time.time()))
            try:
                zipcrypto_runner = None
                if tool == "zipcrypto_attack":
                    from metis.core.ctf_zipcrypto_worker import run_zipcrypto_attack
                    def zipcrypto_runner(data, settings):
                        return run_zipcrypto_attack(self.database, run_id, name, settings,
                                                    _operation_id=operation_id)
                elif tool == "zipcrypto_stay_scan":
                    from metis.core.ctf_zipcrypto_worker import run_zipcrypto_stay_scan
                    def zipcrypto_runner(data, settings):
                        return run_zipcrypto_stay_scan(self.database, run_id, name, settings,
                                                       _operation_id=operation_id)
                elif tool == "zipcrypto_stay_stage2":
                    from metis.core.ctf_zipcrypto_worker import run_zipcrypto_stay_stage2
                    def zipcrypto_runner(data, settings):
                        return run_zipcrypto_stay_stage2(self.database, run_id, name, settings,
                                                         _operation_id=operation_id)
                elif tool == "zipcrypto_stay_recover":
                    from metis.core.ctf_zipcrypto_worker import run_zipcrypto_stay_recover
                    def zipcrypto_runner(data, settings):
                        return run_zipcrypto_stay_recover(self.database, run_id, name, settings,
                                                          _operation_id=operation_id)
                result = inspect_file(root, name, tool, options, zipcrypto_runner=zipcrypto_runner)
                output = {"run_id": run_id, "ok": True, "result": result, "_tool": tool}
            except ARTIFACT_ERRORS as exc:
                output = {"run_id": run_id, "ok": False, "error": "artifact rejected or unsupported",
                          "error_type": type(exc).__name__, "_tool": tool}
                output["detail"] = _safe_cause(exc)
            except BaseException:
                self._finish_artifact_operation(run_id, operation_id, {"ok": False})
                raise
            return self._finish_artifact_operation(run_id, operation_id, output,
                                                  retain=_retain_operation and output.get("ok") is True)

    def _finish_artifact_operation(self, run_id: str, operation_id: str, output: dict,
                                   *, retain: bool = False) -> dict:
        with run_lock(self.database, run_id):
            with sqlite3.connect(self.database) as db:
                row = db.execute("SELECT cancel_requested FROM codex_active_operations "
                                  "WHERE run_id=? AND operation_id=?", (run_id, operation_id)).fetchone()
                if not retain or row is None or row[0]:
                    db.execute("DELETE FROM codex_active_operations WHERE run_id=? AND operation_id=?",
                               (run_id, operation_id))
            if row is None or row[0] or self.context(run_id)["status"] != RunStatus.EXECUTING.value:
                if self.context(run_id)["status"] == RunStatus.EXECUTING.value:
                    self._emit(run_id, RunStatus.OBSERVING, tool_ok="false", cancelled="true")
                    self._emit(run_id, RunStatus.REPLANNING)
                    self._emit(run_id, RunStatus.PLANNING)
                return {"run_id": run_id, "ok": False, "cancelled": True,
                        "error": "artifact result discarded after cancellation or recovery"}
            evidence_sequence = self._emit(run_id, RunStatus.OBSERVING,
                                           **_artifact_evidence(output.get("_tool", "unknown"), output))
            self._emit(run_id, RunStatus.REPLANNING)
            self._emit(run_id, RunStatus.PLANNING)
            return {key: value for key, value in output.items() if key != "_tool"} | {
                "_evidence_sequence": evidence_sequence}

    def export(self, run_id: str, name: str, destination: Path) -> dict:
        """Copy one declared artifact into a directory for host-side static tools.

        The copy is non-executable (0600) and recorded as evidence. Challenge
        programs still run only through ``metis sandbox``. The destination must
        lie outside the private state directory (agents must not read it) or in
        its ``work/`` directory, where agents keep their helper files.
        """
        operation_id = uuid4().hex
        state = self.database.parent.resolve()
        work = state / "work"
        requested = Path(destination).expanduser()
        # Agents keep helper files under work/; create a missing directory there instead of
        # refusing (agents otherwise fell back to reading run snapshots directly).
        # Resolve symlinks first: a lexical check would let work/link -> state create directories
        # in the private state directory before the export is refused.
        absolute = requested if requested.is_absolute() else Path.cwd() / requested
        resolved = absolute.resolve(strict=False)
        if not resolved.exists() and work.resolve() in resolved.parents:
            resolved.mkdir(parents=True, exist_ok=True, mode=0o700)
        if not requested.exists():
            raise ValueError("export destination must be an existing directory (directories under "
                             ".metis-state/work/ are created automatically)")
        target_dir = requested.resolve(strict=True)
        if not target_dir.is_dir():
            raise ValueError("export destination must be an existing directory")
        if (target_dir == state or state in target_dir.parents) \
                and not (target_dir == work or work in target_dir.parents):
            raise ValueError("export destination must be outside the METIS state directory "
                             "(its work/ directory is allowed)")
        with operation_lock(self.database, run_id):
            with run_lock(self.database, run_id):
                manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
                if name not in manifest.artifacts:
                    raise ValueError("artifact is outside the declared scope")
                root = self.artifact_root(run_id)
                if root is None:
                    raise ValueError("no artifact root registered")
                self._reserve(run_id, "read_only_artifact_analysis", tool="export")
                with sqlite3.connect(self.database) as db:
                    db.execute("INSERT OR REPLACE INTO codex_active_operations "
                               "(run_id,operation_id,assignment_id,attempt_id,cancel_requested,started) "
                               "VALUES (?,?,NULL,NULL,0,?)", (run_id, operation_id, time.time()))
            target = target_dir / re.sub(r"[^\w.-]", "_", name)
            created = False
            try:
                digest, size = hashlib.sha256(), 0
                descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                created = True
                with (os.fdopen(descriptor, "wb") as stream,
                      artifact_stream(root, name, max_bytes=MAX_FILE) as source):
                    while chunk := source.read(1_048_576):
                        size += len(chunk)
                        digest.update(chunk)
                        stream.write(chunk)
                output = {"run_id": run_id, "ok": True, "_tool": "export",
                          "result": {"path": str(target), "size": size, "sha256": digest.hexdigest()}}
            except (OSError, ValueError) as exc:
                if created:
                    target.unlink(missing_ok=True)
                output = {"run_id": run_id, "ok": False, "error": "export failed",
                          "error_type": type(exc).__name__, "detail": _safe_cause(exc), "_tool": "export"}
            except BaseException:
                self._finish_artifact_operation(run_id, operation_id, {"ok": False})
                raise
            return self._finish_artifact_operation(run_id, operation_id, output)

    def cancel_active_operation(self, run_id: str, assignment_id: str, attempt_id: str) -> dict:
        """Request cancellation of this assignment's active artifact operation."""
        with run_lock(self.database, run_id):
            with sqlite3.connect(self.database) as db:
                row = db.execute("SELECT operation_id FROM codex_active_operations WHERE run_id=? "
                                 "AND assignment_id=? AND attempt_id=?", (run_id, assignment_id,
                                                                           attempt_id)).fetchone()
                if row is None:
                    return {"status": "not_running"}
                db.execute("UPDATE codex_active_operations SET cancel_requested=1 WHERE run_id=? "
                           "AND operation_id=?", (run_id, row[0]))
            from metis.core.ctf_sandbox import cancel_registered_worker
            teardown = cancel_registered_worker(self.database, run_id)
            return {"status": "requested", "worker_teardown": teardown}

    def intake(self, *, title: str, description: str, paths: list[Path],
               categories: list[str] | None = None, commitment: str | None = None,
               max_actions: int = 80, wall_seconds: int = 3600,
               evaluation_split: str = "unlisted", run_id: str | None = None) -> dict:
        if len(paths) > 32 or len(description.encode()) > 65_536:
            raise ValueError("intake limit exceeded")
        workspace = Path(tempfile.mkdtemp(prefix=".metis-artifacts-", dir=self.database.parent))
        try:
            copied = []
            total = 0
            for index, supplied in enumerate(paths):
                # The user named these paths explicitly; resolve OS-level symlinks such as
                # macOS /tmp -> /private/tmp. The target must still be a bounded regular file.
                path = supplied.resolve(strict=True)
                name = f"{index:02d}-" + re.sub(r"[^\w.-]", "_", supplied.name)[:40]
                descriptor = os.open(workspace / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with (os.fdopen(descriptor, "wb") as stream,
                      artifact_stream(path.parent, path.name, max_bytes=MAX_FILE) as source):
                    consumed = 0
                    while chunk := source.read(1_048_576):
                        consumed += len(chunk)
                        total += len(chunk)
                        if consumed > MAX_FILE or total > 512 * 1024 * 1024:
                            raise ValueError("intake exceeds file or total byte limit")
                        stream.write(chunk)
                copied.append(name)
            identity = "ctf-" + uuid4().hex
            manifest = ChallengeManifest.model_validate({
                "challenge_id": identity, "title": title, "description": description,
                "categories": categories or [], "artifacts": copied,
                "scope": {"authorized": True, "granted_by": "explicit-user-intake",
                          "challenge_id": identity},
            })
            return self.start(manifest, artifact_root=workspace, commitment=commitment,
                              max_actions=max_actions, wall_seconds=wall_seconds,
                              evaluation_split=evaluation_split, run_id=run_id)
        except (OSError, ValueError):
            shutil.rmtree(workspace)
            raise

    def derive(self, run_id: str, name: str, tool: str, options: dict | None = None, *,
               _owner: tuple[str, str] | None = None, _defer_store: bool = False) -> dict:
        if tool not in DERIVE_TOOLS:
            raise ValueError("only bounded archive decoding can derive an artifact")
        if tool in {"gzip", "zlib", "bzip2", "xz"} and "max_bytes" not in (options or {}):
            # Deriving materializes a file, so decode up to the cap instead of the 64 KiB
            # inline-view default; typical distributions decompress to ~100 KB (issue #175).
            options = {**(options or {}), "max_bytes": 1_048_576}
        with operation_lock(self.database, run_id):
            observation = self.artifact(run_id, name, tool, options, _owner=_owner, _retain_operation=True)
            if not observation["ok"]:
                return observation
            try:
                content = base64.b64decode(observation["result"]["base64"], validate=True)
                if len(content) > 1_048_576:
                    raise ValueError("derived artifact exceeds one MiB")
                with run_lock(self.database, run_id):
                    with sqlite3.connect(self.database) as db:
                        active = db.execute("SELECT operation_id,cancel_requested FROM codex_active_operations "
                                             "WHERE run_id=?", (run_id,)).fetchone()
                    if (active is None or active[1]
                            or self.context(run_id)["status"] != RunStatus.PLANNING.value):
                        return {"run_id": run_id, "ok": False, "cancelled": True,
                                "error": "derived output discarded after cancellation"}
                    if _defer_store:
                        return {"run_id": run_id, "ok": True,
                                "_derived_content": base64.b64encode(content).decode("ascii"),
                                "_derived_suffix": _suffix(content), "size": len(content),
                                "sha256": hashlib.sha256(content).hexdigest(),
                                "_evidence_sequence": observation["_evidence_sequence"]}
                    relative = self.store_artifact(run_id, content, suffix=_suffix(content))
                    with sqlite3.connect(self.database) as db:
                        db.execute("DELETE FROM codex_active_operations WHERE run_id=? AND operation_id=?",
                                   (run_id, active[0]))
                return {"run_id": run_id, "ok": True, "artifact": relative,
                        "size": len(content), "sha256": hashlib.sha256(content).hexdigest(),
                        "_evidence_sequence": observation["_evidence_sequence"]}
            finally:
                with sqlite3.connect(self.database) as db:
                    db.execute("DELETE FROM codex_active_operations WHERE run_id=? AND assignment_id IS ? "
                               "AND attempt_id IS ?", (run_id, _owner[0] if _owner else None,
                                                        _owner[1] if _owner else None))

    def _artifact_magics(self, run_id: str) -> dict[str, bytes]:
        """First bytes of each declared artifact (best effort; unreadable files are skipped)."""
        root = self.artifact_root(run_id)
        if root is None:
            return {}
        manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
        magics: dict[str, bytes] = {}
        for name in manifest.artifacts:
            try:
                with (root / name).open("rb") as handle:
                    magics[name] = handle.read(8)
            except OSError:
                continue
        return magics

    def user_prerequisites(self, run_id: str) -> list[dict]:
        """Questions only the user can answer (external receiver, exact libc); see ctf_prerequisites."""
        from metis.core.ctf_prerequisites import detect

        root = self.artifact_root(run_id)
        manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
        files = [root / name for name in manifest.artifacts] if root is not None else []
        return detect(files, manifest.title + "\n" + manifest.description)

    def artifact_root(self, run_id: str) -> Path | None:
        """Snapshot directory of a run; relative roots live beside the database."""
        self._session(run_id)
        with closing(sqlite3.connect(self.database)) as db:
            root = db.execute("SELECT artifact_root FROM codex_sessions WHERE run_id=?",
                              (run_id,)).fetchone()[0]
        if root is None:
            return None
        path = Path(root)
        return path if path.is_absolute() else self.database.parent.resolve() / path

    @locked
    def store_artifact(self, run_id: str, content: bytes, *, directory_name: str = ".metis-derived",
                       suffix: str = ".bin") -> str:
        """Write controller-produced bytes into the run snapshot and declare them in scope."""
        if len(content) > MAX_FILE or not re.fullmatch(r"\.metis-[a-z]{1,16}", directory_name) \
                or not re.fullmatch(r"\.[a-z0-9]{1,8}", suffix):
            raise ValueError("invalid controller artifact")
        if directory_name == ".metis-derived":
            manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
            derived_count = sum(path.startswith(".metis-derived/") for path in manifest.artifacts)
            if derived_count >= MAX_DERIVED_ARTIFACTS_PER_RUN:
                raise DerivedArtifactLimitError(derived_count + 1)
        root = self.artifact_root(run_id)
        if root is None:
            raise ValueError("no artifact root registered")
        directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            try:
                os.mkdir(directory_name, mode=0o700, dir_fd=directory)
            except FileExistsError:
                pass
            output_directory = os.open(directory_name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                       dir_fd=directory)
        finally:
            os.close(directory)
        filename = uuid4().hex + suffix
        try:
            descriptor = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=output_directory)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
        finally:
            os.close(output_directory)
        relative = directory_name + "/" + filename
        manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
        data = manifest.model_dump()
        data["artifacts"] = [*manifest.artifacts, relative]
        updated = ChallengeManifest.model_validate(data)
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_sessions SET manifest=? WHERE run_id=?",
                       (updated.model_dump_json(), run_id))
        return relative

    def purge_derived(self, run_id: str, *, apply: bool = False) -> dict[str, object]:
        """Dry-run or remove only generated `.metis-derived` files for a terminal run."""
        return self._purge_registered_artifacts(
            run_id, kind="derived", apply=apply,
        )

    def purge_added(self, run_id: str, *, apply: bool = False) -> dict[str, object]:
        """Dry-run or remove only user-added `.metis-added` files for a terminal run."""
        return self._purge_registered_artifacts(
            run_id, kind="added", apply=apply,
        )

    def _purge_registered_artifacts(self, run_id: str, *, kind: Literal["derived", "added"],
                                    apply: bool) -> dict[str, object]:
        """Remove one bounded registered artifact class; retry tolerates missing files."""
        directory = ".metis-derived" if kind == "derived" else ".metis-added"
        limit = MAX_DERIVED_ARTIFACTS_PER_RUN if kind == "derived" else MAX_ADDED_ARTIFACTS_PER_RUN
        prefix = directory + "/"
        with operation_lock(self.database, run_id), run_lock(self.database, run_id):
            events = self.store.read(run_id)
            if not events:
                raise ValueError("run not found")
            # Age alone does not make a run disposable. PLANNING can accept the
            # next action; EXHAUSTED can be extended by the operator. Check the
            # allowlist while holding both run locks, before any unlink.
            if events[-1].status not in {RunStatus.SOLVED, RunStatus.CANCELLED,
                                        RunStatus.ERROR, RunStatus.POLICY_DENIED}:
                raise ValueError(f"run must be terminal before {kind} artifact purge")

            with closing(sqlite3.connect(self.database)) as db:
                tables = {row[0] for row in db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")}
                active_operations = (db.execute(
                    "SELECT 1 FROM codex_active_operations WHERE run_id=? LIMIT 1", (run_id,),
                ).fetchone() if "codex_active_operations" in tables else None)
                active_workers = (db.execute(
                    "SELECT 1 FROM sandbox_workers WHERE run_id=? LIMIT 1", (run_id,),
                ).fetchone() if "sandbox_workers" in tables else None)
                active_jobs = (db.execute(
                    "SELECT 1 FROM agent_jobs WHERE run_id=? AND state IN ('queued','running','unknown') LIMIT 1",
                    (run_id,),
                ).fetchone() if "agent_jobs" in tables else None)
            if active_operations:
                raise ValueError("run has active operations")
            if active_workers:
                raise ValueError("run has active sandbox workers")
            if active_jobs:
                raise ValueError("run has active agent jobs")

            manifest_text = self._session(run_id)[0]
            manifest = ChallengeManifest.model_validate_json(manifest_text)
            artifact_paths = sorted(path for path in manifest.artifacts if path.startswith(prefix))
            if kind == "derived" and len(artifact_paths) > limit:
                raise DerivedArtifactLimitError(len(artifact_paths))
            if kind == "added" and len(artifact_paths) > MAX_LEGACY_ADDED_ARTIFACTS_FOR_PURGE:
                raise ValueError("added artifact manifest exceeds legacy purge safety limit")
            selected_paths = artifact_paths[:limit]
            expected_names: set[str] = set()
            for path in artifact_paths:
                name = path.removeprefix(prefix)
                if kind == "derived":
                    valid_name = re.fullmatch(r"[0-9a-f]{32}\.[a-z0-9]{1,8}", name) is not None
                else:
                    # Prior add-file versions appended unbounded collision
                    # counters after truncating to 60 characters. Preserve
                    # purge access to any component the filesystem could store.
                    valid_name = (len(os.fsencode(name)) <= MAX_LEGACY_ADDED_ARTIFACT_NAME_BYTES
                                  and re.fullmatch(r"[\w.-]+", name) is not None
                                  and not name.startswith("."))
                if not valid_name:
                    raise ValueError(f"registered {kind} artifact path is unexpected")
                expected_names.add(name)
            if len(expected_names) != len(artifact_paths):
                raise ValueError(f"registered {kind} artifact path is duplicated")

            root = self.artifact_root(run_id)
            if root is None:
                if expected_names:
                    raise ValueError("run has no registered artifact root")
                return {"run_id": run_id, "applied": apply, "files": [], "bytes": 0,
                        "remaining_registered": 0}
            root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            artifact_fd: int | None = None
            entries: list[dict[str, str | int]]
            try:
                try:
                    artifact_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                          dir_fd=root_fd)
                except FileNotFoundError:
                    entries = [
                        {"path": path, "state": "missing", "size": 0} for path in selected_paths
                    ]
                    directory_exists = False
                else:
                    seen_entries = 0
                    with os.scandir(artifact_fd) as directory_entries:
                        for directory_entry in directory_entries:
                            seen_entries += 1
                            scan_limit = (MAX_LEGACY_ADDED_ARTIFACTS_FOR_PURGE
                                          if kind == "added" else limit)
                            if seen_entries > scan_limit:
                                raise ValueError(f"{kind} directory exceeds per-run artifact limit")
                            if directory_entry.name not in expected_names:
                                raise ValueError(f"{kind} directory contains unregistered entries")
                    entries = []
                    for path in selected_paths:
                        name = path.removeprefix(prefix)
                        try:
                            file_stat = os.stat(name, dir_fd=artifact_fd, follow_symlinks=False)
                        except FileNotFoundError:
                            entries.append({"path": path, "state": "missing", "size": 0})
                            continue
                        if not stat.S_ISREG(file_stat.st_mode) or file_stat.st_nlink != 1:
                            raise ValueError(f"{kind} artifact is not a private regular file")
                        entries.append({"path": path, "state": "present", "size": file_stat.st_size})
                    directory_exists = True

                total_bytes = sum(int(item["size"]) for item in entries)
                if not apply:
                    return {"run_id": run_id, "applied": False, "files": entries, "bytes": total_bytes,
                            "remaining_registered": len(artifact_paths) - len(selected_paths)}

                if directory_exists and artifact_fd is not None:
                    for item in entries:
                        if item["state"] == "present":
                            os.unlink(str(item["path"]).removeprefix(prefix), dir_fd=artifact_fd)
                            item["state"] = "deleted"
                    os.fsync(artifact_fd)

                data = manifest.model_dump()
                selected_set = set(selected_paths)
                data["artifacts"] = [path for path in manifest.artifacts if path not in selected_set]
                updated = ChallengeManifest.model_validate(data)
                with closing(sqlite3.connect(self.database)) as db, db:
                    db.execute("UPDATE codex_sessions SET manifest=? WHERE run_id=?",
                               (updated.model_dump_json(), run_id))
                return {"run_id": run_id, "applied": True, "files": entries, "bytes": total_bytes,
                        "manifest_entries_removed": len(selected_paths),
                        "remaining_registered": len(artifact_paths) - len(selected_paths)}
            finally:
                if artifact_fd is not None:
                    os.close(artifact_fd)
                os.close(root_fd)

    @locked
    def add_file(self, run_id: str, supplied: Path) -> dict:
        """Add a user-supplied file (e.g. downloaded in the browser) to a run's snapshot."""
        path = supplied.resolve(strict=True)
        if not path.is_file():
            raise ValueError("add-file requires a regular file")
        root = self.artifact_root(run_id)
        if root is None:
            raise ValueError("no artifact root registered")
        name = _added_filename(supplied.name)
        manifest = ChallengeManifest.model_validate_json(self._session(run_id)[0])
        added_count = sum(item.startswith(".metis-added/") for item in manifest.artifacts)
        if added_count >= MAX_ADDED_ARTIFACTS_PER_RUN:
            raise ValueError("added artifact count exceeds per-run limit")
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            try:
                os.mkdir(".metis-added", mode=0o700, dir_fd=root_fd)
            except FileExistsError:
                pass
            try:
                added_directory_fd = os.open(
                    ".metis-added", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd,
                )
            except OSError as error:
                raise ValueError("invalid snapshot directory") from error
        finally:
            os.close(root_fd)
        digest = hashlib.sha256()
        size = 0
        descriptor: int | None = None
        try:
            suffix = Path(name).suffix
            if not re.fullmatch(r"\.[A-Za-z0-9]{1,15}", suffix):
                suffix = ""
            stem = name[:-len(suffix)] if suffix else name
            candidate_name: str | None = None
            for collision_index in range(MAX_ADDED_ARTIFACTS_PER_RUN + 1):
                if collision_index == 0:
                    candidate_name = name
                else:
                    counter_suffix = f"-{collision_index + 1}"
                    suffix_budget = MAX_ADDED_ARTIFACT_NAME - len(counter_suffix) - 1
                    kept_suffix = suffix[:suffix_budget]
                    stem_budget = MAX_ADDED_ARTIFACT_NAME - len(counter_suffix) - len(kept_suffix)
                    candidate_name = f"{stem[:stem_budget]}{counter_suffix}{kept_suffix}"
                try:
                    descriptor = os.open(
                        candidate_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                        0o600, dir_fd=added_directory_fd,
                    )
                except FileExistsError:
                    continue
                break
            else:
                raise ValueError("could not allocate a unique added artifact name within the collision limit")
            assert descriptor is not None and candidate_name is not None
            try:
                with (os.fdopen(descriptor, "wb") as stream,
                      artifact_stream(path.parent, path.name, max_bytes=MAX_FILE) as source):
                    while chunk := source.read(1_048_576):
                        size += len(chunk)
                        if size > MAX_FILE:
                            raise ValueError("file exceeds the artifact limit")
                        digest.update(chunk)
                        stream.write(chunk)
                relative = ".metis-added/" + candidate_name
                data = manifest.model_dump()
                data["artifacts"] = [*manifest.artifacts, relative]
                updated = ChallengeManifest.model_validate(data)
                with sqlite3.connect(self.database) as db:
                    db.execute("UPDATE codex_sessions SET manifest=? WHERE run_id=?",
                               (updated.model_dump_json(), run_id))
            except BaseException:
                try:
                    os.unlink(candidate_name, dir_fd=added_directory_fd)
                except FileNotFoundError:
                    pass
                raise
        finally:
            os.close(added_directory_fd)
        return {"run_id": run_id, "ok": True, "artifact": relative, "size": size,
                "sha256": digest.hexdigest()}

    @locked
    def cancel(self, run_id: str) -> dict:
        context = self.context(run_id)
        worker = {"status": "not_running"}
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_active_operations SET cancel_requested=1 WHERE run_id=?", (run_id,))
        if context["status"] not in {RunStatus.SOLVED.value, RunStatus.EXHAUSTED.value,
                                     RunStatus.ERROR.value, RunStatus.CANCELLED.value,
                                     RunStatus.POLICY_DENIED.value}:
            self._emit(run_id, RunStatus.CANCELLED)
        # A cancelled run can no longer dispatch queued assignments. Reconcile
        # them here so retention and explicit purge do not depend on a later
        # scheduler tick. Running jobs still require the scheduler to confirm stop.
        with sqlite3.connect(self.database) as db:
            has_jobs = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='agent_jobs'",
            ).fetchone()
            if has_jobs:
                db.execute("UPDATE agent_jobs SET state='cancelled', failure='run cancelled', finished=? "
                           "WHERE run_id=? AND state='queued'", (time.time(), run_id))
        # The sandbox registers its container under this same run lock before
        # launch. Keep the lock while removing it so recovery cannot race teardown.
        from metis.core.ctf_sandbox import cancel_registered_worker
        worker = cancel_registered_worker(self.database, run_id)
        return self.context(run_id) | {"worker_teardown": worker}

    @locked
    def recover(self, run_id: str) -> dict:
        self._session(run_id)
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE codex_active_operations SET cancel_requested=1 WHERE run_id=?", (run_id,))
        # After a controller restart, never resume a run while its previous
        # sandbox might still be executing. An unconfirmed engine response is
        # a hard recovery stop; the operator must reconcile the worker first.
        from metis.core.ctf_sandbox import cancel_registered_worker
        worker = cancel_registered_worker(self.database, run_id)
        if worker["status"] == "unknown":
            raise RuntimeError("recovery blocked: sandbox worker teardown is unknown")
        # Revocation is persistent: an old caller must present its original ID
        # at launch/finalization and cannot adopt a later operation's identity.
        with sqlite3.connect(self.database) as db:
            db.execute("DELETE FROM codex_active_operations WHERE run_id=?", (run_id,))
        events = self.store.read(run_id)
        if not events:
            self._emit(run_id, RunStatus.NEW)
            events = self.store.read(run_id)
        status = events[-1].status
        routes = {
            RunStatus.NEW: (RunStatus.VALIDATED, RunStatus.CLASSIFIED, RunStatus.PLANNING),
            RunStatus.VALIDATED: (RunStatus.CLASSIFIED, RunStatus.PLANNING),
            RunStatus.CLASSIFIED: (RunStatus.PLANNING,),
            RunStatus.EXECUTING: (RunStatus.OBSERVING, RunStatus.REPLANNING, RunStatus.PLANNING),
            RunStatus.OBSERVING: (RunStatus.REPLANNING, RunStatus.PLANNING),
            RunStatus.VERIFYING: (RunStatus.REPLANNING, RunStatus.PLANNING),
            RunStatus.REPLANNING: (RunStatus.PLANNING,),
        }
        for state in routes.get(status, ()):
            self._emit(run_id, state, reason="interrupted_operation_discarded")
        context = self.context(run_id)
        if context["status"] == "planning" and (
            not context["actions_remaining"] or not context["seconds_remaining"]
        ):
            self._emit(run_id, RunStatus.EXHAUSTED, reason="budget_limit")
        return self.context(run_id) | {"worker_teardown": worker}

    def board(self, limit: int = 30) -> list[dict]:
        if not 1 <= limit <= 100:
            raise ValueError("board limit must be between 1 and 100")
        with sqlite3.connect(self.database) as db:
            ids = db.execute("SELECT run_id FROM codex_sessions ORDER BY started DESC LIMIT ?",
                             (limit,)).fetchall()
        output = []
        for (run_id,) in ids:
            try:
                context = self.context(run_id)
                output.append({key: context[key] for key in
                               ("run_id", "status", "actions_remaining", "seconds_remaining")} |
                              {"title": context["challenge"]["title"],
                               "categories": context["challenge"]["categories"]})
            except IndexError:
                output.append({"run_id": run_id, "status": "incomplete_start", "recoverable": True})
        return output

    def demo(self) -> list[dict]:
        contexts = []
        for category, encoding in (("crypto", "base64"), ("misc", "hex")):
            answer = "METIS{" + secrets.token_hex(16) + "}"
            payload = (base64.b64encode(answer.encode()).decode() if encoding == "base64"
                       else answer.encode().hex())
            identity = "codex-demo-" + secrets.token_hex(4)
            manifest = ChallengeManifest.model_validate({
                "challenge_id": identity, "title": f"Local {encoding} puzzle",
                "description": f"Decode the {encoding} data and submit its exact UTF-8 text: {payload}",
                "categories": [category],
                "scope": {"authorized": True, "granted_by": "local-demo-generator",
                          "challenge_id": identity},
            })
            contexts.append(self.start(manifest, commitment=hashlib.sha256(answer.encode()).hexdigest(),
                                       evaluation_split="practice"))
        return contexts


def tool_catalog() -> dict[str, dict[str, str]]:
    """Compact per-tool input discovery for `metis codex tools`."""
    return {
        "inline_tool_inputs": {tool: input_shape(tool) for tool in sorted(DATA_TOOLS)},
        "artifact_tool_options": {
            tool: "{" + ",".join(sorted(ALLOWED_OPTIONS.get(tool, ()))) + "}" for tool in sorted(ARTIFACT_TOOLS)
        },
    }


_PATH_TEXT =re.compile(r"(?<![\w.])/(?:[\w.\-]+/)+[\w.\-]*")


def _safe_cause(exc: BaseException) -> str:
    """Short operator-facing cause: exception class plus a bounded first message line.

    OSError text is reduced to the OS reason (no filename), and absolute path
    fragments are masked so host paths outside the run never reach the output.
    """
    if isinstance(exc, OSError):
        text = exc.strerror or ""
    else:
        text = str(exc).splitlines()[0] if str(exc) else ""
    text = _PATH_TEXT.sub("<path>", text)[:200]
    kind = type(exc)
    if kind in (ValueError, TypeError):
        return text
    qualified = kind.__name__ if kind.__module__ == "builtins" else f"{kind.__module__}.{kind.__name__}"
    return f"{qualified}: {text}" if text else qualified


def _suffix(content: bytes) -> str:
    """Keep a recognisable extension so viewers and parsers pick the right format."""
    for magic, suffix in ((b"\xff\xd8\xff", ".jpg"), (b"\x89PNG\r\n\x1a\n", ".png"), (b"GIF8", ".gif"),
                          (b"PK\x03\x04", ".zip"), (b"%PDF", ".pdf"), (b"\x1f\x8b", ".gz")):
        if content.startswith(magic):
            return suffix
    return ".bin"


def _added_filename(name: str) -> str:
    """Sanitize a basename and retain a short, ordinary file extension."""
    sanitized = re.sub(r"[^\w.-]", "_", name).lstrip(".") or "added.bin"
    suffix = Path(sanitized).suffix
    if not re.fullmatch(r"\.[A-Za-z0-9]{1,15}", suffix):
        suffix = ""
    stem = sanitized[:-len(suffix)] if suffix else sanitized
    return stem[:MAX_ADDED_ARTIFACT_NAME - len(suffix)] + suffix
