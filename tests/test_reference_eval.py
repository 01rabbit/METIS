import json
import os
import sys

import pytest
from pydantic import ValidationError

from metis.cli import main
from metis.core.reference_eval import (
    RetrievalCaseFile,
    card_hits,
    copied_terms,
    evaluate_cases,
    load_cases,
    regressions,
    run_case,
)
from metis.core.reference_kb import ReferenceLibrary, parse_cards

CARDS = """# sample
### [Network] 独自プロトコルの検査値を計算して偽のフレームを作る
- 見分け方: pcap に独自のバイナリプロトコルがあり、末尾に 2 バイトの検査値が付いている。
- 解法: 既知の CRC-16 の多項式と初期値を総当たりし、全フレームで一致する組を選ぶ。
- 落とし穴: 初期値がフレームごとに変わることがある。

### [Network] DNS の問い合わせ名に分割したデータ
- 見分け方: pcap に、1 つのドメインの下で長いサブドメインの DNS クエリが大量にある。
- 解法: tshark でクエリ名を抜き出し、Base32 としてデコードする。
- 落とし穴: 再送による重複と順序。

### [Crypto] RSA の小さい公開指数
- 見分け方: RSA の公開鍵の e が 3 や 5 で、平文が短い。
- 解法: 暗号文の整数の e 乗根を取る。
- 落とし穴: パディングがあると効かない。

### [Crypto] RSA の共通の素因数を二つの公開鍵の最大公約数で見つける
- 見分け方: RSA の公開鍵が二つ以上あり、同じ乱数生成器で作られている。
- 解法: 公開鍵の n どうしの最大公約数を取り、素因数分解する。
- 落とし穴: 公約数が 1 なら別の弱点を探す。

### [Crypto] RSA の暗号文を公開指数と法から復号する基本計算
- 見分け方: RSA の公開鍵と暗号文が与えられ、素因数が小さい。
- 解法: n を素因数分解して秘密指数を計算する。
- 落とし穴: 公開指数と φ が互いに素か確かめる。

### [Web] SSRF の localhost 判定を IP の別表記で回避する
- 見分け方: URL を入れるとサーバが取得して表示する機能がある。
- 解法: 10 進の 2130706433 や 0x7f000001 を試す。
- 落とし穴: ipaddress で正規化されていれば効かない。
"""

METHOD = """# method
<!-- kb-tags: method -->
### [Crypto/Network] 回転と排他的論理和の部分構造が見つかったら等価な形をすべて試す
- 見分け方: チャレンジと応答の組から回転と排他的論理和の部分構造が分かったが、残りの定数が決まらない。
- 解法: 等価な形を並べ、形ごとの残りの値に候補を照合する。
- 落とし穴: 1 つの形だけに照合すると外れる。
"""

LATE = """# late
### [Network] チャレンジ応答の鍵を接続ごとの値から作る（後から足したカード）
- 見分け方: チャレンジ応答の応答が回転と排他的論理和に分けられる。
- 解法: 接続ごとの値に検査値の関数を当てる。
- 落とし穴: なし。
"""


def cards(*parts: tuple[str, str]):
    out = []
    for text, source in parts:
        out.extend(parse_cards(text, source=source, file_tags=frozenset()))
    return out


def case_file(*cases, generic_terms=()):
    return RetrievalCaseFile.model_validate({"version": 1, "generic_terms": list(generic_terms),
                                             "cases": list(cases)})


def positive(**overrides):
    base = {"id": "pos-one", "kind": "positive", "stage": "stuck", "gating": True,
            "text": "チャレンジと応答の組から回転と排他的論理和の部分構造が分かったが、残りの定数が決まらない。",
            "expect": [{"source": "method.md", "title_contains": "等価な形"}], "provenance": "test"}
    base.update(overrides)
    return base


def negative(**overrides):
    base = {"id": "neg-one", "kind": "negative", "stage": "start", "gating": True, "title": "Small e",
            "text": "RSA の公開鍵の e が 5 で、暗号文が与えられる。", "categories": ["crypto"],
            "forbid_sources": ["method.md"], "provenance": "test"}
    base.update(overrides)
    return base


def test_positive_hits_and_misses():
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"))
    result = evaluate_cases(library, case_file(positive()))
    assert result["cases"][0]["passed"] is True
    assert result["summary"] == {"positive_stuck": "1/1"} and result["gating_passed"] is True
    without = evaluate_cases(cards((CARDS, "cards.md")), case_file(positive()))
    row = without["cases"][0]
    assert row["passed"] is False and row["missing_card"] == [{"source": "method.md", "title_contains": "等価な形"}]


