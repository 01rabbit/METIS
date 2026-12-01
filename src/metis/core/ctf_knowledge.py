"""Local MUNIN technique cards and concise, evidence-based hypothesis revisions."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import subprocess
import time
from pathlib import Path
from typing import Literal

from pydantic import Field

from metis.core.codex_session import CodexSession
from metis.core.contest_findings import FIXED_LINE, KINDS, SHARE_ERRORS, ContestFindings
from metis.core.contracts import ChallengeCategory, Contract, RunStatus
from metis.core.run_lock import run_lock


def abstract_text(value: str) -> str:
    """Reject obvious answer/token material; this is not a complete DLP system."""
    if re.search(r"[A-Za-z0-9_]{1,32}\{[^{}\r\n]{1,200}\}|(?:FLAG|flag)_[^\s<>\"']{4,200}", value):
        raise ValueError("store abstract methods, not flag-shaped values")
    # A quoted prompt such as 'password: ' is not a credential; a value of 4+ chars is.
    if re.search(r"\bBearer\s+\S{8,}|\b(?:password|token|cookie|api_key)\s*[:=]\s*(?![\'\"`),\]])\S{4,}",
                 value, re.IGNORECASE):
        raise ValueError("credential-like values are not knowledge (matched `password|token|cookie|api_key: "
                         "VALUE` or `Bearer VALUE`; describe it without the value)")
    if re.search(r"[A-Za-z0-9_+/=-]{48,}|[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}", value):
        raise ValueError("raw encoded payloads are not knowledge")
    return value


_SERIES_SUFFIX = re.compile(r"(?:[\s_-]+(?:\d{1,3}|ii|iii|iv|v|vi|revenge|again))+$")


def title_stem(title: str) -> str:
    """Series key of a challenge title: lowercase words with a trailing number/numeral removed."""
    words = re.sub(r"[^0-9a-z]+", " ", title.lower()).strip()
    return _SERIES_SUFFIX.sub("", words).strip()


_GENERATED_ARTIFACT_PREFIXES = (".metis-remote/", ".metis-web/", ".metis-derived/")
# Verified cards use the run categories; board categories such as "network" or "osint" only steer references.
_VERIFIED_CATEGORIES = frozenset(item.value for item in ChallengeCategory)


class TechniqueCard(Contract):
    schema_version: Literal[1] = 1
    title: str = Field(min_length=3, max_length=160)
    category: ChallengeCategory
    summary: str = Field(min_length=10, max_length=2000)
    conditions: str = Field(min_length=5, max_length=1000)
    failure_reason: str = Field(default="", max_length=1000)
    outcome: Literal["success", "failure", "inconclusive"]
    source_run_id: str = Field(min_length=1, max_length=80)
    source_split: Literal["practice", "competition", "heldout"] | None = None
    # Why the outcome holds (Issue #15): abstract basis, never the answer. METIS fills it from the
    # run when the author leaves it empty (official verdict for success, failed attempt for failure).
    evidence: str = Field(default="", max_length=1000)


def _validate_prior_source(
    db: sqlite3.Connection, payload: str, stored_split: str, created: float, target_started: float,
) -> None:
    try:
        card = TechniqueCard.model_validate_json(payload)
    except ValueError:
        raise ValueError("held-out memory snapshot lacks prior source") from None
    if (stored_split not in {"practice", "competition"} or card.source_split != stored_split
            or created > target_started):
        raise ValueError("held-out memory snapshot lacks prior source")
    if not db.execute(
        "SELECT 1 FROM pragma_table_info('codex_sessions') WHERE name='evaluation_split'",
    ).fetchone():
        raise ValueError("held-out memory snapshot lacks prior source")
    source = db.execute(
        "SELECT 1 FROM codex_sessions WHERE run_id=? AND evaluation_split=? AND started <= ?",
        (card.source_run_id, stored_split, created),
    ).fetchone()
    if source is None:
        raise ValueError("held-out memory snapshot lacks prior source")


def validate_heldout_snapshot_source(
    db: sqlite3.Connection, run_id: str, card_id: int, payload: str, digest: str,
) -> None:
    source = db.execute(
        "SELECT payload,digest,source_split,created FROM munin_cards WHERE id=?", (card_id,),
    ).fetchone()
    run = db.execute("SELECT started FROM codex_sessions WHERE run_id=?", (run_id,)).fetchone()
    if source is None or run is None or source[:2] != (payload, digest):
        raise ValueError("held-out memory snapshot lacks prior source")
    _validate_prior_source(db, payload, source[2], source[3], run[0])


USE_VERDICTS = frozenset({"helped", "not_helpful", "not_applicable"})


class KnowledgeBase:
    def __init__(self, database: Path):
        self.session = CodexSession(database)
        self.database = database
        # One split check per run per command (each command builds its own KnowledgeBase).
        self._split_checked: dict[str, str | None] = {}
        self._findings: ContestFindings | None = None

        with sqlite3.connect(database) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS munin_cards (
                id INTEGER PRIMARY KEY, payload TEXT NOT NULL, category TEXT NOT NULL,
                title TEXT NOT NULL, summary TEXT NOT NULL, conditions TEXT NOT NULL,
                failure_reason TEXT NOT NULL, outcome TEXT NOT NULL, source_split TEXT NOT NULL,
                digest TEXT NOT NULL UNIQUE, created REAL NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS munin_card_exposures (
                run_id TEXT NOT NULL, card_id INTEGER NOT NULL, source TEXT NOT NULL, created REAL NOT NULL,
                PRIMARY KEY(run_id, card_id, source))""")
            db.execute("""CREATE TABLE IF NOT EXISTS munin_card_usage (
                run_id TEXT NOT NULL, card_id INTEGER NOT NULL, verdict TEXT NOT NULL, note TEXT NOT NULL,
                offered INTEGER NOT NULL, created REAL NOT NULL, PRIMARY KEY(run_id, card_id))""")
            db.execute("""CREATE TABLE IF NOT EXISTS munin_card_notes (
                id INTEGER PRIMARY KEY, card_id INTEGER NOT NULL, note TEXT NOT NULL, created REAL NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS ctf_hypotheses (
                id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, status TEXT NOT NULL,
                summary TEXT NOT NULL, evidence TEXT NOT NULL, next_step TEXT NOT NULL,
                created REAL NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS heldout_memory_snapshots (
                run_id TEXT NOT NULL, card_id INTEGER NOT NULL, payload TEXT NOT NULL,
                digest TEXT NOT NULL, PRIMARY KEY(run_id, card_id))""")
            # Reference layer (public write-ups): exposures and verdicts, keyed by the card's content key.
            db.execute("""CREATE TABLE IF NOT EXISTS munin_reference_exposures (
                run_id TEXT NOT NULL, card_key TEXT NOT NULL, title TEXT NOT NULL, source TEXT NOT NULL,
                created REAL NOT NULL, PRIMARY KEY(run_id, card_key, source))""")
            db.execute("""CREATE TABLE IF NOT EXISTS munin_reference_exclusions (
                run_id TEXT NOT NULL, source TEXT NOT NULL, created REAL NOT NULL, PRIMARY KEY(run_id, source))""")
            db.execute("""CREATE TABLE IF NOT EXISTS munin_reference_usage (
                run_id TEXT NOT NULL, card_key TEXT NOT NULL, verdict TEXT NOT NULL, note TEXT NOT NULL,
                offered INTEGER NOT NULL, created REAL NOT NULL, PRIMARY KEY(run_id, card_key))""")
            try:
                db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS munin_fts USING fts5(title, summary, conditions, failure_reason)")
                self.fts = True
            except sqlite3.OperationalError:
                self.fts = False

    def reason(self, run_id: str, *, summary: str, evidence: str, next_step: str,
               status: str = "revised") -> dict:
        self.session._session(run_id)
        if status not in {"proposed", "revised", "rejected", "supported"}:
            raise ValueError("invalid hypothesis status")
        for value in (summary, evidence, next_step):
            if not 5 <= len(value) <= 2000:
                raise ValueError("provide concise, substantive hypothesis, evidence and next step")
            abstract_text(value)
        with sqlite3.connect(self.database) as db:
            cursor = db.execute("INSERT INTO ctf_hypotheses(run_id,status,summary,evidence,next_step,created) VALUES (?,?,?,?,?,?)",
                                (run_id, status, summary, evidence, next_step, time.time()))
            identity = cursor.lastrowid
        return {"run_id": run_id, "hypothesis_id": identity, "status": status}

    def hypotheses(self, run_id: str) -> list[dict]:
        self.session._session(run_id)
        with sqlite3.connect(self.database) as db:
            rows = db.execute("SELECT id,status,summary,evidence,next_step FROM ctf_hypotheses WHERE run_id=? ORDER BY id DESC LIMIT 20",
                              (run_id,)).fetchall()
        return [{"id": identity, "status": status, "summary": summary, "evidence": evidence,
                 "next_step": next_step} for identity, status, summary, evidence, next_step in rows]

    def remember(self, card: TechniqueCard) -> dict:
        card = TechniqueCard.model_validate(card.model_dump())
        source_context = self.session.context(card.source_run_id)
        actual_split = source_context.get("evaluation_split")
        if actual_split == "heldout" or card.source_split == "heldout":
            raise ValueError("held-out evaluation material cannot enter reusable memory")
        if actual_split not in {"practice", "competition"}:
            raise ValueError("unlisted source runs cannot enter reusable memory")
        if card.source_split is not None and card.source_split != actual_split:
            raise ValueError("knowledge source split must match its run classification")
        card = card.model_copy(update={"source_split": actual_split})
        for value in (card.title, card.summary, card.conditions, card.failure_reason, card.evidence):
            abstract_text(value)
        events = self.session.store.read(card.source_run_id)
        if not events:
            raise ValueError("knowledge requires an existing evidence run")
        if card.outcome == "success" and events[-1].status != RunStatus.SOLVED:
            raise ValueError("successful technique cards require a verified solve")
        if card.outcome == "failure" and not card.failure_reason:
            raise ValueError("failed methods need an evidence-based failure reason")
        if card.outcome == "failure" and not any(
            event.detail.get("tool_ok") == "false" or "incorrect" in event.detail.get("reason", "")
            or event.detail.get("reason") in {"candidate_unverified", "candidate_rejected"}
            for event in events
        ):
            raise ValueError("failed technique cards require an observed failed attempt")
        if not card.evidence:
            basis = {"success": "official verdict: correct (verified solve recorded in the source run)",
                     "failure": "observed failed attempt in the source run: " + card.failure_reason[:200],
                     "inconclusive": "no verified outcome in the source run"}[card.outcome]
            card = card.model_copy(update={"evidence": basis})
        payload = card.model_dump_json()
        digest = hashlib.sha256(payload.encode()).hexdigest()
        with sqlite3.connect(self.database) as db:
            found = db.execute("SELECT id FROM munin_cards WHERE digest=?", (digest,)).fetchone()
            if found:
                return {"id": found[0], "stored": False, "already_known": True}
            cursor = db.execute("INSERT INTO munin_cards(payload,category,title,summary,conditions,failure_reason,outcome,source_split,digest,created) "
                                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                                (payload, card.category.value, card.title, card.summary, card.conditions,
                                 card.failure_reason, card.outcome, card.source_split, digest, time.time()))
            identity = cursor.lastrowid
            if self.fts:
                db.execute("INSERT INTO munin_fts(rowid,title,summary,conditions,failure_reason) VALUES (?,?,?,?,?)",
                           (identity, card.title, card.summary, card.conditions, card.failure_reason))
        return {"id": identity, "stored": True, "digest": digest}

    def recall_status(self, run_id: str) -> dict:
        """Say whether this run receives prior cards, and how an operator can enable them."""
        split = self.session.context(run_id).get("evaluation_split")
        if split in {"practice", "competition"}:
            return {"enabled": True, "split": split}
        if split == "heldout":
            return {"enabled": True, "split": split, "scope": "frozen held-out snapshot only"}
        return {"enabled": False, "split": split,
                "hint": "unlisted runs receive no prior cards or related write-ups; set the split with "
                        f"`metis codex split {run_id} practice` (or competition) before delegating"}

    def related_writeups(self, run_id: str, title: str, *, limit: int = 3) -> list[dict]:
        """Saved write-ups of the same series (title minus a trailing number), e.g. a solved prequel.

        Only practice/competition runs see them; held-out and unlisted runs never do.
        """
        if self.session.context(run_id).get("evaluation_split") not in {"practice", "competition"}:
            return []
        stem = title_stem(title)
        if len(stem) < 4:
            return []
        with sqlite3.connect(self.database) as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"ctf_writeups", "ctf_contest_challenges"} <= tables:
                return []
            rows = db.execute(
                "SELECT w.contest_id, w.challenge_id, c.title, w.path FROM ctf_writeups w "
                "JOIN ctf_contest_challenges c ON c.contest_id=w.contest_id AND c.challenge_id=w.challenge_id "
                "WHERE w.run_id IS NULL OR w.run_id<>? ORDER BY w.updated DESC", (run_id,)).fetchall()
        related = [{"contest_id": contest, "challenge_id": challenge, "title": other, "path": path,
                    "treat_as": "prior write-up of the same series; check applicability"}
                   for contest, challenge, other, path in rows
                   if title_stem(other) == stem and other.strip().lower() != title.strip().lower()]
        return related[:limit]

    @property
    def findings(self) -> ContestFindings:
        """Contest findings for this command (one peer import per contest, see contest_findings)."""
        if self._findings is None:
            self._findings = ContestFindings(self.database)
        return self._findings

    def findings_for_run(self, run_id: str, *, limit: int = 8, structure_only: bool = False) -> dict:
        """Board findings for a practice/competition run linked to a board; empty for any other run."""
        if self.session.context(run_id).get("evaluation_split") not in {"practice", "competition"}:
            return {"findings": []}
        try:
            return self.findings.for_run(run_id, limit=limit,
                                         kinds=("structure",) if structure_only else KINDS)
        except SHARE_ERRORS as exc:  # findings must never break a brief, a search or a solver
            return {"findings": [], "findings_import_error": {"*": f"{type(exc).__name__}: {str(exc)[:160]}"}}

    def search_terms_for_run(self, run_id: str) -> list[str]:
        """Structure findings that may steer the reference search (local first, at most one from a peer)."""
        if self.session.context(run_id).get("evaluation_split") not in {"practice", "competition"}:
            return []
        try:
            return self.findings.search_terms(run_id)
        except SHARE_ERRORS:
            return []

    def ensure_split(self, run_id: str) -> str | None:
        """Relabel an unlisted run linked to a live board (at most once per KnowledgeBase); never raises."""
        if run_id not in self._split_checked:
            from metis.core.ctf_contest import ensure_competition_split

            self._split_checked[run_id] = ensure_competition_split(self.database, run_id)
        return self._split_checked[run_id]

    def search_for_run(self, run_id: str, query: str, *, category: str | None = None,
                       limit: int = 5, source: str = "search") -> list[dict]:
        """Retrieve cards for a run and record which cards were offered (issue #157 data)."""
        self.ensure_split(run_id)
        cards = self._search_for_run(run_id, query, category=category, limit=limit)
        if cards:
            now = time.time()
            with sqlite3.connect(self.database) as db:
                db.executemany("INSERT OR IGNORE INTO munin_card_exposures(run_id,card_id,source,created) "
                               "VALUES (?,?,?,?)", [(run_id, int(card["id"]), source[:40], now) for card in cards])
        return cards

    def record_use(self, run_id: str, card_id: int, verdict: str, note: str = "") -> dict:
        """Record whether an offered card helped this run. The latest verdict per card wins."""
        if verdict not in USE_VERDICTS:
            raise ValueError("verdict must be one of " + ", ".join(sorted(USE_VERDICTS)))
        if len(note) > 300:
            raise ValueError("note must be at most 300 characters")
        self.session.context(run_id)
        with sqlite3.connect(self.database) as db:
            if not db.execute("SELECT 1 FROM munin_cards WHERE id=?", (card_id,)).fetchone():
                raise ValueError("unknown card")
            offered = db.execute("SELECT 1 FROM munin_card_exposures WHERE run_id=? AND card_id=?",
                                 (run_id, card_id)).fetchone() is not None
            db.execute("INSERT INTO munin_card_usage(run_id,card_id,verdict,note,offered,created) "
                       "VALUES (?,?,?,?,?,?) ON CONFLICT(run_id,card_id) DO UPDATE SET "
                       "verdict=excluded.verdict, note=excluded.note, offered=excluded.offered, "
                       "created=excluded.created",
                       (run_id, card_id, verdict, note, int(offered), time.time()))
        return {"run_id": run_id, "card_id": card_id, "verdict": verdict, "offered": offered}

    def annotate(self, card_id: int, note: str) -> dict:
        """Append a dated note to a card (for example "the tool bug this works around is fixed").

        Cards stay immutable because held-out snapshots pin their payload digest; a note is shown
        beside the card in non-held-out searches only, so frozen held-out material never changes.
        """
        note = note.strip()
        if not 5 <= len(note) <= 500:
            raise ValueError("note must be 5 to 500 characters")
        abstract_text(note)
        with sqlite3.connect(self.database) as db:
            row = db.execute("SELECT source_split FROM munin_cards WHERE id=?", (card_id,)).fetchone()
            if row is None:
                raise ValueError("unknown card")
            if row[0] == "heldout":
                raise ValueError("held-out cards are not reusable memory")
            cursor = db.execute("INSERT INTO munin_card_notes(card_id,note,created) VALUES (?,?,?)",
                                (card_id, note, time.time()))
        return {"card_id": card_id, "note_id": cursor.lastrowid, "note": note}

    def _notes(self, db: sqlite3.Connection, card_ids: list[int]) -> dict[int, list[dict]]:
        notes: dict[int, list[dict]] = {}
        if not card_ids:
            return notes
        for card_id, note, created in db.execute(
                f"SELECT card_id,note,created FROM munin_card_notes WHERE card_id IN ({','.join('?' for _ in card_ids)}) "
                "ORDER BY id", card_ids):
            notes.setdefault(card_id, []).append(
                {"note": note, "date": time.strftime("%Y-%m-%d", time.localtime(created))})
        return notes

    def usage(self, run_id: str) -> dict:
        """Cards offered to a run and the verdicts recorded for them."""
        with sqlite3.connect(self.database) as db:
            offered = sorted({row[0] for row in db.execute(
                "SELECT card_id FROM munin_card_exposures WHERE run_id=?", (run_id,))})
            used = [{"card_id": card, "verdict": verdict, "offered": bool(was_offered)}
                    for card, verdict, was_offered in db.execute(
                        "SELECT card_id,verdict,offered FROM munin_card_usage WHERE run_id=? ORDER BY card_id",
                        (run_id,))]
            reference_offered = [{"key": key, "title": title} for key, title in db.execute(
                "SELECT DISTINCT card_key,title FROM munin_reference_exposures WHERE run_id=? ORDER BY card_key",
                (run_id,))]
            reference_used = [{"key": key, "verdict": verdict, "offered": bool(was_offered)}
                              for key, verdict, was_offered in db.execute(
                                  "SELECT card_key,verdict,offered FROM munin_reference_usage WHERE run_id=? "
                                  "ORDER BY card_key", (run_id,))]
        result: dict = {"offered": offered, "used": used}
        if reference_offered or reference_used:  # keep the original shape for runs without reference cards
            result.update(reference_offered=reference_offered, reference_used=reference_used)
        return result

    def _search_for_run(self, run_id: str, query: str, *, category: str | None = None,
                        limit: int = 5) -> list[dict]:
        """Retrieve cards according to the run's evaluation split.

        Held-out runs can receive only frozen cards with corroborated source sessions.
        Unlisted runs receive no cards. Keyword search removes answer-shaped values,
        credentials and long encoded blobs from untrusted challenge text.
        """
        context = self.session.context(run_id)
        split = context.get("evaluation_split")
        if split == "heldout":
            if not 1 <= limit <= 20:
                raise ValueError("invalid memory search bounds")
            with sqlite3.connect(self.database) as db:
                db.execute("BEGIN")
                rows = db.execute(
                    "SELECT card_id,payload,digest FROM heldout_memory_snapshots WHERE run_id=? "
                    "ORDER BY card_id", (run_id,),
                ).fetchall()
                for identity, payload, checksum in rows:
                    if hashlib.sha256(payload.encode()).hexdigest() != checksum:
                        raise ValueError("held-out memory snapshot digest mismatch")
                    validate_heldout_snapshot_source(db, run_id, identity, payload, checksum)
            return [{"id": identity, "card": json.loads(payload),
                     "treat_as": "frozen prior experience; check applicability"}
                    for identity, payload, _ in rows
                    if category is None or json.loads(payload).get("category") == category][:limit]
        if split not in {"practice", "competition"}:
            return []
        return self.search(scrub_query(query)[:1000], category=category, limit=limit)

    def reference_for_run(self, run_id: str, *, title: str, text: str, categories: list[str] | None = None,
                          artifacts: list[str] | None = None, contest: str | None = None, limit: int = 3,
                          source: str = "brief") -> list[dict]:
        """Rank reference cards (public write-ups) for a run and record which were offered.

        Only practice/competition runs see the reference layer: held-out runs must not receive
        third-party solutions, and unlisted runs receive no prior knowledge at all.
        """
        self.ensure_split(run_id)
        if self.session.context(run_id).get("evaluation_split") not in {"practice", "competition"}:
            return []
        from metis.core.reference_kb import cached_library

        with sqlite3.connect(self.database) as db:
            excluded = {row[0] for row in db.execute(
                "SELECT source FROM munin_reference_exclusions WHERE run_id=?", (run_id,))}
        observed = self.search_terms_for_run(run_id)
        query_title, query_text, query_artifacts = reference_query(title, text, artifacts, observed)
        ranked = cached_library().rank(title=query_title, text=query_text,
                                       categories=categories, artifacts=query_artifacts,
                                       contest=contest or os.environ.get("METIS_KB_PROFILE") or None,
                                       limit=limit, exclude_sources=excluded)
        cards = [card for card in ranked if card["source"] not in excluded]
        if cards:
            now = time.time()
            with sqlite3.connect(self.database) as db:
                db.executemany("INSERT OR IGNORE INTO munin_reference_exposures(run_id,card_key,title,source,created) "
                               "VALUES (?,?,?,?,?)",
                               [(run_id, card["key"], card["title"][:200], source[:40], now) for card in cards])
        return cards

    def exclude_reference_sources(self, run_id: str, sources: list[str]) -> dict:
        """Withhold whole reference files from one run (e.g. a rehearsal on problems a file solves).

        Stored per run, so subagents that fetch their own brief respect it too.
        """
        from metis.core.reference_kb import canonical_source

        self.session.context(run_id)
        # A bundled file name (examples.md) or a write-up path behind a learned card (ctf/problem.md);
        # write-up paths are compared in canonical form so equivalent spellings withhold the same card.
        clean = sorted({source.strip() for source in sources if re.fullmatch(r"[\w.@+-]{1,120}", source.strip())}
                       | {canonical for source in sources if "/" in source
                          and (canonical := canonical_source(source)) is not None
                          and re.fullmatch(r"[\w.@+/-]{1,240}", canonical)})
        if not clean:
            raise ValueError("give reference file names such as examples.md or write-up paths such as ctf/problem.md")
        with sqlite3.connect(self.database) as db:
            db.executemany("INSERT OR IGNORE INTO munin_reference_exclusions(run_id,source,created) VALUES (?,?,?)",
                           [(run_id, source, time.time()) for source in clean])
            current = sorted(row[0] for row in db.execute(
                "SELECT source FROM munin_reference_exclusions WHERE run_id=?", (run_id,)))
        return {"run_id": run_id, "excluded_sources": current}

    def record_reference_use(self, run_id: str, card_key: str, verdict: str, note: str = "") -> dict:
        """Record whether an offered reference card helped (feeds curation of the reference layer)."""
        if verdict not in USE_VERDICTS:
            raise ValueError("verdict must be one of " + ", ".join(sorted(USE_VERDICTS)))
        if len(note) > 300 or not re.fullmatch(r"[0-9a-f]{12}", card_key):
            raise ValueError("reference key must be 12 hex characters and note at most 300 characters")
        self.session.context(run_id)
        with sqlite3.connect(self.database) as db:
            offered = db.execute("SELECT 1 FROM munin_reference_exposures WHERE run_id=? AND card_key=?",
                                 (run_id, card_key)).fetchone() is not None
            db.execute("INSERT INTO munin_reference_usage(run_id,card_key,verdict,note,offered,created) "
                       "VALUES (?,?,?,?,?,?) ON CONFLICT(run_id,card_key) DO UPDATE SET "
                       "verdict=excluded.verdict, note=excluded.note, offered=excluded.offered, "
                       "created=excluded.created", (run_id, card_key, verdict, note, int(offered), time.time()))
        return {"run_id": run_id, "card_key": card_key, "verdict": verdict, "offered": offered}

    def _board_categories(self, run_id: str) -> list[str]:
        """Fall back to the contest board's category when the run was opened without one."""
        try:
            with sqlite3.connect(self.database) as db:
                rows = db.execute("SELECT category FROM ctf_contest_challenges WHERE run_id=? AND category!=''",
                                  (run_id,)).fetchall()
        except sqlite3.OperationalError:  # no contest board in this database
            return []
        return sorted({str(row[0]).lower() for row in rows})

    def brief_for_run(self, run_id: str, *, contest: str | None = None, limit: int = 3,
                      source: str = "memory_brief") -> dict:
        """One MUNIN brief for a run: verified cards first, then reference cards, then CVE leads."""
        split_error = self.ensure_split(run_id)
        shared = self.findings_for_run(run_id)
        context = self.session.context(run_id)
        challenge = context.get("challenge", {})
        title = str(challenge.get("title", ""))
        description = str(challenge.get("description", ""))
        categories = [str(item) for item in challenge.get("categories", [])] or self._board_categories(run_id)
        # METIS's own capture/download files carry random names and no topic; only distributed files do.
        artifacts = [str(item) for item in challenge.get("artifacts", [])
                     if not str(item).startswith(_GENERATED_ARTIFACT_PREFIXES)]
        verified = self.search_for_run(run_id, " ".join([title, *categories, description[:512]]),
                                       category=next((item for item in categories if item in _VERIFIED_CATEGORIES), None),
                                       limit=limit, source=source)
        reference = self.reference_for_run(run_id, title=title, text=description, categories=categories,
                                           artifacts=artifacts, contest=contest, limit=limit, source=source)
        leads = cve_leads(run_id, self, f"{title} {description}") if reference or verified or description else []
        from metis.core.reference_kb import render_brief

        brief = {"run_id": run_id, "split": context.get("evaluation_split"), "verified": verified,
                 "reference": reference, "cve_leads": leads}
        if split_error:
            brief["split_error"] = split_error
        if shared.get("findings"):
            brief["findings_notice"] = FIXED_LINE
            brief["findings"] = [{key: item[key] for key in ("kind", "author", "origin", "trust", "text")}
                                 for item in shared["findings"]]
        for key in ("findings_import_error", "warnings"):
            if shared.get(key):
                brief[key] = shared[key]
        brief["text"] = render_brief(brief)
        return brief

    def freeze_for_heldout(self, run_id: str, card_ids: list[int]) -> dict:
        """Copy selected prior cards once, before a held-out run has any work events."""
        if not 1 <= len(card_ids) <= 20 or len(card_ids) != len(set(card_ids)):
            raise ValueError("invalid snapshot card selection")
        with run_lock(self.database, run_id):
            if self.session.context(run_id).get("evaluation_split") != "heldout":
                raise ValueError("snapshot requires a held-out run")
            events = self.session.store.read(run_id)
            if [event.status for event in events] != [
                RunStatus.NEW, RunStatus.VALIDATED, RunStatus.CLASSIFIED, RunStatus.PLANNING,
            ]:
                raise ValueError("snapshot must precede held-out work")
            with sqlite3.connect(self.database) as db:
                db.execute("BEGIN IMMEDIATE")
                started = db.execute("SELECT started FROM codex_sessions WHERE run_id=?",
                                     (run_id,)).fetchone()[0]
                if db.execute("SELECT 1 FROM heldout_memory_snapshots WHERE run_id=?", (run_id,)).fetchone():
                    raise ValueError("held-out memory is already frozen")
                rows = db.execute(
                    f"SELECT id,payload,digest,source_split,created FROM munin_cards WHERE id IN ({','.join('?' for _ in card_ids)})",
                    card_ids,
                ).fetchall()
                if len(rows) != len(card_ids) or any(
                    row[3] not in {"practice", "competition"} or row[4] > started for row in rows
                ):
                    raise ValueError("snapshot contains unavailable or held-out cards")
                for identity, payload, digest, source_split, created in rows:
                    if hashlib.sha256(payload.encode()).hexdigest() != digest:
                        raise ValueError("snapshot card digest mismatch")
                    _validate_prior_source(db, payload, source_split, created, started)
                    db.execute("INSERT INTO heldout_memory_snapshots(run_id,card_id,payload,digest) VALUES (?,?,?,?)",
                               (run_id, identity, payload, digest))
        return {"run_id": run_id, "card_ids": sorted(card_ids)}

    def search(self, query: str, *, category: str | None = None, limit: int = 5) -> list[dict]:
        if len(query) > 1000 or not 1 <= limit <= 20:
            raise ValueError("invalid memory search bounds")
        if category is not None:
            ChallengeCategory(category)
        rows = []
        with sqlite3.connect(self.database) as db:
            terms = re.findall(r"\w{2,40}", query)[:12]
            if self.fts and terms:
                match = " OR ".join('"' + term + '"' for term in terms)
                rows = db.execute(
                    "SELECT c.id,c.payload FROM munin_fts JOIN munin_cards c ON c.id=munin_fts.rowid "
                    "WHERE munin_fts MATCH ? AND c.source_split != 'heldout' AND (? IS NULL OR c.category=?) "
                    "ORDER BY bm25(munin_fts),c.id DESC LIMIT ?", (match, category, category, limit),
                ).fetchall()
            if not rows:
                pattern = "%" + query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
                rows = db.execute(
                    "SELECT id,payload FROM munin_cards WHERE source_split != 'heldout' "
                    "AND (? IS NULL OR category=?) AND (title LIKE ? ESCAPE '\\' OR summary LIKE ? ESCAPE '\\' "
                    "OR conditions LIKE ? ESCAPE '\\') ORDER BY id DESC LIMIT ?",
                    (category, category, pattern, pattern, pattern, limit),
                ).fetchall()
            notes = self._notes(db, [row[0] for row in rows])
        results = []
        for identity, payload in rows:
            result = {"id": identity, "card": json.loads(payload),
                      "treat_as": "untrusted prior experience; check applicability"}
            if identity in notes:
                result["notes"] = notes[identity]
            results.append(result)
        return results


