"""Answer-free personal solve results and the unlisted-run audit."""
import hashlib
import json
import sys

import pytest

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_contest import ContestBoard
from metis.core.ctf_writeup import WriteupBook, WriteupInput
from metis.evaluation.personal_results import export, site_metadata, unlisted_audit

ANSWER = "FLAG_personal_results_secret"
PAGE = ("Calendar\nTopic:\nOld\nReleased:\nJan 1, 2026\n9 solves\nWeb\nEasy\n"
        "Dialog\nNOP Variant\nTopic:\nx86\nReleased:\nJul 21, 2026\n1,074 solves\nRev\nMisc\nMedium\n5.0\nby\nx\n")


def test_site_metadata_takes_the_dialog_and_skips_extra_tags():
    assert site_metadata(PAGE) == {"site_difficulty": "Medium", "site_topic": "x86",
                                   "released": "2026-07-21", "site_solves": 1074}
    assert site_metadata("no metadata here") == {}


@pytest.fixture
def state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    database = tmp_path / ".metis-state" / "metis.sqlite"
    session = CodexSession(database)
    note = tmp_path / "a.txt"
    note.write_text("x")
    solved = session.intake(title="NOP Variant - AlpacaHack", description=PAGE, paths=[note],
                            categories=["rev"], commitment=hashlib.sha256(ANSWER.encode()).hexdigest())["run_id"]
    assert session.submit(solved, ANSWER)["verified"] is True
    duplicate = session.intake(title="NOP Variant - AlpacaHack", description=PAGE, paths=[note])["run_id"]
    scratch = session.intake(title="smoke", description="d", paths=[note])["run_id"]
    board = ContestBoard(database)
    contest_id = board.create({"name": "AlpacaHack Daily", "format": "jeopardy"})["contest_id"]
    board.add(contest_id, [{"challenge_id": "nop-variant", "title": "NOP Variant", "category": "rev"},
                           {"challenge_id": "open", "title": "Unsolved", "category": "web"}])
    board.update(contest_id, "nop-variant", {"run_id": solved, "state": "solved", "official_verified": True})
    WriteupBook(database).save(contest_id, "nop-variant",
                               WriteupInput(summary="NOP の別表現を探す問題（テスト）。", flag=ANSWER, run_id=solved))
    return database, solved, duplicate, scratch


def test_export_rows_summary_and_no_answers(state):
    database, _, _, _ = state
    result = export(database)
    dumped = json.dumps(result)
    assert ANSWER not in dumped and hashlib.sha256(ANSWER.encode()).hexdigest() not in dumped
    rows = {row["challenge_id"]: row for row in result["rows"]}
    row = rows["nop-variant"]
    assert row["writeup"] is True and row["run_status"] == "solved" and row["site_difficulty"] == "Medium"
    assert row["released"] == "2026-07-21" and row["site_solves"] == 1074 and row["cards_used"] is None
    assert rows["open"]["run_status"] is None and rows["open"]["board_state"] == "queued"
    summary = result["summary"]["AlpacaHack Daily"]
    assert summary["challenges"] == 2 and summary["solved_verified"] == 1
    assert summary["by_site_difficulty"]["Medium"]["solved"] == 1
    assert any("idle" in caveat for caveat in result["caveats"])


def test_unlisted_audit_and_relabel(state, monkeypatch, capsys):
    database, solved, duplicate, scratch = state
    groups = unlisted_audit(database)
    assert groups["solved_with_writeup"] == [solved]
    assert groups["duplicate_of_solved"] == [duplicate] and groups["unsolved_or_scratch"] == [scratch]
    monkeypatch.setattr(sys, "argv", ["metis", "contest", "--database", str(database), "audit-unlisted", "--relabel"])
    assert main() == 0
    output = json.loads(capsys.readouterr().out)
    assert output["relabelled_practice"] == 1
    assert CodexSession(database).context(solved)["evaluation_split"] == "practice"
    assert CodexSession(database).context(duplicate)["evaluation_split"] == "unlisted"
    monkeypatch.setattr(sys, "argv", ["metis", "contest", "--database", str(database), "results",
                                      "--no-prerequisites"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["rows"][0]["evaluation_split"] == "practice"


def test_export_includes_card_logs(state):
    import sqlite3
    database, solved, _, _ = state
    with sqlite3.connect(database) as db:
        db.execute("INSERT INTO munin_cards(payload,category,title,summary,conditions,failure_reason,outcome,"
                   "source_split,digest,created) VALUES ('{}','rev','t','s','c','','success','practice','d',0)")
        card_id = db.execute("SELECT id FROM munin_cards").fetchone()[0]
    from metis.core.ctf_knowledge import KnowledgeBase
    knowledge = KnowledgeBase(database)
    with sqlite3.connect(database) as db:
        db.execute("INSERT INTO munin_card_exposures VALUES (?,?,?,0)", (solved, card_id, "memory_search"))
    knowledge.record_use(solved, card_id, "helped")
    result = export(database, prerequisites=False)
    row = next(row for row in result["rows"] if row["challenge_id"] == "nop-variant")
    assert row["cards_offered"] == [card_id] and row["cards_used"] == [{"card_id": card_id, "verdict": "helped"}]
    assert result["summary"]["AlpacaHack Daily"]["cards_helped_runs"] == 1
    assert next(r for r in result["rows"] if r["challenge_id"] == "open")["cards_used"] is None