def test_negative_detects_intrusion():
    intruding = negative(text="チャレンジと応答の組から回転と排他的論理和の部分構造が分かった。", categories=[])
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"))
    result = evaluate_cases(library, case_file(negative(), {**intruding, "id": "neg-two"}))
    passed = {row["id"]: row["passed"] for row in result["cases"]}
    assert passed == {"neg-one": True, "neg-two": False}
    assert result["summary"]["negative_clean"] == "1/2"


def test_exclude_sources_rebuilds_the_library():
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"), (LATE, "late.md"))
    case = positive(expect=[{"source": "late.md", "title_contains": "後から"}])
    assert run_case(library, case_file(case).cases[0])["passed"] is True
    excluded = run_case(library, case_file({**case, "exclude_sources": ["late.md"]}).cases[0])
    assert excluded["passed"] is False and excluded["missing_card"]
    # Removing a file changes document frequencies, not only the candidate list.
    full = ReferenceLibrary(library)
    reduced = ReferenceLibrary([card for card in library if card.source != "late.md"])
    assert full._idf["k:チャレンジ"] != reduced._idf["k:チャレンジ"]


def test_every_profile_must_pass():
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"))
    result = run_case(library, case_file(positive(contests=["mod", None])).cases[0])
    assert [run["contest"] for run in result["runs"]] == ["mod", None] and result["passed"] is True


def test_preprocessing_matches_production():
    flag_shaped = "F" + "LAG{" + "abcdef" + "}"
    library = cards((CARDS, "cards.md"))
    case = positive(text=("あ" * 1980) + " DNS の問い合わせ", expect=[{"source": "cards.md", "title_contains": "DNS"}])
    from metis.core.ctf_knowledge import reference_query

    title, text, artifacts = reference_query(flag_shaped, "y " + flag_shaped, [".metis-web/a.html", "q.pcap"])
    assert "abcdef" not in title + text and artifacts == ["q.pcap"]
    _, long_text, _ = reference_query("", "あ" * 2100)
    assert len(long_text) == 2000
    _, ordered, _ = reference_query("", "い" * 2000, findings=["回転と排他的論理和"])
    assert ordered.startswith("回転と排他的論理和") and len(ordered) == 2000
    assert run_case(library, case_file(case).cases[0])["passed"] is True


def test_findings_belong_to_later_stages():
    with pytest.raises(ValidationError):
        case_file(positive(stage="start", findings=["回転"]))
    assert case_file(positive(findings=["回転"])).cases[0].findings == ["回転"]


def test_card_hits_and_regressions():
    base = cards((CARDS, "cards.md"))
    before = card_hits(base)
    assert all("recognize_top3" in checks for checks in before.values())
    assert regressions(before, before) == []
    lost = {next(iter(before)): {"recognize_top3": False}}
    assert regressions(before, lost)[0]["check"] == "recognize_top3"


def test_copied_terms_uses_the_allow_list():
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"))
    method = next(card for card in library if card.source == "method.md")
    raw = copied_terms(method, case_file(positive()), library, "method.md")
    assert raw and all(isinstance(term, str) for term in raw)
    allowed = copied_terms(method, case_file(positive(), generic_terms=raw), library, "method.md")
    assert allowed == []


@pytest.mark.parametrize("change", [
    {"id": "Bad Id"},
    {"expect": []},
    {"contests": ["nope"]},
    {"surprise": 1},
])
def test_schema_rejects(change):
    with pytest.raises(ValidationError):
        case_file(positive(**change))


def test_schema_rejects_duplicate_ids_and_negative_without_forbid():
    with pytest.raises(ValidationError):
        case_file(positive(), positive())
    with pytest.raises(ValidationError):
        case_file(negative(forbid_sources=[]))


def test_load_cases_rejects_large_files_and_symlinks(tmp_path):
    good = tmp_path / "cases.json"
    good.write_text(json.dumps({"version": 1, "cases": [positive()]}), encoding="utf-8")
    assert load_cases(good).cases[0].id == "pos-one"
    big = tmp_path / "big.json"
    big.write_text(" " * (256 * 1024 + 1), encoding="utf-8")
    with pytest.raises(ValueError):
        load_cases(big)
    link = tmp_path / "link.json"
    os.symlink(good, link)
    with pytest.raises(OSError):
        load_cases(link)


