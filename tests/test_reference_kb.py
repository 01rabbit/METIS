import json
import sqlite3
import sys
from pathlib import Path

import pytest

from metis.core.ctf_knowledge import KnowledgeBase
from metis.core.reference_kb import (
    ReferenceLibrary,
    cached_library,
    evaluate,
    parse_cards,
    render_brief,
    tokens,
)

CARDS = """# sample
<!-- kb-tags: mod -->
### [Crypto] 二重の鍵（サンプルCTF・2026）
- 見分け方: 大文字のみで 5 文字ずつ区切られ、文字頻度が平坦（多表式）。
- 解法: 外側はヴィジュネル。復号文の指示から内側の鍵を得て、プレイフェアを復号する。
- 落とし穴: プレイフェアの I/J の統合とパディング X。
- 出典: https://example.invalid/a

### [Network] DNS の問い合わせ名に分割したデータ
- 見分け方: pcap に、1 つのドメインの下で長いサブドメインの DNS クエリが大量にある。
- 解法: tshark でクエリ名を抜き出し、Base32 としてデコードする。
- 落とし穴: 再送による重複と順序。

### [Forensics/Network] Modbus/TCP のレジスタに ASCII が入っている
- 見分け方: pcap に port 502 の Modbus 通信がある。
- 解法: function code 3 の応答のレジスタ値を 2 バイトずつ ASCII にする。
- 落とし穴: ビッグエンディアン。

### [Web] SSRF の localhost 判定を IP の別表記で回避する
- 見分け方: URL を入れるとサーバが取得して表示する機能がある。
- 解法: 10 進の 2130706433 や 0x7f000001 を試す。
- 落とし穴: ipaddress で正規化されていれば効かない。
"""


@pytest.fixture
def library_dir(tmp_path, monkeypatch):
    directory = tmp_path / "kb"
    directory.mkdir()
    (directory / "cards.md").write_text(CARDS, encoding="utf-8")
    monkeypatch.setenv("METIS_REFERENCE_KB", str(directory))
    monkeypatch.delenv("METIS_KB_PROFILE", raising=False)
    monkeypatch.delenv("METIS_CVE_SEARCH", raising=False)
    return directory


def test_parse_reads_fields_tags_and_compound_categories():
    cards = parse_cards(CARDS, source="cards.md")
    assert [card.category for card in cards] == ["Crypto", "Network", "Forensics", "Web"]
    assert cards[2].categories == {"Forensics", "Network"}
    assert "mod" in cards[0].tags and "ヴィジュネル" in cards[0].fields["method"]
    assert len({card.key for card in cards}) == 4


def test_tokens_keep_technical_words_and_whole_katakana():
    terms = tokens("パケットキャプチャのDNS通信をsqlite3で調べる")
    assert "a:dns" in terms and "a:sqlite3" in terms and "a:sqlite" in terms
    assert "k:パケットキャプチャ" in terms


def test_rank_uses_title_statement_category_and_artifacts():
    library = ReferenceLibrary(parse_cards(CARDS, source="cards.md"))
    assert library.rank(title="二重の鍵", limit=1)[0]["title"].startswith("二重の鍵")
    dns = library.rank(text="一見すると通常のDNS通信に見えるpcapを解析せよ", categories=["forensics"],
                       artifacts=["00-capture.pcap"], limit=1)
    assert dns[0]["title"].startswith("DNS")
    modbus = library.rank(text="port 502 の Modbus", categories=["forensics"], limit=1)
    assert modbus[0]["category"] == "Forensics" and modbus[0]["tier"] == "reference"
    assert "not evidence" in modbus[0]["treat_as"]
    with pytest.raises(ValueError):
        library.rank(text="x", contest="unknown")


def test_reference_layer_respects_evaluation_split(tmp_path, library_dir):
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    artifact = tmp_path / "ciphertext.txt"
    artifact.write_text("EFLVK OVLJP", encoding="utf-8")
    run_id = knowledge.session.intake(title="二重の鍵", description="古典暗号を二重に用いた文書",
                                      paths=[artifact], evaluation_split="unlisted")["run_id"]
    kwargs = {"title": "二重の鍵", "text": "古典暗号を二重に用いた文書", "categories": ["crypto"]}
    assert knowledge.session.context(run_id)["evaluation_split"] == "unlisted"
    assert knowledge.reference_for_run(run_id, **kwargs) == []
    knowledge.session.set_split(run_id, "practice")
    offered = knowledge.reference_for_run(run_id, **kwargs)
    assert offered and offered[0]["title"].startswith("二重の鍵")
    usage = knowledge.usage(run_id)
    assert usage["reference_offered"][0]["key"] == offered[0]["key"]
    recorded = knowledge.record_reference_use(run_id, offered[0]["key"], "helped", "matched the layers")
    assert recorded["offered"] is True
    assert knowledge.usage(run_id)["reference_used"][0]["verdict"] == "helped"
    with pytest.raises(ValueError):
        knowledge.record_reference_use(run_id, "not-a-key", "helped")


