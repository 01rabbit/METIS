"""`metis codex export` copies a declared artifact out for host-side static tools."""
import hashlib
import stat

import pytest

from metis.core.codex_session import CodexSession


def _session(tmp_path):
    source = tmp_path / "chall.bin"
    source.write_bytes(b"\x7fELF" + bytes(range(256)) * 40)
    database = tmp_path / "state" / "metis.sqlite"
    session = CodexSession(database)
    run_id = session.intake(title="export", description="static copy", paths=[source])["run_id"]
    return session, run_id, source.read_bytes()


def test_export_copies_bytes_without_exec_bit_and_logs_evidence(tmp_path):
    session, run_id, data = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    out = tmp_path / "scratch"
    out.mkdir()
    result = session.export(run_id, name, out)
    assert result["ok"] and "_evidence_sequence" in result
    copied = out / name
    assert result["result"] == {"path": str(copied.resolve()), "size": len(data),
                                "sha256": hashlib.sha256(data).hexdigest()}
    assert copied.read_bytes() == data
    assert stat.S_IMODE(copied.stat().st_mode) == 0o600
    assert session.context(run_id)["status"] == "planning"
    # A second export does not overwrite the first copy.
    again = session.export(run_id, name, out)
    assert not again["ok"] and again["error"] == "export failed"


def test_export_refuses_undeclared_names_and_state_directory(tmp_path):
    session, run_id, _ = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    out = tmp_path / "scratch"
    out.mkdir()
    with pytest.raises(ValueError, match="declared scope"):
        session.export(run_id, "../metis.sqlite", out)
    with pytest.raises(ValueError, match="outside the METIS state directory"):
        session.export(run_id, name, tmp_path / "state")
    with pytest.raises(FileNotFoundError):
        session.export(run_id, name, tmp_path / "missing")


def test_export_into_state_work_directory_is_allowed(tmp_path):
    session, run_id, data = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    work = tmp_path / "state" / "work" / "rev"
    work.mkdir(parents=True)
    result = session.export(run_id, name, work)
    assert result["ok"] and (work / name).read_bytes() == data