def test_cli_cases(tmp_path, monkeypatch, capsys):
    library = tmp_path / "lib"
    library.mkdir()
    (library / "cards.md").write_text(CARDS, encoding="utf-8")
    (library / "method.md").write_text(METHOD, encoding="utf-8")
    cases = tmp_path / "cases.json"
    cases.write_text(json.dumps({"version": 1, "cases": [positive(), negative()]}), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(tmp_path / "m.sqlite"), "reference",
                                      "cases", "--file", str(cases), "--library", str(library)])
    assert main() == 0
    output = json.loads(capsys.readouterr().out)
    assert output["gating_passed"] is True and output["method_cards"] == 0
    assert {row["id"] for row in output["cases"]} == {"pos-one", "neg-one"}


def test_bundled_cases_are_valid():
    from metis.core.reference_eval import bundled_cases

    loaded = load_cases(bundled_cases())
    assert {case.id for case in loaded.cases} >= {"u25-25-stuck", "u25-25-start", "u25-25-brief"}
    assert all(case.kind == "negative" for case in loaded.cases if case.id.startswith("neg-"))


def test_bundled_cases_gate_passes_on_the_bundled_library():
    """The shipped cases pass on the shipped cards: real positives on existing cards, clean negatives."""
    from metis.core.reference_eval import evaluate_bundled

    result = evaluate_bundled()
    assert result["gating_passed"] is True, result["gating_summary"]
    gating_positives = [row for row in result["cases"] if row["gating"] and row["kind"] == "positive"]
    assert len(gating_positives) >= 2 and all(row["passed"] for row in gating_positives)
    assert result["regressions"] == "not applicable: no method cards in the library"


def test_bundled_gate_fails_when_retrieval_is_broken(tmp_path):
    """Control: an empty library, or one without the expected cards, must fail the same gate."""
    from metis.core.reference_eval import evaluate_bundled

    empty = tmp_path / "empty"
    empty.mkdir()
    broken = evaluate_bundled(library_dir=empty)
    assert broken["gating_passed"] is False
    assert all(not row["passed"] for row in broken["cases"] if row["gating"])  # negatives fail on empty tops too
    unrelated = tmp_path / "unrelated"
    unrelated.mkdir()
    (unrelated / "cards.md").write_text(CARDS, encoding="utf-8")
    assert evaluate_bundled(library_dir=unrelated)["gating_passed"] is False


def test_negative_with_an_empty_result_does_not_pass():
    result = run_case([], case_file(negative()).cases[0])
    assert result["passed"] is False


@pytest.mark.parametrize(("text", "small"), [
    ("RSA e = 5", True), ("RSA, e=3", True), ("RSA E: 17", True), ("公開指数が 3", True),
    ("RSA small e", True), ("Textbook RSA with a low public exponent", True), ("RSA, small exponent", True),
    ("We used RSA with e = 3.", True), ("公開鍵の e = 3", True),
    # too large, not e, or not an integer
    ("RSA e = 65537", False), ("RSA e=18", False), ("RSA size=5", False), ("RSA we = 3", False),
    ("RSA e=3.14", False), ("RSA e=3e5", False), ("RSA e = 3E+5", False),
    # not an RSA statement
    ("e = 5", False), ("x = 2, e = 3 (Euler)", False), ("temperature e: 12", False), ("small e", False),
])
def test_small_exponent_cue(text, small):
    from metis.core.reference_kb import _small_exponent

    assert _small_exponent(text) is small


def test_small_e_cases_pass_on_the_bundled_library():
    """docs/reports/munin-small-e-eval-2026-11-30.md: pos-small-e and its reworded variants."""
    from pathlib import Path

    from metis.core.reference_eval import bundled_cases, evaluate_bundled

    variants = Path(bundled_cases()).with_name("small-e-variants.json")
    rows = evaluate_bundled(case_path=variants)["cases"]
    assert {row["kind"] for row in rows} == {"positive", "negative"}  # the e=65537 controls are kept
    assert all(row["passed"] for row in rows)
    bundled = {row["id"]: row["passed"] for row in evaluate_bundled()["cases"]}
    assert bundled["pos-small-e"] is True


def test_negative_can_forbid_a_single_card():
    library = cards((CARDS, "cards.md"), (METHOD, "method.md"))
    rsa = negative(forbid_sources=[], forbid_cards=[{"source": "cards.md", "title_contains": "小さい公開指数"}])
    assert run_case(library, case_file(rsa).cases[0])["passed"] is False
    other = negative(forbid_sources=[], forbid_cards=[{"source": "cards.md", "title_contains": "SSRF"}])
    assert run_case(library, case_file(other).cases[0])["passed"] is True
    with pytest.raises(ValidationError):
        case_file(positive(forbid_cards=[{"source": "cards.md", "title_contains": "x"}]))
