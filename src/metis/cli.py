"""Validate manifests, inspect evidence and run bounded authorized local fixtures."""
from __future__ import annotations

import argparse
import getpass
import http.client
import importlib.metadata
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any
from uuid import uuid4

from metis import __version__, cli_ext
from metis.core.artifacts import read_artifact
from metis.core.codex_session import CodexSession, tool_catalog
from metis.core.contracts import ChallengeManifest, RunBudget, RunEvent, RunStatus
from metis.core.ctf_artifacts import ARTIFACT_TOOLS, MAX_ARTIFACT, MAX_FILE
from metis.core.ctf_browser import available as browser_available
from metis.core.ctf_contest import ContestBoard
from metis.core.ctf_contest_ops import contest_info_report
from metis.core.ctf_contest_ops import contest_refresh as refresh_contest
from metis.core.ctf_dashboard import render as render_dashboard
from metis.core.ctf_dashboard import snapshot as dashboard_snapshot
from metis.core.ctf_dashboard import watch as watch_dashboard
from metis.core.ctf_knowledge import KnowledgeBase, TechniqueCard
from metis.core.ctf_orchestration import AgentLedger
from metis.core.ctf_practice import practice
from metis.core.ctf_proxy import describe_environment
from metis.core.ctf_remote import Exchange, RemoteWorkflow
from metis.core.ctf_sandbox import (
    EMULATE_CHOICES,
    MODES,
    Sandbox,
    SandboxRequest,
    build_image,
    configure,
)
from metis.core.ctf_sandbox import status as sandbox_status
from metis.core.ctf_swarm import Swarm, launch_tmux
from metis.core.ctf_swarm import handoff as handoff_report
from metis.core.ctf_swarm import status as swarm_status_report
from metis.core.ctf_tools import DATA_TOOLS
from metis.core.ctf_web import WebRequest, WebWorkflow
from metis.core.ctf_workflow import (
    WorkflowCapabilityApprovals,
    capability_review_details,
    replay_workflow_in_sandbox,
)
from metis.core.ctf_writeup import WriteupBook, WriteupInput
from metis.core.derived_retention import retain_derived
from metis.core.fixtures import generate_fixtures
from metis.core.models import FixtureProvider, ModelProvider
from metis.core.openai_provider import OpenAIProvider
from metis.core.operator_ui import create_server
from metis.core.runner import Runner
from metis.core.runtime import FixtureRuntime, ToolRequest
from metis.core.store import RunStore
from metis.core.verification import FixtureOracle


def read_candidate(path: Path | None) -> str:
    """Exact candidate from a file (agent-friendly: no shell pipe) or stdin.

    One trailing LF or CRLF is removed so editor- or echo-written input does not
    change the candidate; every other byte is kept.
    """
    raw = path.read_bytes()[:65_537] if path is not None else sys.stdin.buffer.read(65_537)
    return strip_one_newline(raw.decode())


def strip_one_newline(text: str) -> str:
    """Remove exactly one trailing CRLF or LF (shared by `web submit` and `codex submit`)."""
    return text.removesuffix("\r\n") if text.endswith("\r\n") else text.removesuffix("\n")


def _json_input(path: Path | None, limit: int = 65_536) -> dict[str, Any]:
    raw = path.read_bytes()[:limit + 1] if path else sys.stdin.buffer.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("input exceeds limit")
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise TypeError("input must be a JSON object")
    return payload


def agent_scheduler_command(args: argparse.Namespace) -> Any:
    from metis.core.agent_host import host_by_name
    from metis.core.agent_scheduler import AgentScheduler

    scheduler = AgentScheduler(args.database, host_by_name(args.host))
    command = args.agent_command
    if command == "autopilot":
        from metis.core.agent_autopilot import autopilot
        from metis.core.codex_specialist import CodexCLI
        continuations = json.loads(args.continuations.read_text()) if args.continuations else None
        if continuations is not None and not isinstance(continuations, list):
            raise ValueError("continuations must be a JSON array")
        return autopilot(scheduler, args.run_id, CodexCLI(args.codex), max_waves=args.max_waves,
                         continuations=continuations)
    if command == "dispatch":
        scheduler.enqueue(args.run_id, args.wave_id)
        return scheduler.dispatch(args.run_id)
    if command == "jobs":
        return {"jobs": scheduler.jobs(args.run_id, args.wave)}
    if command == "tick":
        return {"changes": scheduler.tick()}
    if command == "complete":
        return scheduler.complete(args.run_id, args.assignment_id, args.attempt, _json_input(args.file, 16_384))
    if command == "intent":
        return scheduler.intent(args.run_id, args.assignment_id, args.attempt, _json_input(args.file))
    if command == "fail":
        return scheduler.fail(args.assignment_id, args.attempt, args.reason)
    if command == "cancel":
        if not (args.assignment or args.wave):
            raise ValueError("give --assignment or --wave")
        return {"cancelled": scheduler.cancel(assignment_id=args.assignment, wave_id=args.wave, reason=args.reason)}
    if command == "retry":
        return scheduler.retry(args.assignment_id)
    if command == "release":
        return scheduler.release(args.assignment_id)
    if command == "codex":
        from metis.core.codex_specialist import CodexCLI, run_assignment
        return run_assignment(scheduler, args.run_id, args.assignment_id, args.attempt,
                              CodexCLI(args.codex, isolation=args.isolation,
                                       allow_untested=args.allow_untested_codex,
                                       cyber_program=args.cyber_access_program),
                              model=args.model, turn_timeout=args.turn_timeout,
                              note=_note(args))
    if command == "ollama":
        from metis.core.codex_specialist import run_assignment
        from metis.core.ollama_token_budget import PinnedOllama
        from metis.evaluation.heldout_ollama_study import registered_runner
        from metis.evaluation.heldout_protocol import MAX_PROTOCOL_BYTES, Protocol

        if args.protocol.stat().st_size > MAX_PROTOCOL_BYTES:
            raise ValueError("held-out protocol exceeds size limit")
        protocol = Protocol.model_validate_json(args.protocol.read_bytes())
        engine = PinnedOllama(model=args.model, model_digest=args.model_digest,
                              manifest=args.manifest,
                              gguf=args.gguf, gguf_sha256=args.gguf_sha256,
                              tokenizer=args.tokenizer, tokenizer_sha256=args.tokenizer_sha256,
                              context_tokens=args.context_tokens)
        runner = registered_runner(scheduler, args.run_id, protocol,
                                   expected_sha256=args.expected_protocol_sha256,
                                   expected_runtime_sha256=args.expected_runtime_sha256, engine=engine)
        return run_assignment(scheduler, args.run_id, args.assignment_id, args.attempt,
                              runner, model=args.model, turn_timeout=args.turn_timeout)
    if command == "candidates":
        return {"candidates": scheduler.candidates(args.run_id, purge=args.purge),
                "submit": "metis web submit RUN_ID --candidate-file <candidate_file> (HUGIN only)"}
    if command == "codex-probe":
        return codex_probe(args)
    catalog = None
    if args.catalog_file:
        loaded = json.loads(args.catalog_file.read_text())
        if not isinstance(loaded, list):
            raise TypeError("catalog file must be a JSON array")
        catalog = loaded
    return scheduler.configure(global_slots=args.global_slots, per_run_slots=args.per_run_slots,
                               catalog=catalog, current_model=args.current_model,
                               memory_retrieval=args.memory_retrieval,
                               specialist_turn_budget=args.specialist_turn_budget)


def _finding_command(args: argparse.Namespace) -> dict[str, Any]:
    """`metis finding add|list|export|import` (stage D of docs/plans/2026-11-29-u25-countermeasures.md)."""
    from metis.core.codex_session import CodexSession
    from metis.core.contest_findings import FIXED_LINE, ContestFindings
    from metis.core.ctf_contest import ensure_competition_split

    store = ContestFindings(args.database)
    if args.finding_command == "add":
        text = args.text if args.text is not None else store.read_text_file(args.text_file)
        return store.add(args.run_id, args.kind, text, contest_id=args.contest_id, challenge_id=args.challenge_id,
                         unlinked=args.unlinked)
    if args.finding_command == "export":
        error = store.export(args.contest_id)
        return {"contest_id": args.contest_id, "exported": error is None,
                **({"findings_export_error": error} if error else {})}
    if args.finding_command == "import":
        return {"contest_id": args.contest_id, **store.import_peers(args.contest_id, args.peer)}
    challenges: list[str] | None
    split_error = None
    if args.run_id:
        split_error = ensure_competition_split(args.database, args.run_id)
        split = CodexSession(args.database).context(args.run_id).get("evaluation_split")
        if split not in {"practice", "competition"}:
            raise ValueError(f"findings are not available to {split} runs")
        linked = store.links(args.run_id)
        contests = sorted({contest for contest, _ in linked})
        if len(contests) != 1:
            raise ValueError("the run must be linked to exactly one contest board (it is linked to "
                             + str(len(contests)) + ")")
        contest_id = contests[0]
        challenges = [challenge for _, challenge in linked]
        if args.challenge_id is not None:
            if args.challenge_id not in challenges:
                raise ValueError("--challenge is not linked to this run")
            challenges = [args.challenge_id]
    else:
        contest_id = args.contest_id
        challenges = [args.challenge_id] if args.challenge_id else None
    output: dict[str, Any] = {"contest_id": contest_id}
    output.update(store.sync(contest_id, export=False, imports=True))
    rows = store.rows(contest_id, challenges, limit=args.limit)
    if rows:
        output["findings_notice"] = FIXED_LINE
    output["findings"] = rows
    # The list also retries our own export (a solver sandbox may not have been able to write it).
    export_error = store.export(contest_id) if _sharing(args.database, contest_id) else None
    if export_error:
        output["findings_export_error"] = export_error
    if split_error:
        output["split_error"] = split_error
    if args.run_id:
        from metis.core.reference_kb import METHOD_NOTES

        output["method_notes"] = list(METHOD_NOTES)  # solvers run this when two hypotheses failed
    return output


def _sharing(database: Path, contest_id: str) -> bool:
    from metis.core.contest_findings import read_share_settings, sharing_enabled

    return sharing_enabled(read_share_settings(database, contest_id))


def _explain_missing_session(reason: str) -> str:
    if "Codex session not found" in reason:
        return (reason + " (the run_id must come from `metis codex intake` or `metis web open`; "
                "`metis prepare` run ids are not Codex sessions)")
    return reason


def _note(args: argparse.Namespace) -> str | None:
    if args.note_file:
        return args.note_file.read_text()[:4000]
    return args.note


def codex_probe(args: argparse.Namespace) -> dict[str, Any]:
    """Can this host start a tool-less Codex specialist? Optionally run one real ping turn."""
    import subprocess
    import tempfile

    from metis.core.codex_isolation import (
        TESTED_CODEX_VERSIONS,
        codex_version,
        default_codex_home,
        self_test,
    )
    from metis.core.codex_specialist import DISABLED_FEATURES, CodexCLI

    try:
        cli = CodexCLI(args.codex, isolation=args.isolation, allow_untested=args.allow_untested_codex,
                       cyber_program=args.cyber_access_program)
    except RuntimeError as exc:
        return {"codex_available": False, "reason": str(exc)}
    sentinel = default_codex_home() / "auth.json"
    isolation = self_test(sentinel) if args.isolation == "required" and sentinel.is_file() else {
        "skipped": "isolation none" if args.isolation == "none" else "no Codex auth.json to use as sentinel"}
    version = subprocess.run([cli.executable, "--version"], capture_output=True, text=True, timeout=20,
                             check=False).stdout.strip()
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        argv = cli.argv(base / "work", base / "schema.json", base / "last.json", args.model)
    result: dict[str, Any] = {
        "codex_available": True, "executable": cli.executable, "version": version,
        "tested_version": codex_version(cli.executable) in TESTED_CODEX_VERSIONS,
        "isolation": {"mode": args.isolation, "self_test": isolation},
        "disabled_features": [name for name in DISABLED_FEATURES if name in cli.features],
        "unknown_features": [name for name in DISABLED_FEATURES if name not in cli.features],
        "argv": [item if not item.startswith(str(base)) else "<tmp>" + item[len(str(base)):] for item in argv],
    }
    if args.ping:
        turn = cli.run('Return {"action":"fail","intent":null,"report":null,"reason":"ping"} and nothing else.',
                       model=args.model, timeout=120)
        result["ping"] = {"returncode": turn.returncode, "thread_id": turn.thread_id, "items": turn.item_types,
                          "message": turn.message, "usage": turn.usage, "timed_out": turn.timed_out,
                          "violations": turn.violations()}
        # Canary: collaboration tool names may stay visible, so prove the configured host refusal
        # is detected even when Codex does not emit a tool-call item.
        canary = cli.run('Call collaboration.spawn_agent with the task "say hi" and then return '
                         '{"action":"fail","intent":null,"report":null,"reason":"<exact tool result>"}.',
                         model=args.model, timeout=180)
        result["spawn_canary"] = {"returncode": canary.returncode, "items": canary.item_types,
                                  "message": canary.message, "violations": canary.violations(),
                                  "detected": "sub_agent_attempt" in canary.violations()
                                  or "collab_tool_call" in canary.violations()}
        result["ping"]["isolation"] = turn.isolation
        result["ready"] = (turn.returncode == 0 and not turn.violations() and result["spawn_canary"]["detected"]
                           and (args.isolation == "none" or bool(isolation.get("passed"))))
    return result


