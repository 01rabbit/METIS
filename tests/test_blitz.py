from __future__ import annotations

import base64
import io
import json
import shutil
import socket
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from metis.core.codex_isolation import seatbelt_profile as codex_profile
from metis.evaluation.blitz import (
    ChallengeProxy,
    digest,
    load_oracle,
    load_suite,
    quick_scan,
    seatbelt_profile,
    verify,
)

FLAG = "FLAG{blitz_test_value}"


def _suite(tmp_path: Path) -> Path:
    suite = tmp_path / "suite"
    one = suite / "01-zip" / "files"
    one.mkdir(parents=True)
    (suite / "01-zip" / "statement.md").write_text("解答形式: FLAG{...}\n接続: nc host.example 30001\n")
    inner = io.BytesIO()
    with zipfile.ZipFile(inner, "w") as archive:
        archive.writestr("note.txt", base64.b64encode(FLAG.encode()).decode())
    with zipfile.ZipFile(one / "dist.zip", "w") as archive:
        archive.writestr("nested.zip", inner.getvalue())
        archive.writestr("example.txt", "format is FLAG{...} or FLAG{XXXX}")
    two = suite / "02-web"
    (two / "files").mkdir(parents=True)
    (two / "statement.md").write_text("http://web-01.ctfd.contest/ flag{...}")
    return suite


def test_load_suite_reads_endpoints_and_prefix(tmp_path: Path) -> None:
    tasks = {t.task_id: t for t in load_suite(_suite(tmp_path))}
    assert tasks["01-zip"].ports == (30001,)
    assert tasks["01-zip"].flag_prefixes == ("FLAG",)
    assert tasks["02-web"].hosts == ("web-01.ctfd.contest",)
    assert tasks["02-web"].flag_prefixes == ("flag",)


def test_quick_scan_finds_nested_base64_and_skips_examples(tmp_path: Path) -> None:
    task = next(t for t in load_suite(_suite(tmp_path)) if t.task_id == "01-zip")
    leads = quick_scan(task)
    assert [lead["candidate"] for lead in leads] == [FLAG]
    assert "base64" in leads[0]["views"]


def test_verify_reports_timings_without_candidate_text(tmp_path: Path) -> None:
    oracle_path = tmp_path / "oracle.json"
    oracle_path.write_text(json.dumps({"accepted_sha256": {"a": [digest(FLAG)], "b": [digest("FLAG{other}")]}}))
    private = {"timeline": {"dispatch_seconds": 0.1, "elapsed": 61},
               "attempts": [
                   {"task": "a", "started": 0.0, "first_output": 2.0, "ended": 40.0, "killed": False,
                    "candidates": [(1.0, "scan:" + FLAG), (30.0, "FLAG{wrong}"), (50.0, FLAG)],
                    "num_turns": 5, "cost_usd": 0.1},
                   {"task": "b", "started": 0.0, "first_output": 2.0, "ended": 70.0, "killed": True,
                    "candidates": [(65.0, "FLAG{other}")], "num_turns": 9, "cost_usd": 0.2}]}
    report = verify(private, load_oracle(oracle_path), window=62)
    rows = {row["task"]: row for row in report["rows"]}
    assert rows["a"]["first_answer"] == 30.0 and rows["a"]["first_correct"] == 1.0
    assert rows["a"]["scan_lead_correct"] and rows["a"]["final_correct"]
    assert rows["b"]["first_correct"] == 65.0
    assert report["summary"]["correct_within_window"] == 1
    assert report["summary"]["answered_within_window"] == 1
    assert report["summary"]["correct_any_time"] == 2
    assert FLAG not in json.dumps(report) and "FLAG{other}" not in json.dumps(report)


def test_profile_never_allows_outbound_by_local_address(tmp_path: Path) -> None:
    profile = seatbelt_profile(work=tmp_path / "w", home=tmp_path, deny_extra=[], proxy_port=1234,
                               claude_install=[], local_ports=(40001,))
    assert "(allow network* (local ip" not in profile
    assert "remote tcp" not in profile and "mDNSResponder" not in profile
    assert '(remote ip "localhost:1234")' in profile and '(remote ip "localhost:40001")' in profile
    codex = codex_profile(turn_dir=tmp_path, readable=[], protected=[tmp_path], proxy_port=1234)
    assert "(allow network* (local ip" not in codex


