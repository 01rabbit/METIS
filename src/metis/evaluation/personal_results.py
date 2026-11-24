"""Answer-free table of personal solve results on real CTF sites (issues #8 and #6).

The contest boards, run event chains, official browser verdicts and write-ups
already hold what #8 asks for: which problems were solved, how long they took and
what blocked them. The evaluation code did not read any of it. This module joins
them into one row per board challenge. It reads local state only and never emits
flags, answer digests, candidates or write-up text.

Field caveats (also written to every export):

* ``event_span_minutes`` is first-to-last event of the linked run. It includes
  idle and waiting time, so it is not active solving time.
* ``site_solves`` / ``site_difficulty`` / ``released`` are parsed from the problem
  page captured at intake. ``site_solves`` is a snapshot at intake, not a final count.
* ``cards_offered`` / ``cards_used`` come from the card exposure and usage logs.
  Runs from before that logging have ``cards_used`` ``null`` (unknown).
* Model calls and tokens are not measured for Claude Code subagents, so they are absent.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

CAVEATS = (
    "event_span_minutes includes idle/waiting time and is not active solving time",
    ("site_solves/site_difficulty/released are parsed from the problem page captured at intake; "
     "site_solves is a snapshot at that time"),
    ("cards_offered/cards_used come from munin_card_exposures/munin_card_usage; runs before that "
     "logging existed have cards_used null (unknown), not an empty list"),
    "model calls/tokens are not measured for Claude Code subagents",
    "no flag, answer digest, candidate or write-up text is included",
)

_DIFFICULTIES = ("Welcome", "Easy", "Medium", "Hard", "Very Hard", "Insane")
# Category tags (one or more lines) sit between the solve count and the difficulty.
_ALPACA_META = re.compile(r"Topic:\n(?P<topic>[^\n]{1,60})\nReleased:\n(?P<released>[^\n]{1,40})\n"
                          r"(?P<solves>[\d,]{1,9}) solves\n(?:[^\n]{1,30}\n){1,4}?"
                          r"(?P<difficulty>" + "|".join(_DIFFICULTIES) + r")\n")


def site_metadata(description: str) -> dict[str, Any]:
    """Difficulty, topic, release date and solve count from a captured AlpacaHack page."""
    matches = list(_ALPACA_META.finditer(description))
    if not matches:
        return {}
    found = matches[-1].groupdict()  # the problem dialog follows the calendar on the page
    released = None
    try:
        released = dt.datetime.strptime(found["released"].strip(), "%b %d, %Y").date().isoformat()
    except ValueError:
        pass
    return {"site_difficulty": found["difficulty"].strip(), "site_topic": found["topic"].strip(),
            "released": released, "site_solves": int(found["solves"].replace(",", ""))}


def _span_minutes(db: sqlite3.Connection, run_id: str) -> float | None:
    times = [row[0] for row in db.execute("SELECT timestamp FROM events WHERE run_id=? ORDER BY sequence",
                                          (run_id,))]
    if len(times) < 2:
        return None
    start, end = (dt.datetime.fromisoformat(times[0]), dt.datetime.fromisoformat(times[-1]))
    return round((end - start).total_seconds() / 60, 1)


def _last_status(db: sqlite3.Connection, run_id: str) -> str | None:
    row = db.execute("SELECT payload FROM events WHERE run_id=? ORDER BY sequence DESC LIMIT 1",
                     (run_id,)).fetchone()
    return json.loads(row[0]).get("status") if row else None


def export(database: Path, *, prerequisites: bool = True) -> dict[str, Any]:
    """One answer-free row per contest-board challenge, plus a per-contest summary."""
    from metis.core.codex_session import CodexSession

    session = CodexSession(database)
    rows: list[dict[str, Any]] = []
    with sqlite3.connect(database) as db:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"ctf_contests", "ctf_contest_challenges"} <= tables:
            return {"rows": [], "summary": {}, "caveats": list(CAVEATS)}
        names = dict(db.execute("SELECT contest_id, name FROM ctf_contests"))
        writeups = set(db.execute("SELECT contest_id, challenge_id FROM ctf_writeups")) \
            if "ctf_writeups" in tables else set()
        challenges = db.execute(
            "SELECT contest_id, challenge_id, title, category, points, solves, state, run_id, official_verified "
            "FROM ctf_contest_challenges ORDER BY contest_id, challenge_id").fetchall()
        for contest_id, challenge_id, title, category, points, solves, state, run_id, verified in challenges:
            row: dict[str, Any] = {
                "contest": names.get(contest_id, contest_id), "challenge_id": challenge_id, "title": title,
                "category": category, "points": points or None, "board_state": state,
                "official_verified": bool(verified), "writeup": (contest_id, challenge_id) in writeups,
                "evaluation_split": None, "run_status": None, "event_span_minutes": None,
                "browser_correct": 0, "browser_incorrect": 0, "user_prerequisites": [],
                "cards_offered": [], "cards_used": None, "site_solves": solves or None,
            }
            if run_id:
                split = db.execute("SELECT evaluation_split, manifest FROM codex_sessions WHERE run_id=?",
                                   (run_id,)).fetchone()
                if split:
                    row["evaluation_split"] = split[0]
                    row.update({key: value for key, value in
                                site_metadata(json.loads(split[1]).get("description", "")).items()
                                if value is not None})
                row["run_status"] = _last_status(db, run_id)
                row["event_span_minutes"] = _span_minutes(db, run_id)
                if "web_attempts" in tables:
                    for verdict, count in db.execute(
                            "SELECT verdict, SUM(attempts) FROM web_attempts WHERE run_id=? GROUP BY verdict",
                            (run_id,)):
                        if verdict in {"correct", "incorrect"}:
                            row[f"browser_{verdict}"] = int(count)
                if {"munin_card_exposures", "munin_card_usage"} <= tables:
                    offered = [row[0] for row in db.execute(
                        "SELECT DISTINCT card_id FROM munin_card_exposures WHERE run_id=? ORDER BY card_id",
                        (run_id,))]
                    used = [{"card_id": card, "verdict": verdict} for card, verdict in db.execute(
                        "SELECT card_id, verdict FROM munin_card_usage WHERE run_id=? ORDER BY card_id", (run_id,))]
                    row["cards_offered"] = offered
                    row["cards_used"] = used if (used or offered) else None
                if prerequisites:
                    try:
                        row["user_prerequisites"] = [item["kind"] for item in session.user_prerequisites(run_id)]
                    except (OSError, ValueError, KeyError):
                        row["user_prerequisites"] = []
            rows.append(row)
    return {"rows": rows, "summary": summarize(rows), "caveats": list(CAVEATS)}


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts and median span by contest and, where known, by site difficulty."""
    def median(values: list[float]) -> float | None:
        ordered = sorted(values)
        if not ordered:
            return None
        middle = len(ordered) // 2
        return ordered[middle] if len(ordered) % 2 else round((ordered[middle - 1] + ordered[middle]) / 2, 1)

    summary: dict[str, Any] = {}
    for contest in sorted({row["contest"] for row in rows}):
        selected = [row for row in rows if row["contest"] == contest]
        solved = [row for row in selected if row["board_state"] == "solved" and row["official_verified"]]
        by_difficulty: dict[str, dict[str, Any]] = {}
        for difficulty in sorted({str(row["site_difficulty"]) for row in selected if row.get("site_difficulty")}):
            group = [row for row in selected if row.get("site_difficulty") == difficulty]
            done = [row for row in group if row in solved]
            by_difficulty[difficulty] = {
                "challenges": len(group), "solved": len(done),
                "median_event_span_minutes": median([row["event_span_minutes"] for row in done
                                                     if row["event_span_minutes"] is not None])}
        summary[contest] = {
            "challenges": len(selected), "solved_verified": len(solved),
            "first_try_correct": sum(1 for row in solved if row["browser_incorrect"] == 0),
            "with_user_prerequisites": sum(1 for row in selected if row["user_prerequisites"]),
            "cards_helped_runs": sum(1 for row in selected
                                     if any(item["verdict"] == "helped" for item in row["cards_used"] or [])),
            "cards_logged_runs": sum(1 for row in selected if row["cards_used"] is not None),
            "median_event_span_minutes": median([row["event_span_minutes"] for row in solved
                                                 if row["event_span_minutes"] is not None]),
            "by_site_difficulty": by_difficulty,
        }
    return summary


