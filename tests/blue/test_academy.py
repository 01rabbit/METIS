import json
import sqlite3
from contextlib import closing

import pytest

from metis.blue.academy import (
    Lesson,
    Pair,
    clock,
    learn,
    main,
    matched_summary,
    mistakes,
    setup,
    summary,
    trial,
)


@pytest.fixture
def db():
    with sqlite3.connect(":memory:") as c:
        setup(c)
        learn(
            c,
            Lesson(
                source_id="self-synthetic-own",
                example=Pair(a="2026-01-01T09:00:00+09:00", b="2026-01-01T01:00:00Z"),
                verified_order="A",
                rule="utc",
            ),
        )
        yield c


@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("2026-02-28T23:59:59Z", "2026-03-01T00:00:00Z", "A"),
        ("2026-03-01T00:00:00Z", "2026-03-01T09:00:00+09:00", "TIE"),
        ("2026-02-28T23:59:59-01:00", "2026-03-01T00:00:00Z", "B"),
        ("2026-03-01T00:00:00", "2026-03-01T00:00:00Z", "UNKNOWN"),
    ],
)
def test_independent_clock(db, a, b, expected):
    p = Pair(a=a, b=b)
    assert clock(db, p, ["utc", "missing-zone"]) == p.answer() == expected
    assert clock(db, p, []) == "ABSTAIN"


def test_trial_prompt_boundary(db):
    pair = Pair(a="2026-03-01T00:00:00Z", b="2026-03-01T09:00:00+09:00")
    prompts = []

    def ask(text):
        prompts.append(text)
        return "B"

    trial(db, pair, ask)
    question = "発生が早いログは？ A / B / TIE / UNKNOWN のいずれかだけを出力。"
    stamps = f" A={pair.a} B={pair.b}"
    assert prompts == [
        question + stamps,
        question + "日付を含めて各時刻からUTCオフセットを引き、同じ基準で比較。" + stamps,
    ]


def test_leakage(db):
    with pytest.raises(ValueError, match="seen pair"):
        trial(db, Pair(a="2026-01-01T01:00:00Z", b="2026-01-01T00:00:00Z"), lambda _: pytest.fail())
    p = Pair(a="2026-01-02T09:00:00+09:00", b="2026-01-02T01:00:00Z")
    seen = []

    def ask(text):
        seen.append(text)
        return "bad answer"

    assert [r["guess"] for r in trial(db, p, ask)] == ["INVALID", "INVALID", "A"]
    assert len(seen) == 2 and "UTC" not in seen[0] and "UTC" in seen[1]
    with pytest.raises(ValueError, match="evaluation material"):
        learn(db, Lesson(source_id="self-synthetic-new", example=p, verified_order="A", rule="utc"))
    with pytest.raises(ValueError, match="seen pair"):
        trial(db, p, ask)
    assert len(summary(db)) == 3


@pytest.mark.parametrize(
    "stamp",
    ["run me", "2026-04-31T10:00:00Z", "2026-01-01T00:00:00-00:00", "2026-01-01T00:00:00+10:99"],
)
def test_invalid(stamp):
    with pytest.raises(ValueError):
        Pair(a=stamp, b="2026-01-01T00:00:01Z")


