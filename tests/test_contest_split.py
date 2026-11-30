"""Stage C of docs/plans/2026-11-29-u25-countermeasures.md: runs linked to a live board get cards."""
import json
import sqlite3
import sys
import threading
import time
from datetime import UTC, datetime, timedelta

import pytest

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_contest import ContestBoard, contest_is_live, ensure_competition_split
from metis.core.ctf_knowledge import KnowledgeBase
from metis.core.run_lock import run_lock

CARDS = """# sample
### [Network] 独自プロトコルの検査値を計算して偽のフレームを作る
- 見分け方: pcap に独自のバイナリプロトコルがあり、末尾に 2 バイトの検査値が付いている。
- 解法: 既知の CRC-16 の多項式と初期値を総当たりし、全フレームで一致する組を選ぶ。
- 落とし穴: 初期値がフレームごとに変わることがある。
"""


def iso(delta_hours: float) -> str:
    return (datetime.now(UTC) + timedelta(hours=delta_hours)).isoformat()


@pytest.fixture
def state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    library = tmp_path / "kb"
    library.mkdir()
    (library / "cards.md").write_text(CARDS, encoding="utf-8")
    monkeypatch.setenv("METIS_REFERENCE_KB", str(library))
    monkeypatch.delenv("METIS_KB_PROFILE", raising=False)
    monkeypatch.delenv("METIS_CVE_SEARCH", raising=False)
    database = tmp_path / ".metis-state" / "metis.sqlite"
    note = tmp_path / "frames.pcap"
    note.write_bytes(b"x")
    session = CodexSession(database)

    def run(split: str = "unlisted") -> str:
        return session.intake(title="独自プロトコル", description="独自のバイナリプロトコルの検査値を偽造する",
                              paths=[note], categories=["forensics"], evaluation_split=split)["run_id"]

    return database, session, run


def board_with(database, ends: str | None, *, via_new: bool = True) -> tuple[ContestBoard, str]:
    board = ContestBoard(database)
    if via_new:
        contest_id = board.new("https://ctf.example.invalid", "Example", ends=ends)["contest_id"]
    else:
        contest_id = board.create({"name": "Example"})["contest_id"]
    board.add(contest_id, [{"challenge_id": "25", "title": "独自プロトコル", "category": "network"},
                           {"challenge_id": "26", "title": "別の問題", "category": "web"}])
    return board, contest_id


def split_of(session: CodexSession, run_id: str) -> str:
    return session.context(run_id)["evaluation_split"]


def test_contest_new_ends_relabels_linked_run_and_brief_has_cards(state):
    database, session, run = state
    run_id = run()
    assert KnowledgeBase(database).brief_for_run(run_id)["reference"] == []
    board, contest_id = board_with(database, iso(4))
    linked = board.update(contest_id, "25", {"run_id": run_id})
    assert "split_error" not in linked and "warnings" not in linked
    assert split_of(session, run_id) == "competition"
    brief = KnowledgeBase(database).brief_for_run(run_id)
    assert brief["split"] == "competition" and brief["reference"]


def test_configure_ends_after_contest_new(state):
    database, session, run = state
    board, contest_id = board_with(database, None)
    result = board.configure(contest_id, {"ends": iso(2)})
    assert result["ends_at"] and contest_is_live(board._contest(contest_id))
    run_id = run()
    board.update(contest_id, "25", {"run_id": run_id})
    assert split_of(session, run_id) == "competition"
    cleared = board.configure(contest_id, {"ends": None})
    assert cleared["ends_at"] is None and not contest_is_live(board._contest(contest_id))


@pytest.mark.parametrize("value", ["2026-11-29T18:00:00", "tomorrow", "", 12])
def test_end_time_must_be_iso_with_zone(state, value):
    database, _, _ = state
    board, contest_id = board_with(database, None)
    with pytest.raises(ValueError):
        board.configure(contest_id, {"ends": value})


def test_past_ends_and_end_before_start_are_refused(state):
    database, _, _ = state
    with pytest.raises(ValueError, match="past"):
        ContestBoard(database).new("https://ctf.example.invalid", "Example", ends=iso(-1))
    board = ContestBoard(database)
    contest_id = board.create({"name": "Timed", "starts_at": time.time() + 7200})["contest_id"]
    with pytest.raises(ValueError, match="follow start"):
        board.configure(contest_id, {"ends": iso(1)})