@pytest.mark.skipif(sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").exists(), reason="Seatbelt")
@pytest.mark.parametrize("which", ["blitz", "codex"])
def test_profiles_deny_direct_connection_by_ip(tmp_path: Path, which: str) -> None:
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    if which == "blitz":
        profile = seatbelt_profile(work=tmp_path, home=tmp_path / "home", deny_extra=[],
                                   proxy_port=listener.getsockname()[1], claude_install=[])
    else:
        profile = codex_profile(turn_dir=tmp_path, readable=[], protected=[tmp_path / "home"],
                                proxy_port=listener.getsockname()[1])
    python = shutil.which("python3") or sys.executable
    probe = "import socket; socket.create_connection(('192.0.2.1', 443), timeout=2)"
    done = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, python, "-I", "-c", probe],
                          capture_output=True, text=True, timeout=30, check=False)
    listener.close()
    assert done.returncode != 0
    assert "Operation not permitted" in done.stderr or "PermissionError" in done.stderr


def test_proxy_allows_only_model_connect_and_challenge_hosts() -> None:
    proxy = ChallengeProxy(("api.anthropic.com",), ("web-01.ctfd.contest",))
    try:
        assert proxy.allows("CONNECT", "api.anthropic.com", 443)
        assert not proxy.allows("CONNECT", "api.anthropic.com", 80)
        assert not proxy.allows("GET", "api.anthropic.com", 80)
        assert proxy.allows("GET", "web-01.ctfd.contest", 80)
        assert proxy.allows("CONNECT", "WEB-01.ctfd.contest", 8443)
        assert not proxy.allows("CONNECT", "example.com", 443)
        assert not proxy.allows("GET", "c.contest2627.mod.go.jp", 80)
    finally:
        proxy.__exit__()


def test_stream_answers_reads_only_complete_assistant_lines(tmp_path: Path) -> None:
    from metis.evaluation.blitz import stream_answers

    stream = tmp_path / "s.jsonl"
    first = {"type": "assistant", "message": {"content": [{"type": "text", "text": "x\nANSWER: `FLAG{a}`"}]}}
    tool = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ANSWER: FLAG{fake}"}]}}
    stream.write_text(json.dumps(first) + "\n" + json.dumps(tool) + "\n" + '{"type": "assist')
    found, offset = stream_answers(stream, 0)
    assert found == ["FLAG{a}"]
    with stream.open("a") as handle:
        handle.write('ant", "message": {"content": [{"type": "text", "text": "ANSWER: none"}]}}\n')
    assert stream_answers(stream, offset)[0] == []


def test_casefold_hashes_apply_only_to_listed_tasks(tmp_path: Path) -> None:
    path = tmp_path / "oracle.json"
    path.write_text(json.dumps({"accepted_sha256": {"a": [digest("FLAG{Abc}")], "b": [digest("FLAG{Abc}")]},
                                "accepted_sha256_casefold": {"a": [digest("flag{abc}")]}}))
    from metis.evaluation.blitz import matches

    oracle = load_oracle(path)
    assert matches("FLAG{ABC}", oracle["a"]) and matches("FLAG{Abc}", oracle["b"])
    assert not matches("FLAG{ABC}", oracle["b"])


def test_replicas_count_once_per_task(tmp_path: Path) -> None:
    oracle_path = tmp_path / "oracle.json"
    oracle_path.write_text(json.dumps({"accepted_sha256": {"a": [digest(FLAG)]}}))
    base = {"started": 0.0, "first_output": 1.0, "ended": 30.0, "killed": False, "num_turns": 3, "cost_usd": 0.1}
    private = {"timeline": {}, "attempts": [
        {**base, "task": "a~0", "candidates": [(10.0, "FLAG{wrong}")]},
        {**base, "task": "a~1", "candidates": [(20.0, FLAG)]}]}
    report = verify(private, load_oracle(oracle_path), window=62)
    summary = report["summary"]
    assert summary["tasks"] == 1 and summary["solver_sessions"] == 2
    assert summary["correct_within_window"] == 1
    assert summary["earliest_answer_correct_within_window"] == 0


