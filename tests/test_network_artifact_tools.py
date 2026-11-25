"""Network-category artifact tools: tolerant pcap parsing, the dns tool, large zips."""
import io
import ipaddress
import struct
import zipfile

import pytest

from metis.core import ctf_artifacts
from metis.core.ctf_artifacts import inspect_bytes, inspect_file


def _name(text: str) -> bytes:
    return b"".join(bytes([len(label)]) + label.encode() for label in text.split(".")) + b"\x00"


def _dns_query(name: str, ident: int = 7) -> bytes:
    return struct.pack(">HHHHHH", ident, 0x0100, 1, 0, 0, 0) + _name(name) + struct.pack(">HH", 1, 1)


def _dns_answer(name: str, address: str, ident: int = 7) -> bytes:
    question = _name(name) + struct.pack(">HH", 1, 1)
    answer = b"\xc0\x0c" + struct.pack(">HHIH", 1, 1, 60, 4) + ipaddress.IPv4Address(address).packed
    return struct.pack(">HHHHHH", ident, 0x8180, 1, 1, 0, 0) + question + answer


def _udp(source_port: int, destination_port: int, payload: bytes) -> bytes:
    return struct.pack(">HHHH", source_port, destination_port, 8 + len(payload), 0) + payload


def _ipv4(source: str, destination: str, transport: bytes, *, total: int | None = None,
          protocol: int = 17) -> bytes:
    length = 20 + len(transport) if total is None else total
    return (struct.pack(">BBHHHBBH", 0x45, 0, length, 0, 0, 64, protocol, 0)
            + ipaddress.IPv4Address(source).packed + ipaddress.IPv4Address(destination).packed + transport)


def _ipv6(source: str, destination: str, transport: bytes) -> bytes:
    return (struct.pack(">IHBB", 0x60000000, len(transport), 17, 64)
            + ipaddress.IPv6Address(source).packed + ipaddress.IPv6Address(destination).packed + transport)


def _ethernet(packet: bytes, ethertype: int = 0x0800) -> bytes:
    return b"\x00" * 12 + struct.pack(">H", ethertype) + packet


def _pcap(frames: list[bytes]) -> bytes:
    data = struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1)
    for number, frame in enumerate(frames):
        data += struct.pack("<IIII", 1_700_000_000 + number, 0, len(frame), len(frame)) + frame
    return data


HEX_NAME = "464c41477b746573747d.exfil.example"


def _capture() -> bytes:
    return _pcap([
        _ethernet(_ipv4("10.0.0.5", "10.0.0.53", _udp(40000, 53, _dns_query("www.example.com", 1)))),
        _ethernet(_ipv4("10.0.0.5", "10.0.0.53", _udp(40001, 53, _dns_query(HEX_NAME, 2)))),
        _ethernet(_ipv4("10.0.0.53", "10.0.0.5", _udp(53, 40001, _dns_answer(HEX_NAME, "203.0.113.9", 2)))),
        _ethernet(_ipv6("fe80::1", "fe80::53", _udp(40002, 53, _dns_query("v6.example.org", 3))), 0x86DD),
        # Segmentation offload: IPv4 total length 0 on the capturing host.
        _ethernet(_ipv4("10.0.0.5", "198.51.100.1", b"\x00" * 20, total=0, protocol=6)),
    ])


def test_pcap_tolerates_offload_lengths_and_reads_ipv6():
    result = inspect_bytes(_capture(), "pcap", {})
    packets = result["packets"]
    assert len(packets) == 5
    assert packets[3]["source"] == "fe80::1" and packets[3]["destination_port"] == 53
    assert packets[4]["ip_length"] == "offload" and packets[4]["destination"] == "198.51.100.1"


def test_dns_tool_lists_names_and_answers():
    result = inspect_bytes(_capture(), "dns", {})
    names = {entry["name"]: entry["count"] for entry in result["names"]}
    assert names[HEX_NAME] == 2 and "www.example.com" in names and "v6.example.org" in names
    answers = [answer for message in result["messages"] for answer in message["answers"]]
    assert {"name": HEX_NAME, "type": "A", "ttl": 60, "data": "203.0.113.9"} in answers
    assert result["unparsed_dns_payloads"] == 0
    assert result["messages_total"] == 4 and result["messages_truncated"] is False
    assert inspect_bytes(_capture(), "dns", {"limit": 1})["messages_truncated"] is True
    assert "dns" in ctf_artifacts.ARTIFACT_TOOLS


def test_dns_tool_survives_garbage_on_port_53():
    data = _pcap([_ethernet(_ipv4("10.0.0.5", "10.0.0.53", _udp(40000, 53, b"\xc0\xc0garbage")))])
    result = inspect_bytes(data, "dns", {})
    assert result["names"] == [] and result["unparsed_dns_payloads"] == 1


def test_zip_list_and_read_work_above_the_structure_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(ctf_artifacts, "MAX_ARTIFACT", 4096)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        archive.writestr("big.bin", bytes(range(256)) * 64)
        archive.writestr("note.txt", "hello")
    (tmp_path / "a.zip").write_bytes(buffer.getvalue())
    listed = inspect_file(tmp_path, "a.zip", "zip_list")
    assert [member["name"] for member in listed["members"]] == ["big.bin", "note.txt"]
    assert inspect_file(tmp_path, "a.zip", "zip_read", {"member": "note.txt"})["utf8"] == "hello"
    with pytest.raises(ValueError, match="max_bytes"):
        inspect_file(tmp_path, "a.zip", "zip_read", {"member": "big.bin", "max_bytes": 100})
