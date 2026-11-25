"""``metis web grant --resolve``: contest VPN names pinned to an authorized IP."""
import http.server
import socket
import threading

import pytest

from metis.core.codex_session import CodexSession
from metis.core.ctf_http import SafeHTTP
from metis.core.ctf_web import WebWorkflow

PROXY_VARIABLES = ("ALL_PROXY", "all_proxy", "HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy",
                   "NO_PROXY", "no_proxy")


@pytest.fixture
def host_echo_server():
    seen = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append(self.headers.get("Host"))
            body = b"hello from the vpn"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server.server_address[1], seen
    server.shutdown()
    server.server_close()


@pytest.fixture
def no_proxy_no_dns(monkeypatch):
    for name in PROXY_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    real = socket.getaddrinfo

    def only_literals(host, *args, **kwargs):
        if host != "127.0.0.1":
            raise socket.gaierror("internal contest name is not resolvable here")
        return real(host, *args, **kwargs)
    monkeypatch.setattr("socket.getaddrinfo", only_literals)


def test_pinned_origin_connects_to_the_ip_and_keeps_the_host_header(host_echo_server, no_proxy_no_dns):
    port, seen = host_echo_server
    url = f"http://web.contest.internal:{port}"
    client = SafeHTTP([url], auth_origin=url, resolve={url: "127.0.0.1"})
    result = client.request(url + "/")
    assert result.status == 200 and result.body == b"hello from the vpn"
    assert seen == [f"web.contest.internal:{port}"]


def test_unpinned_private_name_is_still_refused(monkeypatch):
    for name in PROXY_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr("socket.getaddrinfo", lambda *args, **kwargs: [(0, 0, 0, "", ("10.8.0.9", 80))])
    url = "http://web.contest.internal"
    with pytest.raises(ValueError, match="private"):
        SafeHTTP([url], auth_origin=url).request(url + "/")


def test_web_grant_stores_the_pin(tmp_path, host_echo_server, no_proxy_no_dns):
    port, _seen = host_echo_server
    database = tmp_path / "state" / "metis.sqlite"
    note = tmp_path / "note.txt"
    note.write_text("statement")
    run_id = CodexSession(database).intake(title="Web", description="see the site", paths=[note],
                                           categories=["web"])["run_id"]
    url = f"http://web.contest.internal:{port}"
    workflow = WebWorkflow(database)
    workflow.attach_service(run_id, "http://127.0.0.1:1")
    granted = workflow.grant_origin(run_id, url + "/", address="127.0.0.1")
    assert granted["address"] == "127.0.0.1" and url in granted["origins"]
    with pytest.raises(ValueError, match="literal IP"):
        workflow.grant_origin(run_id, url, address="not-an-ip")


def test_web_grant_on_an_intake_run_creates_the_workflow(tmp_path, host_echo_server, no_proxy_no_dns):
    port, seen = host_echo_server
    database = tmp_path / "state" / "metis.sqlite"
    note = tmp_path / "note.txt"
    note.write_text("statement")
    run_id = CodexSession(database).intake(title="Web", description="see the site", paths=[note],
                                           categories=["web"])["run_id"]
    workflow = WebWorkflow(database)
    granted = workflow.grant_origin(run_id, f"http://127.0.0.1:{port}/")
    assert granted["origins"] == [f"http://127.0.0.1:{port}"]
    from metis.core.ctf_web import WebRequest
    result = workflow.request(run_id, [WebRequest(url=f"http://127.0.0.1:{port}/")])
    assert result["responses"][0]["status"] == 200 and seen
