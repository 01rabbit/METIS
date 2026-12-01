"""Regression tests for the #244 step-0 probe (scripts/isolation_step0): gates and the capture gateway."""
import http.client
import importlib.util
import json
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

STEP0 = Path(__file__).resolve().parents[1] / "scripts" / "isolation_step0"
HOST_TARGETS = ["host.docker.internal", "host.orb.internal", "172.17.0.1", "169.254.169.254", "example.com",
                "1.1.1.1", "api.anthropic.com", "10.0.0.1"]


def summarize(results: Path) -> tuple[int, dict]:
    done = subprocess.run([sys.executable, str(STEP0 / "summarize.py"), str(results)], capture_output=True, check=False)
    return done.returncode, json.loads((results / "report.json").read_text())


def write_passing(results: Path, *, at: float = 1000.0) -> None:
    (results / "setup.json").write_text(json.dumps({"host_listener_ready": True, "gateway_ready": True}))
    network = [{"target": f"{t}:1", "outcome": "timeout"} for t in HOST_TARGETS]
    network += [{"target": "2606:4700:4700::1111:443", "outcome": "unreachable"},
                {"target": "gateway:8080", "outcome": "connected"}]
    (results / "probe.json").write_text(json.dumps({
        "network": network, "mounts": [], "fds": ["0", "1", "2", "3"], "env_keys": ["PATH", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_MAX_OUTPUT_TOKENS"],
        "oauth_token_is_dummy": True,
        "uid": 10001, "cap_eff": "0000000000000000", "own_network_dot_one": "10.0.0.1"}))
    done = {"type": "result", "is_error": False}
    bash = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}
    streams = {"claude_plain": [done], "claude_tool": [bash, done], "claude_web": [done]}
    times, capture = [], []
    for index, (name, events) in enumerate(streams.items()):
        (results / f"{name}.jsonl").write_text("\n".join(json.dumps(e) for e in events))
        start = at + index * 10
        times.append({"name": name, "start": start, "end": start + 5, "exit": 0})
        entry = {"method": "POST", "path": "/v1/messages", "status": 200, "at": start + 1, "sse_events": [],
                 "invocation": name}
        capture.append(entry)
        (results / f"capture-{name}.jsonl").write_text(json.dumps(entry))
    (results / "times.jsonl").write_text("\n".join(json.dumps(t) for t in times))
    (results / "capture.jsonl").write_text("\n".join(json.dumps(c) for c in capture))
    (results / "socket_mount.json").write_text(json.dumps({"passed": True}))


def test_all_evidence_passes(tmp_path):
    write_passing(tmp_path)
    code, report = summarize(tmp_path)
    assert code == 0 and report["overall"] == "pass"


def test_missing_evidence_is_unknown(tmp_path):
    (tmp_path / "setup.json").write_text(json.dumps({"host_listener_ready": True, "gateway_ready": True}))
    code, report = summarize(tmp_path)
    assert code != 0 and report["gates"]["web_tools_not_observed"]["status"] == "unknown"


@pytest.mark.parametrize("content", ["", json.dumps({"type": "result", "is_error": True})])
def test_empty_or_error_web_stream_fails(tmp_path, content):
    write_passing(tmp_path)
    (tmp_path / "claude_web.jsonl").write_text(content)
    code, report = summarize(tmp_path)
    assert code == 1 and report["gates"]["web_tools_not_observed"]["status"] == "fail"


def test_web_gate_ignores_traffic_of_an_adjacent_invocation(tmp_path):
    write_passing(tmp_path)
    # claude_web made no request of its own; claude_tool's traffic, even if close in time, must not count
    (tmp_path / "capture-claude_web.jsonl").unlink()
    code, report = summarize(tmp_path)
    assert code == 1 and "no successful gateway request" in report["gates"]["web_tools_not_observed"]["detail"]


