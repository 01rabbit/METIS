"""Issue #164: recall status is explicit, unlisted runs can be relabelled, sequels are linked."""
import json
import sys

import pytest

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_contest import ContestBoard
from metis.core.ctf_knowledge import KnowledgeBase, title_stem
from metis.core.ctf_writeup import WriteupBook, WriteupInput


@pytest.mark.parametrize(("title", "stem"), [
    ("Greetings i18n 2", "greetings i18n"), ("greetings-i18n", "greetings i18n"),
    ("Secret Table 3", "secret table"), ("true or false", "true or false"),
    ("what is my pointer 4", "what is my pointer"), ("Alpaca Rangers II", "alpaca rangers"),
    ("RFC100008", "rfc100008"),
])
def test_title_stem(title, stem):
    assert title_stem(title) == stem


def _intake(session, tmp_path, title, split):
    note = tmp_path / f"{title.replace(' ', '_')}.txt"
    note.write_text("statement")
    return session.intake(title=title, description="d", paths=[note], categories=["web"],
                          evaluation_split=split)["run_id"]


@pytest.fixture
def series(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    database = tmp_path / ".metis-state" / "metis.sqlite"
    session = CodexSession(database)
    prequel = _intake(session, tmp_path, "Greetings i18n", "practice")
    board = ContestBoard(database)
    contest_id = board.create({"name": "daily", "format": "jeopardy"})["contest_id"]
    board.add(contest_id, [{"challenge_id": "greetings-i18n", "title": "Greetings i18n", "category": "web"},
                           {"challenge_id": "other", "title": "Other Problem", "category": "web"}])
    book = WriteupBook(database)
    book.save(contest_id, "greetings-i18n", WriteupInput(summary="前作の解法メモ（テスト）。", run_id=prequel))
    book.save(contest_id, "other", WriteupInput(summary="無関係な問題のメモ（テスト）。"))
    return database, session


def test_practice_sequel_sees_prequel_writeup(series, tmp_path):
    database, session = series
    sequel = _intake(session, tmp_path, "Greetings i18n 2", "practice")
    knowledge = KnowledgeBase(database)
    related = knowledge.related_writeups(sequel, "Greetings i18n 2")
    assert [item["challenge_id"] for item in related] == ["greetings-i18n"]
    assert related[0]["path"].endswith(".md")
    assert knowledge.related_writeups(sequel, "Totally Different") == []
    assert knowledge.recall_status(sequel) == {"enabled": True, "split": "practice"}


@pytest.mark.parametrize("split", ["unlisted", "heldout"])
def test_unlisted_and_heldout_runs_never_see_related_writeups(series, tmp_path, split):
    database, session = series
    run_id = _intake(session, tmp_path, "Greetings i18n 2", split)
    knowledge = KnowledgeBase(database)
    assert knowledge.related_writeups(run_id, "Greetings i18n 2") == []
    status = knowledge.recall_status(run_id)
    assert status["split"] == split
    if split == "unlisted":
        assert status["enabled"] is False and f"metis codex split {run_id} practice" in status["hint"]


def test_split_relabel_rules(series, tmp_path):
    _, session = series
    unlisted = _intake(session, tmp_path, "Some Run", "unlisted")
    assert session.set_split(unlisted, "practice") == {"run_id": unlisted, "evaluation_split": "practice",
                                                       "changed": True}
    assert session.set_split(unlisted, "practice")["changed"] is False
    with pytest.raises(ValueError, match="only unlisted"):
        session.set_split(unlisted, "competition")
    heldout = _intake(session, tmp_path, "Held Run", "heldout")
    with pytest.raises(ValueError, match="held-out"):
        session.set_split(heldout, "practice")
    with pytest.raises(ValueError, match="practice or competition"):
        session.set_split(unlisted, "heldout")


def test_cli_split_and_context_report_recall(series, tmp_path, monkeypatch, capsys):
    database, session = series
    run_id = _intake(session, tmp_path, "CLI Run", "unlisted")
    base = ["metis", "codex", "--database", str(database)]
    monkeypatch.setattr(sys, "argv", [*base, "context", run_id])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["memory_recall"]["enabled"] is False
    monkeypatch.setattr(sys, "argv", [*base, "split", run_id, "practice"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["changed"] is True
    monkeypatch.setattr(sys, "argv", [*base, "context", run_id])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["memory_recall"] == {"enabled": True, "split": "practice"}
