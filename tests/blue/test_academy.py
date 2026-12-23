import sqlite3

import pytest

from metis.blue.academy import Lesson, Pair, clock, learn, setup, summary, trial


@pytest.fixture
def db():
    with sqlite3.connect(":memory:") as c:
        setup(c)
        learn(
            c,
            Lesson(
                source_id="own",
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
        learn(db, Lesson(source_id="new", example=p, verified_order="A", rule="utc"))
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


def test_wrong_card(db):
    p = Pair(a="2026-01-02T09:00:00", b="2026-01-02T01:00:00Z")
    with pytest.raises(ValueError, match="not supported"):
        learn(db, Lesson(source_id="bad", example=p, verified_order="B", rule="missing-zone"))
    assert clock(db, p, ["utc"]) == "ABSTAIN"
