"""scripts/migrate.py: pack a checkout for another machine and restore its extras."""
import json
import tarfile
from pathlib import Path

import pytest

from scripts import migrate


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("METIS_ANSWER_VAULT", raising=False)
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    root = tmp_path / "work" / "METIS"
    for relative, text in {"README.md": "metis", ".metis-state/metis.sqlite": "db",
                           ".claude/settings.local.json": "{}", ".venv/bin/python": "x",
                           ".metis-cache/uv/blob": "x", ".claude/worktrees/w/file": "x",
                           "src/metis/__pycache__/a.pyc": "x", "src/metis/a.py": "print()"}.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return root, home


def test_claude_memory_is_keyed_by_the_absolute_path(checkout):
    root, home = checkout
    # Same rule as ~/.claude/projects/-Users-me-personal-METIS: every non-alphanumeric becomes "-".
    assert migrate.claude_memory(Path("/Users/me.x/my proj/METIS")) == \
        home / ".claude" / "projects" / "-Users-me-x-my-proj-METIS" / "memory"
    assert root.name == "METIS"


def test_pack_keeps_state_and_drops_rebuildable_dirs(checkout):
    root, home = checkout
    vault = home / ".local/share/metis/answers.json"
    vault.parent.mkdir(parents=True)
    vault.write_text('{"a": "flag{x}"}')
    memory = migrate.claude_memory(root)
    memory.mkdir(parents=True)
    (memory / "MEMORY.md").write_text("- note")
    out = home / "m.tgz"
    result = migrate.pack(root, out, with_vault=True, with_memory=True)
    assert result["extras"] == ["answer vault", "Claude Code memory"]
    assert oct(out.stat().st_mode & 0o777) == "0o600"
    with tarfile.open(out) as archive:
        names = set(archive.getnames())
    assert {"METIS/README.md", "METIS/.metis-state/metis.sqlite", "METIS/.claude/settings.local.json",
            "METIS/src/metis/a.py", "METIS/.migration-extras/answers.json",
            "METIS/.migration-extras/claude-memory/MEMORY.md"} <= names
    assert not any(part in name for name in names
                   for part in (".venv", ".metis-cache", "worktrees", "__pycache__"))
    assert not (root / ".migration-extras").exists()


def test_pack_refuses_an_archive_inside_the_checkout(checkout):
    root, _home = checkout
    with pytest.raises(SystemExit):
        migrate.pack(root, root / "inside.tgz", with_vault=False, with_memory=False)


def test_restore_rekeys_memory_to_the_new_path_and_removes_extras(checkout, tmp_path):
    root, home = checkout
    extras = root / ".migration-extras"
    (extras / "claude-memory").mkdir(parents=True)
    (extras / "claude-memory" / "MEMORY.md").write_text("- moved")
    (extras / "answers.json").write_text(json.dumps({"k": "v"}))
    result = migrate.restore(root, force=False)
    assert (migrate.claude_memory(root) / "MEMORY.md").read_text() == "- moved"
    vault = home / ".local/share/metis/answers.json"
    assert vault.read_text() == '{"k": "v"}' and oct(vault.stat().st_mode & 0o777) == "0o600"
    assert result["extras_removed"] is True and not extras.exists()


def test_restore_does_not_overwrite_without_force(checkout):
    root, home = checkout
    vault = home / ".local/share/metis/answers.json"
    vault.parent.mkdir(parents=True)
    vault.write_text("existing")
    extras = root / ".migration-extras"
    extras.mkdir()
    (extras / "answers.json").write_text("incoming")
    result = migrate.restore(root, force=False)
    assert vault.read_text() == "existing" and result["skipped"] and extras.exists()
    assert migrate.restore(root, force=True)["extras_removed"] is True
    assert vault.read_text() == "incoming"


def test_restore_without_extras_is_a_no_op(checkout):
    root, _home = checkout
    assert migrate.restore(root, force=False)["restored"] == []
    assert Path(root / "README.md").exists()
