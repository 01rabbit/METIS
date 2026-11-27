import json
import socket
import sys
import threading
from pathlib import Path

import pytest

from metis.cli import main
from metis.core import ctf_udp as U
from metis.core.codex_session import CodexSession
from metis.core.ctf_remote import Exchange, RemoteWorkflow, Step

# ----------------------------------------------------------------------------- codecs


def test_coap_request_round_trips_options_and_payload():
    raw = U.coap_request("post", "/sensors/temp", message_id=0x1234, token=b"\x01\x02", query=["a=1", "b=2"],
                         payload=b"hello", content_format=50, block2=(3 << 4) | 6,
                         uri_host="iot.example")
    message = U.coap_parse(raw)
    assert (message.type, message.code, message.message_id, message.token) == ("CON", "0.02", 0x1234, b"\x01\x02")
    assert message.option(11) == [b"sensors", b"temp"] and message.option(15) == [b"a=1", b"b=2"]
    assert message.option(3) == [b"iot.example"] and message.payload == b"hello"
    described = message.describe()["options"]
    assert {"number": 12, "name": "Content-Format", "value": 50, "format": "application/json"} in described
    assert next(item for item in described if item["number"] == 23)["block"] == {"num": 3, "more": False,
                                                                                    "size": 1024}


def test_coap_long_option_values_use_extended_lengths():
    segment = "x" * 300
    message = U.coap_parse(U.coap_request("get", "/" + segment, message_id=1, token=b""))
    assert message.option(11) == [segment.encode()]


@pytest.mark.parametrize("data", [b"\x40", b"\x80\x01\x00\x01", b"\x49\x01\x00\x01", b"\x40\x01\x00\x01\xff",
                                  b"\x40\x01\x00\x01\xf1"])
def test_malformed_coap_is_rejected(data):
    with pytest.raises(ValueError):
        U.coap_parse(data)


def test_link_format_is_parsed():
    links = U.parse_link_format('</flag>;rt="secret";ct=0,</sensors/temp>;if="sensor";obs,</a>')
    assert links == [{"href": "/flag", "rt": "secret", "ct": "0"},
                     {"href": "/sensors/temp", "if": "sensor", "obs": True}, {"href": "/a"}]


def test_snmp_request_and_response_round_trip():
    oid = U.parse_oid("1.3.6.1.2.1.1.5.0")
    raw = U.snmp_request(U.PDU_GET, [oid], community="public", version="2c", request_id=7)
    parsed = U.snmp_parse(raw)
    assert parsed["version"] == "2c" and parsed["community"] == "public" and parsed["request_id"] == 7
    assert parsed["varbinds"] == [{"oid": "1.3.6.1.2.1.1.5.0", "type": "NULL", "value": None}]
    with pytest.raises(ValueError, match="v2c"):
        U.snmp_request(U.PDU_GETBULK, [oid], community="public", version="1", request_id=1)


def test_snmp_values_and_large_oid_arcs_decode():
    oid = U.parse_oid("1.3.6.1.4.1.99999.2147483647")
    assert U._decode_oid(U._ber_oid(oid)[2:]) == oid
    assert U._decode_oid(U._ber_oid((2, 999, 3))[2:]) == (2, 999, 3)
    assert U._decode_value(0x40, bytes([10, 0, 0, 1])) == {"type": "IpAddress", "value": "10.0.0.1"}
    assert U._decode_value(0x43, (123456).to_bytes(3, "big")) == {"type": "TimeTicks", "value": 123456}
    assert U._decode_value(0x04, b"\xff\x00")["value"] is None
    assert U._decode_value(0x82, b"")["exception"] is True
    for bad in ("1", "3.1", "1.40", "x.y"):
        with pytest.raises(ValueError):
            U.parse_oid(bad)


@pytest.mark.parametrize("data", [b"", b"\x30\x05\x02\x01", b"\x30\x84\xff\xff\xff\xff", b"\x02\x01\x00"])
def test_malformed_snmp_is_rejected(data):
    with pytest.raises(ValueError):
        U.snmp_parse(data)