def test_heldout_runs_never_receive_reference_cards(tmp_path, library_dir):
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    artifact = tmp_path / "ciphertext.txt"
    artifact.write_text("EFLVK OVLJP", encoding="utf-8")
    run_id = knowledge.session.intake(title="二重の鍵", description="古典暗号を二重に用いた文書",
                                      paths=[artifact], evaluation_split="heldout")["run_id"]
    assert knowledge.session.context(run_id)["evaluation_split"] == "heldout"
    assert knowledge.reference_for_run(run_id, title="二重の鍵", text="古典暗号") == []
    assert knowledge.brief_for_run(run_id)["reference"] == []


def test_brief_combines_layers_and_scrubs_flag_shaped_text(tmp_path, library_dir):
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    brief = knowledge.brief_for_run(run_id)
    assert set(brief) >= {"verified", "reference", "cve_leads", "text"}
    assert "MUNIN" in brief["text"]
    rendered = render_brief({"verified": [], "reference": [], "cve_leads": []})
    assert "該当するカードなし" in rendered
    ranked = knowledge.reference_for_run(run_id, title="", text="flag{secret_value} SSRF localhost 2130706433")
    assert all("secret_value" not in json.dumps(item, ensure_ascii=False) for item in ranked)


def test_cve_leads_use_an_optional_local_index(tmp_path, library_dir, monkeypatch):
    script = tmp_path / "cve.py"
    script.write_text(
        "import json, sys\n"
        "word = sys.argv[1].lower()\n"
        "print(json.dumps([{'cve_id': 'CVE-2099-0001', 'product': 'Jenkins', 'cvss_v3': 9.8}] "
        "if word == 'jenkins' else []))\n", encoding="utf-8")
    monkeypatch.setenv("METIS_CVE_SEARCH", str(script))
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    from metis.core.ctf_knowledge import cve_leads

    leads = cve_leads(run_id, knowledge, "A Jenkins server is exposed")
    assert leads and leads[0]["cve_id"] == "CVE-2099-0001" and "confirm" in leads[0]["treat_as"]
    assert cve_leads(run_id, knowledge, "nothing product-like here") == []


def test_evaluate_and_cache(library_dir):
    library = cached_library()
    assert cached_library() is library
    result = evaluate(library)
    assert result["title_top1"] == "1/1"
    assert result["recognize_top3_rate"] == 1.0


def test_cli_brief_and_reference_commands(tmp_path, library_dir, capsys, monkeypatch):
    from metis import cli

    database = tmp_path / "metis.sqlite"
    knowledge = KnowledgeBase(database)
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(database), "reference", "stats"])
    assert cli.main() == 0
    assert json.loads(capsys.readouterr().out)["cards"] == 4
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(database), "brief", run_id, "--text"])
    assert cli.main() == 0
    assert "MUNIN" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["metis", "memory", "--database", str(database), "search", "SSRF localhost",
                                      "--reference"])
    assert cli.main() == 0
    assert json.loads(capsys.readouterr().out)["reference"][0]["category"] == "Web"


