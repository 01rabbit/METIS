"""Issue #157 data: which cards a run was offered and whether they helped."""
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
    answer = "FLAG_card_usage_source"
    source = session.intake(title="secret table 2", description="blind SQL injection", paths=[note],
                            categories=["web"], evaluation_split="practice",
                            commitment=hashlib.sha256(answer.encode()).hexdigest())["run_id"]
    assert session.submit(source, answer)["verified"] is True
    knowledge = KnowledgeBase(database)
    card = knowledge.remember(TechniqueCard(
        title="Blind SQL injection by boolean response", category="web", outcome="success",
        summary="Compare page differences for true and false conditions to read data bit by bit.",
        conditions="A query parameter reaches SQL and the page differs by result.", source_run_id=source))
    practice = session.intake(title="secret table 3", description="blind SQL injection", paths=[note],
                              categories=["web"], evaluation_split="practice")["run_id"]
    unlisted = session.intake(title="secret table 3", description="blind SQL injection", paths=[note],
                              categories=["web"])["run_id"]
    return database, knowledge, card["id"], practice, unlisted


def test_offered_cards_are_logged_and_use_is_recorded(kb):
    _, knowledge, card_id, practice, unlisted = kb
    offered = knowledge.search_for_run(practice, "blind SQL injection", category="web", source="memory_search")
    assert [item["id"] for item in offered] == [card_id]
    assert knowledge.search_for_run(unlisted, "blind SQL injection", category="web") == []
    assert knowledge.usage(unlisted) == {"offered": [], "used": []}
    assert knowledge.record_use(practice, card_id, "helped", "used the bit-by-bit loop") == {
        "run_id": practice, "card_id": card_id, "verdict": "helped", "offered": True}
    knowledge.record_use(practice, card_id, "not_helpful")
    assert knowledge.usage(practice) == {"offered": [card_id],
                                         "used": [{"card_id": card_id, "verdict": "not_helpful", "offered": True}]}


def test_use_without_offer_is_marked_and_bad_input_refused(kb):
    _, knowledge, card_id, _, unlisted = kb
    assert knowledge.record_use(unlisted, card_id, "not_applicable")["offered"] is False
    with pytest.raises(ValueError, match="verdict"):
        knowledge.record_use(unlisted, card_id, "maybe")
    with pytest.raises(ValueError, match="unknown card"):
        knowledge.record_use(unlisted, 9999, "helped")
    with pytest.raises(ValueError, match="300"):
        knowledge.record_use(unlisted, card_id, "helped", "x" * 301)


def test_cli_search_run_used_usage(kb, monkeypatch, capsys):
    database, _, card_id, practice, _ = kb
    base = ["metis", "memory", "--database", str(database)]
    monkeypatch.setattr(sys, "argv", [*base, "search", "blind SQL injection", "--category", "web", "--run", practice])
    assert main() == 0
    assert [item["id"] for item in json.loads(capsys.readouterr().out)["cards"]] == [card_id]
    monkeypatch.setattr(sys, "argv", [*base, "used", practice, str(card_id), "--verdict", "helped"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["offered"] is True
    monkeypatch.setattr(sys, "argv", [*base, "usage", practice])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["used"] == [{"card_id": card_id, "verdict": "helped", "offered": True}]
