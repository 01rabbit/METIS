"""Case-based retrieval evaluation for the MUNIN reference layer.

``reference_kb.evaluate`` only checks that a card finds itself. This module checks what matters in a
contest: given what a solver could observe (the statement at the start, the structure found when
stuck), do useful cards reach the top three, and do method cards stay out of unrelated problems?

Cases live in ``knowledge/eval/cases.json`` (shipped as ``metis/knowledge_eval`` in a wheel). Each case
is ranked through the same preprocessing as production (``ctf_knowledge.reference_query``) against a
library rebuilt without the case's ``exclude_sources``, so IDF and length statistics match the
library a solver had on the day. This is a measurement, never a gate on any command.
"""

from __future__ import annotations

import collections
import os
import re
import stat
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from metis.core.reference_kb import PROFILES, ReferenceCard, ReferenceLibrary, load_cards, tokens

MAX_CASE_FILE = 256 * 1024
TOP = 3
RARE_CARD_COUNT = 3


def bundled_cases() -> Path:
    """The shipped cases: package data in an installed wheel, else the checkout's knowledge/eval."""
    packaged = Path(__file__).resolve().parents[1] / "knowledge_eval" / "cases.json"
    if packaged.is_file():
        return packaged
    return Path(__file__).resolve().parents[3] / "knowledge" / "eval" / "cases.json"


def bundled_reference_dir() -> Path:
    from metis.core.reference_kb import _bundled_library

    return _bundled_library()


class RetrievalExpectation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str = Field(min_length=1, max_length=120)
    title_contains: str = Field(min_length=1, max_length=80)


class RetrievalCase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9-]{3,64}$")
    kind: Literal["positive", "negative"]
    stage: Literal["start", "stuck", "brief"]
    gating: bool
    title: str = Field(default="", max_length=300)
    text: str = Field(default="", max_length=2000)
    findings: list[str] = Field(default_factory=list, max_length=3)
    categories: list[str] = Field(default_factory=list, max_length=4)
    artifacts: list[str] = Field(default_factory=list, max_length=32)
    contests: list[str | None] = Field(default_factory=lambda: list[str | None]([None]), min_length=1, max_length=5)
    exclude_sources: list[str] = Field(default_factory=list, max_length=20)
    expect: list[RetrievalExpectation] = Field(default_factory=list, max_length=10)
    forbid_sources: list[str] = Field(default_factory=list, max_length=10)
    # A negative can also forbid single cards (by source and title), for a card whose file holds
    # cards that may rightly appear.
    forbid_cards: list[RetrievalExpectation] = Field(default_factory=list, max_length=10)
    provenance: str = Field(min_length=3, max_length=400)

    @field_validator("findings")
    @classmethod
    def _short_findings(cls, value: list[str]) -> list[str]:
        if any(len(item) > 300 for item in value):
            raise ValueError("each finding is at most 300 characters")
        return value

    @field_validator("contests")
    @classmethod
    def _known_profiles(cls, value: list[str | None]) -> list[str | None]:
        unknown = [item for item in value if item is not None and item not in PROFILES]
        if unknown:
            raise ValueError("unknown contest profile: " + ", ".join(unknown))
        return value

    @model_validator(mode="after")
    def _shape(self) -> RetrievalCase:
        if self.kind == "positive" and not self.expect:
            raise ValueError("a positive case needs at least one expectation")
        if self.kind == "negative" and not (self.forbid_sources or self.forbid_cards):
            raise ValueError("a negative case needs at least one forbidden source or card")
        if self.kind == "positive" and self.forbid_cards:
            raise ValueError("forbid_cards belongs to negative cases")
        if self.findings and self.stage == "start":
            raise ValueError("findings belong to the stuck or brief stage")
        return self


class RetrievalCaseFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: Literal[1]
    generic_terms: list[str] = Field(default_factory=list, max_length=100)
    cases: list[RetrievalCase] = Field(min_length=1, max_length=200)

    @model_validator(mode="after")
    def _unique_ids(self) -> RetrievalCaseFile:
        counts = collections.Counter(case.id for case in self.cases)
        duplicated = sorted(name for name, count in counts.items() if count > 1)
        if duplicated:
            raise ValueError("duplicate case id: " + ", ".join(duplicated))
        return self


def load_cases(path: Path) -> RetrievalCaseFile:
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("case file must be a regular file")
        if info.st_size > MAX_CASE_FILE:
            raise ValueError("case file is larger than 256 KB")
        raw = os.read(descriptor, MAX_CASE_FILE + 1)
    finally:
        os.close(descriptor)
    if len(raw) > MAX_CASE_FILE:
        raise ValueError("case file is larger than 256 KB")
    return RetrievalCaseFile.model_validate_json(raw)


def _query(case: RetrievalCase) -> dict:
    from metis.core.ctf_knowledge import reference_query

    title = "" if case.stage == "stuck" else case.title
    findings = case.findings if case.stage in {"stuck", "brief"} else []
    query_title, query_text, query_artifacts = reference_query(title, case.text, case.artifacts, findings)
    return {"title": query_title, "text": query_text, "artifacts": query_artifacts,
            "categories": list(case.categories)}


def _hit(item: dict, expectation: RetrievalExpectation) -> bool:
    return item["source"] == expectation.source and expectation.title_contains in item["title"]


