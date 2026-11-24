"""Issue #182: disassemble pages with run-time addresses, larger PCAPNG files, pdf_text fallback hint."""
import struct

import pytest

from metis.core import ctf_artifacts
from metis.core.ctf_artifacts import inspect_bytes, inspect_file


def _elf_with_load(code: bytes) -> bytes:
    ident = b"\x7fELF" + bytes([2, 1, 1, 0]) + b"\x00" * 8
    total = 64 + 56 + len(code)
    header = ident + struct.pack("<HHIQQQIHHHHHH", 2, 62, 1, 0x400078, 64, 0, 0, 64, 56, 1, 64, 0, 0)
    phdr = struct.pack("<IIQQQQQQ", 1, 5, 0, 0x400000, 0x400000, total, total, 0x1000)
    return header + phdr + code


def test_disassemble_pages_with_elf_addresses(tmp_path):
    code = b"\x90" * 300 + b"\xc3"
    (tmp_path / "bin").write_bytes(_elf_with_load(code))
    first = inspect_file(tmp_path, "bin", "disassemble", {"offset": 120, "count": 100})
    assert first["instructions"][0]["address"] == "0x400078"
    assert len(first["instructions"]) == 100 and first["next_offset"] == 220 and first["more_instructions"]
    second = inspect_file(tmp_path, "bin", "disassemble", {"offset": first["next_offset"], "count": 1000})
    assert second["instructions"][0]["address"] == hex(0x400078 + 100)
    assert second["instructions"][-1]["mnemonic"] == "ret" and not second["more_instructions"]
    by_vaddr = inspect_file(tmp_path, "bin", "disassemble", {"vaddr": 0x400078 + 300, "count": 1})
    assert by_vaddr["file_offset"] == 420 and by_vaddr["instructions"][0]["mnemonic"] == "ret"
    with pytest.raises(ValueError, match="loadable ELF segment"):
        inspect_file(tmp_path, "bin", "disassemble", {"vaddr": 0x10})
    (tmp_path / "raw").write_bytes(b"\x90\x90\xc3")
    assert inspect_file(tmp_path, "raw", "disassemble")["instructions"][0]["address"] == "0x0"


def test_disassemble_address_alone_starts_at_that_address(tmp_path):
    (tmp_path / "bin").write_bytes(_elf_with_load(b"\x90" * 300 + b"\xc3"))
    by_address = inspect_file(tmp_path, "bin", "disassemble", {"address": 0x400078 + 300, "count": 1})
    assert by_address["file_offset"] == 420 and by_address["instructions"][0]["mnemonic"] == "ret"
    assert by_address["instructions"][0]["address"] == hex(0x400078 + 300)
    with pytest.raises(ValueError, match="loadable ELF segment"):
        inspect_file(tmp_path, "bin", "disassemble", {"address": 0x10})
    # With an explicit offset, address only labels the window (unchanged behaviour).
    labelled = inspect_file(tmp_path, "bin", "disassemble", {"offset": 120, "address": 0x1000, "count": 1})
    assert labelled["file_offset"] == 120 and labelled["instructions"][0]["address"] == "0x1000"
    # Raw blobs keep address as the label base for a window starting at offset 0.
    (tmp_path / "raw").write_bytes(b"\x90\x90\xc3")
    raw = inspect_file(tmp_path, "raw", "disassemble", {"address": 0x8000})
    assert raw["file_offset"] == 0 and raw["instructions"][0]["address"] == "0x8000"


def _pcapng(packets: int) -> bytes:
    def block(kind, body):
        length = 12 + len(body)
        return struct.pack("<II", kind, length) + body + struct.pack("<I", length)
    shb = block(0x0A0D0D0A, struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1))
    idb = block(1, struct.pack("<HHI", 1, 0, 65535))
    frame = b"\x00" * 14 + b"\x45" + b"\x00" * 19
    epb = block(6, struct.pack("<IIIII", 0, 0, 0, len(frame), len(frame)) + frame.ljust(36, b"\x00"))
    return shb + idb + epb * packets


def test_pcapng_with_more_than_4096_blocks_is_accepted():
    converted, _ = ctf_artifacts._pcapng_to_classic(_pcapng(6000), 10_000)
    assert len(converted) > 24 + 6000 * 16


def test_pdf_text_without_host_helper_points_to_the_sandbox(monkeypatch):
    monkeypatch.setattr(ctf_artifacts, "PDFTOTEXT_PATHS", ())
    with pytest.raises(ValueError, match="inside the sandbox"):
        inspect_bytes(b"%PDF-1.4\n%%EOF\n", "pdf_text", {})