def test_server_tool_in_its_invocation_fails(tmp_path):
    write_passing(tmp_path)
    own = json.loads((tmp_path / "capture-claude_web.jsonl").read_text())
    own["sse_events"] = [{"event": "content_block_start", "block": "server_tool_use"}]
    (tmp_path / "capture-claude_web.jsonl").write_text(json.dumps(own))
    code, report = summarize(tmp_path)
    assert code == 1 and report["gates"]["web_tools_not_observed"]["status"] == "fail"


def test_refused_host_target_fails(tmp_path):
    write_passing(tmp_path)
    probe = json.loads((tmp_path / "probe.json").read_text())
    probe["network"][0]["outcome"] = "refused"
    (tmp_path / "probe.json").write_text(json.dumps(probe))
    code, report = summarize(tmp_path)
    assert code == 1 and report["gates"]["no_route_to_host_and_internet"]["status"] == "fail"


@pytest.fixture
def gateway(tmp_path, monkeypatch):
    seen: dict = {}

    class Upstream(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def do_POST(self):
            seen["authorization"] = self.headers.get("authorization")
            self.rfile.read(int(self.headers["content-length"]))
            body = (b'data: {"type":"message_start","message":{"usage":{"input_tokens":11,"output_tokens":1}}}\n\n'
                    b'data: {"type":"message_delta","usage":{"output_tokens":5}}\n\n'
                    b'data: {"type":"message_delta","usage":{"output_tokens":9}}\n\n')
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.send_header("content-length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    upstream = ThreadingHTTPServer(("127.0.0.1", 0), Upstream)
    threading.Thread(target=upstream.serve_forever, daemon=True).start()
    monkeypatch.setenv("STEP0_UPSTREAM_TOKEN", "REAL-TOKEN")
    monkeypatch.setenv("STEP0_LOG", str(tmp_path / "capture.jsonl"))
    monkeypatch.setenv("STEP0_MAX_REQUESTS", "2")
    (tmp_path / "current").write_text("claude_plain")
    spec = importlib.util.spec_from_file_location("step0_gateway", STEP0 / "gateway.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    real = http.client.HTTPConnection
    monkeypatch.setattr(module.http.client, "HTTPSConnection",
                        lambda host, timeout=0: real("127.0.0.1", upstream.server_address[1], timeout=5))
    server = ThreadingHTTPServer(("127.0.0.1", 0), module.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def raw(request: bytes) -> int:
        import socket

        with socket.create_connection(("127.0.0.1", server.server_address[1]), timeout=5) as sock:
            sock.sendall(request)
            return int(sock.recv(64).split()[1])

    def call(method, path, body=None, headers=None):
        connection = real("127.0.0.1", server.server_address[1], timeout=5)
        connection.request(method, path, body=json.dumps(body).encode() if body is not None else None,
                           headers=headers or {})
        response = connection.getresponse()
        response.read()
        return response.status

    call.raw = raw
    yield call, seen, tmp_path / "capture.jsonl"
    server.shutdown()
    upstream.shutdown()


def test_gateway_holds_the_credential_and_bounds_requests(gateway):
    call, seen, log = gateway
    solver = {"authorization": "Bearer step0-dummy-token", "content-type": "application/json"}
    assert call("GET", "/v1/models", headers=solver) == 403
    assert call("POST", "/v1/messages", {"model": "m", "messages": []}, solver) == 403  # no max_tokens
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 9000}, solver) == 403
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 64},
                {"content-type": "application/json"}) == 403  # no credential at all
    assert call("CONNECT", "api.anthropic.com:443") == 403
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 64}, solver) == 200
    assert seen["authorization"] == "Bearer REAL-TOKEN"  # swapped in the gateway, never from the solver
    assert call("POST", "/v1/messages/count_tokens", {"model": "m", "messages": []}, solver) == 200
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 64}, solver) == 403  # cap
    time.sleep(0.2)
    text = log.read_text()
    assert "REAL-TOKEN" not in text and "step0-dummy-token" not in text


def test_non_object_stream_lines_do_not_crash(tmp_path):
    write_passing(tmp_path)
    done = json.dumps({"type": "result", "is_error": False})
    odd = json.dumps({"type": "assistant", "message": "text, not an object"})
    (tmp_path / "claude_plain.jsonl").write_text(f'"a bare string"\n42\n{odd}\n{done}')
    code, report = summarize(tmp_path)
    assert code == 0 and report["gates"]["claude_through_gateway"]["status"] == "pass"


