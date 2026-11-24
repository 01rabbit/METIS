"""Notes on immutable cards: shown in normal searches, never inside frozen held-out snapshots."""
import hashlib
import json
import sys

import pytest

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_knowledge import KnowledgeBase, TechniqueCard


@pytest.fixture
def kb(tmp_path):
    database = tmp_path / "state" / "metis.sqlite"
    note = tmp_path / "s.txt"
    note.write_text("x")
    session = CodexSession(database)
    answer = "FLAG_card_notes_source"
    source = session.intake(title="vm crackme", description="custom bytecode VM", paths=[note],
                            categories=["rev"], evaluation_split="practice",
                            commitment=hashlib.sha256(answer.encode()).hexdigest())["run_id"]
    assert session.submit(source, answer)["verified"] is True
    knowledge = KnowledgeBase(database)
    card = knowledge.remember(TechniqueCard(
        title="Disassemble by ELF virtual address", category="rev", outcome="success",
        summary="Ask the disassembler for the run-time address instead of converting file offsets by hand.",
        conditions="A tool window starts at the wrong place for a known function address.", source_run_id=source))
    practice = session.intake(title="vm crackme 2", description="custom bytecode VM", paths=[note],
                              categories=["rev"], evaluation_split="practice")["run_id"]
    heldout = session.intake(title="other vm", description="custom bytecode VM", paths=[note],
                             categories=["rev"], evaluation_split="heldout",
                             commitment=hashlib.sha256(b"FLAG_other").hexdigest())["run_id"]
    knowledge.freeze_for_heldout(heldout, [card["id"]])
    return database, knowledge, card["id"], practice, heldout


def test_note_shows_in_search_but_not_in_heldout_snapshot(kb):
    _, knowledge, card_id, practice, heldout = kb
    before = knowledge.search_for_run(heldout, "bytecode VM")
    result = knowledge.annotate(card_id, "  The disassemble address bug is fixed (#188); address alone now works.  ")
    assert result["note"].startswith("The disassemble")
    found = knowledge.search_for_run(practice, "disassembler address", category="rev")
    assert [item["id"] for item in found] == [card_id]
    assert [note["note"] for note in found[0]["notes"]] == [result["note"]]
    after = knowledge.search_for_run(heldout, "bytecode VM")
    assert after == before and "notes" not in after[0]


def test_note_rejects_bad_input(kb):
    _, knowledge, card_id, _, _ = kb
    with pytest.raises(ValueError, match="unknown card"):
        knowledge.annotate(9999, "fixed upstream")
    with pytest.raises(ValueError, match="5 to 500"):
        knowledge.annotate(card_id, "x")
    with pytest.raises(ValueError, match="flag-shaped"):
        knowledge.annotate(card_id, "the answer was ctf{abc}")


def test_cli_note(kb, monkeypatch, capsys):
    database, _, card_id, _, _ = kb
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(database), "note", str(card_id),
                                      "Fixed in #188"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["card_id"] == card_id
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(database), "search", "disassembler"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["cards"][0]["notes"][0]["note"] == "Fixed in #188"
