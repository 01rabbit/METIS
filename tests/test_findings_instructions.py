"""Every solver definition and the swarm worker prompt tell solvers how to record and read findings."""
from pathlib import Path

from metis.core.ctf_swarm import PROMPT

AGENTS = sorted((Path(__file__).resolve().parents[1] / "integrations" / "claude-code" / "agents").glob("ctf-*.md"))


def test_nine_solver_definitions_carry_the_findings_rules():
    assert len(AGENTS) == 9
    for path in AGENTS:
        text = path.read_text(encoding="utf-8")
        assert "metis finding add" in text and "--text-file" in text, path.name
        assert "metis finding list --run" in text, path.name
        assert "findings_export_error" in text, path.name
        assert "`metis finding list --contest`" in text and "`metis finding export|import`" in text, path.name


def test_swarm_prompt_carries_the_findings_rules():
    assert "metis finding add" in PROMPT and "metis finding list --run" in PROMPT
    assert "findings_export_error" in PROMPT and "finding export|import" in PROMPT
    assert "metis codex split RUN_ID {split}" in PROMPT  # the manual fallback stays


def test_method_notes_ride_along_with_every_brief():
    from metis.core.codex_specialist import render_prompt
    from metis.core.reference_kb import METHOD_NOTES, render_brief

    text = render_brief({})
    assert "【詰まったときの手順" in text and all(note in text for note in METHOD_NOTES)
    prompt = render_prompt({"run_id": "r", "method_notes": list(METHOD_NOTES)}, [])
    assert "等価な書き方" in prompt