# ----------------------------------------------------------------------------- local UDP services
def _udp_server(handler):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 0))
    sock.settimeout(0.2)
    stop = threading.Event()

    def loop():
        while not stop.is_set():
            try:
                data, peer = sock.recvfrom(65_536)
            except TimeoutError:
                continue
            for reply in handler(data):
                sock.sendto(reply, peer)

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()
    return sock, stop, thread


@pytest.fixture
def udp_service(request):
    sock, stop, thread = _udp_server(request.param)
    yield sock.getsockname()[1]
    stop.set()
    thread.join()
    sock.close()


def _coap_server(data: bytes) -> list[bytes]:
    """CoAP resources: discovery, a 2500-byte blockwise /big, a separate response on /slow, echo on POST."""
    request = U.coap_parse(data)
    if request.type == "ACK":
        return []
    path = "/" + "/".join(part.decode() for part in request.option(11))
    header = lambda kind, code: bytes([0x40 | (U.COAP_TYPES[kind] << 4) | len(request.token), code])
    mid = request.message_id.to_bytes(2, "big")
    if path == "/.well-known/core":
        body = b'</flag>;rt="secret",</big>;sz=2500,</slow>'
        return [header("ACK", 0x45) + mid + request.token + b"\xc1\x28\xff" + body]
    if path == "/big":
        blocks = request.option(23)
        value = int.from_bytes(blocks[0], "big") if blocks and blocks[0] else 6
        num, szx = value >> 4, value & 7
        size = 2 ** (szx + 4)
        data_all = bytes(range(256)) * 10
        chunk = data_all[num * size:(num + 1) * size]
        more = (num + 1) * size < len(data_all)
        option = ((num << 4) | (8 if more else 0) | szx).to_bytes(2 if num >= 16 else 1, "big")
        return [header("ACK", 0x45) + mid + request.token + bytes([0xd0 | len(option), 23 - 13]) + option +
                b"\xff" + chunk]
    if path in {"/bigpost", "/bigfetch"}:
        if path == "/bigpost":
            POSTS.append(request.payload)
        if path == "/bigfetch" and request.payload != b"q":
            return [header("ACK", 0x80) + mid + request.token]  # 4.00: FETCH must repeat its payload
        blocks = request.option(23)
        value = int.from_bytes(blocks[0], "big") if blocks and blocks[0] else 0
        num = value >> 4
        option = bytes([(num << 4) | (8 if num < 2 else 0) | 2])  # three 64-byte blocks
        return [header("ACK", 0x45) + mid + request.token + bytes([0xd1, 23 - 13]) + option + b"\xff" +
                bytes([65 + num]) * 64]
    if path == "/slow":
        empty_ack = bytes([0x60, 0x00]) + mid
        separate = bytes([0x40 | len(request.token), 0x45]) + b"\x77\x77" + request.token + b"\xff" + b"FLAG{separate}"
        return [empty_ack, separate]
    if request.code == "0.02":
        return [header("ACK", 0x44) + mid + request.token + b"\xff" + b"echo:" + request.payload]
    return [header("ACK", 0x84) + mid + request.token]


POSTS: list[bytes] = []


MIB = {
    "1.3.6.1.2.1.1.1.0": (0x04, b"Linux ctf 6.1"),
    "1.3.6.1.2.1.1.5.0": (0x04, b"router01"),
    "1.3.6.1.2.1.1.3.0": (0x43, (4242).to_bytes(2, "big")),
    "1.3.6.1.4.1.8072.1.3.2.3.1.1.4.102.108.97.103": (0x04, b"FLAG{snmp_walk}"),
}


def _snmp_agent(data: bytes) -> list[bytes]:
    """A v1/v2c agent over MIB that only answers the community 'secret'."""
    _, message, _ = U._read_tlv(data, 0)
    version, community, (pdu, body) = U._children(message)
    if community[1] != b"secret":
        return []
    fields = U._children(body)
    request_id = int.from_bytes(fields[0][1], "big", signed=True)
    asked = [U.format_oid(U._decode_oid(U._children(item)[0][1])) for _, item in U._children(fields[3][1])]
    ordered = sorted(MIB, key=U.parse_oid)
    answers = []
    for oid in asked:
        if pdu == U.PDU_GET:
            answers.append((oid, MIB.get(oid, (0x80, b""))))
            continue
        repeat = int.from_bytes(fields[2][1], "big") if pdu == U.PDU_GETBULK else 1
        following = [item for item in ordered if U.parse_oid(item) > U.parse_oid(oid)][:repeat]
        answers += [(item, MIB[item]) for item in following] or [(oid, (0x82, b""))]
    varbinds = b"".join(U._tlv(0x30, U._ber_oid(U.parse_oid(oid)) + U._tlv(kind, value))
                        for oid, (kind, value) in answers)
    pdu_body = U._ber_int(request_id) + U._ber_int(0) + U._ber_int(0) + U._tlv(0x30, varbinds)
    return [U._tlv(0x30, U._tlv(version[0], version[1]) + U._tlv(0x04, community[1]) +
                   U._tlv(U.PDU_RESPONSE, pdu_body))]


