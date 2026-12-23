"""Offline Blue timeline drills. Only normalized timestamps reach a local runner."""

import argparse
import json
import re
import sqlite3
import time
from collections.abc import Callable
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    a: str = Field(max_length=32)
    b: str = Field(max_length=32)

    @field_validator("a", "b")
    @classmethod
    def stamp(cls, value: str) -> str:
        dt = datetime.fromisoformat(value)
        if (
            not re.fullmatch(
                r"[1-9][0-9]{3}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-](?:0[0-9]|1[0-3]):[0-5][0-9])?",
                value,
            )
            or value.endswith("-00:00")
            or dt.year > 9998
        ):
            raise ValueError("canonical ISO timestamp required")
        return dt.isoformat()

    def key(self) -> str:
        def norm(x: str) -> str:
            t = datetime.fromisoformat(x)
            return (t.astimezone(UTC) if t.tzinfo else t).isoformat()

        return "|".join(sorted(map(norm, (self.a, self.b))))

    def answer(self) -> str:
        a, b = map(datetime.fromisoformat, (self.a, self.b))
        if not a.tzinfo or not b.tzinfo:
            return "UNKNOWN"
        return "A" if a < b else "B" if b < a else "TIE"


class Lesson(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(pattern=r"^self-synthetic-[A-Za-z0-9][A-Za-z0-9_-]*$", max_length=64)
    example: Pair
    verified_order: Literal["A", "B", "TIE", "UNKNOWN"]
    rule: Literal["utc", "missing-zone"]


RULES = {
    "utc": "日付を含めて各時刻からUTCオフセットを引き、同じ基準で比較。",
    "missing-zone": "片方でも時刻基準がない場合は UNKNOWN。",
}


def setup(db: sqlite3.Connection) -> None:
    db.executescript("""
    CREATE TABLE IF NOT EXISTS lessons(source TEXT PRIMARY KEY, pair TEXT UNIQUE, rule TEXT);
    CREATE TABLE IF NOT EXISTS attempts(pair TEXT PRIMARY KEY NOT NULL);
    CREATE TABLE IF NOT EXISTS results(pair TEXT, arm TEXT, rules TEXT, guess TEXT, expected TEXT, ms INTEGER, PRIMARY KEY(pair,arm));
    """)


def learn(db: sqlite3.Connection, card: Lesson) -> None:
    pair = card.example.key()
    if db.execute(
        "SELECT 1 FROM attempts WHERE pair=? UNION ALL SELECT 1 FROM results WHERE pair=?",
        (pair, pair),
    ).fetchone():
        raise ValueError("evaluation material")
    if card.example.answer() != card.verified_order or (card.rule == "missing-zone") != (
        card.verified_order == "UNKNOWN"
    ):
        raise ValueError("lesson not supported")
    if (
        card.rule == "utc"
        and datetime.fromisoformat(card.example.a).utcoffset()
        == datetime.fromisoformat(card.example.b).utcoffset()
    ):
        raise ValueError("need distinct offsets")
    with db:
        db.execute("INSERT INTO lessons VALUES(?,?,?)", (card.source_id, pair, card.rule))


def clock(db: sqlite3.Connection, pair: Pair, rules: list[str]) -> str:
    # Separate implementation from the Python oracle. No model, no gold labels.
    if len(pair.a) == 19 or len(pair.b) == 19:
        return "UNKNOWN" if "missing-zone" in rules else "ABSTAIN"
    if "utc" not in rules:
        return "ABSTAIN"
    a, b = db.execute("SELECT strftime('%s',?),strftime('%s',?)", (pair.a, pair.b)).fetchone()
    if a is None or b is None:
        return "ABSTAIN"
    return "A" if int(a) < int(b) else "B" if int(b) < int(a) else "TIE"


def trial(db: sqlite3.Connection, pair: Pair, ask: Callable[[str], str]) -> list[dict]:
    key = pair.key()
    rules = [r for (r,) in db.execute("SELECT DISTINCT rule FROM lessons ORDER BY rule")]
    if not rules:
        raise ValueError("no lessons")
    # Commit before exposure, independently of scores. Older trials have only results.
    with db:
        claim = db.execute(
            """INSERT INTO attempts(pair) SELECT :pair
               WHERE NOT EXISTS (SELECT 1 FROM lessons WHERE pair=:pair)
                 AND NOT EXISTS (SELECT 1 FROM results WHERE pair=:pair)
               ON CONFLICT(pair) DO NOTHING""",
            {"pair": key},
        )
        if claim.rowcount != 1:
            raise ValueError("seen pair")
    rows = []
    for arm, active in [("baseline", []), ("study", rules), ("clock", rules)]:
        prompt = (
            "発生が早いログは？ A / B / TIE / UNKNOWN のいずれかだけを出力。"
            + "".join(RULES[r] for r in active)
            + f" A={pair.a} B={pair.b}"
        )
        start = time.monotonic_ns()
        answer = clock(db, pair, active) if arm == "clock" else ask(prompt).strip()
        ms = (time.monotonic_ns() - start) // 1000000
        if answer not in ("A", "B", "TIE", "UNKNOWN", "ABSTAIN"):
            answer = "INVALID"
        rows.append(
            {
                "pair": key,
                "arm": arm,
                "rules": ",".join(active),
                "guess": answer,
                "expected": pair.answer(),
                "ms": ms,
            }
        )
    with db:
        db.executemany("INSERT INTO results VALUES(:pair,:arm,:rules,:guess,:expected,:ms)", rows)
    return rows


def summary(db: sqlite3.Connection) -> list[tuple]:
    return db.execute(
        "SELECT arm,rules,count(*),sum(guess=expected),round(avg(ms),1) FROM results GROUP BY arm,rules ORDER BY arm,rules"
    ).fetchall()


_MATCHED = """
        WITH matched AS (
            SELECT s.pair, s.rules
            FROM results AS s
            JOIN results AS b ON b.pair = s.pair AND b.arm = 'baseline'
            JOIN results AS c ON c.pair = s.pair AND c.arm = 'clock'
            WHERE s.arm = 'study' AND b.rules = '' AND s.rules <> ''
              AND s.rules = c.rules AND s.expected = b.expected AND s.expected = c.expected
              AND b.guess IS NOT NULL AND s.guess IS NOT NULL AND c.guess IS NOT NULL
              AND b.ms IS NOT NULL AND s.ms IS NOT NULL AND c.ms IS NOT NULL
        )
"""


def matched_summary(db: sqlite3.Connection) -> list[tuple]:
    """Group complete trials by the rules recorded at evaluation time."""
    return db.execute(
        _MATCHED
        + """
        SELECT r.arm, m.rules, count(*), sum(r.guess = r.expected), round(avg(r.ms), 1)
        FROM matched AS m JOIN results AS r ON r.pair = m.pair
        WHERE r.arm IN ('baseline', 'study', 'clock')
        GROUP BY m.rules, r.arm ORDER BY m.rules, r.arm
    """
    ).fetchall()


def mistakes(db: sqlite3.Connection) -> list[dict[str, object]]:
    """Suggest review topics, never lessons. Counts are decisions, not unique pairs."""
    rows = db.execute(
        _MATCHED
        + """
        SELECT r.arm, m.rules, r.expected, r.guess, count(*) AS misses
        FROM matched AS m JOIN results AS r ON r.pair = m.pair
        WHERE r.arm IN ('baseline', 'study', 'clock') AND r.guess <> r.expected
        GROUP BY m.rules, r.arm, r.expected, r.guess
        ORDER BY m.rules, r.arm, misses DESC, r.expected, r.guess
        """
    )
    candidates: list[dict[str, object]] = []
    for arm, rules, expected, guess, misses in rows:
        if guess == "INVALID":
            topic = "output-format"
        elif guess == "ABSTAIN":
            topic = "coverage"
        elif expected == "UNKNOWN":
            topic = "missing-zone"
        elif "TIE" in (expected, guess):
            topic = "same-instant"
        else:
            topic = "utc-order"
        candidates.append(
            {
                "arm": arm,
                "rules": rules,
                "expected": expected,
                "guess": guess,
                "misses": misses,
                "topic": topic,
            }
        )
    return candidates


def _unique_fields(items: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(items)
    if len(fields) != len(items):
        raise ValueError("duplicate JSON field")
    return fields


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    parser.add_argument(
        "action", choices=["learn", "trial", "report", "matched", "mistakes", "fast"]
    )
    parser.add_argument("input", type=Path, nargs="?")
    args = parser.parse_args()
    if args.action in ("matched", "mistakes"):
        uri = args.database.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as reader:
            rows = matched_summary(reader) if args.action == "matched" else mistakes(reader)
            print(json.dumps(rows))
        return
    if args.action == "report":
        with closing(sqlite3.connect(args.database)) as db:
            setup(db)
            print(json.dumps(summary(db)))
        return
    if not args.input or not args.input.is_file():
        parser.error("small JSON required")
    with args.input.open("rb") as stream:
        raw = stream.read(4097)
    if len(raw) > 4096:
        parser.error("small JSON required")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_fields)
        item = Lesson.model_validate(data) if args.action == "learn" else Pair.model_validate(data)
    except (ValueError, RecursionError):
        parser.error("invalid Academy input; check fields and self-synthetic- lesson ID")
    with closing(sqlite3.connect(args.database)) as db:
        setup(db)
        if isinstance(item, Lesson):
            learn(db, item)
            print(item.source_id, item.rule)
        elif args.action == "fast":
            rules = [r for (r,) in db.execute("SELECT DISTINCT rule FROM lessons")]
            print(clock(db, item, rules))
        else:
            print(json.dumps(trial(db, item, _ask)))


def _ask(prompt: str) -> str:
    from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

    class LocalOnly(HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    body = json.dumps(
        {
            "model": "gemma4:12b",
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "think": False,
            "options": {"temperature": 0, "num_predict": 24},
        }
    ).encode()
    req = Request(
        "http://127.0.0.1:11434/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with build_opener(ProxyHandler({}), LocalOnly()).open(req, timeout=60) as response:
        result = json.loads(response.read(65536))
    if result["done_reason"] != "stop":
        return "INVALID"
    return result["message"]["content"]


if __name__ == "__main__":
    main()