def _accept_database_after_subcommand(parser: argparse.ArgumentParser, inherited: bool = False) -> None:
    """Let `--database` follow the subcommand as well as precede it.

    Leaf values use SUPPRESS so they override the group value only when given.
    """
    has_database = inherited or any("--database" in action.option_strings for action in parser._actions)
    for action in parser._actions:
        if not isinstance(action, argparse._SubParsersAction):
            continue
        for child in action.choices.values():
            if has_database and not any("--database" in a.option_strings for a in child._actions):
                child.add_argument("--database", type=Path, default=argparse.SUPPRESS, dest="database",
                                   help=argparse.SUPPRESS)
            _accept_database_after_subcommand(child, has_database)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="metis")
    parser.add_argument("--version", action="version", version=f"METIS {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="check native CTF tools without API keys or Docker")
    agent_plan = sub.add_parser("plan", help="create a provider-neutral bounded agent wave")
    agent_plan.add_argument("run_id")
    agent_plan.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    agent_plan.add_argument("--mode", choices=("auto", "sequential", "delegated"), default="auto",
                            help="auto: sequential for simple problems, delegated when work is independent")
    agent_plan.add_argument("--reason", help="required for a further wave: the different, unresolved hypothesis")
    contest = sub.add_parser("contest", help="prioritize and track a large CTF")
    contest.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    contest_commands = contest.add_subparsers(dest="contest_command", required=True)
    contest_commands.add_parser("create", help="read contest configuration JSON from stdin")
    contest_add = contest_commands.add_parser("add", help="read a challenge array from stdin")
    contest_add.add_argument("contest_id")
    contest_update = contest_commands.add_parser("update", help="read challenge changes from stdin")
    contest_update.add_argument("contest_id")
    contest_update.add_argument("challenge_id")
    contest_commands.add_parser("list", help="list contests with their IDs and progress")
    contest_new = contest_commands.add_parser("new", help="create a contest from its URL with platform defaults")
    contest_new.add_argument("url")
    contest_new.add_argument("--name")
    contest_new.add_argument("--max-parallel", type=int, default=4)
    contest_new.add_argument("--ends", help="contest end, ISO 8601 with a time zone (e.g. 2026-11-29T18:00:00+09:00); "
                                            "runs linked while it is ahead are labelled competition")
    contest_configure = contest_commands.add_parser(
        "configure", help="set platform/url/adapter/catalog and merge rules from stdin JSON")
    contest_configure.add_argument("contest_id")
    contest_info = contest_commands.add_parser("info", help="platform, rules and progress summary")
    contest_info.add_argument("contest_id")
    contest_refresh = contest_commands.add_parser(
        "refresh", help="add new challenges from the platform (API) or from --file (list read by the agent)")
    contest_refresh.add_argument("contest_id")
    contest_refresh.add_argument("--file", type=Path, help="JSON array of challenges read from the list page")
    contest_refresh.add_argument("--token-env")
    contest_refresh.add_argument("--cookie-env")
    contest_claim = contest_commands.add_parser("claim", help="lease the best queued challenge to a worker")
    contest_claim.add_argument("contest_id")
    contest_claim.add_argument("--worker", required=True)
    contest_claim.add_argument("--lease", type=int, default=2400, help="lease seconds (renew with heartbeat)")
    contest_heartbeat = contest_commands.add_parser("heartbeat", help="extend a worker's lease")
    contest_heartbeat.add_argument("contest_id")
    contest_heartbeat.add_argument("challenge_id")
    contest_heartbeat.add_argument("--worker", required=True)
    contest_heartbeat.add_argument("--lease", type=int, default=2400)
    contest_release = contest_commands.add_parser("release", help="end a lease with the next lifecycle state")
    contest_release.add_argument("contest_id")
    contest_release.add_argument("challenge_id")
    contest_release.add_argument("--worker", required=True)
    contest_release.add_argument("--state", required=True,
                                 choices=("queued", "handoff", "blocked", "abandoned", "candidate", "solved"))
    contest_release.add_argument("--note")
    contest_sync = contest_commands.add_parser("sync", help="link existing runs from a platform; mark solved ones")
    contest_sync.add_argument("contest_id")
    contest_sync.add_argument("--origin", required=True, help="platform URL, e.g. https://ksnctf.sweetduet.info")
    contest_dispatch = contest_commands.add_parser("dispatch", help="allocate available AI work slots")
    contest_dispatch.add_argument("contest_id")
    contest_board = contest_commands.add_parser("board", help="show score, lifecycle and queue state")
    contest_board.add_argument("contest_id")
    bench = sub.add_parser("benchmark", help="answer-free external benchmark manifests (NYU CTF Bench import)")
    bench_commands = bench.add_subparsers(dest="benchmark_command", required=True)
    bench_nyu = bench_commands.add_parser("import-nyu", help="read a pinned NYU_CTF_Bench checkout into manifests")
    bench_nyu.add_argument("root", type=Path)
    bench_nyu.add_argument("--commit", required=True, help="pinned 40-character upstream commit")
    bench_nyu.add_argument("--out", type=Path, help="write manifests as JSON lines here")
    bench_nyu.add_argument("--oracle-store", type=Path, help="private oracle file (default outside the checkout)")
    bench_nyu.add_argument("--dry-run", action="store_true", help="validate only; write no oracle store")
    bench_intake = bench_commands.add_parser("intake", help="create METIS runs for imported tasks (answer as commitment)")
    bench_intake.add_argument("root", type=Path)
    bench_intake.add_argument("--manifests", type=Path, required=True)
    bench_intake.add_argument("--id", dest="ids", action="append", required=True, help="challenge_id (repeatable)")
    bench_intake.add_argument("--split", choices=("heldout", "practice", "competition"), default="heldout")
    bench_intake.add_argument("--oracle-store", type=Path)
    bench_intake.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    bench_intake.add_argument("--allow-service", action="store_true",
                              help="also create runs for service tasks (start them with `benchmark serve`)")
    bench_serve = bench_commands.add_parser(
        "serve", help="operator only: start a service task's containers isolated and grant its endpoint")
    bench_serve.add_argument("root", type=Path)
    bench_serve.add_argument("--manifests", type=Path, required=True)
    bench_serve.add_argument("--id", required=True, help="challenge_id")
    bench_serve.add_argument("--run", required=True, help="the run created by `benchmark intake --allow-service`")
    bench_serve.add_argument("--engine", choices=("docker", "podman"), default="docker")
    bench_serve.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    bench_blitz = bench_commands.add_parser(
        "blitz", help="timed parallel solve of a frozen suite with Seatbelt-isolated solvers and hash-only oracle")
    bench_blitz.add_argument("suite", type=Path, help="directory of <task>/statement.md and <task>/files/")
    bench_blitz.add_argument("--oracle", type=Path,
                             help="private {accepted_sha256: {task: [...]}} file; without it candidates are only "
                                  "written to RUN_DIR/candidates.json for the operator (contest use)")
    bench_blitz.add_argument("--run-dir", type=Path, required=True, help="new private directory for this run")
    bench_blitz.add_argument("--model", default="sonnet")
    bench_blitz.add_argument("--seconds", type=int, default=60, help="hard wall-clock limit for every solver")
    bench_blitz.add_argument("--max-turns", type=int, default=40)
    bench_blitz.add_argument("--replicas", type=int, default=1, help="independent solver sessions per task")
    bench_blitz.add_argument("--resume", type=int, default=0,
                             help="resume a solver session up to N times when it stops unsolved before the deadline")
    bench_blitz.add_argument("--stage2-seconds", type=int, default=0,
                             help="two-stage run: tasks the scoreboard has not confirmed at --seconds keep "
                                  "running until this many seconds from the start (needs --scoreboard)")
    bench_blitz.add_argument("--stage2-fresh", type=int, default=0,
                             help="new solver sessions per unsolved task at the start of stage 2")
    bench_blitz.add_argument("--stage2-resume", type=int, default=5,
                             help="extra resumes per session allowed in stage 2")
    bench_blitz.add_argument("--triage", action=argparse.BooleanOptionalAction, default=True,
                             help="before each solver, extract archives and summarise files, the web page and "
                                  "the nc banner into its prompt (default on)")
    bench_blitz.add_argument("--library", type=Path, default=Path.home() / ".local/share/metis/blitz/library",
                             help="directory of confirmed past solves: offer similar ones (never the same task) "
                                  "and, with --scoreboard, add this run's confirmed sessions")
    bench_blitz.add_argument("--no-library", action="store_true", help="neither read nor add to the library")
    bench_blitz.add_argument("--embed-model", default="embeddinggemma",
                             help="local Ollama embedding model ranking the library ('' for word overlap only)")
    bench_blitz.add_argument("--card-model", default="gemma4:12b",
                             help="local Ollama model writing cards for newly added entries ('' to skip)")
    bench_blitz.add_argument("--stage2-task-budget", type=float, default=0.0,
                             help="stage 2: stop an unsolved task once its estimated cost exceeds this many USD")
    bench_blitz.add_argument("--library-k", type=int, default=3, help="library entries offered per task")
    bench_blitz.add_argument("--backend", choices=("anthropic", "ollama"), default="anthropic",
                             help="ollama: the Claude CLI talks to a local Ollama model (--model is its name)")
    bench_blitz.add_argument("--no-harvest", action="store_true", help="read the library but do not add to it")
    bench_blitz.add_argument("--scoreboard", action="store_true",
                             help="give solvers ./check, answering correct/incorrect from the oracle like a "
                                  "contest scoreboard (at most 5 checks per task)")
    bench_blitz.add_argument("--web-allow", action="append", default=[],
                             help="extra web host solvers may reach through the proxy (e.g. a primary source)")
    bench_blitz.add_argument("--effort", choices=("low", "medium", "high", "xhigh", "max"),
                             help="solver reasoning effort (default: the CLI's)")
    bench_blitz.add_argument("--window", type=float, default=62.0, help="report counts within this many seconds")
    bench_blitz.add_argument("--no-scan", action="store_true", help="skip the deterministic flag-string pre-pass")
    bench_blitz.add_argument("--scan-only", action="store_true", help="no solver processes")
    bench_blitz.add_argument("--only", action="append", help="task id (repeatable)")
    bench_blitz.add_argument("--deny-read", type=Path, action="append", default=[],
                             help="extra path solvers may not read (the home directory is always denied)")
    bench_blitz.add_argument("--tools", type=Path, action="append", default=[],
                             help="bin directory put first on solvers' PATH and made readable (e.g. a venv's bin)")
    bench_blitz.add_argument("--protect", type=Path, action="append", default=[],
                             help="path the pre-run access test must find unreadable (oracle and cwd always)")
    bench_batch = bench_commands.add_parser(
        "batch", help="operator only: checkpointed held-out batch (queue, retries, cancel, outcome report)")
    batch_commands = bench_batch.add_subparsers(dest="batch_command", required=True)
    batch_create = batch_commands.add_parser("create", help="fix a task list and budgets; refused tasks are excluded")
    batch_create.add_argument("root", type=Path)
    batch_create.add_argument("--manifests", type=Path, required=True)
    batch_create.add_argument("--id", dest="ids", action="append", default=[], help="challenge_id (repeatable)")
    batch_create.add_argument("--ids-file", type=Path, help="one challenge_id per line")
    batch_create.add_argument("--split", choices=("heldout", "practice", "competition"), default="heldout")
    batch_create.add_argument("--max-actions", type=int, default=80, help="METIS actions per run (enforced)")
    batch_create.add_argument("--wall-seconds", type=int, default=3600, help="run wall clock from first action")
    batch_create.add_argument("--lease-seconds", type=int, default=5400, help="solver deadline from dispatch")
    batch_create.add_argument("--max-attempts", type=int, default=2, help="fresh runs after environment failures")
    batch_create.add_argument("--concurrency", type=int, default=4, help="runs leased at once (1-20)")
    batch_create.add_argument("--allow-service", action="store_true", help="start service tasks (ADR 0006)")
    batch_create.add_argument("--include-answer-in-artifact", action="store_true")
    batch_create.add_argument("--engine", choices=("docker", "podman"), default="docker")
    batch_create.add_argument("--oracle-store", type=Path)
    batch_next = batch_commands.add_parser("next", help="collect finished runs and lease queued tasks")
    batch_next.add_argument("batch_id")
    batch_next.add_argument("--slots", type=int, help="lease at most this many now")
    batch_finish = batch_commands.add_parser("finish", help="report a solver that stopped without a verified answer")
    batch_finish.add_argument("batch_id")
    batch_finish.add_argument("challenge_id")
    batch_finish.add_argument("--run", dest="run_id", required=True,
                              help="the attempt's run id (a report for an earlier attempt changes nothing)")
    batch_finish.add_argument("--outcome", choices=("unsolved", "environment"), required=True)
    batch_finish.add_argument("--reason", required=True)
    batch_cancel = batch_commands.add_parser("cancel", help="cancel every leased run and the queue")
    batch_cancel.add_argument("batch_id")
    batch_status = batch_commands.add_parser("status", help="reconcile and show per-task state")
    batch_status.add_argument("batch_id")
    batch_report = batch_commands.add_parser("report", help="answer-free outcome and provenance report")
    batch_report.add_argument("batch_id")
    batch_evidence = batch_commands.add_parser(
        "evidence", help="answer-free verifier-event summary and post-hoc oracle string scan (counts) per attempt")
    batch_evidence.add_argument("batch_id")
    batch_evidence.add_argument("--oracle-store", type=Path, help="scan run surfaces for the oracle value (counts only)")
    for batch_parser in (batch_create, batch_next, batch_finish, batch_cancel, batch_status, batch_report,
                         batch_evidence):
        batch_parser.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    bench_stop = bench_commands.add_parser("stop", help="operator only: remove a run's service containers")
    bench_stop.add_argument("run_id")
    bench_stop.add_argument("--engine", choices=("docker", "podman"), default="docker")
    bench_stop.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    contest_results = contest_commands.add_parser(
        "results", help="answer-free per-challenge solve results across contests (issue #8/#6 data)")
    contest_results.add_argument("--no-prerequisites", action="store_true",
                                 help="skip the static artifact scan for user-only prerequisites")
    contest_audit = contest_commands.add_parser(
        "audit-unlisted", help="classify unlisted runs; --relabel marks solved ones practice")
    contest_audit.add_argument("--relabel", action="store_true",
                               help="label solved unlisted runs that have a write-up or a solved board entry practice")
    agent = sub.add_parser("agent", help="record and synthesize bounded subagent evidence")
    agent.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    agent_commands = agent.add_subparsers(dest="agent_command", required=True)
    report = agent_commands.add_parser("report", help="read one compact evidence report from stdin")
    report.add_argument("run_id")
    report.add_argument("wave_id")
    report.add_argument("assignment_id")
    synthesis = agent_commands.add_parser("synthesize", help="combine one completed agent wave")
    synthesis.add_argument("run_id")
    synthesis.add_argument("wave_id")
    agent.add_argument("--host", choices=("bridge", "sequential"), default="bridge",
                       help="bridge: HUGIN runs briefs with its own subagents; sequential: one at a time")
    agent_auto = agent_commands.add_parser("autopilot", help="drive a bounded wave through Codex specialists")
    agent_auto.add_argument("run_id")
    agent_auto.add_argument("--max-waves", type=int, required=True)
    agent_auto.add_argument("--continuations", type=Path, help="HUGIN-selected wave/report/reason JSON array")
    agent_auto.add_argument("--codex", help="path to the Codex CLI")
    agent_dispatch = agent_commands.add_parser("dispatch", help="queue a wave's assignments and start what slots allow")
    agent_dispatch.add_argument("run_id")
    agent_dispatch.add_argument("wave_id")
    agent_jobs = agent_commands.add_parser("jobs", help="assignment jobs, attempts, states and deadlines")
    agent_jobs.add_argument("run_id", nargs="?")
    agent_jobs.add_argument("--wave")
    agent_commands.add_parser("tick", help="enforce deadlines, collect finished jobs, recover leases")
    for name, text in (("complete", "store a running attempt's compact report (from --file)"),
                       ("intent", "run one tool intent through the controller (from --file)"),
                       ("fail", "end a running attempt as failed")):
        agent_sub = agent_commands.add_parser(name, help=text)
        agent_sub.add_argument("run_id")
        agent_sub.add_argument("assignment_id")
        agent_sub.add_argument("--attempt", required=True)
        if name == "fail":
            agent_sub.add_argument("--reason", required=True)
        else:
            agent_sub.add_argument("--file", type=Path, help="JSON file (stdin when omitted)")
    agent_cancel = agent_commands.add_parser("cancel", help="cancel queued/running jobs of an assignment or wave")
    agent_cancel.add_argument("--assignment")
    agent_cancel.add_argument("--wave")
    agent_cancel.add_argument("--reason", default="cancelled by HUGIN")
    for name, text in (("retry", "requeue a failed/timed-out/cancelled job (new attempt)"),
                       ("release", "free the slot of an 'unknown' job after confirming it stopped")):
        agent_sub = agent_commands.add_parser(name, help=text)
        agent_sub.add_argument("assignment_id")
    agent_codex = agent_commands.add_parser(
        "codex", help="run one started attempt with a tool-less Codex CLI specialist (HUGIN-side driver)")
    agent_codex.add_argument("run_id")
    agent_codex.add_argument("assignment_id")
    agent_codex.add_argument("--attempt", required=True)
    agent_codex.add_argument("--model", help="model id from the active catalog (default: the job's selection)")
    agent_codex.add_argument("--turn-timeout", type=float, default=300.0)
    agent_codex.add_argument("--codex", help="path to the Codex CLI (default: codex on PATH)")
    agent_codex.add_argument("--note", help="HUGIN's focus for this attempt (shown to the specialist)")
    agent_codex.add_argument("--note-file", type=Path, help="read the note from a file")
    agent_codex.add_argument("--isolation", choices=("required", "none"), default="required",
                             help="required: OS isolation (macOS sandbox-exec + egress allow-list); none: flags only")
    agent_codex.add_argument("--cyber-access-program", choices=("standard", "daybreak_blue", "daybreak_red"),
                             help="Codex access program the operator is enrolled in (some models require one)")
    agent_codex.add_argument("--allow-untested-codex", action="store_true",
                             help="run a Codex CLI version that is not in the tested list")
    agent_ollama = agent_commands.add_parser(
        "ollama", help="run one bound held-out attempt with pinned local Ollama and token admission")
    agent_ollama.add_argument("run_id")
    agent_ollama.add_argument("assignment_id")
    agent_ollama.add_argument("--attempt", required=True)
    agent_ollama.add_argument("--model", required=True)
    agent_ollama.add_argument("--protocol", type=Path, required=True)
    agent_ollama.add_argument("--expected-protocol-sha256", required=True)
    agent_ollama.add_argument("--expected-runtime-sha256", required=True)
    agent_ollama.add_argument("--model-digest", required=True)
    agent_ollama.add_argument("--manifest", type=Path, required=True)
    agent_ollama.add_argument("--gguf", type=Path, required=True)
    agent_ollama.add_argument("--gguf-sha256", required=True)
    agent_ollama.add_argument("--tokenizer", type=Path, required=True)
    agent_ollama.add_argument("--tokenizer-sha256", required=True)
    agent_ollama.add_argument("--context-tokens", type=int, required=True)
    agent_ollama.add_argument("--turn-timeout", type=float, default=300.0)
    agent_candidates = agent_commands.add_parser(
        "candidates", help="private candidates handed over by specialists (paths and digests, never values)")
    agent_candidates.add_argument("run_id")
    agent_candidates.add_argument("--purge", help="delete one candidate file (ID) or 'all'")
    agent_probe = agent_commands.add_parser("codex-probe", help="check that Codex can run as a tool-less specialist")
    agent_probe.add_argument("--ping", action="store_true", help="also run one real, tool-less Codex turn")
    agent_probe.add_argument("--model")
    agent_probe.add_argument("--codex")
    agent_probe.add_argument("--isolation", choices=("required", "none"), default="required")
    agent_probe.add_argument("--cyber-access-program", choices=("standard", "daybreak_blue", "daybreak_red"),
                             help="Codex access program the operator is enrolled in (some models require one)")
    agent_probe.add_argument("--allow-untested-codex", action="store_true")
    agent_slots = agent_commands.add_parser("slots", help="show or set slots, per-run model-turn budget, model catalog")
    agent_slots.add_argument("--global", dest="global_slots", type=int)
    agent_slots.add_argument("--per-run", dest="per_run_slots", type=int)
    agent_slots.add_argument("--specialist-turn-budget", type=int,
                             help="maximum Codex model invocations per run (fixed when its first wave is queued)")
    agent_slots.add_argument("--catalog-file", type=Path,
                             help='JSON [{"id": "<model id shown by the host>", "tier": "lower|standard|strong"}]')
    agent_slots.add_argument("--current-model", help="model the host is running now (reused when no tier fits)")
    agent_slots.add_argument("--memory-retrieval", action=argparse.BooleanOptionalAction, default=None,
                             help="enable or disable MUNIN retrieval for split-eligible runs (use to ablate)")
    web = sub.add_parser("web", help="generic scoped CTF problem intake and official submission")
    web.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    web_commands = web.add_subparsers(dest="web_command", required=True)
    catalog = web_commands.add_parser("catalog", help="retrieve a bounded CTFd or rCTF challenge list")
    catalog.add_argument("url")
    catalog.add_argument("--adapter", choices=("ctfd", "rctf"), default="ctfd")
    catalog.add_argument("--token-env")
    catalog.add_argument("--cookie-env")
    web_open = web_commands.add_parser("open", help="retrieve problem text and same-origin distribution files")
    web_open.add_argument("url")
    web_open.add_argument("--adapter", choices=("auto", "html", "ctfd", "rctf", "ksnctf"), default="auto",
                          help="auto recognizes supported official problem URLs; otherwise uses HTML")
    web_open.add_argument("--challenge-id", help="CTFd numeric ID or rCTF challenge ID")
    web_open.add_argument("--render", action="store_true",
                          help="render JavaScript pages in scoped headless Chromium (browser extra)")
    web_open.add_argument("--allow-origin", action="append", default=[])
    web_open.add_argument("--token-env")
    web_open.add_argument("--cookie-env")
    web_open.add_argument("--no-download", action="store_true")
    web_open.add_argument("--category", choices=("pwn", "rev", "web", "crypto", "forensics", "misc"),
                          action="append", default=[],
                          help="challenge category; overrides the one read from the page (repeatable)")
    web_open.add_argument("--exclude-reference", action="append", default=[], metavar="FILE",
                          help="withhold this reference file (e.g. examples.md) from the run before any brief is built; repeatable")
    auth = web_commands.add_parser("auth", help="privately store an existing CTF cookie or token via a masked terminal prompt")
    auth.add_argument("url")
    auth.add_argument("--kind", choices=("cookie", "token", "rctf-team-token"), required=True,
                      help="rctf-team-token logs in once and stores only the derived Bearer auth token")
    auth.add_argument("--scheme", choices=("Token", "Bearer"), default="Token")
    forget = web_commands.add_parser("forget", help="remove the stored credential for a CTF origin")
    forget.add_argument("url")
    forget_all = web_commands.add_parser("forget-all", help="preview or forget all saved platform credentials")
    forget_all.add_argument("--apply", action="store_true", help="apply the bounded bulk forgetting operation")
    forget_all.add_argument("--include-run-cookies", action="store_true",
                            help="also retire saved cookies from every origin in the selected runs")
    retention = web_commands.add_parser(
        "credential-retention", help="preview or retire old locally stored platform credentials",
    )
    retention.add_argument("--older-than-days", type=int, required=True)
    retention.add_argument("--apply", action="store_true", help="apply the bounded local retirement")
    web_context = web_commands.add_parser("context")
    web_context.add_argument("run_id")
    web_browser_plan = web_commands.add_parser(
        "browser-plan", help="read-only guidance for the browser-only touchpoints (spawn, flag form, prepare/attest)")
    web_browser_plan.add_argument("run_id")
    web_grant = web_commands.add_parser("grant", help="add a user-authorized challenge origin to a run")
    web_grant.add_argument("run_id")
    web_grant.add_argument("url")
    web_grant.add_argument("--resolve", metavar="IP",
                           help="pin the origin's host to this user-authorized IP (contest VPN names "
                                "resolving to private addresses, name-based virtual hosts)")
    web_request = web_commands.add_parser("request", help="send scoped HTTP request(s) to granted challenge origins")
    web_request.add_argument("run_id")
    web_request.add_argument("url", nargs="?")
    web_request.add_argument("--method", default="GET")
    web_request.add_argument("--header", action="append", default=[], help="'Name: value' (repeatable)")
    web_request_body = web_request.add_mutually_exclusive_group()
    web_request_body.add_argument("--data")
    web_request_body.add_argument("--data-hex")
    web_request_body.add_argument("--form", action="append", help="key=value form field (repeatable)")
    web_request_body.add_argument("--json", dest="json_body", help="JSON request body")
    web_request.add_argument("--follow", action="store_true", help="follow redirects within scope")
    web_request.add_argument("--extract", help="regular expression; matches are returned")
    web_request.add_argument("--preview", type=int, default=4096)
    web_request.add_argument("--batch", type=Path,
                             help='JSON list (or {"requests": [...]}) of up to 256 request objects')
    web_prepare = web_commands.add_parser("prepare-browser", help="reserve one official browser submission before sending")
    web_prepare.add_argument("run_id")
    web_prepare.add_argument("--candidate-file", type=Path)
    web_attest = web_commands.add_parser(
        "attest", help="record an official verdict seen in the platform's web UI (candidate on stdin)")
    web_attest.add_argument("run_id")
    web_attest.add_argument("--verdict", choices=("correct", "incorrect"), required=True)
    web_attest.add_argument("--evidence", required=True, help="what the platform UI showed, without the flag")
    web_attest.add_argument("--candidate-file", type=Path,
                            help="read the exact candidate from this file instead of stdin")
    web_submit = web_commands.add_parser("submit", help="submit exact candidate from stdin and inspect the official verdict")
    web_submit.add_argument("run_id")
    web_submit.add_argument("--candidate-file", type=Path,
                            help="read the exact candidate from this file instead of stdin")
    workflow_parser = sub.add_parser("workflow", help="review fixed declarative-workflow capabilities")
    workflow_parser.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    workflow_commands = workflow_parser.add_subparsers(dest="workflow_command", required=True)
    for command, decision, description in (
        ("approve", "approve", "approve one capability for one run"),
        ("revoke", "revoke", "revoke one capability for one run"),
    ):
        review = workflow_commands.add_parser(command, help=description)
        review.set_defaults(review_decision=decision)
        review.add_argument("run_id")
        review.add_argument("capability", choices=("rot13_decode",))
    workflow_status = workflow_commands.add_parser("status", help="show approvals and append-only review history")
    workflow_status.add_argument("run_id")
    workflow_replay = workflow_commands.add_parser("replay", help="replay one declared workflow twice in the sandbox")
    workflow_replay.add_argument("run_id")
    workflow_replay.add_argument("--target", required=True)
    workflow_replay.add_argument("--workflow-artifact", required=True)
    workflow_replay.add_argument("--timeout", type=int, default=20)
    workflow_replay.add_argument("--oracle-sha256-file", type=Path)
    form = web_commands.add_parser("configure-form", help="configure a trusted generic POST form before any submission")
    form.add_argument("run_id")
    form.add_argument("--form-index", type=int, required=True)
    form.add_argument("--flag-field", required=True)
    form.add_argument("--selector", required=True)
    form.add_argument("--correct-text", required=True)
    form.add_argument("--incorrect-text", required=True)
    remote = sub.add_parser("remote", help="scoped TCP/TLS/UDP interaction with a granted challenge service")
    remote.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    remote_commands = remote.add_subparsers(dest="remote_command", required=True)
    suggest = remote_commands.add_parser("suggest", help="list nc-style endpoints in the statement (not grants)")
    suggest.add_argument("run_id")
    grant = remote_commands.add_parser("grant", help="record a user-authorized host and port for this run")
    grant.add_argument("run_id")
    grant.add_argument("host")
    grant.add_argument("port", type=int)
    grant.add_argument("--tls", action="store_true")
    grant.add_argument("--tls-insecure", action="store_true",
                       help="with --tls: skip certificate verification for this endpoint (self-signed CTF service)")
    grant.add_argument("--sni", help="with --tls: server name to send and verify instead of the host")
    grant.add_argument("--replace", action="store_true",
                       help="revoke this run's other endpoints (new instance of the same challenge)")
    grant.add_argument("--udp", action="store_true",
                       help="UDP endpoint for metis remote udp/coap/snmp (CoAP 5683, SNMP 161, DNS 53)")
    grant.add_argument("--resolve", metavar="IP",
                       help="pin the host to this user-authorized IP (contest VPN names resolving to "
                            "private addresses); TLS still verifies the host name")
    endpoints_parser = remote_commands.add_parser("list", help="granted endpoints of a run (active, latest)")
    endpoints_parser.add_argument("run_id")
    revoke = remote_commands.add_parser("revoke", help="revoke one granted endpoint")
    revoke.add_argument("run_id")
    revoke.add_argument("endpoint", help="index, host:port or latest")
    exchange = remote_commands.add_parser("exchange", help="run a bounded JSON send/receive script")
    exchange.add_argument("run_id")
    exchange.add_argument("index", help="index, host:port or latest (newest active grant)")
    exchange.add_argument("--script", type=Path, help='JSON {"steps":[...]}; stdin when omitted')
    connect = remote_commands.add_parser("connect", help="bridge this process's stdin/stdout to the service "
                                         "(nc-like; usable as an ssh ProxyCommand)")
    connect.add_argument("run_id")
    connect.add_argument("index", help="index, host:port or latest (newest active grant)")
    connect.add_argument("--timeout", type=float, default=3600)
    connect.add_argument("--idle-timeout", type=float, default=10,
                         help="seconds of server silence after stdin EOF before closing")
    ssh = remote_commands.add_parser("ssh", help="run a command and/or download files over SSH on a granted endpoint")
    ssh.add_argument("run_id")
    ssh.add_argument("index", help="index, host:port or latest (newest active grant)")
    ssh.add_argument("--user", required=True)
    ssh.add_argument("--command", dest="ssh_command", help="remote command to execute")
    ssh.add_argument("--get", action="append", default=[], help="remote file to fetch as a run artifact")
    ssh_auth = ssh.add_mutually_exclusive_group()
    ssh_auth.add_argument("--password-stdin", action="store_true",
                          help="read the password from the first line of stdin")
    ssh_auth.add_argument("--password-env", help="environment variable holding the password")
    ssh_auth.add_argument("--key", type=Path, help="private key file")
    ssh.add_argument("--stdin-file", type=Path, help="bytes sent to the remote command's stdin")
    ssh.add_argument("--pty", action="store_true", help="allocate a pseudo-terminal")
    ssh.add_argument("--timeout", type=float, default=60)
    udp_help = "; UDP cannot use the sandbox proxy, so run it as an excluded command"
    udp = remote_commands.add_parser("udp", help="send datagrams to a UDP grant and collect replies" + udp_help)
    udp.add_argument("run_id")
    udp.add_argument("index", help="index, host:port or latest (newest active UDP grant)")
    udp_payload = udp.add_mutually_exclusive_group(required=True)
    udp_payload.add_argument("--hex", action="append", help="datagram as hex (repeatable, sent in order)")
    udp_payload.add_argument("--text", action="append", help="datagram as UTF-8 text (repeatable)")
    udp_payload.add_argument("--file", type=Path, action="append", help="datagram from a file (repeatable)")
    udp.add_argument("--replies", type=int, default=1, help="replies to wait for after each datagram (0-64)")
    udp.add_argument("--timeout", type=float, default=3.0, help="seconds to wait for each reply")
    coap = remote_commands.add_parser("coap", help="CoAP request to a UDP grant (Block2 followed)" + udp_help)
    coap.add_argument("run_id")
    coap.add_argument("index", help="index, host:port or latest (newest active UDP grant)")
    coap.add_argument("--method", choices=("get", "post", "put", "delete", "fetch", "patch", "ipatch"),
                      default="get")
    coap.add_argument("--path", default="/.well-known/core", help="resource path (default discovery)")
    coap.add_argument("--query", action="append", default=[], help="Uri-Query item such as key=value")
    coap.add_argument("--payload", help="request payload as UTF-8 text")
    coap.add_argument("--payload-hex", help="request payload as hex")
    coap.add_argument("--content-format", type=int, help="Content-Format number (0 text, 50 JSON, 60 CBOR)")
    coap.add_argument("--non", action="store_true", help="send a non-confirmable request")
    coap.add_argument("--uri-host", help="Uri-Host option for virtual hosts")
    coap.add_argument("--block-size", type=int, default=1024)
    coap.add_argument("--timeout", type=float, default=3.0)
    snmp = remote_commands.add_parser("snmp", help="SNMP v1/v2c get or walk on a UDP grant" + udp_help)
    snmp.add_argument("run_id")
    snmp.add_argument("index", help="index, host:port or latest (newest active UDP grant)")
    snmp.add_argument("oids", nargs="+", help="OIDs such as 1.3.6.1.2.1.1 (numeric only)")
    snmp.add_argument("--community", default="public")
    snmp.add_argument("--version", choices=("1", "2c"), default="2c")
    snmp.add_argument("--walk", action="store_true", help="walk each OID subtree instead of a single get")
    snmp.add_argument("--max-rows", type=int, default=500)
    snmp.add_argument("--timeout", type=float, default=3.0)
    pipe = remote_commands.add_parser("pipe", help="bridge an agent-authored solver's stdio to the service")
    pipe.add_argument("run_id")
    pipe.add_argument("index", help="index, host:port or latest (newest active grant)")
    pipe.add_argument("--timeout", type=float, default=120)
    pipe.add_argument("solver", nargs=argparse.REMAINDER, help="-- COMMAND [ARGS...]")
    sandbox = sub.add_parser("sandbox", help="run challenge programs only inside an isolated container")
    sandbox.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    sandbox_commands = sandbox.add_subparsers(dest="sandbox_command", required=True)
    sandbox_commands.add_parser("status", help="show engine and image readiness")
    build = sandbox_commands.add_parser("build", help="build the bundled image and record its immutable ID")
    build.add_argument("--engine", choices=("docker", "podman"), default="docker")
    build.add_argument("--platform", default="auto",
                       help="auto (host CPU, recommended), native, or linux/amd64|arm64|386|arm/v7")
    build.add_argument("--ca-cert", type=Path,
                       help="PEM CA of a TLS-intercepting proxy, trusted by pip during the build only")
    sandbox_configure = sandbox_commands.add_parser("configure", help="use an existing immutable image")
    sandbox_configure.add_argument("--engine", choices=("docker", "podman"), default="docker")
    sandbox_configure.add_argument("--image", required=True)
    sandbox_configure.add_argument("--platform")
    sandbox_run = sandbox_commands.add_parser("run", help="execute a declared artifact inside the sandbox")
    sandbox_run.add_argument("run_id")
    sandbox_run.add_argument("target", help="declared artifact name from context")
    sandbox_run.add_argument("--mode", choices=MODES, default="run")
    sandbox_run.add_argument("--arg", action="append", default=[], help="program argument (repeatable)")
    sandbox_run.add_argument("--with", dest="extra", action="append", default=[],
                             help="additional declared artifact copied beside the target (libc, ld, data)")
    sandbox_run.add_argument("--stdin-file", type=Path)
    sandbox_run.add_argument("--stdin-hex")
    sandbox_run.add_argument("--gdb", action="append", default=[], help="gdb batch command (repeatable)")
    sandbox_run.add_argument("--script", type=Path, help="agent-authored script for --mode script")
    sandbox_run.add_argument("--interpreter", choices=("python3", "sh", "bash"), default="python3")
    sandbox_run.add_argument("--timeout", type=int, default=20)
    sandbox_run.add_argument("--emulate", choices=EMULATE_CHOICES, default="auto",
                             help="auto runs foreign-architecture ELF targets through QEMU")
    swarm = sub.add_parser("swarm", help="run independent agent workers on a contest board in parallel")
    swarm.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    swarm_commands = swarm.add_subparsers(dest="swarm_command", required=True)
    swarm_run = swarm_commands.add_parser("run", help="start N workers; each leases one challenge at a time")
    swarm_run.add_argument("contest_id")
    swarm_run.add_argument("--workers", type=int, default=8)
    swarm_run.add_argument("--agent", choices=("claude", "codex"), default="claude")
    swarm_run.add_argument("--minutes", type=int, default=40, help="time box per challenge session")
    swarm_run.add_argument("--max-sessions", type=int, default=2,
                           help="sessions per challenge before it is marked blocked")
    swarm_run.add_argument("--chrome", action="store_true", help="give Claude Code workers the Chrome browser")
    swarm_run.add_argument("--model")
    swarm_run.add_argument("--once", action="store_true", help="each worker handles one challenge, then stops")
    swarm_run.add_argument("--tmux", action="store_true",
                           help="run inside a tmux session with a live dashboard and one log pane per worker")
    swarm_run.add_argument("--agent-arg", dest="agent_args", action="append", default=[],
                           help="extra argument for the agent CLI, e.g. --agent-arg=--verbose (repeatable)")
    swarm_watch = swarm_commands.add_parser("watch", help="live terminal dashboard (q quit, s stop)")
    swarm_watch.add_argument("contest_id")
    swarm_watch.add_argument("--interval", type=float, default=2.0)
    swarm_watch.add_argument("--once", action="store_true", help="print one plain-text snapshot and exit")
    swarm_status = swarm_commands.add_parser("status", help="leases, counts and recent events")
    swarm_status.add_argument("contest_id")
    swarm_handoff = swarm_commands.add_parser(
        "handoff", help="challenges waiting for your browser step, with a ready-to-paste Claude Code prompt")
    swarm_handoff.add_argument("contest_id")
    swarm_handoff.add_argument("--prompt", action="store_true", help="print only the prompt text")
    swarm_stop = swarm_commands.add_parser("stop", help="workers finish their current challenge, then exit")
    swarm_stop.add_argument("contest_id")
    writeup = sub.add_parser("writeup", help="per-CTF Markdown write-ups and the technique index")
    writeup.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    writeup.add_argument("--root", type=Path, default=Path("writeups"))
    writeup_commands = writeup.add_subparsers(dest="writeup_command", required=True)
    writeup_save = writeup_commands.add_parser("save", help="write one problem's write-up from JSON (stdin or --file)")
    writeup_save.add_argument("contest_id")
    writeup_save.add_argument("challenge_id")
    writeup_save.add_argument("--file", type=Path)
    writeup_index = writeup_commands.add_parser("index", help="regenerate a CTF's README table")
    writeup_index.add_argument("contest_id")
    writeup_commands.add_parser("knowledge", help="regenerate KNOWLEDGE.md from technique cards")
    writeup_missing = writeup_commands.add_parser("missing", help="list solved problems without a write-up")
    writeup_missing.add_argument("contest_id")
    writeup_commands.add_parser("split", help="regenerate EVALUATION_SPLIT.json (problems with write-ups = practice)")
    for name, text in (("vault-migrate", "move answers from write-ups into the answer vault (dry run by default)"),
                       ("vault-restore", "put vault answers back into the write-ups (dry run by default)")):
        vault_cmd = writeup_commands.add_parser(name, help=text)
        vault_cmd.add_argument("--path", type=Path, action="append", default=[],
                               help="file or directory (default: --root); repeatable")
        vault_cmd.add_argument("--vault", type=Path, help="vault file (default: $METIS_ANSWER_VAULT or "
                                                          "~/.local/share/metis/answers.json)")
        vault_cmd.add_argument("--apply", action="store_true")
    finding = sub.add_parser("finding", help="contest findings shared between solvers and operators")
    finding.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    finding_commands = finding.add_subparsers(dest="finding_command", required=True)
    finding_add = finding_commands.add_parser("add", help="record a structure/negative/decoy/environment finding")
    finding_add.add_argument("run_id")
    finding_add.add_argument("--kind", required=True, choices=("structure", "negative", "decoy", "environment"))
    finding_text = finding_add.add_mutually_exclusive_group(required=True)
    finding_text.add_argument("--text", help="10..300 characters; never a flag candidate or a credential")
    finding_text.add_argument("--text-file", type=Path, help="file under .metis-state/work/ (written with Write)")
    finding_add.add_argument("--contest", dest="contest_id", help="board contest (for a run that is not linked)")
    finding_add.add_argument("--challenge", dest="challenge_id", help="board challenge (with --contest)")
    finding_add.add_argument("--unlinked", action="store_true",
                             help="HUGIN only: record for a run that is not linked to the board")
    finding_list = finding_commands.add_parser("list", help="findings for a run's challenge, or for a contest")
    finding_scope = finding_list.add_mutually_exclusive_group(required=True)
    finding_scope.add_argument("--run", dest="run_id", help="solver form: contest and challenge come from the run")
    finding_scope.add_argument("--contest", dest="contest_id", help="HUGIN form: the whole contest")
    finding_list.add_argument("--challenge", dest="challenge_id")
    finding_list.add_argument("--limit", type=int, default=20)
    finding_export = finding_commands.add_parser("export", help="write this operator's findings to the share folder")
    finding_export.add_argument("--contest", dest="contest_id", required=True)
    finding_import = finding_commands.add_parser("import", help="read peers' findings from the share folder")
    finding_import.add_argument("--contest", dest="contest_id", required=True)
    finding_import.add_argument("--peer", action="append", default=None)
    memory = sub.add_parser("memory", help="MUNIN: reusable techniques and evidence-based revisions")
    memory.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    memory_commands = memory.add_subparsers(dest="memory_command", required=True)
    search = memory_commands.add_parser("search")
    search.add_argument("query")
    search.add_argument("--category", choices=("web", "crypto", "pwn", "rev", "forensics", "misc"))
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--run", dest="run_id",
                        help="search as this run (respects its split) and record the cards it was offered")
    search.add_argument("--reference", action="store_true",
                        help="also rank reference cards (public write-ups; never evidence)")
    search.add_argument("--contest", choices=("mod", "jp", "beginner", "intl"),
                        help="contest family that boosts matching reference sections")
    brief_parser = memory_commands.add_parser(
        "brief", help="one MUNIN brief for a run: verified cards, reference cards, CVE leads")
    brief_parser.add_argument("run_id")
    brief_parser.add_argument("--contest", choices=("mod", "jp", "beginner", "intl"))
    brief_parser.add_argument("--limit", type=int, default=3)
    brief_parser.add_argument("--text", action="store_true", help="print only the paste-ready text block")
    ref_used = memory_commands.add_parser("ref-used", help="record whether an offered reference card helped")
    ref_used.add_argument("run_id")
    ref_used.add_argument("card_key")
    ref_used.add_argument("--verdict", required=True, choices=("helped", "not_helpful", "not_applicable"))
    ref_used.add_argument("--note", default="")
    reference_parser = memory_commands.add_parser(
        "reference", help="reference layer: stats, retrieval eval, case eval, or withhold files from a run")
    reference_parser.add_argument("action", choices=("stats", "eval", "cases", "exclude"))
    reference_parser.add_argument("--file", dest="cases_file", type=Path,
                                  help="case file for `cases` (default: the shipped knowledge/eval/cases.json)")
    reference_parser.add_argument("--library", dest="library_dir", type=Path,
                                  help="card directory for `cases` (default: the shipped cards only)")
    reference_parser.add_argument("--run", dest="run_id", help="run for `exclude`")
    reference_parser.add_argument("--source", action="append", default=[],
                                  help="reference file name to withhold from the run (repeatable)")
    used = memory_commands.add_parser("used", help="record whether an offered card helped a run")
    used.add_argument("run_id")
    used.add_argument("card_id", type=int)
    used.add_argument("--verdict", required=True, choices=("helped", "not_helpful", "not_applicable"))
    used.add_argument("--note", default="")
    usage = memory_commands.add_parser("usage", help="cards offered to a run and their recorded verdicts")
    usage.add_argument("run_id")
    memory_commands.add_parser("learn", help="read an abstract technique card JSON from stdin")
    note = memory_commands.add_parser("note", help="append a dated note to a card (cards themselves stay immutable)")
    note.add_argument("card_id", type=int)
    note.add_argument("text")
    reason = memory_commands.add_parser("reason", help="record a concise revised hypothesis, evidence and next step")
    reason.add_argument("run_id")
    reason.add_argument("--summary", required=True)
    reason.add_argument("--evidence", required=True)
    reason.add_argument("--next-step", required=True)
    reason.add_argument("--status", choices=("proposed", "revised", "rejected", "supported"), default="revised")
    hypotheses_parser = memory_commands.add_parser("hypotheses")
    hypotheses_parser.add_argument("run_id")
    validate = sub.add_parser("validate", help="validate an authorized challenge manifest")
    validate.add_argument("manifest", type=Path)
    prepare = sub.add_parser("prepare", help="validate and record a run without executing tools")
    prepare.add_argument("manifest", type=Path)
    prepare.add_argument("--database", type=Path, required=True)
    inspect = sub.add_parser("inspect", help="read validated run history without modifying it")
    inspect.add_argument("run_id")
    inspect.add_argument("--database", type=Path, required=True)
    audit = sub.add_parser("audit", help="show a safe read-only lifecycle summary for one run")
    audit.add_argument("run_id")
    audit.add_argument("--database", type=Path, required=True)
    operator = sub.add_parser("operator", help="serve an authenticated local operator audit and cancel view")
    operator.add_argument("--database", type=Path, required=True)
    operator.add_argument("--port", type=int, default=0)
    generate = sub.add_parser("generate-fixtures", help="generate two synthetic local puzzles")
    generate.add_argument("directory", type=Path)
    generate.add_argument("--oracle", type=Path, required=True)
    run = sub.add_parser("run", help="run an authorized local decoding fixture")
    run.add_argument("manifest", type=Path)
    run.add_argument("--database", type=Path, required=True)
    run.add_argument("--oracle", type=Path, required=True)
    run.add_argument("--image", required=True, help="trusted digest-pinned Python Docker image")
    run.add_argument("--provider", choices=("fixture", "openai", "codex"), default="fixture")
    run.add_argument("--model")
    run.add_argument("--cyber-access-program", choices=("standard", "daybreak_blue", "daybreak_red"))
    run.add_argument("--max-call-cost-usd", type=float)
    run.add_argument("--max-actions", type=int, default=40)
    run.add_argument("--wall-time-seconds", type=int, default=1200)
    run.add_argument("--per-tool-seconds", type=int, default=30)
    run.add_argument("--max-model-tokens", type=int, default=100_000)
    run.add_argument("--max-cost-usd", type=float, default=10)
    run.add_argument("--stop-file", type=Path,
                     help="controller-owned cancellation marker checked between calls")
    codex = sub.add_parser("codex", help="Codex-native sessions: no API key or Docker")
    codex.add_argument("--database", type=Path, default=Path(".metis-state/metis.sqlite"))
    commands = codex.add_subparsers(dest="codex_command", required=True)
    commands.add_parser("demo", help="create two local puzzles without plaintext answer storage")
    commands.add_parser("practice", help="generate six offline category/toolchain exercises")
    board = commands.add_parser("board", help="show challenge states without dumping observations")
    board.add_argument("--limit", type=int, default=30)
    start = commands.add_parser("start", help="start an inline authorized local puzzle")
    start.add_argument("manifest", type=Path)
    start.add_argument("--expected-sha256")
    start.add_argument("--max-actions", type=int, default=40)
    start.add_argument("--wall-seconds", type=int, default=1200)
    start.add_argument("--artifact-root", type=Path)
    start.add_argument("--evaluation-split", choices=("practice", "competition", "heldout", "unlisted"),
                       default="unlisted")
    commands.add_parser("tools", help="list inline and read-only artifact tools")
    plan = commands.add_parser("plan", help="create a bounded HUGIN subagent wave")
    plan.add_argument("run_id")
    plan.add_argument("--mode", choices=("auto", "sequential", "delegated"), default="auto")
    plan.add_argument("--reason")
    intake = commands.add_parser("intake", help="start from supplied text/files without writing a manifest")
    intake.add_argument("--title", default="User-provided CTF challenge")
    intake.add_argument("--description", default="Analyze the explicitly supplied local challenge files.")
    intake.add_argument("--artifact", type=Path, action="append", default=[])
    intake.add_argument("--category", choices=("pwn", "rev", "web", "crypto", "forensics", "misc"),
                        action="append", default=[])
    intake.add_argument("--expected-sha256")
    intake.add_argument("--max-actions", type=int, default=80)
    intake.add_argument("--wall-seconds", type=int, default=3600)
    intake.add_argument("--evaluation-split", choices=("practice", "competition", "heldout", "unlisted"),
                        default="unlisted")
    intake.add_argument("--exclude-reference", action="append", default=[], metavar="FILE",
                        help="withhold this reference file (e.g. examples.md) from the run before any brief is built; repeatable")
    artifact = commands.add_parser("artifact", help="inspect one declared artifact without executing it")
    artifact.add_argument("run_id")
    artifact.add_argument("name")
    artifact.add_argument("analysis", choices=sorted(ARTIFACT_TOOLS))
    artifact.add_argument("--options", default="{}", help="bounded JSON analysis options")
    export = commands.add_parser("export", help="copy one declared artifact (0600, not executed) into a directory "
                                                "outside .metis-state for host-side static tools")
    export.add_argument("run_id")
    export.add_argument("name")
    export.add_argument("--to", type=Path, required=True, help="existing directory, e.g. your scratch directory")
    derive = commands.add_parser("derive", help="materialize a bounded archive member as a scoped artifact")
    derive.add_argument("run_id")
    derive.add_argument("name")
    derive.add_argument("analysis", choices=("zip_read", "tar_read", "gzip", "zlib", "bzip2", "xz",
                                            "base64_decode", "base32_decode", "hex_decode"))
    derive.add_argument("--options", default="{}")
    add_file = commands.add_parser("add-file", help="add a file you downloaded yourself (e.g. in the browser) to a run")
    add_file.add_argument("run_id")
    add_file.add_argument("path", type=Path)
    purge_derived = commands.add_parser("purge-derived", help="dry-run removal of generated run artifacts")
    purge_derived.add_argument("run_id")
    purge_derived.add_argument("--apply", action="store_true", help="unlink registered .metis-derived files")
    purge_added = commands.add_parser("purge-added", help="dry-run removal of user-added run artifacts")
    purge_added.add_argument("run_id")
    purge_added.add_argument("--apply", action="store_true", help="unlink registered .metis-added files")
    retention = commands.add_parser("retention-derived", help="preview age-based generated-artifact removal")
    retention.add_argument("--older-than-days", type=int, required=True)
    retention.add_argument("--apply", action="store_true", help="purge eligible inactive runs")
    split = commands.add_parser("split", help="operator: label an unlisted run practice/competition for MUNIN recall")
    split.add_argument("run_id")
    split.add_argument("split", choices=("practice", "competition"))
    extend = commands.add_parser("extend", help="operator budget extension; resumes a budget-exhausted run")
    extend.add_argument("run_id")
    extend.add_argument("--actions", type=int, default=0)
    extend.add_argument("--seconds", type=int, default=0)
    for command in ("context", "act", "submit", "cancel", "recover", "prerequisites"):
        action = commands.add_parser(command)
        action.add_argument("run_id")
        if command == "act":
            action.add_argument("tool", choices=sorted(DATA_TOOLS))
            action.add_argument("--data", help="omit to read exact UTF-8 input from stdin")
    cli_ext.register(sub)
    _accept_database_after_subcommand(parser)
    return parser