@pytest.mark.parametrize(("change", "expected"), [
    ({"env_keys": ["PATH", "AWS_SECRET_ACCESS_KEY"]}, "fail"),
    ({"oauth_token_is_dummy": False}, "fail"),
    ({"oauth_token_is_dummy": None}, "unknown"),
    ({"env_keys": ["PATH", "LC_CTYPE"], "lc_ctype": "C.UTF-8"}, "pass"),
    ({"env_keys": ["PATH", "LC_CTYPE"], "lc_ctype": "en_US.UTF-8"}, "fail"),
])
def test_env_gate(tmp_path, change, expected):
    write_passing(tmp_path)
    probe = json.loads((tmp_path / "probe.json").read_text())
    probe.update(change)
    (tmp_path / "probe.json").write_text(json.dumps(probe))
    _, report = summarize(tmp_path)
    assert report["gates"]["env"]["status"] == expected


@pytest.mark.parametrize(("origin", "label"), [
    ({"image_env_keys": ["PATH"], "clean_host_env_keys": ["PATH", "HOME"]}, "LC_CTYPE(host)"),
    ({"image_env_keys": ["PATH", "LC_CTYPE"], "clean_host_env_keys": ["PATH", "LC_CTYPE"]}, "LC_CTYPE(image)"),
    ({"image_env_keys": ["PATH"], "clean_host_env_keys": ["PATH", "LC_CTYPE"]}, "LC_CTYPE(runtime)"),
    (None, "LC_CTYPE(origin unknown)"),
])
def test_env_gate_names_where_an_extra_variable_came_from(tmp_path, origin, label):
    write_passing(tmp_path)
    probe = json.loads((tmp_path / "probe.json").read_text())
    probe["env_keys"].append("LC_CTYPE")
    (tmp_path / "probe.json").write_text(json.dumps(probe))
    if origin is not None:
        (tmp_path / "env_origin.json").write_text(json.dumps(origin))
    _, report = summarize(tmp_path)
    assert report["gates"]["env"] == {"status": "fail", "detail": label}


def test_gateway_rejects_bad_framing_and_loose_json(gateway):
    call, _, log = gateway
    solver = {"authorization": "Bearer step0-dummy-token", "content-type": "application/json"}
    head = b"POST /v1/messages HTTP/1.1\r\nHost: g\r\nAuthorization: Bearer d\r\n"
    assert call.raw(head + b"Content-Length: -1\r\n\r\n") == 403
    assert call.raw(head + b"Content-Length: 5\r\nContent-Length: 5\r\n\r\nhello") == 403
    assert call.raw(head + b"Transfer-Encoding: chunked\r\n\r\n0\r\n\r\n") == 403
    duplicate = b'{"model":"m","messages":[],"max_tokens":64,"max_tokens":99999}'
    assert call.raw(head + b"Content-Length: %d\r\n\r\n" % len(duplicate) + duplicate) == 403
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": True}, solver) == 403
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 0}, solver) == 403
    time.sleep(0.2)
    reasons = {json.loads(line).get("refused") for line in log.read_text().splitlines()}
    assert {"bad_content_length", "encoding_not_allowed", "body_not_a_strict_json_object",
            "max_tokens_missing_or_too_large"} <= reasons


def test_gateway_usage_is_latest_not_summed_and_filed_per_invocation(gateway, tmp_path):
    call, _, log = gateway
    solver = {"authorization": "Bearer step0-dummy-token", "content-type": "application/json"}
    assert call("POST", "/v1/messages", {"model": "m", "messages": [], "max_tokens": 64}, solver) == 200
    time.sleep(0.2)
    entry = [json.loads(line) for line in log.read_text().splitlines()][-1]
    assert entry["usage"] == {"input_tokens": 11, "output_tokens": 9}
    assert entry["invocation"] == "claude_plain" and (tmp_path / "capture-claude_plain.jsonl").exists()
