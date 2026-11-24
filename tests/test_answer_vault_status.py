"""Issue #161: doctor reports whether the answer vault is writable."""
import json
import sys

from metis.cli import main
from metis.core.answer_vault import vault_status


def test_writable_vault_is_reported_and_left_untouched(tmp_path):
    target = tmp_path / "metis" / "answers.json"
    status = vault_status(target)
    assert status == {"path": str(target), "writable": True}
    assert not target.exists() and list(target.parent.iterdir()) == []


def test_unwritable_vault_gives_a_hint(tmp_path):
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o500)
    try:
        status = vault_status(locked / "answers.json")
    finally:
        locked.chmod(0o700)
    assert status["writable"] is False
    assert "METIS_ANSWER_VAULT" in status["hint"] and "allowWrite" in status["hint"]


def test_doctor_includes_answer_vault(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("METIS_ANSWER_VAULT", str(tmp_path / "vault" / "answers.json"))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["metis", "doctor"])
    main()
    report = json.loads(capsys.readouterr().out)
    assert report["answer_vault"] == {"path": str(tmp_path / "vault" / "answers.json"), "writable": True}