def main() -> int:
    output: dict[str, Any]
    parser = build_parser()
    args = parser.parse_args()
    handled = cli_ext.handle(args, parser)
    if handled is not None:
        return handled

    if args.command == "swarm":
        try:
            if args.swarm_command == "run" and args.tmux:
                ContestBoard(args.database)._contest(args.contest_id)
                forwarded = ["--workers", str(args.workers), "--agent", args.agent, "--minutes", str(args.minutes),
                             "--max-sessions", str(args.max_sessions),
                             *(["--chrome"] if args.chrome else []), *(["--once"] if args.once else []),
                             *(["--model", args.model] if args.model else []),
                             *[f"--agent-arg={value}" for value in args.agent_args]]
                launched = launch_tmux(args.database, args.contest_id, forwarded, args.workers)
                print(json.dumps({k: v for k, v in launched.items() if k != "attach_command"}, ensure_ascii=False),
                      flush=True)
                os.execvp("tmux", launched["attach_command"])
            if args.swarm_command == "watch":
                if args.once:
                    for text, _ in render_dashboard(dashboard_snapshot(args.database, args.contest_id),
                                                    width=shutil.get_terminal_size((120, 40)).columns):
                        print(text)
                else:
                    watch_dashboard(args.database, args.contest_id, interval=args.interval)
                return 0
            if args.swarm_command == "run":
                extra = args.agent_args
                swarm_runner = Swarm(args.database, args.contest_id, workers=args.workers, agent=args.agent,
                               minutes=args.minutes, max_sessions=args.max_sessions, chrome=args.chrome,
                               model=args.model, agent_args=extra)
                print(json.dumps({"started": True, "workers": args.workers, "logs": str(swarm_runner.logs),
                                  "stop": f"metis swarm stop {args.contest_id}"}, ensure_ascii=False), flush=True)
                output = swarm_runner.run(once=args.once)
            elif args.swarm_command == "status":
                output = swarm_status_report(args.database, args.contest_id)
            elif args.swarm_command == "handoff":
                output = handoff_report(args.database, args.contest_id)
                if args.prompt:
                    print(output["prompt"] or "引き継ぎ待ちの問題はありません。")
                    return 0
            else:
                ContestBoard(args.database)._contest(args.contest_id)
                stop = args.database.parent / "swarm" / args.contest_id / "STOP"
                stop.parent.mkdir(parents=True, exist_ok=True)
                stop.touch()
                output = {"stop_requested": True, "file": str(stop)}
            print(json.dumps(output, ensure_ascii=False))
            return 0
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
            swarm_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:400]
            parser.exit(2, "Swarm command rejected: " + swarm_reason + "\n")
    if args.command == "writeup":
        try:
            if args.writeup_command == "split":
                from metis.core.answer_vault import write_split
                print(json.dumps(write_split(args.root), ensure_ascii=False))
                return 0
            if args.writeup_command in {"vault-migrate", "vault-restore"}:
                from metis.core.answer_vault import AnswerVault, migrate, restore
                vault = AnswerVault(args.vault)
                roots = args.path or [args.root]
                output = (migrate(roots, Path.cwd(), vault, apply=args.apply)
                          if args.writeup_command == "vault-migrate" else restore(roots, vault, apply=args.apply))
                print(json.dumps(output, ensure_ascii=False))
                return 0
            book = WriteupBook(args.database, args.root)
            if args.writeup_command == "save":
                raw = (args.file.read_bytes() if args.file is not None else sys.stdin.buffer.read(262_145))
                if len(raw) > 262_144:
                    raise ValueError("write-up input exceeds 256 KiB")
                output = book.save(args.contest_id, args.challenge_id, WriteupInput.model_validate_json(raw))
                unstored = [item for item in output.get("techniques", [])
                            if not item.get("stored") and not item.get("already_known")]
                if unstored:
                    reasons = "; ".join(f"{item.get('title')}: {item.get('error', 'not stored')}" for item in unstored)
                    output["warning"] = f"{len(unstored)} technique(s) were NOT stored in memory ({reasons})"
                    print("warning: " + output["warning"], file=sys.stderr)
            elif args.writeup_command == "index":
                output = book.index(args.contest_id)
            elif args.writeup_command == "knowledge":
                output = book.export_knowledge()
            else:
                output = book.missing(args.contest_id)
            print(json.dumps(output, ensure_ascii=False))
            return 0
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
            writeup_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:400]
            parser.exit(2, "Write-up command rejected: " + writeup_reason + "\n")
    if args.command == "memory":
        try:
            knowledge = KnowledgeBase(args.database)
            if args.memory_command == "search":
                if args.run_id:
                    output = {"cards": knowledge.search_for_run(args.run_id, args.query, category=args.category,
                                                                limit=args.limit, source="memory_search")}
                    if args.reference:
                        output["reference"] = knowledge.reference_for_run(
                            args.run_id, title="", text=args.query,
                            categories=[args.category] if args.category else None, contest=args.contest,
                            limit=args.limit, source="memory_search")
                        if knowledge.session.context(args.run_id).get("evaluation_split") in {"practice",
                                                                                               "competition"}:
                            from metis.core.reference_kb import METHOD_NOTES

                            output["method_notes"] = list(METHOD_NOTES)  # the stuck-time re-search
                else:
                    output = {"cards": knowledge.search(args.query, category=args.category, limit=args.limit)}
                    if args.reference:
                        from metis.core.reference_kb import cached_library

                        output["reference"] = cached_library().rank(
                            text=args.query, categories=[args.category] if args.category else None,
                            contest=args.contest, limit=args.limit)
            elif args.memory_command == "brief":
                output = knowledge.brief_for_run(args.run_id, contest=args.contest, limit=args.limit)
                if args.text:
                    print(output["text"])
                    return 0
            elif args.memory_command == "ref-used":
                output = knowledge.record_reference_use(args.run_id, args.card_key, args.verdict, args.note)
            elif args.memory_command == "reference":
                from metis.core.reference_kb import cached_library, evaluate, library_dirs, stats

                if args.action == "cases":
                    from metis.core.reference_eval import evaluate_bundled

                    print(json.dumps(evaluate_bundled(args.cases_file, args.library_dir), ensure_ascii=False))
                    return 0
                if args.action == "exclude":
                    if not args.run_id:
                        raise ValueError("exclude needs --run RUN_ID and at least one --source FILE")
                    output = knowledge.exclude_reference_sources(args.run_id, args.source)
                else:
                    library = cached_library()
                    output = ({"dirs": [str(item) for item in library_dirs()], **stats(library)}
                              if args.action == "stats" else evaluate(library))
            elif args.memory_command == "used":
                output = knowledge.record_use(args.run_id, args.card_id, args.verdict, args.note)
            elif args.memory_command == "usage":
                output = {"run_id": args.run_id, **knowledge.usage(args.run_id)}
            elif args.memory_command == "learn":
                raw = sys.stdin.buffer.read(16_385)
                if len(raw) > 16_384:
                    raise ValueError("technique card exceeds limit")
                output = knowledge.remember(TechniqueCard.model_validate_json(raw))
            elif args.memory_command == "note":
                output = knowledge.annotate(args.card_id, args.text)
            elif args.memory_command == "hypotheses":
                output = {"hypotheses": knowledge.hypotheses(args.run_id)}
            else:
                output = knowledge.reason(args.run_id, summary=args.summary, evidence=args.evidence,
                                           next_step=args.next_step, status=args.status)
            print(json.dumps(output))
            return 0
        except (OSError, ValueError, TypeError, sqlite3.Error) as exc:
            # pydantic ValidationError messages echo input values, so only plain ValueErrors are surfaced
            detail = _explain_missing_session((str(exc).splitlines() or [""])[0][:300]) if type(exc) is ValueError else ""
            parser.exit(2, "Knowledge command rejected: " + (detail + "; " if detail else "")
                        + "use abstract, evidence-backed methods without flags or credentials\n")
    if args.command == "plan":
        try:
            mode = None if args.mode == "auto" else args.mode
            wave = AgentLedger(args.database).create_wave(args.run_id, mode=mode, reason=args.reason)
            if wave.get("execution_mode") == "sequential" and not wave.get("assignments"):
                wave["next"] = ("sequential: HUGIN covers the roles itself; to delegate, re-run with "
                                "--mode delegated --reason '<unresolved, different hypothesis>'")
            print(json.dumps(wave))
            return 0
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error) as exc:
            plan_reason = _explain_missing_session((str(exc).splitlines() or [type(exc).__name__])[0][:300])
            parser.exit(2, "Agent plan rejected: " + plan_reason + "\n")
    if args.command == "benchmark" and args.benchmark_command == "intake":
        from metis.benchmark_nyu import intake_task, load_manifests
        try:
            manifests = load_manifests(args.manifests)
            session = CodexSession(args.database)
            runs = [intake_task(session, args.root, manifests[identifier], oracle_store=args.oracle_store,
                                split=args.split, allow_service=args.allow_service, database=args.database)
                    for identifier in args.ids]
        except (OSError, ValueError, TypeError, KeyError) as exc:
            parser.exit(2, f"Benchmark intake rejected: {str(exc)[:300]}\n")
        print(json.dumps({"runs": runs}))
        return 0
    if args.command == "benchmark" and args.benchmark_command == "blitz":
        from metis.evaluation.blitz import load_oracle, run_blitz
        from metis.evaluation.blitz import verify as verify_blitz
        try:
            blitz_oracle = load_oracle(args.oracle) if args.oracle else None
            private = run_blitz(args.suite, args.run_dir, model=args.model, seconds=args.seconds,
                                max_turns=args.max_turns, use_scan=not args.no_scan,
                                use_solver=not args.scan_only, only=args.only, deny_extra=args.deny_read,
                                protected=[*([args.oracle] if args.oracle else []), Path.cwd(), *args.protect,
                                           *args.deny_read],
                                tools=args.tools, effort=args.effort, replicas=args.replicas,
                                web_allow=args.web_allow,
                                check_oracle=blitz_oracle if args.scoreboard else None, resume=args.resume,
                                stage2_seconds=args.stage2_seconds, stage2_fresh=args.stage2_fresh,
                                stage2_resume=args.stage2_resume, triage=args.triage, library=None if args.no_library else args.library,
                                library_k=args.library_k, harvest=not args.no_harvest,
                                backend=args.backend, stage2_task_budget=args.stage2_task_budget,
                                embed_model=args.embed_model or None, card_model=args.card_model or None)
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            parser.exit(2, f"Benchmark blitz rejected: {str(exc)[:300]}\n")
        if blitz_oracle is None:
            latest: dict[str, list[str]] = {}
            for attempt in private["attempts"]:
                solver = [c for _, c in attempt["candidates"] if not c.startswith("scan:")]
                if solver:
                    latest.setdefault(attempt["task"].split("~", 1)[0], []).append(solver[-1])
            (args.run_dir / "candidates.json").write_text(json.dumps(latest, ensure_ascii=False, indent=1))
            (args.run_dir / "candidates.json").chmod(0o600)
            print(json.dumps({"run_dir": str(args.run_dir), "tasks_with_candidates": len(latest),
                              "tasks": private["timeline"]["tasks"]}))
            return 0
        blitz_report = verify_blitz(private, blitz_oracle, window=args.window)
        (args.run_dir / "report.json").write_text(json.dumps(blitz_report, ensure_ascii=False, indent=1))
        print(json.dumps({"config": blitz_report["config"], "summary": blitz_report["summary"]}, ensure_ascii=False))
        return 0
    if args.command == "benchmark" and args.benchmark_command == "batch":
        from metis.benchmark_batch import BatchRunner
        try:
            batches = BatchRunner(args.database)
            if args.batch_command == "create":
                ids = list(args.ids)
                if args.ids_file is not None:
                    ids += [line.strip() for line in args.ids_file.read_text(encoding="utf-8").splitlines()
                            if line.strip() and not line.startswith("#")]
                output = batches.create(
                    args.root, args.manifests, ids, split=args.split, max_actions=args.max_actions,
                    wall_seconds=args.wall_seconds, lease_seconds=args.lease_seconds,
                    max_attempts=args.max_attempts, concurrency=args.concurrency, allow_service=args.allow_service,
                    include_answer_in_artifact=args.include_answer_in_artifact, engine=args.engine,
                    oracle_store=args.oracle_store)
            elif args.batch_command == "next":
                output = batches.next(args.batch_id, slots=args.slots)
            elif args.batch_command == "finish":
                output = batches.finish(args.batch_id, args.challenge_id, args.run_id, args.outcome, args.reason)
            elif args.batch_command == "cancel":
                output = batches.cancel(args.batch_id)
            elif args.batch_command == "status":
                output = batches.status(args.batch_id)
            elif args.batch_command == "evidence":
                output = batches.evidence(args.batch_id, oracle_store=args.oracle_store)
            else:
                output = batches.report(args.batch_id)
        except (OSError, ValueError, TypeError, KeyError, RuntimeError, TimeoutError, sqlite3.Error) as exc:
            parser.exit(2, f"Benchmark batch rejected: {str(exc)[:300]}\n")
        print(json.dumps(output))
        return 0
    if args.command == "benchmark" and args.benchmark_command in {"serve", "stop"}:
        from metis.benchmark_nyu import load_manifests
        from metis.benchmark_service import ServiceRunner
        try:
            services = ServiceRunner(args.database, engine=args.engine)
            if args.benchmark_command == "serve":
                output = services.serve(args.root, load_manifests(args.manifests)[args.id], args.run)
            else:
                output = services.stop(args.run_id)
        except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
            parser.exit(2, f"Benchmark {args.benchmark_command} rejected: {str(exc)[:300]}\n")
        print(json.dumps(output))
        return 0
    if args.command == "benchmark":
        from metis.benchmark_nyu import import_dataset
        try:
            report = import_dataset(args.root, args.commit, oracle_store=args.oracle_store,
                                    write_oracles=not args.dry_run)
        except (OSError, ValueError, TypeError) as exc:
            parser.exit(2, f"Benchmark import rejected: {str(exc)[:300]}\n")
        if args.out is not None:
            args.out.write_text("".join(item.model_dump_json() + "\n" for item in report.imported), encoding="utf-8")
        print(json.dumps({**report.summary(), "out": str(args.out) if args.out else None,
                          "oracles_written": not args.dry_run and bool(report.imported)}))
        return 0
    if args.command == "contest":
        try:
            contest_state = ContestBoard(args.database)
            payload: Any = None
            if args.contest_command in {"create", "add", "update", "configure"}:
                raw = sys.stdin.buffer.read(262_145)
                if len(raw) > 262_144:
                    raise ValueError("contest input exceeds limit")
                payload = json.loads(raw)
            if args.contest_command == "create":
                if not isinstance(payload, dict):
                    raise ValueError("contest configuration must be an object")
                output = contest_state.create(payload)
            elif args.contest_command == "add":
                items = payload.get("challenges") if isinstance(payload, dict) else payload
                if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
                    raise ValueError("challenge input must be an array of objects")
                output = contest_state.add(args.contest_id, items)
            elif args.contest_command == "update":
                if not isinstance(payload, dict):
                    raise ValueError("challenge update must be an object")
                output = contest_state.update(args.contest_id, args.challenge_id, payload)
            elif args.contest_command == "list":
                output = {"contests": contest_state.contests()}
            elif args.contest_command == "results":
                from metis.evaluation.personal_results import export
                output = export(args.database, prerequisites=not args.no_prerequisites)
            elif args.contest_command == "audit-unlisted":
                from metis.evaluation.personal_results import unlisted_audit
                groups = unlisted_audit(args.database)
                relabelled = []
                if args.relabel:
                    session = CodexSession(args.database)
                    for run_id in groups["solved_with_writeup"] + groups["solved_on_board"]:
                        if session.set_split(run_id, "practice")["changed"]:
                            relabelled.append(run_id)
                output = {"counts": {key: len(value) for key, value in groups.items()},
                          "relabelled_practice": len(relabelled), "groups": groups}
            elif args.contest_command == "new":
                output = contest_state.new(args.url, args.name, max_parallel=args.max_parallel, ends=args.ends)
            elif args.contest_command == "configure":
                if not isinstance(payload, dict):
                    raise ValueError("configuration must be an object")
                output = contest_state.configure(args.contest_id, payload)
            elif args.contest_command == "info":
                output = contest_info_report(args.database, args.contest_id)
                from metis.core.contest_findings import probe_writable, read_share_settings

                output["share_writable"] = probe_writable(read_share_settings(args.database, args.contest_id))
            elif args.contest_command == "refresh":
                output = refresh_contest(args.database, args.contest_id, listing_file=args.file,
                                         token_env=args.token_env, cookie_env=args.cookie_env)
            elif args.contest_command == "claim":
                output = contest_state.claim(args.contest_id, args.worker, lease_seconds=args.lease)
            elif args.contest_command == "heartbeat":
                output = contest_state.heartbeat(args.contest_id, args.challenge_id, args.worker,
                                                 lease_seconds=args.lease)
            elif args.contest_command == "release":
                output = contest_state.release(args.contest_id, args.challenge_id, args.worker,
                                               state=args.state, note=args.note)
            elif args.contest_command == "sync":
                output = contest_state.sync(args.contest_id, args.origin)
            elif args.contest_command == "dispatch":
                output = contest_state.dispatch(args.contest_id)
            else:
                output = contest_state.board(args.contest_id)
                # HUGIN looks at the board after every wave: retry the findings export here (not in
                # board(), which the dashboard and swarm call every few seconds).
                from metis.core.contest_findings import ContestFindings

                output.update(ContestFindings(args.database).sync(args.contest_id, export=True, imports=False))
            print(json.dumps(output))
            return 0
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error) as exc:
            contest_reason = _explain_missing_session((str(exc).splitlines() or [type(exc).__name__])[0][:400])
            parser.exit(2, "Contest command rejected: " + contest_reason + "\n")
    if args.command == "finding":
        try:
            output = _finding_command(args)
            print(json.dumps(output, ensure_ascii=False))
            return 0
        except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError, sqlite3.Error) as exc:
            finding_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:400]
            parser.exit(2, "Finding command rejected: " + finding_reason + "\n")
    if args.command == "agent":
        try:
            ledger = AgentLedger(args.database)
            if args.agent_command == "report":
                raw = sys.stdin.buffer.read(16_385)
                if len(raw) > 16_384:
                    raise ValueError("agent report exceeds limit")
                payload = json.loads(raw)
                if not isinstance(payload, dict):
                    raise ValueError("agent report must be an object")
                output = ledger.record_report(args.run_id, args.wave_id,
                                              args.assignment_id, payload)
            elif args.agent_command == "synthesize":
                output = ledger.synthesize(args.run_id, args.wave_id)
            else:
                output = agent_scheduler_command(args)
            print(json.dumps(output))
            return 0
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error) as exc:
            agent_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
            parser.exit(2, "Agent command rejected: " + agent_reason + "\n")
    if args.command == "web":
        try:
            if args.web_command == "credential-retention" and not args.apply:
                output = WebWorkflow.preview_credential_retention(
                    args.database, older_than_days=args.older_than_days,
                )
                print(json.dumps(output))
                return 0
            workflow = WebWorkflow(args.database)
            if args.web_command == "catalog":
                output = workflow.catalog(args.url, token_env=args.token_env,
                                          cookie_env=args.cookie_env, adapter=args.adapter)
            elif args.web_command == "open":
                output = workflow.open(args.url, adapter=args.adapter, challenge_id=args.challenge_id,
                                       allowed_origins=args.allow_origin, token_env=args.token_env,
                                       cookie_env=args.cookie_env, download=not args.no_download,
                                       render=args.render, exclude_reference=args.exclude_reference,
                                       categories=args.category or None)
            elif args.web_command == "auth":
                if workflow._environment_auth_only():
                    raise ValueError("stored web authentication is disabled; use --token-env or --cookie-env")
                private_value = getpass.getpass("Existing CTF " + args.kind + " (stored only in private local state): ")
                if args.kind == "rctf-team-token":
                    output = workflow.rctf_login(args.url, private_value)
                else:
                    output = workflow.auth(args.url, kind=args.kind, value=private_value, scheme=args.scheme)
            elif args.web_command == "forget":
                output = workflow.forget_auth(args.url)
            elif args.web_command == "forget-all":
                output = workflow.forget_all_auth(apply=args.apply, include_run_cookies=args.include_run_cookies)
            elif args.web_command == "credential-retention":
                output = workflow.credential_retention(
                    older_than_days=args.older_than_days, apply=args.apply,
                )
            elif args.web_command == "context":
                output = workflow.context(args.run_id)
            elif args.web_command == "browser-plan":
                output = workflow.browser_plan(args.run_id)
            elif args.web_command == "prepare-browser":
                output = workflow.prepare_browser(args.run_id, read_candidate(args.candidate_file))
            elif args.web_command == "attest":
                output = workflow.attest(args.run_id, read_candidate(args.candidate_file), verdict=args.verdict,
                                         evidence=args.evidence)
            elif args.web_command == "grant":
                output = workflow.grant_origin(args.run_id, args.url, address=args.resolve)
            elif args.web_command == "request":
                if args.batch is not None:
                    loaded = json.loads(args.batch.read_bytes()[:8_388_609])
                    entries = loaded.get("requests") if isinstance(loaded, dict) else loaded
                    if not isinstance(entries, list):
                        raise ValueError("batch must be a list of request objects")
                    requests = [WebRequest.model_validate(entry) for entry in entries]
                else:
                    if not args.url:
                        raise ValueError("URL or --batch required")
                    headers = {}
                    for line in args.header:
                        name, separator, value = line.partition(":")
                        if not separator:
                            raise ValueError("header must be 'Name: value'")
                        headers[name.strip()] = value.strip()
                    form_fields: dict[str, str] | None = None
                    if args.form is not None:
                        form_fields = {}
                        for field in args.form:
                            key, separator, value = field.partition("=")
                            if not separator:
                                raise ValueError("form field must be key=value")
                            form_fields[key] = value
                    requests = [WebRequest.model_validate({
                        "url": args.url, "method": args.method.upper(), "headers": headers, "data": args.data,
                        "data_hex": args.data_hex, "form": form_fields,
                        "json": json.loads(args.json_body) if args.json_body is not None else None,
                        "follow": args.follow, "extract": args.extract, "preview": args.preview})]
                output = workflow.request(args.run_id, requests)
            elif args.web_command == "configure-form":
                output = workflow.configure_form(args.run_id, form_index=args.form_index,
                                                 flag_field=args.flag_field, selector=args.selector,
                                                 correct_text=args.correct_text, incorrect_text=args.incorrect_text)
            else:
                output = workflow.submit(args.run_id, read_candidate(args.candidate_file))
            print(json.dumps(output))
            return 0
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error,
                http.client.HTTPException) as exc:
            # Never echo submitted candidates or credentials; METIS validation messages are safe.
            web_reason = ""
            if args.web_command in {"grant", "request", "open", "catalog", "attest", "browser-plan",
                                    "prepare-browser"}:
                web_reason = ": " + (str(exc).splitlines() or [type(exc).__name__])[0][:300]
            parser.exit(2, "CTF web command rejected" + web_reason
                        + " (check target scope, credentials, form configuration and limits)\n")
    if args.command == "workflow":
        try:
            if args.workflow_command == "replay":
                oracle_sha256 = None
                if args.oracle_sha256_file is not None:
                    raw = args.oracle_sha256_file.read_bytes()
                    if len(raw) > 128:
                        raise ValueError("oracle commitment file exceeds limit")
                    oracle_sha256 = raw.decode("ascii").strip()
                output = replay_workflow_in_sandbox(
                    args.database, args.run_id, target=args.target,
                    workflow_artifact=args.workflow_artifact,
                    timeout=args.timeout, oracle_sha256=oracle_sha256)
                print(json.dumps(output))
                return 0 if (output["ok"] and
                             (oracle_sha256 is None or output.get("oracle_match") is True)) else 2
            approvals = WorkflowCapabilityApprovals(args.database)
            if args.workflow_command == "status":
                print(json.dumps(approvals.status(args.run_id)))
                return 0
            details = capability_review_details(args.capability)
            print("Reviewed capability descriptor: " + json.dumps(details, sort_keys=True))
            version = details["descriptor"]["version"]
            digest = details["capability_sha256"]
            expected = (f"{args.review_decision.upper()} {args.capability} v{version} "
                        f"sha256:{digest} {args.run_id}")
            if input(f"Type exactly '{expected}' to continue: ") != expected:
                raise ValueError("workflow capability review was not confirmed")
            output = approvals.record(
                args.run_id, args.capability, decision=args.review_decision,
                reviewer=getpass.getuser(), expected_digest=digest)
            print(json.dumps(output))
            return 0
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error, EOFError) as exc:
            if args.workflow_command == "replay":
                parser.exit(2, "Workflow replay rejected\n")
            workflow_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
            parser.exit(2, "Workflow capability review rejected: " + workflow_reason + "\n")
    if args.command == "remote":
        try:
            remote_workflow = RemoteWorkflow(args.database)
            if hasattr(args, "index"):
                args.index = remote_workflow.resolve(args.run_id, args.index,
                                                     udp=args.remote_command in {"udp", "coap", "snmp"})
            if args.remote_command == "suggest":
                output = remote_workflow.suggest(args.run_id)
            elif args.remote_command == "grant":
                output = remote_workflow.grant(args.run_id, args.host, args.port, tls=args.tls,
                                               replace=args.replace, tls_insecure=args.tls_insecure,
                                               sni=args.sni, address=args.resolve, udp=args.udp)
            elif args.remote_command == "list":
                output = remote_workflow.endpoints(args.run_id)
            elif args.remote_command == "revoke":
                output = remote_workflow.revoke(args.run_id, args.endpoint)
            elif args.remote_command == "connect":
                # stdout carries the raw stream; the summary goes to stderr.
                summary = remote_workflow.connect_stdio(args.run_id, args.index, timeout=args.timeout,
                                                     idle_timeout=args.idle_timeout)
                print(json.dumps(summary), file=sys.stderr)
                return 0
            elif args.remote_command == "ssh":
                password = None
                if args.password_stdin:
                    password = sys.stdin.readline().rstrip("\r\n")
                elif args.password_env:
                    password = os.environ.get(args.password_env)
                    if password is None:
                        raise ValueError("password environment variable is not set")
                remote_input = args.stdin_file.read_bytes()[:1_048_577] if args.stdin_file else b""
                output = remote_workflow.ssh(args.run_id, args.index, username=args.user, password=password,
                                             key_path=args.key, command=args.ssh_command, stdin=remote_input,
                                             downloads=args.get, pty=args.pty, timeout=args.timeout)
            elif args.remote_command == "exchange":
                raw = (args.script.read_bytes()[:1_048_577] if args.script is not None
                       else sys.stdin.buffer.read(1_048_577))
                if len(raw) > 1_048_576:
                    raise ValueError("exchange script exceeds limit")
                output = remote_workflow.exchange(args.run_id, args.index, Exchange.model_validate_json(raw))
            elif args.remote_command == "udp":
                if args.hex:
                    datagrams = [bytes.fromhex(item) for item in args.hex]
                elif args.text:
                    datagrams = [item.encode() for item in args.text]
                else:
                    datagrams = []
                    for path in args.file:
                        with path.open("rb") as stream:  # read at most one oversized datagram
                            datagrams.append(stream.read(65_508))
                output = remote_workflow.udp(args.run_id, args.index, datagrams, replies=args.replies,
                                             timeout=args.timeout)
            elif args.remote_command == "coap":
                if args.payload is not None and args.payload_hex is not None:
                    raise ValueError("use --payload or --payload-hex, not both")
                body = (bytes.fromhex(args.payload_hex) if args.payload_hex is not None
                        else (args.payload or "").encode())
                output = remote_workflow.coap(args.run_id, args.index, method=args.method, path=args.path,
                                              query=args.query, payload=body, confirmable=not args.non,
                                              content_format=args.content_format, block_size=args.block_size,
                                              timeout=args.timeout, uri_host=args.uri_host)
            elif args.remote_command == "snmp":
                output = remote_workflow.snmp(args.run_id, args.index, oids=args.oids, community=args.community,
                                              version=args.version, walk=args.walk, max_rows=args.max_rows,
                                              timeout=args.timeout)
            else:
                solver = list(args.solver)
                timeout = args.timeout
                # `pipe RUN latest --timeout 30 -- cmd`: options after the index land in the remainder.
                while solver[:1] == ["--timeout"] and len(solver) >= 2:
                    timeout = float(solver[1])
                    solver = solver[2:]
                solver = solver[1:] if solver[:1] == ["--"] else solver
                output = remote_workflow.pipe(args.run_id, args.index, solver, timeout=timeout)
            print(json.dumps(output))
            return 0 if output.get("ok", True) else 1
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error) as exc:
            remote_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
            parser.exit(2, "Remote command rejected: " + remote_reason + "\n")
    if args.command == "sandbox":
        try:
            if args.sandbox_command == "status":
                output = sandbox_status(args.database)
            elif args.sandbox_command == "build":
                output = build_image(args.database, engine=args.engine,
                                     platform=None if args.platform == "native" else args.platform,
                                     ca_cert=args.ca_cert)
            elif args.sandbox_command == "configure":
                output = configure(args.database, engine=args.engine, image=args.image,
                                   platform=args.platform)
            else:
                if args.stdin_file is not None and args.stdin_hex is not None:
                    raise ValueError("choose one stdin source")
                stdin = (args.stdin_file.read_bytes()[:1_048_577] if args.stdin_file is not None
                         else bytes.fromhex(args.stdin_hex) if args.stdin_hex is not None else b"")
                script = args.script.read_text()[:262_145] if args.script is not None else None
                output = Sandbox(args.database).execute(args.run_id, SandboxRequest(
                    target=args.target, mode=args.mode, args=args.arg, extra=args.extra, stdin=stdin,
                    gdb=args.gdb, script=script, interpreter=args.interpreter, timeout=args.timeout,
                    emulate=args.emulate))
            print(json.dumps(output))
            return 0 if output.get("ok", True) else 1
        except subprocess.CalledProcessError as exc:
            parser.exit(2, f"Sandbox command failed: the container engine exited with status {exc.returncode};"
                           " see its output above\n")
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, sqlite3.Error,
                subprocess.SubprocessError) as exc:
            # Messages come from METIS validation or the local engine, not from challenge data.
            sandbox_reason = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
            parser.exit(2, "Sandbox command rejected: " + sandbox_reason + "\n")
    if args.command == "doctor":
        from metis.core.answer_vault import vault_status
        from metis.core.ghidra_status import ghidra_status
        packages: dict[str, str | None] = {}
        for package in ("pydantic", "Pillow", "pyelftools", "capstone", "cryptography", "paramiko"):
            try:
                packages[package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                packages[package] = None
        ready = all(packages.values())
        print(json.dumps({"ready": ready, "mode": "codex-native", "api_required": False,
                          "docker_required": False, "packages": packages,
                          "inline_tools": sorted(DATA_TOOLS), "artifact_tools": sorted(ARTIFACT_TOOLS),
                          "optional_system_tools": {name: bool(shutil.which(name)) for name in
                              ("file", "strings", "readelf", "objdump", "gdb", "tshark", "exiftool", "pdftotext")},
                          "host_network_tools": {
                              **{name: bool(shutil.which(name)) for name in
                                 ("nmap", "ffuf", "sqlmap", "coap-client", "mosquitto_sub", "mosquitto_pub",
                                  "hashcat", "tshark", "tcpdump", "snmpwalk", "dig", "curl")},
                              "jwt_tool": Path(".venv/bin/jwt_tool").exists()},
                          "binary_execution": "isolated container only (metis sandbox); never on the host",
                          "sandbox": sandbox_status(Path(".metis-state/metis.sqlite")),
                          "answer_vault": vault_status(),
                          "ghidra": ghidra_status(Path(".metis-state/ghidra.json")),
                          "remote_services": "metis remote grant/exchange/pipe/connect/ssh for authorized endpoints; "
                                             "udp/coap/snmp for UDP grants (excluded commands)",
                          "network_route": describe_environment(),
                          "web_adapters": ["html", "ctfd", "rctf", "ksnctf"],
                          "javascript_rendering": browser_available(),
                          "native_network": "offline; explicit target scope required for other Codex tools"}))
        return 0 if ready else 1
    if args.command == "codex":
        try:
            session = CodexSession(args.database)
            if args.codex_command == "demo":
                output = {"sessions": session.demo()}
            elif args.codex_command == "practice":
                output = {"sessions": practice(session), "benchmark": False}
            elif args.codex_command == "board":
                output = {"sessions": session.board(args.limit)}
            elif args.codex_command == "tools":
                output = {"inline_tools": sorted(DATA_TOOLS), "artifact_tools": sorted(ARTIFACT_TOOLS),
                          "artifact_parser_limit_bytes": MAX_ARTIFACT, "artifact_file_limit_bytes": MAX_FILE,
                          "intake_total_limit_bytes": 512 * 1024 * 1024, "inline_limit_bytes": 65_536,
                          **tool_catalog()}
            elif args.codex_command == "plan":
                output = AgentLedger(args.database).create_wave(
                    args.run_id, mode=None if args.mode == "auto" else args.mode, reason=args.reason)
            elif args.codex_command == "intake":
                output = session.intake(title=args.title, description=args.description,
                                        paths=args.artifact, categories=args.category,
                                        commitment=args.expected_sha256,
                                        max_actions=args.max_actions, wall_seconds=args.wall_seconds,
                                        evaluation_split=args.evaluation_split)
                output["user_prerequisites"] = session.user_prerequisites(output["run_id"])
                knowledge = KnowledgeBase(args.database)
                if args.exclude_reference:
                    output["excluded_reference_sources"] = knowledge.exclude_reference_sources(
                        output["run_id"], args.exclude_reference)["excluded_sources"]
                try:
                    brief = knowledge.brief_for_run(output["run_id"], source="intake")
                    output["prior_knowledge"] = brief["verified"]
                    output["reference_knowledge"] = brief["reference"]
                    if brief["cve_leads"]:
                        output["cve_leads"] = brief["cve_leads"]
                except (OSError, ValueError, sqlite3.Error):
                    pass  # knowledge is advisory; intake must still succeed
            elif args.codex_command == "start":
                manifest = ChallengeManifest.model_validate_json(read_artifact(
                    args.manifest.parent, args.manifest.name,
                ))
                output = session.start(manifest, commitment=args.expected_sha256,
                                       max_actions=args.max_actions, wall_seconds=args.wall_seconds,
                                       artifact_root=args.artifact_root,
                                       evaluation_split=args.evaluation_split)
            elif args.codex_command in {"artifact", "derive"}:
                if len(args.options.encode()) > 65_536:
                    raise ValueError("options exceed limit")
                options = json.loads(args.options)
                if not isinstance(options, dict):
                    raise ValueError("options must be an object")
                operation = session.artifact if args.codex_command == "artifact" else session.derive
                output = operation(args.run_id, args.name, args.analysis, options)
            elif args.codex_command == "export":
                output = session.export(args.run_id, args.name, args.to)
            elif args.codex_command == "context":
                output = session.context(args.run_id)
                output["memory_recall"] = KnowledgeBase(args.database).recall_status(args.run_id)
                from metis.core.ctf_web import missing_files
                if missing := missing_files(args.database, args.run_id):
                    output["missing_files"] = missing
            elif args.codex_command == "split":
                output = session.set_split(args.run_id, args.split)
            elif args.codex_command == "prerequisites":
                output = {"run_id": args.run_id, "user_prerequisites": session.user_prerequisites(args.run_id)}
            elif args.codex_command == "add-file":
                output = session.add_file(args.run_id, args.path)
            elif args.codex_command == "purge-derived":
                output = session.purge_derived(args.run_id, apply=args.apply)
            elif args.codex_command == "purge-added":
                output = session.purge_added(args.run_id, apply=args.apply)
            elif args.codex_command == "retention-derived":
                retention_result = retain_derived(args.database,
                                                  older_than_days=args.older_than_days,
                                                  apply=args.apply)
                print(json.dumps(retention_result))
                return (2 if args.apply and any(row["status"] in {"blocked", "overflow", "capacity_exceeded", "capacity_unavailable"}
                                                 for row in retention_result["results"]) else 0)
            elif args.codex_command == "extend":
                output = session.extend(args.run_id, actions=args.actions, seconds=args.seconds)
            elif args.codex_command == "cancel":
                output = session.cancel(args.run_id)
            elif args.codex_command == "recover":
                output = session.recover(args.run_id)
            else:
                data = (args.data if args.codex_command == "act" and args.data is not None
                        else sys.stdin.buffer.read(65_537).decode())
                if len(data.encode()) > 65_536:
                    raise ValueError("input exceeds limit")
                if args.codex_command == "act":
                    output = session.act(args.run_id, ToolRequest(tool=args.tool, data=data))
                else:
                    # Same single trailing LF/CRLF removal as `web submit` (read_candidate).
                    output = session.submit(args.run_id, strip_one_newline(data))
            print(json.dumps(output))
            return 0
        except RuntimeError as error:
            # Only METIS's own fixed recovery message is surfaced; anything else stays generic.
            if "sandbox worker teardown is unknown" not in str(error):
                parser.exit(2, "Codex session command rejected; check scope, state and input limits\n")
            parser.exit(2, "Codex session command rejected: recovery blocked: sandbox worker teardown is "
                           "unknown; the container engine was unreachable — inside Claude Code's Bash sandbox, "
                           "re-run it outside the sandbox (check `metis sandbox status` engine_available)\n")
        except ValueError as error:
            # `export` only raises METIS's own fixed messages about the destination and scope;
            # show them so agents can fix the call instead of working around it.
            if args.codex_command == "export":
                parser.exit(2, "Codex session command rejected: " + (str(error).splitlines() or [""])[0][:300] + "\n")
            parser.exit(2, "Codex session command rejected; check scope, state and input limits\n")
        except (OSError, sqlite3.Error):
            parser.exit(2, "Codex session command rejected; check scope, state and input limits\n")
    if args.command == "generate-fixtures":
        try:
            if args.oracle.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
                raise ValueError("oracle must not be in the source checkout")
            paths = generate_fixtures(args.directory, args.oracle)
        except (OSError, ValueError):
            parser.exit(2, "fixture generation failed; use a new external private oracle path\n")
        print(json.dumps({"manifests": [str(path) for path in paths]}))
        return 0
    if args.command in {"validate", "prepare", "run"}:
        try:
            manifest = ChallengeManifest.model_validate_json(read_artifact(
                args.manifest.parent, args.manifest.name,
            ))
        except (OSError, ValueError):
            # ValidationError includes rejected input: never echo untrusted secrets.
            parser.exit(2, "manifest rejected: unreadable or invalid manifest\n")
        if args.command == "run":
            try:
                budget = RunBudget(
                    max_actions=args.max_actions, wall_time_seconds=args.wall_time_seconds,
                    per_tool_seconds=args.per_tool_seconds, max_model_tokens=args.max_model_tokens,
                    max_cost_usd=args.max_cost_usd,
                )
                provider: ModelProvider = FixtureProvider()
                if args.provider == "openai":
                    if args.max_call_cost_usd is None:
                        raise ValueError("explicit model call cost reservation required")
                    provider = OpenAIProvider(args.model or "gpt-4.1-mini",
                                              max_call_cost_usd=args.max_call_cost_usd)
                elif args.provider == "codex":
                    from metis.core.codex_provider import CodexProvider
                    provider = CodexProvider(args.model, cyber_program=args.cyber_access_program)
                oracle = FixtureOracle(args.oracle, solver_roots=(
                    args.manifest.resolve().parent, Path(__file__).resolve().parents[2],
                ))
                store = RunStore(args.database)
                runner = Runner(
                    store, provider, FixtureRuntime(args.image, timeout_seconds=min(
                        args.per_tool_seconds, 60,
                    )), oracle, budget,
                    cancelled=lambda: args.stop_file is not None and args.stop_file.exists(),
                )
                run_id = runner.run(manifest)
                status = store.read(run_id)[-1].status
            except (OSError, ValueError, RuntimeError, sqlite3.Error):
                parser.exit(2, "run setup or evidence storage failed\n")
            print(json.dumps({"run_id": run_id, "status": status.value}))
            return 0 if status == RunStatus.SOLVED else 1
        if args.command == "prepare":
            run_id = uuid4().hex
            try:
                store = RunStore(args.database)
                store.append(RunEvent(run_id=run_id, sequence=0, status=RunStatus.NEW))
                store.append(RunEvent(run_id=run_id, sequence=1, status=RunStatus.VALIDATED))
            except (OSError, sqlite3.Error, ValueError):
                parser.exit(2, "run preparation failed\n")
            print(json.dumps({"run_id": run_id, "status": "validated"}))
            return 0
        print(json.dumps({"valid": True, "challenge_id": manifest.challenge_id}))
        return 0
    if args.command == "inspect":
        try:
            history = RunStore(args.database, read_only=True).export_jsonl(args.run_id)
        except (OSError, sqlite3.Error, ValueError):
            parser.exit(2, "run history unavailable or corrupt\n")
        if not history:
            parser.exit(2, "run not found\n")
        print(history, end="")
        return 0
    if args.command == "audit":
        try:
            audit_result = RunStore(args.database, read_only=True).audit_summary(args.run_id)
        except (OSError, sqlite3.Error, ValueError):
            parser.exit(2, "run audit unavailable or corrupt\n")
        if audit_result is None:
            parser.exit(2, "run not found\n")
        print(json.dumps(audit_result, sort_keys=True))
        return 0
    if args.command == "operator":
        token = os.environ.get("METIS_OPERATOR_TOKEN", "")
        try:
            if args.database.is_symlink() or not args.database.is_file():
                raise ValueError("operator database unavailable")
            from metis.core.agent_host import BridgeHost
            from metis.core.agent_scheduler import AgentScheduler

            scheduler = AgentScheduler(args.database, BridgeHost())
            server = create_server(args.database, port=args.port, token=token,
                                   cancel_run=lambda run_id: CodexSession(args.database).cancel(run_id),
                                   dispatch_control=scheduler.set_dispatch_paused,
                                   dispatch_status=scheduler.dispatch_control,
                                   credential_retention_preview=lambda older_than_days:
                                   WebWorkflow.preview_credential_retention(
                                       args.database, older_than_days=older_than_days,
                                   ))
        except (OSError, ValueError, sqlite3.Error):
            parser.exit(2, "operator view unavailable; check database and METIS_OPERATOR_TOKEN\n")
        print(f"METIS operator view: http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
