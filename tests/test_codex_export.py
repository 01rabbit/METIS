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
    # A missing directory outside work/ is still refused, with a message that says how to fix it.
    with pytest.raises(ValueError, match="created automatically"):
        session.export(run_id, name, tmp_path / "missing")
    assert not (tmp_path / "missing").exists()


def test_export_into_state_work_directory_is_allowed(tmp_path):
    session, run_id, data = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    work = tmp_path / "state" / "work" / "rev"
    work.mkdir(parents=True)
    result = session.export(run_id, name, work)
    assert result["ok"] and (work / name).read_bytes() == data


def test_export_creates_a_missing_directory_under_work(tmp_path):
    session, run_id, data = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    target = tmp_path / "state" / "work" / "rev" / "nested"
    result = session.export(run_id, name, target)
    assert result["ok"] and (target / name).read_bytes() == data
    # Lexical tricks do not reach outside work/: this resolves into the state directory itself.
    with pytest.raises(ValueError):
        session.export(run_id, name, tmp_path / "state" / "work" / ".." / "x")
    assert not (tmp_path / "state" / "x").exists()


def test_cli_export_reports_why_it_refused(tmp_path, monkeypatch, capsys):
    import sys

    from metis.cli import main
    session, run_id, _ = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    monkeypatch.setattr(sys, "argv", ["metis", "codex", "--database", str(session.database), "export", run_id, name,
                                      "--to", str(tmp_path / "nowhere")])
    with pytest.raises(SystemExit):
        main()
    assert "created automatically" in capsys.readouterr().err


def test_export_does_not_create_directories_through_a_symlink_out_of_work(tmp_path):
    session, run_id, _ = _session(tmp_path)
    name = session.context(run_id)["challenge"]["artifacts"][0]
    work = tmp_path / "state" / "work"
    work.mkdir(parents=True, exist_ok=True)
    (work / "link").symlink_to(tmp_path / "state", target_is_directory=True)
    with pytest.raises(ValueError):
        session.export(run_id, name, work / "link" / "new")
    assert not (tmp_path / "state" / "new").exists()