def unlisted_audit(database: Path) -> dict[str, list[str]]:
    """Classify unlisted runs: solved with a write-up, solved without, duplicate or abandoned."""
    with sqlite3.connect(database) as db:
        sessions = [(run_id, json.loads(manifest)["title"]) for run_id, manifest in db.execute(
            "SELECT run_id, manifest FROM codex_sessions WHERE evaluation_split='unlisted'")]
        all_titles = db.execute("SELECT run_id, manifest FROM codex_sessions").fetchall()
        with_writeup = {row[0] for row in db.execute("SELECT run_id FROM ctf_writeups WHERE run_id IS NOT NULL")}
        on_board = {row[0] for row in db.execute(
            "SELECT run_id FROM ctf_contest_challenges WHERE run_id IS NOT NULL AND state='solved'")}
        solved_titles = {json.loads(manifest)["title"] for run_id, manifest in all_titles
                         if _last_status(db, run_id) == "solved"}
        groups: dict[str, list[str]] = {"solved_with_writeup": [], "solved_on_board": [], "solved_other": [],
                                        "duplicate_of_solved": [], "unsolved_or_scratch": []}
        for run_id, title in sessions:
            if _last_status(db, run_id) == "solved":
                key = ("solved_with_writeup" if run_id in with_writeup else
                       "solved_on_board" if run_id in on_board else "solved_other")
            else:
                key = "duplicate_of_solved" if title in solved_titles else "unsolved_or_scratch"
            groups[key].append(run_id)
    return groups
