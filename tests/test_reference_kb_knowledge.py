from __future__ import annotations

import json
from pathlib import Path

from metis.core.reference_kb import load_cards, parse_knowledge

KNOWLEDGE = """# 手法ナレッジ（MUNIN）

## crypto

### Low-density knapsack by lattice reduction（成功） — [出典](alpacahack-daily/iwashi.md)
<!-- munin:0123456789abcdef -->

Reduce a CJLOSS lattice; the shortest vector carries the 0/1 solution.

- 適用条件: public weights much longer than the number of items

### Timing oracle on regex matching（未確定） — [出典](alpacahack-daily-2026-02/hit-and-hit.md)

Measure match time per prefix.

- 適用条件: a regex is matched against a secret
- 失敗理由: the timing difference was below network jitter

## web

### Held-out technique（成功） — [出典](secret/held.md)

Never offered.
"""


PRACTICE = frozenset({"alpacahack-daily/iwashi.md", "alpacahack-daily-2026-02/hit-and-hit.md", "secret/held.md"})


def _write(tmp_path: Path, knowledge: str = KNOWLEDGE, split: object | None = None) -> Path:
    path = tmp_path / "KNOWLEDGE.md"
    path.write_text(knowledge, encoding="utf-8")
    if split is not None:
        (tmp_path / "EVALUATION_SPLIT.json").write_text(
            split if isinstance(split, str) else json.dumps(split), encoding="utf-8")
    return path


def _split(practice: list[str], heldout: list[str] = []) -> dict:  # noqa: B006 - read-only default
    return {"policy": "test", "practice": [{"writeup": w} for w in practice],
            "heldout": [{"writeup": w} for w in heldout]}


def test_knowledge_cards_keep_their_writeup_as_source_and_skip_heldout() -> None:
    cards = parse_knowledge(KNOWLEDGE, practice=PRACTICE, heldout={"secret/held.md"})
    assert [c.source for c in cards] == ["alpacahack-daily/iwashi.md", "alpacahack-daily-2026-02/hit-and-hit.md"]
    first, second = cards
    assert first.category == "Crypto" and "CJLOSS" in first.fields["method"]
    assert "weights" in first.fields["recognize"] and "munin" not in first.fields.get("method", "")
    assert second.title.endswith("（未確定）") and "jitter" in second.fields["pitfalls"]


def test_cards_without_a_listed_canonical_source_are_dropped() -> None:
    text = KNOWLEDGE + ("\n## misc\n\n### No source（成功）\n\nbody\n\n"
                        "### Escapes the tree（成功） — [出典](../secret.md)\n\nbody\n\n"
                        "### Absolute（成功） — [出典](/etc/x.md)\n\nbody\n")
    titles = {c.title for c in parse_knowledge(text, practice=PRACTICE | {"../secret.md", "/etc/x.md"})}
    assert not titles & {"No source", "Escapes the tree", "Absolute"}
    unlisted = parse_knowledge(KNOWLEDGE, practice=frozenset({"alpacahack-daily/iwashi.md"}))
    assert [c.source for c in unlisted] == ["alpacahack-daily/iwashi.md"]


def test_equivalent_spellings_of_a_heldout_writeup_are_still_withheld(tmp_path: Path) -> None:
    from metis.core.reference_kb import canonical_source

    assert canonical_source("./alpacahack-daily//iwashi.md") == "alpacahack-daily/iwashi.md"
    path = _write(tmp_path, split=_split(["./alpacahack-daily/iwashi.md", "alpacahack-daily-2026-02/hit-and-hit.md"],
                                         ["alpacahack-daily//iwashi.md"]))
    assert {c.source for c in load_cards(path)} == {"alpacahack-daily-2026-02/hit-and-hit.md"}


def test_missing_or_corrupt_manifest_loads_no_learned_card(tmp_path: Path) -> None:
    path = _write(tmp_path)
    assert load_cards(path) == []
    for bad in ("{not json", json.dumps([]), json.dumps({"practice": []}),
                json.dumps({"practice": [{"writeup": "a.md"}], "heldout": [{"writeup": 3}]}),
                json.dumps({"practice": [{"writeup": "../a.md"}], "heldout": []})):
        _write(tmp_path, split=bad)
        assert load_cards(path) == [], bad


def test_load_cards_reads_knowledge_file_and_evaluation_split(tmp_path: Path) -> None:
    path = _write(tmp_path, split=_split(sorted(PRACTICE), ["alpacahack-daily/iwashi.md"]))
    assert {c.source for c in load_cards(path)} == {"alpacahack-daily-2026-02/hit-and-hit.md", "secret/held.md"}


def test_run_exclusion_withholds_a_learned_card_through_the_brief_entrypoint(tmp_path: Path, monkeypatch) -> None:
    from metis.core.ctf_knowledge import KnowledgeBase

    path = _write(tmp_path, split=_split(sorted(PRACTICE)))
    monkeypatch.setenv("METIS_REFERENCE_KB", str(path))
    monkeypatch.delenv("METIS_KB_PROFILE", raising=False)
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    query = {"title": "knapsack lattice", "text": "public weights much longer than the number of items CJLOSS"}
    offered = knowledge.reference_for_run(run_id, **query, limit=3)
    assert any(card["source"] == "alpacahack-daily/iwashi.md" for card in offered)
    stored = knowledge.exclude_reference_sources(run_id, ["./alpacahack-daily//iwashi.md"])
    assert stored["excluded_sources"] == ["alpacahack-daily/iwashi.md"]
    assert all(card["source"] != "alpacahack-daily/iwashi.md"
               for card in knowledge.reference_for_run(run_id, **query, limit=3))


def test_alpacahack_statement_keeps_header_and_article_only() -> None:
    from metis.core.ctf_html import Page
    from metis.core.ctf_web import alpacahack_statement

    html = ("<html><head><title>demo - AlpacaHack</title></head><body><nav>Leaderboard alice bob</nav>"
            "<div>Writeup for other-problem</div><div>demo</div><div>Topic:</div><div>Node.js</div>"
            "<div>Web</div><div>Easy</div><article><p>Can you login as admin?</p></article></body></html>")
    page = Page(html, "https://alpacahack.com/daily/challenges/demo")
    text = alpacahack_statement(page.title, page.text, page.article_text)
    assert "Can you login as admin?" in text and "Node.js" in text and "Web" in text
    assert "Leaderboard" not in text and "other-problem" not in text