def test_scoreboard_check_goes_through_proxy_only_for_known_tokens() -> None:
    import urllib.request

    seen: list[tuple[str, str]] = []

    def checker(token: str, flag: str) -> str:
        seen.append((token, flag))
        return "correct" if token == "t1" and flag == FLAG else "incorrect"

    with ChallengeProxy(("api.anthropic.com",), (), checker) as proxy:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler(
            {"http": f"http://127.0.0.1:{proxy.port}"}))
        query = urllib.parse.urlencode({"flag": FLAG})
        assert opener.open(f"http://check.blitz/t1?{query}", timeout=5).read() == b"correct"
        assert opener.open(f"http://check.blitz/t2?{query}", timeout=5).read() == b"incorrect"
    assert seen == [("t1", FLAG), ("t2", FLAG)]


def test_resume_command_keeps_sandbox_and_flags() -> None:
    from metis.evaluation.blitz import RESUME_PROMPT, _resume_command

    command = ["/usr/bin/sandbox-exec", "-f", "p.sb", "claude", "-p", "original", "--model", "opus"]
    resumed = _resume_command(command, "0" * 8 + "-0000-0000-0000-" + "0" * 12)
    assert resumed[:4] == command[:4] and resumed[5] == RESUME_PROMPT
    assert resumed[-2] == "--resume" and command[5] == "original"


def test_stage2_requires_scoreboard(tmp_path: Path) -> None:
    from metis.evaluation.blitz import run_blitz

    with pytest.raises(ValueError, match="scoreboard"):
        run_blitz(_suite(tmp_path), tmp_path / "run", use_solver=False, stage2_seconds=300)
    assert not (tmp_path / "run").exists()


def test_stage2_sessions_count_toward_their_task_and_curve(tmp_path: Path) -> None:
    oracle_path = tmp_path / "oracle.json"
    oracle_path.write_text(json.dumps({"accepted_sha256": {"a": [digest(FLAG)]}}))
    base = {"started": 0.0, "first_output": 1.0, "killed": False, "num_turns": 3, "cost_usd": None}
    private = {"timeline": {"elapsed": 400.0, "stage2_seconds": 900}, "attempts": [
        {**base, "task": "a", "ended": 400.0, "candidates": [(50.0, "FLAG{wrong}")]},
        {**base, "task": "a~s2-0", "started": 60.0, "ended": 250.0, "candidates": [(240.0, FLAG)]}]}
    report = verify(private, load_oracle(oracle_path), window=62)
    summary = report["summary"]
    assert summary["tasks"] == 1 and summary["correct_within_window"] == 0
    assert summary["correct_by_seconds"] == {"30": 0, "62": 0, "120": 0, "180": 0, "300": 1}
    assert summary["sessions_without_cost"] == 2 and report["config"]["stage2_seconds"] == 900


def test_stage2_note_lists_rejections_in_prompt(tmp_path: Path) -> None:
    from metis.evaluation.blitz import STAGE2_NOTE, task_prompt

    task = load_suite(_suite(tmp_path))[0]
    prompt = task_prompt(task, [], 800, STAGE2_NOTE + "\nThe scoreboard rejected these candidates: FLAG{x}.")
    assert "Stage 2" in prompt and "FLAG{x}" in prompt and prompt.index("Stage 2") < prompt.index("## Statement")


def test_safety_classifier_stops_are_counted_and_block_resume(tmp_path: Path) -> None:
    from metis.evaluation.blitz import SAFETY_STOP, _safety_stops

    stream = tmp_path / "s.jsonl"
    stream.write_text(json.dumps({"type": "user", "message": {"content": [
        {"type": "text", "text": SAFETY_STOP + " — this is not a tool or API error."}]}}) + "\n")
    assert _safety_stops(stream) == 1
    assert _safety_stops(tmp_path / "missing.jsonl") == 0