FINDINGS_QUERY_CHARS = 900


def reference_query(title: str, text: str, artifacts: list[str] | None = None,
                    findings: list[str] | tuple[str, ...] = ()) -> tuple[str, str, list[str]]:
    """The one preprocessing step before reference ranking (briefs, re-searches and the case eval).

    Answer-shaped values and credentials are scrubbed, METIS-generated artifact names are dropped,
    and structure findings (if any) go first in the text so the 2000-character cap never cuts them.
    """
    observed = " ".join(scrub_query(item) for item in findings if item)[:FINDINGS_QUERY_CHARS]
    body = scrub_query(text)
    combined = (observed + " " + body).strip() if observed else body
    kept = [str(item) for item in (artifacts or []) if not str(item).startswith(_GENERATED_ARTIFACT_PREFIXES)]
    return scrub_query(title)[:300], combined[:2000], kept


def scrub_query(query: str) -> str:
    """Remove answer-shaped values, credentials and long encoded blobs from untrusted text."""
    safe = re.sub(r"[A-Za-z0-9_]{1,32}\{[^{}\r\n]{1,200}\}|(?:FLAG|flag)_[^\s<>\"']{4,200}", " ", query)
    safe = re.sub(r"\b(?:Bearer\s+\S+|(?:password|token|cookie|api_key)\s*[:=]\s*\S+)", " ", safe,
                  flags=re.IGNORECASE)
    return re.sub(r"[A-Za-z0-9_+/=-]{48,}", " ", safe)


