"""Bounded HUGIN-side driver for scheduler waves.

Existing running attempts belong to an unknown driver after restart and are never
started a second time. The operator must reconcile them before resuming.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any, get_args

from metis.core.agent_scheduler import MAX_ATTEMPTS, AgentScheduler
from metis.core.codex_specialist import CodexRunner, FailureCategory, run_assignment
from metis.core.run_lock import run_lock
from metis.core.study_token_admission import StudyTokenAdmission

_FAILURE_CATEGORIES = frozenset(get_args(FailureCategory))


def autopilot(scheduler: AgentScheduler, run_id: str, runner: CodexRunner, *, max_waves: int,
              drive: Callable[..., dict[str, Any]] = run_assignment,
              continuations: list[dict[str, str]] | None = None,
              study_token_admission: StudyTokenAdmission | None = None) -> dict[str, Any]:
    lock_id = "autopilot-" + hashlib.sha256(run_id.encode()).hexdigest()
    with run_lock(scheduler.database, lock_id, timeout=0):
        started = time.time()
        specialist_outcomes: Counter[str] = Counter()
        result = _autopilot(scheduler, run_id, runner, max_waves=max_waves, drive=drive,
                            continuations=continuations, study_token_admission=study_token_admission,
                            specialist_outcomes=specialist_outcomes)
        result["metrics"] = _record_metrics(scheduler, run_id, max_waves, started, result,
                                            dict(specialist_outcomes))
        return result


def _record_metrics(scheduler: AgentScheduler, run_id: str, max_waves: int, started: float,
                    result: dict[str, Any], specialist_outcomes: dict[str, int]) -> dict[str, Any]:
    """Persist bounded, answer-free per-invocation operations, outcomes and usage."""
    finished = time.time()
    wave_ids = {wave["wave_id"] for wave in result["waves"] if isinstance(wave.get("wave_id"), str)}
    jobs = [job for job in scheduler.jobs(run_id)
            if job["wave_id"] in wave_ids and job["started"] is not None and job["started"] >= started]
    usage_keys = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")
    tokens: dict[str, int | str] = {}
    for key in usage_keys:
        values = [job["usage"].get(key) for job in jobs]
        tokens[key] = (sum(value for value in values if isinstance(value, int) and not isinstance(value, bool))
                       if values and all(isinstance(value, int) and not isinstance(value, bool)
                                        for value in values) else "unknown")
    reserved_turns: int | None = None
    with sqlite3.connect(scheduler.database) as db:
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='agent_turn_reservations'").fetchone():
            assignment_ids = sorted({job["assignment_id"] for job in jobs})
            if assignment_ids:
                placeholders = ",".join("?" for _ in assignment_ids)
                reserved_turns = db.execute(
                    f"SELECT COUNT(*) FROM agent_turn_reservations WHERE run_id=? "
                    f"AND assignment_id IN ({placeholders}) AND reserved>=? AND reserved<=?",
                    (run_id, *assignment_ids, started, finished),
                ).fetchone()[0]
            else:
                reserved_turns = 0
    stop = result["stop"] or "unspecified"
    handoff_stops = {"candidate_for_hugin", "sequential_work_for_hugin", "other_wave_needs_reconciliation",
                     "existing_attempt_needs_reconciliation", "slots_unavailable_or_spawn_failed",
                     "failed_attempt_for_hugin", "unresolved_attempts", "synthesis_for_hugin",
                     "continuation_for_hugin", "invalid_or_repeated_continuation", "wave_limit",
                     "host_model_turn_budget_unenforced", "specialist_driver_exception"}
    metrics = {"invocation_id": uuid.uuid4().hex,
               "elapsed_seconds": round(max(0.0, finished - started), 3), "max_waves": max_waves,
               "waves_inspected": len(result["waves"]), "stop_reason": stop,
               "hugin_handoffs": int(stop in handoff_stops), "operations": result.get("operations", {}),
               "specialist_turns": (reserved_turns if reserved_turns is not None else
                                    sum(job["usage"].get("turns", job["turns_used"]) for job in jobs
                                        if isinstance(job["usage"].get("turns", job["turns_used"]), int))),
               "tokens": tokens, "cost": "unknown", "specialist_outcomes": specialist_outcomes}
    with sqlite3.connect(scheduler.database) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS agent_autopilot_runs (
            invocation_id TEXT PRIMARY KEY, run_id TEXT NOT NULL, started REAL NOT NULL, finished REAL NOT NULL,
            elapsed_seconds REAL NOT NULL, max_waves INTEGER NOT NULL, waves_inspected INTEGER NOT NULL,
            stop_reason TEXT NOT NULL, hugin_handoffs INTEGER NOT NULL, operations TEXT NOT NULL,
            specialist_turns INTEGER NOT NULL, tokens TEXT NOT NULL, cost TEXT NOT NULL,
            specialist_outcomes TEXT)""")
        columns = {row[1] for row in db.execute("PRAGMA table_info(agent_autopilot_runs)")}
        if "daybreak_handoffs" in columns:
            db.execute("ALTER TABLE agent_autopilot_runs RENAME COLUMN daybreak_handoffs TO hugin_handoffs")
        if "specialist_outcomes" not in columns:
            db.execute("ALTER TABLE agent_autopilot_runs ADD COLUMN specialist_outcomes TEXT")
        db.execute("""INSERT INTO agent_autopilot_runs (
                    invocation_id, run_id, started, finished, elapsed_seconds, max_waves, waves_inspected,
                    stop_reason, hugin_handoffs, operations, specialist_turns, tokens, cost, specialist_outcomes
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (metrics["invocation_id"], run_id, started, finished, metrics["elapsed_seconds"], max_waves,
                    metrics["waves_inspected"], stop, metrics["hugin_handoffs"],
                    json.dumps(metrics["operations"], sort_keys=True), metrics["specialist_turns"],
                    json.dumps(tokens, sort_keys=True), metrics["cost"], json.dumps(specialist_outcomes, sort_keys=True)))
    return metrics


def _autopilot(scheduler: AgentScheduler, run_id: str, runner: CodexRunner, *, max_waves: int,
               drive: Callable[..., dict[str, Any]], continuations: list[dict[str, str]] | None,
               study_token_admission: StudyTokenAdmission | None,
               specialist_outcomes: Counter[str]) -> dict[str, Any]:
    if not 1 <= max_waves <= 10:
        raise ValueError("max-waves must be 1..10")
    continuations = continuations or []
    if len(continuations) > 10 or any(set(c) != {"wave_id", "report_id", "reason"}
                                      or not all(isinstance(v, str) for v in c.values())
                                      for c in continuations):
        raise ValueError("continuations must be a bounded list of wave_id, report_id, reason objects")
    context = scheduler.session.context(run_id)
    result: dict[str, Any] = {"run_id": run_id, "waves": [], "stop": "", "operations": {
        "plan_created": 0, "enqueue": 0, "dispatch": 0, "spawn_retry": 0, "synthesize": 0,
        "continuation_created": 0, "specialists_started": 0,
    }}
    if context["status"] == "solved":
        result["stop"] = "already_solved"
        return result
    if any(c["state"] == "pending" for c in scheduler.candidates(run_id)):
        result["stop"] = "candidate_for_hugin"
        return result
    with sqlite3.connect(scheduler.database) as db:
        row = db.execute("SELECT plan FROM ctf_agent_waves WHERE run_id=? ORDER BY created DESC LIMIT 1",
                         (run_id,)).fetchone()
    plan = json.loads(row[0]) if row else scheduler.ledger.create_wave(run_id)
    result["operations"]["plan_created"] += int(row is None)
    if plan.get("assignments") and getattr(runner, "model_turn_budget_enforced", False) is not True:
        result["stop"] = "host_model_turn_budget_unenforced"
        result["budget_enforcement"] = "unavailable"
        return result
    result["budget_enforcement"] = "codex_call_reservations" if plan.get("assignments") else "not_applicable"
    for _ in range(max_waves):
        wave_id = plan["wave_id"]
        if plan.get("execution_mode") == "sequential" or not plan["assignments"]:
            result["stop"] = "sequential_work_for_hugin"
            break
        if any(j["wave_id"] != wave_id and j["state"] in {"queued", "running", "unknown"}
               for j in scheduler.jobs(run_id)):
            result["stop"] = "other_wave_needs_reconciliation"
            break
        scheduler.enqueue(run_id, wave_id)
        result["operations"]["enqueue"] += 1
        jobs = scheduler.jobs(run_id, wave_id)
        if any(j["state"] in {"running", "unknown"} for j in jobs):
            result["stop"] = "existing_attempt_needs_reconciliation"
            break
        while True:
            if any(c["state"] == "pending" for c in scheduler.candidates(run_id)):
                result["stop"] = "candidate_for_hugin"
                break
            jobs = scheduler.jobs(run_id, wave_id)
            # Only a failure to start the host is automatically retryable. Other failures
            # can require a different hypothesis, authorization, or human intervention.
            for job in jobs:
                if (job["state"] == "failed" and (job["failure"] or "").startswith("spawn_error:")
                        and job["attempt_no"] < MAX_ATTEMPTS):
                    scheduler.retry(job["assignment_id"])
                    result["operations"]["spawn_retry"] += 1
            jobs = scheduler.jobs(run_id, wave_id)
            if not any(j["state"] == "queued" for j in jobs):
                break
            result["operations"]["dispatch"] += 1
            started = scheduler.dispatch(run_id)["started"]
            if not started:
                # Spawn failures consume attempts, whereas slots occupied by other runs
                # require external progress and must not cause an unbounded poll.
                if any(j["state"] == "failed" and (j["failure"] or "").startswith("spawn_error:")
                       and j["attempt_no"] < MAX_ATTEMPTS for j in scheduler.jobs(run_id, wave_id)):
                    continue
                result["stop"] = "slots_unavailable_or_spawn_failed"
                break
            result["operations"]["specialists_started"] += len(started)
            with ThreadPoolExecutor(max_workers=len(started)) as pool:
                if study_token_admission is None:
                    futures = [pool.submit(drive, scheduler, run_id, j["assignment_id"], j["attempt_id"], runner)
                               for j in started]
                else:
                    futures = [pool.submit(
                        drive, scheduler, run_id, j["assignment_id"], j["attempt_id"], runner,
                        study_token_admission=study_token_admission,
                    ) for j in started]
                driver_failed = False
                for future in futures:
                    try:
                        summary = future.result()
                    except Exception:  # noqa: BLE001 -- preserve attempt for operator reconciliation
                        driver_failed = True
                        specialist_outcomes["driver_exception"] += 1
                    else:
                        category = summary.get("failure_category") if isinstance(summary, dict) else None
                        if isinstance(category, str) and category in _FAILURE_CATEGORIES:
                            specialist_outcomes[category] += 1
                        else:
                            specialist_outcomes["missing_or_invalid_category"] += 1
                if driver_failed:
                    # A driver exception does not prove that its external worker stopped.
                    # Leave scheduler attempts untouched and persist an answer-free handoff.
                    result["stop"] = "specialist_driver_exception"
                    break
        synthesis = scheduler.ledger.synthesize(run_id, wave_id)
        result["operations"]["synthesize"] += 1
        result["waves"].append(synthesis)
        if result["stop"]:
            break
        if any(c["state"] == "pending" for c in scheduler.candidates(run_id)):
            result["stop"] = "candidate_for_hugin"
        elif synthesis["decision"]["ended_without_report"]:
            result["stop"] = "failed_attempt_for_hugin"
        elif not synthesis["decision"]["ready_for_synthesis"]:
            result["stop"] = "unresolved_attempts"
        elif not synthesis["decision"]["new_wave"]["allowed"]:
            result["stop"] = "synthesis_for_hugin"
        elif len(result["waves"]) >= max_waves:
            result["stop"] = "wave_limit"
        else:
            choices = [c for c in continuations if c["wave_id"] == wave_id]
            if len(choices) != 1:
                result["stop"] = "continuation_for_hugin"
                break
            choice = choices[0]
            report = next((r for r in synthesis["reports"] if r["report_id"] == choice["report_id"]), None)
            with sqlite3.connect(scheduler.database) as db:
                earlier = [json.loads(row[0]).get("reason", "") for row in db.execute(
                    "SELECT plan FROM ctf_agent_waves WHERE run_id=?", (run_id,))]
            reason = choice["reason"].strip()
            if (not report or report["status"] != "inconclusive" or reason != report["next_action"].strip()
                    or len(reason) < 10 or reason.casefold() in {r.casefold() for r in earlier}):
                result["stop"] = "invalid_or_repeated_continuation"
                break
            plan = scheduler.ledger.create_wave(run_id, reason=reason)
            result["operations"]["continuation_created"] += 1
            continue
        break
    return result