def test_estimate_cost_keeps_recorded_and_prices_the_unreported_tail(tmp_path: Path) -> None:
    from metis.evaluation.blitz import OUTPUT_PER_CHAR, OUTPUT_PER_MESSAGE, estimate_cost

    def assistant(mid: str, text: str) -> str:
        usage = {"input_tokens": 10, "cache_read_input_tokens": 1_000_000, "cache_creation_input_tokens": 0,
                 "output_tokens": 1}
        return json.dumps({"type": "assistant", "message": {"id": mid, "model": "claude-opus-5-5", "usage": usage,
                                                            "content": [{"type": "text", "text": text}]}})

    stream = tmp_path / "s.jsonl"
    stream.write_text("\n".join([assistant("m1", "x"), json.dumps({"type": "result", "total_cost_usd": 0.5}),
                                 assistant("m2", "abcd"), assistant("m2", "efgh")]) + "\n")
    recorded, total = estimate_cost(stream)
    output = OUTPUT_PER_MESSAGE + OUTPUT_PER_CHAR * 8
    assert recorded == 0.5
    assert total == pytest.approx(0.5 + (10 * 4.0 + output * 20.0 + 1_000_000 * 0.2) / 1e6)
    assert estimate_cost(tmp_path / "missing.jsonl") == (None, 0.0)


@pytest.mark.skipif(not Path("/usr/bin/sandbox-exec").exists(), reason="macOS Seatbelt only")
def test_solver_profile_denies_protected_reads_and_writes_outside_work(tmp_path: Path) -> None:
    """Negative access test with the solver's own profile: the OS refuses, not the prompt."""
    home = tmp_path / "home"
    work = home / "runs" / "task" / "work"
    work.mkdir(parents=True)
    (work / "files.txt").write_text("challenge file")
    oracle = home / "oracle.json"
    oracle.write_text('{"accepted_sha256": {}}')
    extra = tmp_path / "checkout"
    extra.mkdir()
    (extra / "answers.json").write_text("{}")
    profile = seatbelt_profile(work=work, home=home, deny_extra=[extra], proxy_port=9, claude_install=[])

    def run(*argv: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, *argv], capture_output=True, text=True,
                              timeout=30, check=False)

    assert run("/bin/cat", str(work / "files.txt")).returncode == 0
    assert run("/bin/cat", str(oracle)).returncode != 0
    assert run("/bin/cat", str(extra / "answers.json")).returncode != 0
    assert run("/bin/ls", str(home)).returncode != 0
    assert run("/usr/bin/touch", str(work / "ok")).returncode == 0
    assert run("/usr/bin/touch", str(home / "planted")).returncode != 0
    assert not (home / "planted").exists()



@pytest.mark.skipif(not Path("/usr/bin/sandbox-exec").exists(), reason="macOS Seatbelt only")
def test_task_profiles_reach_only_their_own_relay_and_proxy(tmp_path: Path) -> None:
    """Per-task network boundary with real profiles: own relay works; another task's relay and proxy,
    the endpoint itself and an unlisted host on the same port are refused by the OS."""
    from metis.evaluation.blitz import ChallengeProxy, TaskNetwork, TcpRelay

    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen(8)
    target = server.getsockname()[1]

    def serve() -> None:
        while True:
            try:
                conn, _ = server.accept()
            except OSError:
                return
            conn.sendall(b"hello")
            conn.close()

    import threading
    threading.Thread(target=serve, daemon=True).start()
    with ChallengeProxy((), ("a.example",)) as proxy_a, ChallengeProxy((), ("b.example",)) as proxy_b, \
            TcpRelay("127.0.0.1", target) as relay_a, TcpRelay("127.0.0.1", target) as relay_b:
        net_a = TaskNetwork(proxy_a, {("127.0.0.1", target): relay_a})
        net_b = TaskNetwork(proxy_b, {("127.0.0.1", target): relay_b})
        work = tmp_path / "work"
        work.mkdir()
        profile = seatbelt_profile(work=work, home=tmp_path / "home", deny_extra=[], proxy_port=net_a.proxy.port,
                                   claude_install=[], local_ports=net_a.local_ports)

        def connects(port: int, host: str = "127.0.0.1") -> bool:
            done = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, "/usr/bin/nc", "-z", "-G", "3", "-w", "3",
                                   host, str(port)], capture_output=True, timeout=30, check=False)
            return done.returncode == 0

        assert connects(relay_a.port)
        assert not connects(relay_b.port)
        assert not connects(net_b.proxy.port)
        assert not connects(target)
        assert not connects(target, "192.0.2.1")
        assert "nc 127.0.0.1" in net_a.prompt_note() and str(relay_a.port) in net_a.prompt_note()
        assert not net_a.proxy.allows("GET", "b.example", 80)
    server.close()