def _run(tmp_path: Path) -> tuple[Path, str]:
    database = tmp_path / "state" / "metis.sqlite"
    note = tmp_path / "note.txt"
    note.write_text("statement copy")
    context = CodexSession(database).intake(title="IoT", description="CoAP on udp/5683", paths=[note],
                                            categories=["misc"])
    return database, context["run_id"]


def _grant(tmp_path: Path, port: int) -> tuple[RemoteWorkflow, str]:
    database, run_id = _run(tmp_path)
    workflow = RemoteWorkflow(database)
    granted = workflow.grant(run_id, "127.0.0.1", port, udp=True)
    assert granted["transport"] == "udp" and "excluded command" in granted["next"]
    return workflow, run_id


@pytest.mark.parametrize("udp_service", [_coap_server], indirect=True)
def test_coap_discovery_blockwise_separate_and_post(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    found = workflow.coap(run_id, 0)
    assert found["ok"] and found["response"]["code"] == "2.05"
    assert [link["href"] for link in found["links"]] == ["/flag", "/big", "/slow"]
    big = workflow.coap(run_id, 0, path="/big", block_size=256)
    assert big["ok"] and big["response"]["blocks"] == 10
    assert bytes.fromhex(big["response"]["payload"]["hex"]) == bytes(range(256)) * 10
    slow = workflow.coap(run_id, 0, path="/slow")
    assert slow["ok"] and slow["response"]["payload"]["text"] == "FLAG{separate}"
    posted = workflow.coap(run_id, 0, method="post", path="/echo", payload=b"hi")
    assert posted["response"]["code"] == "2.04" and posted["response"]["payload"]["text"] == "echo:hi"
    missing = workflow.coap(run_id, 0, path="/nope")
    assert missing["ok"] and missing["ok_code"] is False and missing["response"]["code"] == "4.04"
    assert missing["received_artifact"] and missing["output_is_untrusted"]


@pytest.mark.parametrize("udp_service", [_snmp_agent], indirect=True)
def test_snmp_get_and_walk(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    got = workflow.snmp(run_id, 0, oids=["1.3.6.1.2.1.1.5.0", "1.3.6.1.2.1.1.3.0"], community="secret")
    assert got["ok"] and [row["value"] for row in got["varbinds"]] == ["router01", 4242]
    for version in ("2c", "1"):
        walked = workflow.snmp(run_id, 0, oids=["1.3.6.1"], community="secret", version=version, walk=True)
        assert walked["ok"] and walked["count"] == 4, walked
        assert "FLAG{snmp_walk}" in [row["value"] for row in walked["varbinds"]]
    limited = workflow.snmp(run_id, 0, oids=["1.3.6.1"], community="secret", walk=True, max_rows=2)
    assert limited["truncated"] and limited["count"] == 2
    wrong = workflow.snmp(run_id, 0, oids=["1.3.6.1.2.1.1.5.0"], community="public", timeout=0.3)
    assert not wrong["ok"] and "community" in wrong["error"]


@pytest.mark.parametrize("udp_service", [lambda data: [b"pong:" + data]], indirect=True)
def test_raw_udp_exchange_and_transport_separation(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    result = workflow.udp(run_id, 0, [b"ping", b"again"])
    assert result["ok"] and [item["replies"][0]["text"] for item in result["datagrams"]] == ["pong:ping",
                                                                                            "pong:again"]
    # A UDP grant is not usable by the TCP commands, and vice versa.
    with pytest.raises(ValueError, match="UDP grant"):
        workflow.exchange(run_id, 0, Exchange(steps=[Step(send="x")]))
    workflow.grant(run_id, "127.0.0.1", udp_service)  # same port over TCP: a separate grant
    assert workflow.resolve(run_id, f"127.0.0.1:{udp_service}", udp=True) == 0
    assert workflow.resolve(run_id, f"127.0.0.1:{udp_service}", udp=False) == 1
    with pytest.raises(ValueError, match="TCP grant"):
        workflow.udp(run_id, 1, [b"x"])
    with pytest.raises(ValueError, match="--tls"):
        workflow.grant(run_id, "127.0.0.1", 9, udp=True, tls=True)


def test_silent_and_closed_udp_ports_are_reported(tmp_path):
    workflow, run_id = _grant(tmp_path, 9)
    closed = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    closed.bind(("127.0.0.1", 0))
    port = closed.getsockname()[1]
    closed.close()
    workflow.grant(run_id, "127.0.0.1", port, udp=True)
    result = workflow.udp(run_id, 1, [b"x"], timeout=0.5)
    # Loopback reports the closed port through ICMP; a filtered port would just stay silent.
    assert not result["ok"] and "port unreachable" in result["error"]
    silent = _udp_server(lambda data: [])
    try:
        workflow.grant(run_id, "127.0.0.1", silent[0].getsockname()[1], udp=True)
        quiet = workflow.udp(run_id, 2, [b"x"], timeout=0.3)
        assert quiet["ok"] and "no reply" in quiet["error"]
    finally:
        silent[1].set()
        silent[2].join()
        silent[0].close()


@pytest.mark.parametrize("udp_service", [lambda data: [b"pong"]], indirect=True)
def test_udp_blocked_by_the_agent_sandbox_explains_the_fix_and_the_run_recovers(tmp_path, monkeypatch,
                                                                                 udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    real_socket = socket.socket

    class Blocked(real_socket):
        def connect(self, address):
            raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr("metis.core.ctf_remote.socket.socket", Blocked)
    with pytest.raises(ValueError, match="excluded command"):
        workflow.udp(run_id, 0, [b"x"])
    # The reserved action was closed, so the run accepts the retry once UDP is allowed.
    monkeypatch.setattr("metis.core.ctf_remote.socket.socket", real_socket)
    retried = workflow.udp(run_id, 0, [b"x"])
    assert retried["ok"] and retried["datagrams"][0]["replies"][0]["text"] == "pong"


def _stale_block_server():
    """Answers each Block2 request after the first with a late duplicate of the previous block first."""
    previous: list[bytes] = []

    def handle(data: bytes) -> list[bytes]:
        replies = _coap_server(data)
        stale = previous[:1]
        previous[:] = replies
        return stale + replies
    return handle


@pytest.mark.parametrize("udp_service", [_stale_block_server()], indirect=True)
def test_coap_blockwise_ignores_late_duplicates_of_earlier_blocks(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    big = workflow.coap(run_id, 0, path="/big", block_size=256)
    assert big["ok"] and big["response"]["blocks"] == 10 and big["response"]["complete"]
    assert bytes.fromhex(big["response"]["payload"]["hex"]) == bytes(range(256)) * 10


@pytest.mark.parametrize("udp_service", [_coap_server], indirect=True)
def test_coap_block_cap_reports_an_incomplete_payload(tmp_path, udp_service, monkeypatch):
    monkeypatch.setattr("metis.core.ctf_remote.MAX_COAP_BLOCKS", 3)
    workflow, run_id = _grant(tmp_path, udp_service)
    capped = workflow.coap(run_id, 0, path="/big", block_size=256)
    assert capped["response"]["complete"] is False and capped["response"]["blocks"] == 3
    assert "incomplete" in capped["error"]
    assert bytes.fromhex(capped["response"]["payload"]["hex"]) == (bytes(range(256)) * 10)[:768]


@pytest.mark.parametrize("udp_service", [_coap_server], indirect=True)
def test_cli_udp_flow(tmp_path, udp_service, capsys, monkeypatch):
    database, run_id = _run(tmp_path)

    def cli(*arguments):
        monkeypatch.setattr(sys, "argv", ["metis", "remote", "--database", str(database), *arguments])
        return main()

    assert cli("grant", run_id, "127.0.0.1", str(udp_service), "--udp") == 0
    capsys.readouterr()
    assert cli("coap", run_id, "latest") == 0
    assert json.loads(capsys.readouterr().out)["links"][0]["href"] == "/flag"
    assert cli("list", run_id) == 0
    assert json.loads(capsys.readouterr().out)["endpoints"][0]["transport"] == "udp"
    script = tmp_path / "steps.json"
    script.write_text(json.dumps({"steps": [{"send": "x"}]}))
    with pytest.raises(SystemExit):  # no TCP grant: `latest` for TCP commands skips the UDP grant
        cli("exchange", run_id, "latest", "--script", str(script))


@pytest.mark.parametrize("udp_service", [_snmp_agent], indirect=True)
def test_snmp_community_never_reaches_stored_transcripts_or_output(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    walked = workflow.snmp(run_id, 0, oids=["1.3.6.1"], community="secret", walk=True)
    assert walked["ok"] and walked["count"] == 4
    assert "secret" not in json.dumps(walked)
    stored = [path.read_bytes() for path in workflow.session.artifact_root(run_id).rglob("*") if path.is_file()]
    remote = [data for data in stored if b"FLAG{snmp_walk}" in data or b"464c41477b736e6d705f77616c6b7d" in data]
    assert remote, "the transcript and received bytes are stored"
    for data in stored:
        assert b"secret" not in data and b"736563726574" not in data


@pytest.mark.parametrize("udp_service", [_coap_server], indirect=True)
def test_invalid_coap_options_fail_before_the_run_is_touched(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    for bad in ({"content_format": -1}, {"content_format": 70000}, {"method": "trace"}):
        with pytest.raises(ValueError):
            workflow.coap(run_id, 0, **bad)
    assert workflow.coap(run_id, 0)["ok"]  # the run still accepts actions


def test_coap_paths_keep_empty_segments():
    def segments(path):
        return U.coap_parse(U.coap_request("get", path, message_id=1, token=b"")).option(11)
    assert segments("/a//b/") == [b"a", b"", b"b", b""]
    assert segments("/a/b") == [b"a", b"b"]
    assert segments("/") == [] and segments("") == []


@pytest.mark.parametrize("udp_service", [_coap_server], indirect=True)
def test_coap_block2_is_followed_only_where_repeating_the_request_is_safe(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    POSTS.clear()
    posted = workflow.coap(run_id, 0, method="post", path="/bigpost", payload=b"input")
    assert POSTS == [b"input"], "the POST is sent once, never repeated without its payload"
    assert posted["response"]["complete"] is False and "not fetched automatically" in posted["error"]
    fetched = workflow.coap(run_id, 0, method="fetch", path="/bigfetch", payload=b"q")
    assert fetched["ok"] and fetched["response"]["complete"] and fetched["response"]["blocks"] == 3
    assert fetched["response"]["payload"]["text"] == "A" * 64 + "B" * 64 + "C" * 64


def _first_block_only(data: bytes) -> list[bytes]:
    """Answers block 0 of /big and then goes silent."""
    request = U.coap_parse(data)
    blocks = request.option(23)
    value = int.from_bytes(blocks[0], "big") if blocks and blocks[0] else 0
    return _coap_server(data) if value >> 4 == 0 else []


@pytest.mark.parametrize("udp_service", [_first_block_only], indirect=True)
def test_interrupted_block_transfer_is_reported_incomplete(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    partial = workflow.coap(run_id, 0, path="/big", block_size=256, timeout=0.2)
    assert partial["ok"] is False and partial["response"]["complete"] is False
    assert partial["response"]["blocks"] == 1


@pytest.mark.parametrize("udp_service", [lambda data: [b"pong"]], indirect=True)
def test_cli_udp_file_reads_are_bounded(tmp_path, udp_service, monkeypatch, capsys):
    database, run_id = _run(tmp_path)

    def cli(*arguments):
        monkeypatch.setattr(sys, "argv", ["metis", "remote", "--database", str(database), *arguments])
        return main()

    assert cli("grant", run_id, "127.0.0.1", str(udp_service), "--udp") == 0
    capsys.readouterr()
    # An endless stream is read only up to one oversized datagram, which is then refused.
    assert cli("udp", run_id, "latest", "--file", "/dev/zero") == 1
    assert "larger than 65507" in json.loads(capsys.readouterr().out)["error"]
    assert cli("udp", run_id, "latest", "--text", "ping") == 0


def _changing_resource(data: bytes) -> list[bytes]:
    """/big whose ETag changes after the first block, as if the resource was updated mid-transfer."""
    request = U.coap_parse(data)
    blocks = request.option(23)
    value = int.from_bytes(blocks[0], "big") if blocks and blocks[0] else 0
    reply = U.coap_parse(_coap_server(data)[0])
    etag = b"v1" if value >> 4 == 0 else b"v2"
    rebuilt = bytearray(data[:0])
    header = bytes([0x60 | len(reply.token), 0x45]) + reply.message_id.to_bytes(2, "big") + reply.token
    rebuilt += header + bytes([0x42]) + etag  # option 4 (ETag), length 2
    block = reply.option(23)[0]
    rebuilt += bytes([0xd0 | len(block), 23 - 13 - 4]) + block + b"\xff" + reply.payload
    return [bytes(rebuilt)]


@pytest.mark.parametrize("udp_service", [_changing_resource], indirect=True)
def test_blocks_of_a_changed_representation_are_not_joined(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    result = workflow.coap(run_id, 0, path="/big", block_size=256)
    assert result["ok"] is False and "ETag mismatch" in result["error"]
    assert result["response"]["complete"] is False and result["response"]["blocks"] == 1
    assert bytes.fromhex(result["response"]["payload"]["hex"]) == bytes(range(256))


def _second_block_fails(data: bytes) -> list[bytes]:
    request = U.coap_parse(data)
    blocks = request.option(23)
    if blocks and blocks[0] and blocks[0][0] >> 4:
        mid = request.message_id.to_bytes(2, "big")
        return [bytes([0x60 | len(request.token), 0x84]) + mid + request.token + b"\xffNot found"]
    return _coap_server(data)


@pytest.mark.parametrize("udp_service", [_second_block_fails], indirect=True)
def test_an_error_on_a_continuation_block_is_not_appended(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    result = workflow.coap(run_id, 0, path="/big", block_size=32)
    assert result["ok"] is False and "4.04" in result["error"]
    assert result["response"]["complete"] is False
    assert result["response"]["payload"]["text"].encode() == bytes(range(32))  # valid UTF-8: no hex


@pytest.mark.parametrize("udp_service", [lambda data: []], indirect=True)
def test_non_confirmable_requests_are_sent_once(tmp_path, udp_service):
    workflow, run_id = _grant(tmp_path, udp_service)
    silent = workflow.coap(run_id, 0, method="post", path="/x", payload=b"once", confirmable=False, timeout=0.2)
    sent = [item for item in silent_transcript(workflow, run_id) if item.get("dir") == "send"]
    assert not silent["ok"] and len(sent) == 1
    confirmable = workflow.coap(run_id, 0, method="post", path="/x", payload=b"once", timeout=0.2)
    sent = [item for item in silent_transcript(workflow, run_id) if item.get("dir") == "send"]
    assert not confirmable["ok"] and len(sent) == 3


def silent_transcript(workflow, run_id):
    """The newest stored UDP transcript of the run."""
    files = sorted((path for path in workflow.session.artifact_root(run_id).rglob("*.json")
                    if path.parent.name == ".metis-remote"), key=lambda path: path.stat().st_mtime_ns)
    return json.loads(files[-1].read_text())


def test_link_format_keeps_quoted_delimiters():
    assert U.parse_link_format('</a>;title="a,b";rt="x",</b>;title="a;b";ct=40') == [
        {"href": "/a", "title": "a,b", "rt": "x"}, {"href": "/b", "title": "a;b", "ct": "40"}]


def test_link_format_parsing_is_linear_on_hostile_input():
    import time
    started = time.monotonic()
    assert U.parse_link_format("<" * 200_000) == []
    assert len(U.parse_link_format("</a>;rt=x," * 100_000)) == 512  # capped
    assert U.parse_link_format('</a>;t="' + "x" * 100_000) == [{"href": "/a", "t": "x" * 100_000}]
    assert time.monotonic() - started < 1.0