def test_reference_sources_can_be_withheld_per_run(tmp_path, library_dir):
    (library_dir / "examples.md").write_text(
        "### [Crypto] 二重の鍵の例題（サンプルCTF 例題・2026）\n- 見分け方: 例題そのもの。\n- 解法: 答えの道筋。\n",
        encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    before = knowledge.reference_for_run(run_id, title="二重の鍵", text="古典暗号", limit=3)
    assert any(item["source"] == "examples.md" for item in before)
    assert knowledge.exclude_reference_sources(run_id, ["examples.md"])["excluded_sources"] == ["examples.md"]
    after = knowledge.reference_for_run(run_id, title="二重の鍵", text="古典暗号", limit=3)
    assert after and all(item["source"] != "examples.md" for item in after)
    with pytest.raises(ValueError):
        knowledge.exclude_reference_sources(run_id, ["../etc/passwd"])


def test_japanese_terms_expand_to_the_ascii_terms_cards_use():
    library = ReferenceLibrary(parse_cards(
        "### [Crypto] Vigenère の鍵長を推定する\n- 見分け方: 多表式の暗号文。\n- 解法: 列ごとに Caesar として解く。\n"
        "### [Web] SSRF の別表記\n- 見分け方: URL を取得する機能。\n", source="cards.md"))
    top = library.rank(text="ヴィジュネル暗号で暗号化された文字列をデコードせよ", categories=["crypto"], limit=1)
    assert top[0]["title"].startswith("Vigenère")


def test_native_specialist_prompt_carries_reference_cards():
    from metis.core.codex_specialist import render_prompt

    card = {"key": "abc123def456", "title": "Sample technique", "recognize": "a sign", "method": "a method"}
    prompt = render_prompt({"run_id": "r", "role": "crypto-specialist", "reference_knowledge": [card]}, [])
    assert "REFERENCE CARDS" in prompt
    assert "Sample technique" in prompt.split("REFERENCE CARDS", 1)[1]


def test_codex_prep_requires_export_ok_field():
    import importlib.util
    import subprocess

    path = Path(__file__).resolve().parents[1] / "integrations/codex-lane/codex_prep.py"
    spec = importlib.util.spec_from_file_location("codex_prep", path)
    assert spec and spec.loader
    prep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prep)

    def done(code: int, stdout: str) -> subprocess.CompletedProcess:
        return subprocess.CompletedProcess([], code, stdout=stdout, stderr="")

    assert prep._export_ok(done(0, '{"ok": true}'))
    assert not prep._export_ok(done(0, '{"ok": false, "error": "export failed", "error_type": "FileExistsError"}'))
    assert not prep._export_ok(done(0, "not json"))
    assert not prep._export_ok(done(1, '{"ok": true}'))
    assert "FileExistsError" in prep._export_error(done(0, '{"ok": false, "error_type": "FileExistsError"}'))


def test_intake_applies_exclusions_before_the_first_brief(tmp_path, library_dir, capsys, monkeypatch):
    from metis import cli

    (library_dir / "examples.md").write_text(
        "### [Crypto] 二重の鍵の例題（サンプルCTF 例題・2026）\n- 見分け方: 例題そのもの。\n- 解法: 答えの道筋。\n",
        encoding="utf-8")
    database = tmp_path / "metis.sqlite"
    monkeypatch.setattr(sys, "argv", ["metis", "codex", "--database", str(database), "intake",
                                      "--title", "二重の鍵", "--description", "古典暗号",
                                      "--evaluation-split", "practice", "--exclude-reference", "examples.md"])
    assert cli.main() == 0
    output = json.loads(capsys.readouterr().out)
    assert output["excluded_reference_sources"] == ["examples.md"]
    assert output["reference_knowledge"]
    assert all(item["source"] != "examples.md" for item in output["reference_knowledge"])
    with sqlite3.connect(database) as db:
        exposed = {row[0] for row in db.execute("SELECT source FROM munin_reference_exposures")}
    assert "examples.md" not in exposed


def test_bundled_library_loads_from_any_working_directory(tmp_path, monkeypatch):
    from metis.core.reference_kb import load_cards

    monkeypatch.delenv("METIS_REFERENCE_KB", raising=False)
    monkeypatch.chdir(tmp_path)
    assert len(load_cards()) > 100


def test_codex_prep_rejects_colliding_export_names(tmp_path, monkeypatch, capsys):
    import importlib.util
    import subprocess

    path = Path(__file__).resolve().parents[1] / "integrations/codex-lane/codex_prep.py"
    spec = importlib.util.spec_from_file_location("codex_prep_clash", path)
    assert spec and spec.loader
    prep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prep)
    assert prep.export_name("dir/a.txt") == prep.export_name("dir_a.txt")
    context = {"status": "running", "seconds_remaining": 100,
               "challenge": {"title": "t", "artifacts": ["dir/a.txt", "dir_a.txt"]}}
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, stdout=json.dumps(context), stderr="")

    monkeypatch.setattr(prep, "ROOT", tmp_path)
    monkeypatch.setattr(prep.subprocess, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["codex_prep.py", "run12345"])
    assert prep.main() == 2
    assert "same export file name" in capsys.readouterr().out
    assert len(calls) == 1  # only the context lookup; nothing exported or deleted