def test_no_end_time_keeps_unlisted_and_warns(state):
    database, session, run = state
    board, contest_id = board_with(database, None)
    run_id = run()
    linked = board.update(contest_id, "25", {"run_id": run_id})
    assert split_of(session, run_id) == "unlisted"
    assert "no end time" in linked["warnings"][0]


def test_ended_contest_and_labelled_runs_are_left_alone(state):
    database, session, run = state
    board, contest_id = board_with(database, None, via_new=False)
    with sqlite3.connect(database) as db:
        db.execute("UPDATE ctf_contests SET ends=? WHERE contest_id=?", (time.time() - 60, contest_id))
    run_id = run()
    board.update(contest_id, "25", {"run_id": run_id})
    assert split_of(session, run_id) == "unlisted"
    live_board, live_id = board_with(database, iso(3))
    for split in ("practice", "heldout"):
        labelled = run(split)
        live_board.update(live_id, "26", {"run_id": labelled})
        assert split_of(session, labelled) == split


def test_link_written_directly_is_relabelled_by_any_read_path(state):
    database, session, run = state
    _, contest_id = board_with(database, iso(3))
    for reader in ("brief", "search"):
        run_id = run()
        with sqlite3.connect(database) as db:  # a link made before this change existed
            db.execute("UPDATE ctf_contest_challenges SET run_id=? WHERE contest_id=? AND challenge_id='25'",
                       (run_id, contest_id))
        knowledge = KnowledgeBase(database)
        if reader == "brief":
            assert knowledge.brief_for_run(run_id)["split"] == "competition"
        else:  # `memory search --run --reference` without any brief
            assert knowledge.reference_for_run(run_id, title="", text="独自プロトコルの検査値")
        assert split_of(session, run_id) == "competition"


def test_held_run_lock_does_not_block_or_raise(state):
    database, session, run = state
    _, contest_id = board_with(database, iso(3))
    run_id = run()
    with sqlite3.connect(database) as db:
        db.execute("UPDATE ctf_contest_challenges SET run_id=? WHERE contest_id=? AND challenge_id='25'",
                   (run_id, contest_id))
    holding, release = threading.Event(), threading.Event()

    def hold() -> None:
        with run_lock(database, run_id):
            holding.set()
            release.wait(10)

    worker = threading.Thread(target=hold)
    worker.start()
    try:
        holding.wait(5)
        started = time.monotonic()
        error = ensure_competition_split(database, run_id, lock_timeout=0.3)
        assert error and "TimeoutError" in error and time.monotonic() - started < 3
        knowledge = KnowledgeBase(database)
        cards = knowledge.reference_for_run(run_id, title="", text="独自プロトコル")
        assert cards == [] and knowledge.ensure_split(run_id)  # tried once, reported, did not raise
    finally:
        release.set()
        worker.join()
    assert split_of(session, run_id) == "unlisted"


def test_update_keeps_the_link_when_relabel_fails(state, monkeypatch):
    database, _, run = state
    board, contest_id = board_with(database, iso(3))
    run_id = run()

    import metis.core.run_lock as locks

    def busy(*args, **kwargs):
        raise TimeoutError("run lock is busy")

    monkeypatch.setattr(locks, "run_lock", busy)
    linked = board.update(contest_id, "25", {"run_id": run_id})
    assert linked["run_id"] == run_id and "TimeoutError" in linked["split_error"]


def test_database_without_a_board(tmp_path):
    assert ensure_competition_split(tmp_path / "empty.sqlite", "0" * 32) is None


def test_cli_contest_new_ends(state, monkeypatch, capsys):
    database, _, _ = state
    monkeypatch.setattr(sys, "argv", ["metis", "contest", "--database", str(database), "new",
                                      "https://ctf.example.invalid", "--ends", iso(5)])
    assert main() == 0
    output = json.loads(capsys.readouterr().out)
    assert output["ends_at"] > time.time()
