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


def test_knowledge_cards_keep_their_writeup_as_source_and_skip_heldout() -> None:
    cards = parse_knowledge(KNOWLEDGE, heldout={"secret/held.md"})
    assert [c.source for c in cards] == ["alpacahack-daily/iwashi.md", "alpacahack-daily-2026-02/hit-and-hit.md"]
    first, second = cards
    assert first.category == "Crypto" and "CJLOSS" in first.fields["method"]
    assert "weights" in first.fields["recognize"] and "munin" not in first.fields.get("method", "")
    assert second.title.endswith("（未確定）") and "jitter" in second.fields["pitfalls"]


def test_load_cards_reads_knowledge_file_and_evaluation_split(tmp_path: Path) -> None:
    (tmp_path / "KNOWLEDGE.md").write_text(KNOWLEDGE, encoding="utf-8")
    (tmp_path / "EVALUATION_SPLIT.json").write_text(json.dumps(
        {"heldout": [{"writeup": "alpacahack-daily/iwashi.md"}]}), encoding="utf-8")
    sources = {c.source for c in load_cards(tmp_path / "KNOWLEDGE.md")}
    assert sources == {"alpacahack-daily-2026-02/hit-and-hit.md", "secret/held.md"}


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