def test_codex_prep_keeps_artifacts_apart_from_lane_files(tmp_path, monkeypatch):
    import importlib.util
    import subprocess

    path = Path(__file__).resolve().parents[1] / "integrations/codex-lane/codex_prep.py"
    spec = importlib.util.spec_from_file_location("codex_prep_layout", path)
    assert spec and spec.loader
    prep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prep)
    context = {"status": "running", "seconds_remaining": 100,
               "challenge": {"title": "t", "artifacts": ["statement.md", ".run_id"]}}

    def fake_run(command, **kwargs):
        if command[2] == "context":
            return subprocess.CompletedProcess(command, 0, stdout=json.dumps(context), stderr="")
        name, target = command[4], Path(command[6])
        (target / prep.export_name(name)).write_text("evidence:" + name)
        return subprocess.CompletedProcess(command, 0, stdout='{"ok": true}', stderr="")

    monkeypatch.setattr(prep, "ROOT", tmp_path)
    monkeypatch.setattr(prep.subprocess, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["codex_prep.py", "run12345"])
    assert prep.main() == 0
    work = tmp_path / ".metis-state/work/codex/run12345"
    assert (work / "files/statement.md").read_text() == "evidence:statement.md"
    assert (work / "files/.run_id").read_text() == "evidence:.run_id"
    assert (work / ".run_id").read_text().strip() == "run12345"
    assert "Files (in files/)" in (work / "statement.md").read_text()


def test_exclusions_apply_before_ranking_and_dedupe(tmp_path, library_dir):
    withheld = "".join(f"### [Crypto] 二重の鍵の解説 {i}（サンプルCTF・2026）\n- 見分け方: 二重の鍵 古典暗号 {i}\n"
                       for i in range(8))
    (library_dir / "examples.md").write_text(withheld, encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    knowledge.session.set_split(run_id, "practice")
    knowledge.exclude_reference_sources(run_id, ["examples.md"])
    cards = knowledge.reference_for_run(run_id, title="二重の鍵", text="古典暗号", limit=3)
    assert cards and all(card["source"] == "cards.md" for card in cards)


def test_ics_statement_terms_reach_ics_cards_under_the_network_category():
    library = ReferenceLibrary(parse_cards(
        "### [Network] PLC の独自プロトコルの checksum を crc として解く\n- 見分け方: SCADA の pcap。\n"
        "### [Forensics] FTP の password を辞書攻撃の記録から探す\n- 見分け方: login の総当たり。\n",
        source="cards.md"))
    statement = "安全インターロックを外せ。センサの値を偽装する。通信ログのパスワードは共有されていない。"
    top = library.rank(text=statement, categories=["network"], limit=1)
    assert top[0]["title"].startswith("PLC")


def test_brief_falls_back_to_board_category_and_skips_generated_artifacts(tmp_path, library_dir, monkeypatch):
    knowledge = KnowledgeBase(tmp_path / "metis.sqlite")
    run_id = knowledge.session.demo()[0]["run_id"]
    assert knowledge._board_categories(run_id) == []  # no contest board yet
    with sqlite3.connect(tmp_path / "metis.sqlite") as db:
        db.execute("CREATE TABLE ctf_contest_challenges (run_id TEXT, category TEXT NOT NULL)")
        db.execute("INSERT INTO ctf_contest_challenges VALUES (?, 'Network')", (run_id,))
    assert knowledge._board_categories(run_id) == ["network"]

    context = knowledge.session.context(run_id)
    context["challenge"] = {**context["challenge"], "categories": [],
                            "artifacts": ["00-problem.json", ".metis-added/plant.pcap",
                                          ".metis-remote/0f5be339.recv", ".metis-web/ab12.bin"]}
    monkeypatch.setattr(knowledge.session, "context", lambda _run: context)
    seen = {}

    def capture(_run, **kwargs):
        seen.update(kwargs)
        return []

    monkeypatch.setattr(knowledge, "reference_for_run", capture)
    knowledge.brief_for_run(run_id)  # "network" must not reach the verified-card category check
    assert seen["categories"] == ["network"]
    assert seen["artifacts"] == ["00-problem.json", ".metis-added/plant.pcap"]