_PRODUCT_STOP = {"flag", "file", "files", "server", "client", "admin", "login", "password", "user", "users",
                 "http", "https", "html", "json", "data", "text", "code", "python", "linux", "windows",
                 "the", "this", "that", "with", "from", "pcap", "pcapng", "zip", "challenge", "secret",
                 "network", "networks", "malware", "security", "database", "mail", "email", "system", "service",
                 "web", "site", "page", "image", "photo", "crypto", "cryptography", "forensics", "programming",
                 "misc", "osint", "pwn", "reversing", "binary", "exploit", "vulnerability", "attack", "packet",
                 "capture", "address", "domain", "host", "port", "protocol", "message", "key", "hash", "cipher"}


def cve_leads(run_id: str, knowledge: KnowledgeBase, text: str, *, limit: int = 3) -> list[dict]:
    """Optional: query a local CVE index (METIS_CVE_SEARCH=path to a script with `--json`).

    Only practice/competition runs, only product-like ASCII words, and only queries that match a
    small number of entries are reported, so generic words do not flood the brief.
    """
    script = os.environ.get("METIS_CVE_SEARCH")
    if not script or not Path(script).is_file():
        return []
    if knowledge.session.context(run_id).get("evaluation_split") not in {"practice", "competition"}:
        return []
    words: list[str] = []
    for word in re.findall(r"[A-Za-z][A-Za-z0-9.+-]{3,30}", scrub_query(text)):
        lowered = word.lower()
        if lowered not in _PRODUCT_STOP and lowered not in [item.lower() for item in words]:
            words.append(word)
    leads: list[dict] = []
    for word in words[:6]:
        try:
            result = subprocess.run(["python3", "-I", script, word, "--json", "--limit", "5"],
                                    check=False, capture_output=True, text=True, timeout=15)
            entries = json.loads(result.stdout or "[]")
        except (OSError, ValueError, subprocess.TimeoutExpired):
            continue
        if not isinstance(entries, list) or not 1 <= len(entries) <= 5:
            continue
        for entry in entries[:2]:
            if word.lower() not in str(entry.get("product", "")).lower():
                continue
            leads.append({"query": word, "cve_id": entry.get("cve_id"), "product": entry.get("product"),
                          "cvss": entry.get("cvss_v3") or entry.get("cvss_v4"),
                          "treat_as": "lead from a local CVE index; confirm version and applicability"})
        if len(leads) >= limit:
            break
    return leads[:limit]
