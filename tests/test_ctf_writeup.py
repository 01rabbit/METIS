import hashlib
import json
import sys
from pathlib import Path

import pytest

from metis.cli import main
from metis.core.codex_session import CodexSession
from metis.core.ctf_contest import ContestBoard
from metis.core.ctf_writeup import WriteupBook, WriteupInput

ANSWER = "FLAG_writeup_mock_answer"


@pytest.fixture
def solved(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    database = tmp_path / ".metis-state" / "metis.sqlite"
    session = CodexSession(database)
    note = tmp_path / "cipher.txt"
    note.write_text("Uryyb")
    run_id = session.intake(title="Easy Cipher", description="decode", paths=[note], categories=["crypto"],
                            evaluation_split="practice",
                            commitment=hashlib.sha256(ANSWER.encode()).hexdigest())["run_id"]
    assert session.submit(run_id, ANSWER)["verified"] is True
    board = ContestBoard(database)
    contest_id = board.create({"name": "ksnctf", "format": "jeopardy"})["contest_id"]
    board.add(contest_id, [{"challenge_id": "2", "title": "Easy Cipher", "category": "crypto", "points": 50},
                           {"challenge_id": "23", "title": "Villager B", "category": "pwn", "points": 450}])
    board.update(contest_id, "2", {"run_id": run_id, "state": "solved", "official_verified": True})
    work = tmp_path / ".metis-state" / "work"
    work.mkdir(parents=True)
    (work / "solve.py").write_text("print('rot13')\n")
    return database, contest_id, run_id


def _entry(run_id=None, **extra):
    return WriteupInput.model_validate({
        "summary": "ROT13で暗号化された文を復号する問題。",
        "analysis": "文字の出現頻度からシーザー系と判断した。",
        "solution": "```python\nimport codecs\nprint(codecs.decode(text, 'rot13'))\n```",
        "flag": ANSWER,
        "lessons": "まず古典暗号の総当たりを試す。",
        "tags": ["rot13", "classical"],
        "scripts": [".metis-state/work/solve.py"],
        "techniques": [
            {"title": "Classical shift cipher brute force", "category": "crypto",
             "summary": "Try all 26 Caesar shifts and pick readable English.",
             "conditions": "Ciphertext keeps letter case and spacing."},
            {"title": "Bad card", "category": "crypto", "summary": "The answer was " + ANSWER + "{x}",
             "conditions": "never"},
        ],
        **({"run_id": run_id} if run_id else {}), **extra})


def test_writeup_files_indexes_and_knowledge(solved, tmp_path):
    database, contest_id, _run_id = solved
    book = WriteupBook(database)
    result = book.save(contest_id, "2", _entry())
    path = Path(result["path"])
    assert path == Path("writeups/ksnctf/2-easy-cipher.md")
    text = path.read_text()
    # Issue #15: the answer lives in the vault; the write-up keeps a reference and the official check.
    assert ANSWER not in text and "`⟦answer:ksnctf/2-easy-cipher.md#flag⟧`" in text
    from metis.core.answer_vault import AnswerVault
    assert AnswerVault().get("ksnctf/2-easy-cipher.md#flag") == ANSWER
    assert result["answers_in_vault"] == 2  # the flag and the answer inside the refused card
    assert "解決済み（公式判定で正解" in text and "local_sha256_commitment" in text
    assert "## 解法" in text and "codecs.decode" in text
    assert "| 00-cipher.txt | 5 |" in text
    assert (tmp_path / "writeups/ksnctf/files/2/solve.py").read_text() == "print('rot13')\n"
    # Valid technique becomes a reusable card; the flag-bearing one is refused.
    stored = {item["title"]: item for item in result["techniques"]}
    assert stored["Classical shift cipher brute force"]["stored"] is True
    assert stored["Bad card"]["stored"] is False
    knowledge = Path("writeups/KNOWLEDGE.md").read_text()
    assert "Classical shift cipher brute force" in knowledge and "[出典](ksnctf/2-easy-cipher.md)" in knowledge
    assert ANSWER not in knowledge
    readme = Path("writeups/ksnctf/README.md").read_text()
    assert "1 / 2 問解決、50 点" in readme and "[WriteUP](2-easy-cipher.md)" in readme
    assert "| 23 | Villager B | pwn | 450 | 未着手 | - |" in readme
    assert "[ksnctf](ksnctf/README.md)" in Path("writeups/README.md").read_text()
    assert book.missing(contest_id)["solved_without_writeup"] == []


def test_save_keeps_evaluation_split_in_sync(solved):
    from metis.core.answer_vault import build_split

    database, contest_id, _run_id = solved
    book = WriteupBook(database)
    result = book.save(contest_id, "2", _entry())
    split_path = Path(result["evaluation_split"])
    assert split_path == Path("writeups/EVALUATION_SPLIT.json")
    recorded = json.loads(split_path.read_text(encoding="utf-8"))
    # save() must not leave EVALUATION_SPLIT.json stale: it equals a fresh rebuild.
    assert recorded == build_split(Path("writeups"))
    assert {"ctf": "ksnctf", "problem": "2", "writeup": "ksnctf/2-easy-cipher.md"} in recorded["practice"]


def test_unsolved_writeup_and_script_scope(solved):
    database, contest_id, _ = solved
    book = WriteupBook(database)
    progress = book.save(contest_id, "23", WriteupInput(summary="PIE有効のpwn。リモート検証待ち。"))
    assert "| 状態 | 未着手 |" in Path(progress["path"]).read_text()
    with pytest.raises(ValueError, match="scripts must be files"):
        book.save(contest_id, "23", WriteupInput(summary="スクリプト範囲の確認", scripts=["/etc/hosts"]))


def test_cli_writeup_save(solved, monkeypatch, capsys):
    database, contest_id, _ = solved
    payload = Path("entry.json")
    payload.write_text(json.dumps({"summary": "CLIからの保存テストです。", "flag": ANSWER}))
    monkeypatch.setattr(sys, "argv", ["metis", "writeup", "--database", str(database), "save", contest_id, "2",
                                      "--file", str(payload)])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["path"].endswith("2-easy-cipher.md")
    monkeypatch.setattr(sys, "argv", ["metis", "writeup", "--database", str(database), "missing", contest_id])
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["solved_without_writeup"] == []


def test_flag_is_checked_against_official_correct_submission(solved):
    import hmac as hmac_module
    import sqlite3
    database, contest_id, run_id = solved
    salt = "11" * 32
    WriteupBook(database)  # ensure tables
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS web_runs (run_id TEXT PRIMARY KEY, config TEXT NOT NULL, "
                   "state TEXT NOT NULL, forms TEXT NOT NULL, links TEXT NOT NULL, salt TEXT NOT NULL, "
                   "paused_until REAL NOT NULL DEFAULT 0)")
        db.execute("CREATE TABLE IF NOT EXISTS web_attempts (run_id TEXT NOT NULL, digest TEXT NOT NULL, "
                   "verdict TEXT NOT NULL, created REAL NOT NULL, attempts INTEGER NOT NULL DEFAULT 1, "
                   "PRIMARY KEY(run_id, digest))")
        db.execute("INSERT INTO web_runs VALUES (?,?,?,?,?,?,0)",
                   (run_id, json.dumps({"page_url": "https://ksnctf.sweetduet.info/problem/2"}), "{}", "[]", "[]", salt))
        digest = hmac_module.new(bytes.fromhex(salt), ANSWER.encode(), hashlib.sha256).hexdigest()
        db.execute("INSERT INTO web_attempts VALUES (?,?,?,?,1)", (run_id, digest, "correct", 1.0))
    book = WriteupBook(database)
    good = book.save(contest_id, "2", WriteupInput(summary="照合テスト（正しいflag）", flag=ANSWER))
    assert good["flag_check"] == "match"
    assert "| Flag照合 | 公式判定で正解した文字列と一致 |" in Path(good["path"]).read_text()
    bad = book.save(contest_id, "2", WriteupInput(summary="照合テスト（誤ったflag）", flag="FLAG_wrong"))
    assert bad["flag_check"] == "mismatch"
    assert book.save(contest_id, "23", WriteupInput(summary="未解決問題でのflag照合テスト", flag="FLAG_x"))["flag_check"] \
        == "unverifiable"


def test_slug_ids_are_not_duplicated_in_file_names(solved):
    database, contest_id, _ = solved
    board = ContestBoard(database)
    board.add(contest_id, [{"challenge_id": "base-16-32-64", "title": "base 16-32-64"}])
    book = WriteupBook(database)
    first = book.save(contest_id, "base-16-32-64", WriteupInput(summary="スラッグ形式のIDの確認です。"))
    assert Path(first["path"]).name == "base-16-32-64.md"
    import sqlite3
    old = Path(first["path"]).with_name("base-16-32-6-base-16-32-64.md")
    Path(first["path"]).rename(old)
    with sqlite3.connect(database) as db:  # simulate a write-up saved under the old naming
        db.execute("UPDATE ctf_writeups SET path=? WHERE challenge_id='base-16-32-64'", (str(old),))
    again = book.save(contest_id, "base-16-32-64", WriteupInput(summary="再保存で名前が揃うことの確認。"))
    assert Path(again["path"]).exists() and not old.exists()


def test_long_accepted_flag_is_stored_and_matched(solved):
    """Issue #163: a 1024-byte flag accepted by the platform must be storable and checkable."""
    import hmac as hmac_module
    import sqlite3
    database, contest_id, run_id = solved
    salt = "22" * 32
    long_flag = "Alpaca{" + "A" * 1016 + "}"
    assert len(long_flag) == 1024
    WriteupBook(database)
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS web_runs (run_id TEXT PRIMARY KEY, config TEXT NOT NULL, "
                   "state TEXT NOT NULL, forms TEXT NOT NULL, links TEXT NOT NULL, salt TEXT NOT NULL, "
                   "paused_until REAL NOT NULL DEFAULT 0)")
        db.execute("CREATE TABLE IF NOT EXISTS web_attempts (run_id TEXT NOT NULL, digest TEXT NOT NULL, "
                   "verdict TEXT NOT NULL, created REAL NOT NULL, attempts INTEGER NOT NULL DEFAULT 1, "
                   "PRIMARY KEY(run_id, digest))")
        db.execute("INSERT INTO web_runs VALUES (?,?,?,?,?,?,0)",
                   (run_id, json.dumps({"page_url": "https://ksnctf.sweetduet.info/problem/2"}), "{}", "[]", "[]", salt))
        digest = hmac_module.new(bytes.fromhex(salt), long_flag.encode(), hashlib.sha256).hexdigest()
        db.execute("INSERT INTO web_attempts VALUES (?,?,?,?,1)", (run_id, digest, "correct", 1.0))
    saved = WriteupBook(database).save(contest_id, "2", WriteupInput(summary="長い flag の照合テスト", flag=long_flag))
    assert saved["flag_check"] == "match"
    assert long_flag not in Path(saved["path"]).read_text()
    with pytest.raises(ValueError):
        WriteupInput(summary="上限を超える flag の拒否", flag="x" * 4097)


def test_indexes_keep_entries_from_other_databases(solved):
    """Issue: writeup save rebuilt README/KNOWLEDGE from a partial local DB and dropped committed entries."""
    database, contest_id, _run_id = solved
    root = Path("writeups")
    root.mkdir()
    (root / "README.md").write_text(
        "# CTF WriteUPs\n\n| CTF | 形式 | 解決 | 得点 | WriteUP |\n| --- | --- | --- | --- | --- |\n"
        "| [Other CTF](other-ctf/README.md) | jeopardy | 3 / 3 | 30 | 3 |\n"
        "| [ksnctf](ksnctf/README.md) | jeopardy | 0 / 9 | 0 | 0 |\n\n"
        "大会をまたいだ手法の一覧は [KNOWLEDGE.md](KNOWLEDGE.md) を参照。\n", encoding="utf-8")
    (root / "KNOWLEDGE.md").write_text(
        "# 手法ナレッジ（MUNIN）\n\n2 件の手法カード。\n\n## crypto\n\n"
        "### Classical shift cipher brute force（成功） — [出典](ksnctf/2-easy-cipher.md)\n\nstale summary\n\n"
        "- 適用条件: stale\n\n"
        "### Lattice trick from another machine（成功） — [出典](other-ctf/1.md)\n\nkept summary\n\n"
        "- 適用条件: kept\n\n## web\n\n### Foreign web card（失敗）\n\nweb summary\n\n- 適用条件: w\n",
        encoding="utf-8")
    book = WriteupBook(database)
    book.save(contest_id, "2", _entry())
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert "| [Other CTF](other-ctf/README.md) | jeopardy | 3 / 3 | 30 | 3 |" in readme
    assert "| [ksnctf](ksnctf/README.md) | jeopardy | 1 / 2 | 50 | 1 |" in readme
    assert readme.index("Other CTF") < readme.index("[ksnctf]")  # existing order is kept
    assert readme.count("[ksnctf]") == 1
    knowledge = (root / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "3 件の手法カード" in knowledge
    assert "Lattice trick from another machine" in knowledge and "kept summary" in knowledge
    assert "## web" in knowledge and "Foreign web card" in knowledge
    assert "stale summary" not in knowledge and "[出典](ksnctf/2-easy-cipher.md)" in knowledge
    assert knowledge.count("### Classical shift cipher brute force") == 1
    # Re-exporting is stable.
    book.export_knowledge()
    assert (root / "KNOWLEDGE.md").read_text(encoding="utf-8") == knowledge


def test_knowledge_drops_committed_entries_that_are_heldout_here(solved):
    database, _contest_id, run_id = solved
    root = Path("writeups")
    root.mkdir()
    (root / "KNOWLEDGE.md").write_text(
        "# 手法ナレッジ（MUNIN）\n\n1 件の手法カード。\n\n## crypto\n\n### Secret held-out trick（成功）\n\nx\n\n"
        "- 適用条件: y\n", encoding="utf-8")
    card = {"title": "Secret held-out trick", "category": "crypto", "summary": "s", "conditions": "c",
            "outcome": "success", "source_run_id": run_id}
    import sqlite3

    from metis.core.ctf_knowledge import KnowledgeBase
    KnowledgeBase(database)  # creates the MUNIN tables
    with sqlite3.connect(database) as db:
        db.execute("INSERT INTO munin_cards(payload, category, title, summary, conditions, failure_reason, "
                   "outcome, source_split, digest, created) VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (json.dumps(card), "crypto", card["title"], "s", "c", "", "success", "heldout", "d1", 0.0))
    result = WriteupBook(database).export_knowledge()
    text = (root / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "Secret held-out trick" not in text and result["cards"] == 0


def test_knowledge_keeps_distinct_cards_that_share_a_title(solved):
    """Review: two write-ups can teach techniques with the same title; neither may be lost."""
    database, contest_id, _run_id = solved
    root = Path("writeups")
    root.mkdir()
    (root / "KNOWLEDGE.md").write_text(
        "# 手法ナレッジ（MUNIN）\n\n4 件の手法カード。\n\n## crypto\n\n"
        "### Classical shift cipher brute force（成功） — [出典](ksnctf/2-easy-cipher.md)\n\nstale summary\n\n"
        "- 適用条件: stale\n\n"
        "### Classical shift cipher brute force（成功） — [出典](other-ctf/9.md)\n\ntwin summary\n\n"
        "- 適用条件: twin\n\n"
        "### Blind SQLi（成功） — [出典](daily/secret-table-2.md)\n\nfirst\n\n- 適用条件: a\n\n"
        "### Blind SQLi（成功） — [出典](daily/secret-table-3.md)\n\nsecond\n\n- 適用条件: b\n",
        encoding="utf-8")
    book = WriteupBook(database)
    book.save(contest_id, "2", _entry())
    knowledge = (root / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "4 件の手法カード" in knowledge
    assert knowledge.count("### Classical shift cipher brute force") == 2
    assert "stale summary" not in knowledge and "twin summary" in knowledge
    assert "first" in knowledge and "second" in knowledge
    book.export_knowledge()
    assert (root / "KNOWLEDGE.md").read_text(encoding="utf-8") == knowledge


def test_knowledge_keeps_subheadings_inside_committed_cards(solved):
    """Review: a `## ` line inside a card's Markdown summary is not a category boundary."""
    database, _contest_id, _run_id = solved
    root = Path("writeups")
    root.mkdir()
    body = ("### Foreign multi-part card（成功） — [出典](other/1.md)\n\nintro\n\n## Step 2\n\nmore detail\n\n"
            "## web\n\nstill the same card\n\n- 適用条件: keep me\n- 根拠: evidence line\n")
    (root / "KNOWLEDGE.md").write_text("# 手法ナレッジ（MUNIN）\n\n1 件の手法カード。\n\n## crypto\n\n" + body,
                                       encoding="utf-8")
    from metis.core.ctf_knowledge import KnowledgeBase
    KnowledgeBase(database)
    result = WriteupBook(database).export_knowledge()
    text = (root / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert result["cards"] == 1
    assert body in text


def test_knowledge_keeps_a_foreign_card_whose_title_matches_a_new_local_card(solved):
    """Review: a shared title alone does not prove a write-up moved; both cards stay."""
    database, contest_id, _run_id = solved
    root = Path("writeups")
    root.mkdir()
    (root / "KNOWLEDGE.md").write_text(
        "# 手法ナレッジ（MUNIN）\n\n1 件の手法カード。\n\n## crypto\n\n"
        "### Classical shift cipher brute force（成功） — [出典](foreign/old.md)\n\nforeign summary\n\n"
        "- 適用条件: foreign\n", encoding="utf-8")
    WriteupBook(database).save(contest_id, "2", _entry())
    knowledge = (root / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "2 件の手法カード" in knowledge
    assert "foreign summary" in knowledge and "[出典](ksnctf/2-easy-cipher.md)" in knowledge


def test_knowledge_keeps_same_title_cards_from_runs_without_writeups(tmp_path, monkeypatch):
    """Review: unlinked cards from different runs must not overwrite each other."""
    monkeypatch.chdir(tmp_path)
    import sqlite3

    from metis.core.ctf_knowledge import KnowledgeBase
    database = tmp_path / "m.db"
    KnowledgeBase(database)
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ctf_writeups(run_id TEXT, path TEXT)")
        for index, summary in enumerate(("first summary", "second summary")):
            card = {"title": "Same trick", "category": "crypto", "summary": summary, "conditions": "c",
                    "outcome": "success", "source_run_id": f"run-{index}"}
            db.execute("INSERT INTO munin_cards(payload, category, title, summary, conditions, failure_reason, "
                       "outcome, source_split, digest, created) VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (json.dumps(card), "crypto", "Same trick", summary, "c", "", "success", "practice",
                        f"d{index}", 0.0))
    book = WriteupBook(database)
    assert book.export_knowledge()["cards"] == 2
    text = (Path("writeups") / "KNOWLEDGE.md").read_text(encoding="utf-8")
    assert "first summary" in text and "second summary" in text
    assert book.export_knowledge()["cards"] == 2
    assert (Path("writeups") / "KNOWLEDGE.md").read_text(encoding="utf-8") == text


def test_knowledge_reconciles_a_card_whose_source_link_appears_later(tmp_path, monkeypatch):
    """Review: exporting before the write-up exists, then after, must not duplicate the card."""
    monkeypatch.chdir(tmp_path)
    import sqlite3

    from metis.core.ctf_knowledge import KnowledgeBase
    database = tmp_path / "m.db"
    KnowledgeBase(database)
    card = {"title": "Late link", "category": "crypto", "summary": "only once", "conditions": "c",
            "outcome": "success", "source_run_id": "run-1"}
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ctf_writeups(run_id TEXT, path TEXT)")
        db.execute("INSERT INTO munin_cards(payload, category, title, summary, conditions, failure_reason, "
                   "outcome, source_split, digest, created) VALUES (?,?,?,?,?,?,?,?,?,?)",
                   (json.dumps(card), "crypto", "Late link", "only once", "c", "", "success", "practice",
                    "ab" * 32, 0.0))
    book = WriteupBook(database)
    assert book.export_knowledge()["cards"] == 1
    for path in ("writeups/ctf/1-late.md", "writeups/ctf/1-renamed.md"):
        with sqlite3.connect(database) as db:
            db.execute("DELETE FROM ctf_writeups")
            db.execute("INSERT INTO ctf_writeups(run_id, path) VALUES ('run-1', ?)", (path,))
        assert book.export_knowledge()["cards"] == 1
        text = (Path("writeups") / "KNOWLEDGE.md").read_text(encoding="utf-8")
        assert text.count("only once") == 1 and f"[出典]({path.removeprefix('writeups/')})" in text