def test_matched_legacy_database(tmp_path, monkeypatch, capsys):
    path = tmp_path / "history #1.db"
    both = "missing-zone,utc"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE results(pair TEXT, arm TEXT, rules TEXT, guess TEXT,
                    expected TEXT, ms INTEGER, PRIMARY KEY(pair,arm))""")
        db.executemany(
            "INSERT INTO results VALUES(?,?,?,?,?,?)",
            [
                ("p", "baseline", "", "A", "A", 10),
                ("p", "study", "utc", "INVALID", "A", 20),
                ("p", "clock", "utc", "A", "A", 1),
                ("q", "baseline", "", "B", "UNKNOWN", 11),
                ("q", "study", "utc", "UNKNOWN", "UNKNOWN", 22),
                ("q", "clock", "utc", "ABSTAIN", "UNKNOWN", 1),
                ("r", "baseline", "", "B", "A", 90),
                ("r", "study", both, "A", "A", 80),
                ("r", "clock", both, "A", "A", 2),
            ],
        )
        assert summary(db)[0] == ("baseline", "", 3, 1, 37.0)
    before = path.read_bytes()
    monkeypatch.setattr("sys.argv", ["academy", str(path), "matched"])
    main()
    assert json.loads(capsys.readouterr().out) == [
        ["baseline", both, 1, 0, 90.0],
        ["clock", both, 1, 1, 2.0],
        ["study", both, 1, 1, 80.0],
        ["baseline", "utc", 2, 1, 10.5],
        ["clock", "utc", 2, 1, 1.0],
        ["study", "utc", 2, 1, 21.0],
    ]
    monkeypatch.setattr("sys.argv", ["academy", str(path), "mistakes"])
    main()
    rows = json.loads(capsys.readouterr().out)
    assert [(r["rules"], r["arm"], r["topic"], r["misses"]) for r in rows] == [
        (both, "baseline", "utc-order", 1),
        ("utc", "baseline", "missing-zone", 1),
        ("utc", "clock", "coverage", 1),
        ("utc", "study", "output-format", 1),
    ]
    assert path.read_bytes() == before


def test_mistakes_counts_decisions_not_pairs(db):
    assert mistakes(db) == []
    for day in (1, 2):
        pair = Pair(a=f"2026-03-0{day}T00:00:00Z", b=f"2026-03-0{day}T09:00:00+09:00")
        trial(db, pair, lambda _: "B")
    before = summary(db)
    db.execute("PRAGMA query_only = ON")
    assert mistakes(db) == [
        {
            "arm": arm,
            "rules": "utc",
            "expected": "TIE",
            "guess": "B",
            "misses": 2,
            "topic": "same-instant",
        }
        for arm in ("baseline", "study")
    ]
    assert summary(db) == before


def test_matched_equal_counts_different_pairs(db):
    db.executemany(
        "INSERT INTO results VALUES(?,?,?, 'A', 'A', ?)",
        [
            ("p", "baseline", "", 99),
            ("p", "clock", "utc", 99),
            ("q", "baseline", "", 1),
            ("q", "study", "utc", 2),
            ("q", "clock", "utc", 3),
            ("r", "study", "utc", 99),
        ],
    )
    assert matched_summary(db) == [
        ("baseline", "utc", 1, 1, 1.0),
        ("clock", "utc", 1, 1, 3.0),
        ("study", "utc", 1, 1, 2.0),
    ]


@pytest.mark.parametrize(
    "change",
    [
        "DELETE FROM results WHERE arm = 'clock'",
        "DELETE FROM results WHERE arm = 'baseline'",
        "UPDATE results SET rules = 'missing-zone' WHERE arm = 'clock'",
        "UPDATE results SET rules = 'utc' WHERE arm = 'baseline'",
        "UPDATE results SET expected = 'B' WHERE arm = 'study'",
        "UPDATE results SET ms = NULL WHERE arm = 'clock'",
        "UPDATE results SET guess = NULL WHERE arm = 'baseline'",
    ],
)
def test_matched_excludes_incomplete_or_inconsistent_pair(db, change):
    trial(db, Pair(a="2026-03-01T00:00:00Z", b="2026-03-01T01:00:00Z"), lambda _: "B")
    assert len(mistakes(db)) == 2
    assert len(matched_summary(db)) == 3
    db.execute(change)
    assert matched_summary(db) == []
    assert mistakes(db) == []


@pytest.mark.parametrize("stop_at", [1, 2])
def test_interrupted_trial_stays_seen(tmp_path, db, stop_at):
    path = tmp_path / "drills.db"
    pair = Pair(a="2026-03-01T09:00:00+09:00", b="2026-03-01T01:00:00Z")
    reverse = Pair(a="2026-03-01T10:00:00+09:00", b="2026-03-01T00:00:00Z")
    calls = 0

    def interrupt(_):
        nonlocal calls
        calls += 1
        if calls == stop_at:
            raise TimeoutError
        return "A"

    with closing(sqlite3.connect(path)) as writer:
        db.backup(writer)
        with pytest.raises(TimeoutError):
            trial(writer, pair, interrupt)
        writer.rollback()
    assert calls == stop_at
    with closing(sqlite3.connect(path)) as reopened:
        setup(reopened)
        for candidate in (pair, reverse):
            with pytest.raises(ValueError, match="seen pair"):
                trial(reopened, candidate, lambda _: pytest.fail())
            with pytest.raises(ValueError, match="evaluation material"):
                learn(
                    reopened,
                    Lesson(
                        source_id="self-synthetic-other",
                        example=candidate,
                        verified_order=candidate.answer(),
                        rule="utc",
                    ),
                )
        assert summary(reopened) == matched_summary(reopened) == []
        fresh = Pair(a=pair.a, b="2026-03-01T01:00:01Z")
        assert len(trial(reopened, fresh, lambda _: "A")) == 3
        for report in (summary, matched_summary):
            assert [row[2] for row in report(reopened)] == [1, 1, 1]


def test_trial_without_rules_does_not_consume_pair():
    pair = Pair(a="2026-03-01T00:00:00Z", b="2026-03-01T01:00:00Z")
    with closing(sqlite3.connect(":memory:")) as empty:
        setup(empty)
        with pytest.raises(ValueError, match="no lessons"):
            trial(empty, pair, lambda _: pytest.fail())
        learn(
            empty,
            Lesson(
                source_id="self-synthetic-local",
                example=Pair(a="2026-01-01T09:00:00+09:00", b="2026-01-01T01:00:00Z"),
                verified_order="A",
                rule="utc",
            ),
        )
        trial(empty, pair, lambda _: "A")
        with pytest.raises(ValueError, match="seen pair"):
            trial(empty, Pair(a=pair.b, b=pair.a), lambda _: pytest.fail())


def test_legacy_result_without_attempt_blocks_reuse(db):
    pair = Pair(a="2026-03-01T09:00:00+09:00", b="2026-03-01T01:00:00Z")
    with db:
        db.execute("INSERT INTO results VALUES(?, 'baseline', '', 'A', 'A', 1)", (pair.key(),))
    with pytest.raises(ValueError, match="seen pair"):
        trial(db, pair, lambda _: pytest.fail())
    with pytest.raises(ValueError, match="evaluation material"):
        learn(
            db,
            Lesson(source_id="self-synthetic-other", example=pair, verified_order="A", rule="utc"),
        )
    assert summary(db) == [("baseline", "", 1, 1, 1.0)]
    assert matched_summary(db) == []


def test_wrong_card(db):
    p = Pair(a="2026-01-02T09:00:00", b="2026-01-02T01:00:00Z")
    with pytest.raises(ValueError, match="not supported"):
        learn(
            db,
            Lesson(
                source_id="self-synthetic-bad", example=p, verified_order="B", rule="missing-zone"
            ),
        )
    assert clock(db, p, ["utc"]) == "ABSTAIN"


EXAMPLE = '{"a":"2026-01-01T09:00:00+09:00","b":"2026-01-01T01:00:00Z"}'
CARD = (
    '{"source_id":"self-synthetic-demo","verified_order":"A","rule":"utc","example":'
    + EXAMPLE
    + "}"
)


@pytest.mark.parametrize(
    "action,raw",
    [
        ("learn", CARD.replace("self-synthetic-demo", name))
        for name in (
            "demo",
            "self-synthetic-",
            "self-synthetic-../demo",
            "self-synthetic-" + "x" * 50,
        )
    ]
    + [
        ("learn", CARD.replace('"source_id"', '"source_id":"other","source_id"')),
        ("learn", CARD.replace('"a":', '"a":"discarded","a":')),
        ("learn", CARD.replace('"rule":', '"text":"discarded","rule":')),
        ("learn", CARD.replace('"a":', '"text":"discarded","a":')),
        ("trial", EXAMPLE.replace('"a":', '"answer":"discarded","a":')),
        ("fast", EXAMPLE.replace('"a":', '"a":"discarded","a":')),
        ("learn", CARD[:-1]),
    ],
)
def test_invalid_input_before_database(tmp_path, monkeypatch, capsys, action, raw):
    path = tmp_path / "unused.db"
    data = tmp_path / "data.json"
    data.write_text(raw, encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["academy", str(path), action, str(data)])
    monkeypatch.setattr("metis.blue.academy.trial", lambda *_: pytest.fail("unexpected trial"))
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert not path.exists()
    assert "discarded" not in capsys.readouterr().err


def test_synthetic_source_round_trip(tmp_path, monkeypatch, capsys):
    path = tmp_path / "cards.db"
    data = tmp_path / "data.json"
    data.write_bytes(CARD.encode().ljust(4096))
    monkeypatch.setattr("sys.argv", ["academy", str(path), "learn", str(data)])
    main()
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT source, rule FROM lessons").fetchall() == [
            ("self-synthetic-demo", "utc")
        ]
    capsys.readouterr()
    prompts = []
    monkeypatch.setattr("metis.blue.academy._ask", lambda text: prompts.append(text) or "A")
    data.write_bytes(EXAMPLE.encode().ljust(4097))
    monkeypatch.setattr("sys.argv", ["academy", str(path), "trial", str(data)])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2 and not prompts
    data.write_text(EXAMPLE.replace("2026-01-01", "2026-01-02"), encoding="utf-8")
    main()
    assert len(prompts) == 2
    assert all("self-synthetic" not in text and "2026-01-01" not in text for text in prompts)
    assert [row["guess"] for row in json.loads(capsys.readouterr().out)] == ["A", "A", "A"]