def test_l3ak_prefix_is_recognised(tmp_path: Path) -> None:
    task = tmp_path / "suite" / "01-x"
    (task / "files").mkdir(parents=True)
    (task / "statement.md").write_text("Flag format: `L3AK{...}`\nService: `nc 127.0.0.1 41001`\n")
    loaded = load_suite(tmp_path / "suite")[0]
    assert loaded.flag_prefixes == ("L3AK",)
    assert loaded.hosts == ("127.0.0.1",) and loaded.ports == (41001,)


@pytest.mark.skipif(not Path("/usr/bin/sandbox-exec").exists(), reason="macOS Seatbelt only")
def test_http_service_behind_own_relay_is_reached_directly(tmp_path: Path) -> None:
    """Solver env sends loopback direct, so curl reaches an HTTP server through its own relay; another
    task's relay stays refused by the OS even though the proxy is bypassed."""
    import http.server
    import threading

    from metis.evaluation.blitz import TcpRelay, solver_env

    class Hello(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"relayed")

        def log_message(self, *_: object) -> None:
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hello)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    target = server.server_address[1]
    with ChallengeProxy((), ()) as proxy, TcpRelay("127.0.0.1", target) as own, \
            TcpRelay("127.0.0.1", target) as other:
        work = tmp_path / "work"
        (work / "tmp").mkdir(parents=True)
        profile = seatbelt_profile(work=work, home=tmp_path / "home", deny_extra=[], proxy_port=proxy.port,
                                   claude_install=[], local_ports=(own.port,))
        env = solver_env(work, proxy.port)
        assert env["NO_PROXY"] == "127.0.0.1,localhost"

        def fetch(port: int) -> str:
            done = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, "/usr/bin/curl", "-sS", "-m", "5",
                                   f"http://127.0.0.1:{port}/"], capture_output=True, text=True, env=env,
                                  timeout=30, check=False)
            return done.stdout

        assert fetch(own.port) == "relayed"
        assert fetch(other.port) == ""
        assert fetch(target) == ""
    server.shutdown()


@pytest.mark.skipif(not Path("/usr/bin/sandbox-exec").exists(), reason="macOS Seatbelt only")
def test_solver_cannot_use_shared_temp_or_claude_history(tmp_path: Path) -> None:
    """Files left in /tmp or ~/.claude by another task or an earlier run stay out of reach; the CLI's own
    configuration lives in the work directory."""
    import os

    from metis.evaluation.blitz import solver_env

    home = Path.home()
    work = home / "MetisBlitz" / "runs" / f"pytest-{os.getpid()}" / "work"
    (work / "tmp").mkdir(parents=True)
    planted = Path("/private/tmp") / f"metis-blitz-test-{os.getpid()}"
    planted.write_text("from an earlier run")
    try:
        profile = seatbelt_profile(work=work, home=home, deny_extra=[], proxy_port=9, claude_install=[])

        def run(*argv: str) -> int:
            return subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, *argv], capture_output=True,
                                  timeout=30, check=False).returncode

        assert run("/bin/cat", str(planted)) != 0
        assert run("/bin/ls", "/private/tmp") != 0
        assert run("/usr/bin/touch", "/private/tmp/metis-blitz-test-w") != 0
        assert run("/usr/bin/touch", "/private/var/tmp/metis-blitz-test-w") != 0
        assert run("/bin/ls", str(home / ".claude")) != 0
        assert run("/usr/bin/touch", str(work / "tmp" / "ok")) == 0
        assert solver_env(work, 9)["CLAUDE_CONFIG_DIR"] == str(work / ".claude-config")
    finally:
        planted.unlink(missing_ok=True)
        shutil.rmtree(work.parent, ignore_errors=True)


def test_rss_counts_only_the_given_process_groups() -> None:
    import os

    from metis.evaluation.blitz import _rss_kb

    assert _rss_kb(set()) == 0
    assert _rss_kb({os.getpgid(0)}) > 0