def run_case(cards: list[ReferenceCard], case: RetrievalCase) -> dict:
    """Rank one case under each of its profiles; it passes only if every profile passes."""
    excluded = set(case.exclude_sources)
    library = ReferenceLibrary([card for card in cards if card.source not in excluded])
    query = _query(case)
    missing = [expectation.model_dump() for expectation in case.expect
               if not any(card.source == expectation.source and expectation.title_contains in card.title
                          for card in library.cards)]
    runs = []
    for profile in case.contests:
        ranked = library.rank(**query, contest=profile, limit=TOP)
        top = [{"key": item["key"], "title": item["title"], "source": item["source"], "score": item["score"]}
               for item in ranked[:TOP]]
        if case.kind == "positive":
            passed = any(_hit(item, expectation) for item in top for expectation in case.expect)
        else:
            # A negative only counts when the search returned something: an empty result says nothing
            # about intrusion and would let a broken library pass the gate.
            passed = bool(top) and not any(
                item["source"] in case.forbid_sources or any(_hit(item, card) for card in case.forbid_cards)
                for item in top)
        runs.append({"contest": profile, "passed": passed, "top": top})
    return {"id": case.id, "kind": case.kind, "stage": case.stage, "gating": case.gating,
            "passed": all(run["passed"] for run in runs), "missing_card": missing, "runs": runs}


def evaluate_cases(cards: list[ReferenceCard], case_file: RetrievalCaseFile) -> dict:
    results = [run_case(cards, case) for case in case_file.cases]

    def tally(rows: list[dict]) -> dict:
        summary: dict[str, str] = {}
        for stage in ("start", "stuck", "brief"):
            positives = [row for row in rows if row["kind"] == "positive" and row["stage"] == stage]
            if positives:
                summary[f"positive_{stage}"] = f"{sum(row['passed'] for row in positives)}/{len(positives)}"
        negatives = [row for row in rows if row["kind"] == "negative"]
        if negatives:
            summary["negative_clean"] = f"{sum(row['passed'] for row in negatives)}/{len(negatives)}"
        return summary

    return {"cases": results, "summary": tally(results),
            "gating_summary": tally([row for row in results if row["gating"]]),
            "gating_passed": all(row["passed"] for row in results if row["gating"])}


def card_hits(cards: list[ReferenceCard]) -> dict[str, dict[str, bool]]:
    """Per-card version of ``reference_kb.evaluate``: title top-1 and recognize top-3, keyed by card."""
    library = ReferenceLibrary(cards)
    hits: dict[str, dict[str, bool]] = {}
    for card in library.cards:
        entry: dict[str, bool] = {}
        name = re.match(r"(.+?)（[^）]*(?:CTF|ctf)[^）]*）", card.title)
        if name:
            top = library.rank(title=name.group(1).strip(), limit=1)
            entry["title_top1"] = bool(top) and top[0]["title"].startswith(name.group(1))
        query = card.fields.get("recognize", "").strip()
        if len(query) >= 20:
            ranked = library.rank(text=query, limit=5)
            entry["recognize_top3"] = any(item["key"] == card.key for item in ranked[:3])
        if entry:
            hits[card.key] = entry
    return hits


def regressions(before: dict[str, dict[str, bool]], after: dict[str, dict[str, bool]]) -> list[dict]:
    """Checks that a card passed before and fails after (cards only present in ``after`` are ignored)."""
    lost = []
    for key, checks in before.items():
        for name, passed in checks.items():
            if passed and not after.get(key, {}).get(name, False):
                lost.append({"key": key, "check": name})
    return lost


def _card_terms(card: ReferenceCard) -> set[str]:
    return set(tokens(" ".join([card.title, *card.fields.values()])))


def copied_terms(card: ReferenceCard, case_file: RetrievalCaseFile, cards: list[ReferenceCard],
                 method_source: str) -> list[str]:
    """Rare case terms that also appear in a method card (a sign that case wording was copied in).

    Rarity is counted over the bundled library without the method cards; ``exclude_sources`` is not
    applied. Terms in the case file's ``generic_terms`` are allowed.
    """
    allowed: set[str] = set()
    for term in case_file.generic_terms:
        allowed.update(tokens(term))
    frequency: collections.Counter = collections.Counter()
    for other in cards:
        if other.source != method_source:
            frequency.update(_card_terms(other))
    case_terms: set[str] = set()
    for case in case_file.cases:
        case_terms.update(tokens(" ".join([case.title, case.text, *case.findings])))
    shared = case_terms & _card_terms(card)
    return sorted(term for term in shared
                  if frequency.get(term, 0) <= RARE_CARD_COUNT and term not in allowed)


def evaluate_bundled(case_path: Path | None = None, library_dir: Path | None = None,
                     method_source: str = "methodology.md") -> dict:
    """Everything the case report needs, from the shipped (or given) cases and library."""
    case_file = load_cases(case_path or bundled_cases())
    cards = load_cards(library_dir or bundled_reference_dir())
    result = evaluate_cases(cards, case_file)
    without = [card for card in cards if card.source != method_source]
    method_cards = [card for card in cards if card.source == method_source]
    result["method_cards"] = len(method_cards)
    # Per-card regressions compare the library with and without the method cards; with no method cards
    # there is nothing to compare, which is reported as such rather than as an empty (passing) list.
    result["regressions"] = (regressions(card_hits(without), card_hits(cards)) if method_cards
                             else "not applicable: no method cards in the library")
    result["copied_terms"] = {card.title: copied_terms(card, case_file, cards, method_source)
                              for card in method_cards}
    return result
