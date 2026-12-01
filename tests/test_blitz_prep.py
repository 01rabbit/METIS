from __future__ import annotations

import json
import time
import zipfile
from pathlib import Path

from metis.evaluation import blitz_prep


def test_extract_archives_skips_traversal_and_encrypted(tmp_path: Path) -> None:
    files = tmp_path / "files"
    files.mkdir()
    with zipfile.ZipFile(files / "dist.zip", "w") as archive:
        archive.writestr("ok/a.txt", "hello")
        archive.writestr("../escape.txt", "nope")
    notes = blitz_prep.extract_archives(files, time.monotonic() + 5)
    assert (files / "_extracted" / "dist.zip" / "ok" / "a.txt").read_text() == "hello"
    assert not (tmp_path / "escape.txt").exists() and not (files / "_extracted" / "escape.txt").exists()
    assert any("dist.zip ->" in n for n in notes)


def test_redact_removes_flags_but_keeps_patterns() -> None:
    text = "print('FLAG{s3cret_value}'); re.findall(r'FLAG\\{[^}]+\\}', s); x='abc_secret'"
    out = blitz_prep.redact(text, ["abc_secret"])
    assert "s3cret_value" not in out and "abc_secret" not in out
    assert "FLAG\\{[^}]+\\}" in out


def _stream(path: Path, work: Path) -> None:
    events = [{"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": f"cd {work}; python3 solve.py"}},
        {"type": "tool_use", "name": "Bash", "input": {"command": "./check 'FLAG{real_one}'"}},
        {"type": "tool_use", "name": "Write", "input": {"file_path": f"{work}/solve.py",
                                                        "content": "print('FLAG{real_one}')"}}]}}]
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n")


def test_harvest_keeps_steps_without_flags_and_select_is_leave_one_out(tmp_path: Path) -> None:
    work = tmp_path / "work" / "01-a"
    work.mkdir(parents=True)
    stream = tmp_path / "s.jsonl"
    _stream(stream, work)
    library = tmp_path / "lib"
    entry = blitz_prep.harvest(library, task="01-a", source="run", statement="pcap の解析 tcp stream",
                               triage_text="", stream=stream, work=work, flags=["FLAG{real_one}"])
    assert entry is not None
    steps = (entry / "steps.md").read_text()
    assert "real_one" not in steps and "./check" not in steps and str(work) not in steps
    assert "python3 solve.py" in steps
    entries = blitz_prep.load_library(library)
    assert blitz_prep.select(entries, task="01-a", statement="pcap の解析 tcp stream", triage_text="") == []
    chosen = blitz_prep.select(entries, task="02-b", statement="pcap の解析 tcp stream", triage_text="",
                               minimum=0.0)
    assert [e["task"] for e in chosen] == ["01-a"]
    prompt = blitz_prep.library_prompt(chosen, tmp_path / "newwork")
    assert "library/01-a/steps.md" in prompt
    assert (tmp_path / "newwork" / "library" / "01-a" / "steps.md").exists()
    assert not (tmp_path / "newwork" / "library" / "01-a" / "meta.json").exists()


def test_triage_text_has_no_control_characters(tmp_path: Path) -> None:
    from metis.evaluation.blitz import seatbelt_profile

    work = tmp_path / "work"
    (work / "files").mkdir(parents=True)
    (work / "tmp").mkdir()
    (work / "files" / "u16.txt").write_bytes("hello world".encode("utf-16"))
    (work / "files" / "bin.dat").write_bytes(b"\x00\x01abcdefgh\x00\x02")
    profile = tmp_path / "p.sb"
    profile.write_text(seatbelt_profile(work=work, home=Path.home(), deny_extra=[], proxy_port=9, ports=(),
                                        claude_install=[]))
    text = blitz_prep.triage(work, hosts=(), ports=(), profile=profile, proxy_port=9, budget=3)
    assert "\x00" not in text and "\x00" not in (work / "TRIAGE.md").read_text()
    assert "files/bin.dat" in text


def test_blitz_cli_defaults_turn_on_triage_and_library() -> None:
    from metis.cli import build_parser

    args = build_parser().parse_args(["benchmark", "blitz", "suite", "--run-dir", "r"])
    assert args.triage is True and args.library.name == "library" and args.no_library is False
    assert args.stage2_task_budget == 0.0
    off = build_parser().parse_args(["benchmark", "blitz", "suite", "--run-dir", "r", "--no-triage", "--no-library",
                                     "--stage2-task-budget", "2.5"])
    assert off.triage is False and off.no_library is True and off.stage2_task_budget == 2.5


def test_select_prefers_embeddings_and_applies_their_threshold(tmp_path: Path) -> None:
    entries = [
        {"task": "a", "features": ["pcap"], "statement": "pcap", "steps": 1, "path": tmp_path,
         "embedding": {"model": "m", "vector": [1.0, 0.0]}},
        {"task": "b", "features": ["pcap"], "statement": "pcap", "steps": 1, "path": tmp_path,
         "embedding": {"model": "m", "vector": [0.0, 1.0]}},
    ]
    chosen = blitz_prep.select(entries, task="c", statement="pcap", triage_text="", query_vector=[0.9, 0.1])
    assert [e["task"] for e in chosen] == ["a"]
    assert blitz_prep.select(entries, task="a", statement="pcap", triage_text="", query_vector=[0.9, 0.1]) == []
    lexical = blitz_prep.select(entries, task="c", statement="pcap", triage_text="", minimum=0.0)
    assert {e["task"] for e in lexical} == {"a", "b"}


def test_embed_returns_none_when_ollama_is_unreachable() -> None:
    assert blitz_prep.embed(["x"], host="http://127.0.0.1:9", timeout=0.5) is None
    assert blitz_prep.postprocess(Path("/nonexistent"), card_model=None, embed_model=None) == {}
