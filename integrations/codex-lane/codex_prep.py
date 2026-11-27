"""Prepare a Codex work directory from a METIS run (Daybreak only).

    .venv/bin/python integrations/codex-lane/codex_prep.py RUN_ID [--format 'flag{...}'] [--note TEXT]

Exports every declared artifact of the run into ``.metis-state/work/codex/<run prefix>/files/``
(a subdirectory, so no artifact name can clash with the lane's own files),
writes ``statement.md`` (title, statement, contest format, file list) and records the run ID
so ``codex-solve.sh`` can attach the run's MUNIN brief. Nothing else is placed in the
directory: no answer vault, no other problems, no local knowledge files.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
METIS = str(ROOT / ".venv/bin/metis")


def export_name(name: str) -> str:
    """The file name `metis codex export` writes for an artifact (same rule as CodexSession.export)."""
    return re.sub(r"[^\w.-]", "_", name)


def _export_ok(result: subprocess.CompletedProcess) -> bool:
    """`metis codex export` exits 0 even when the copy failed; the JSON `ok` field decides."""
    if result.returncode != 0:
        return False
    try:
        return json.loads(result.stdout).get("ok") is True
    except (ValueError, AttributeError):
        return False


def _export_error(result: subprocess.CompletedProcess) -> str:
    try:
        payload = json.loads(result.stdout)
        return f"{payload.get('error_type', '')} {payload.get('detail', payload.get('error', ''))}".strip()[:120]
    except (ValueError, AttributeError):
        return (result.stderr or result.stdout).strip()[:120]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--format", default="", help="contest standard flag format, e.g. 'FLAG{...}'")
    parser.add_argument("--note", default="", help="extra operator instruction (answer form etc.)")
    args = parser.parse_args()
    context = json.loads(subprocess.run([METIS, "codex", "context", args.run_id], cwd=ROOT,
                                        capture_output=True, text=True, check=True).stdout)
    challenge = context.get("challenge", {})
    if context.get("status") == "exhausted" or context.get("seconds_remaining") == 0:
        print(f"run {args.run_id} has no budget left (status {context.get('status')}, "
              f"seconds_remaining {context.get('seconds_remaining')}); exports are refused. Open a fresh run "
              "(e.g. `metis codex intake ... --wall-seconds 28800`) or recover this one before using the lane.")
        return 2
    work = ROOT / ".metis-state/work/codex" / args.run_id[:8]
    files = work / "files"
    files.mkdir(parents=True, exist_ok=True)
    names = list(challenge.get("artifacts", []))
    targets = [export_name(name) for name in names]
    clashes = sorted({name for name, target in zip(names, targets, strict=True) if targets.count(target) > 1})
    if clashes:
        print("artifacts map to the same export file name: " + ", ".join(clashes)
              + "\nexport them one by one into separate directories instead")
        return 2
    exported = []
    for name in names:
        # Re-preparing a run: export refuses to overwrite, so drop our own earlier copy first
        # (names are unique, so this never removes a file exported in this loop).
        previous = files / export_name(name)
        if previous.is_file() and not previous.is_symlink():
            previous.unlink()
        result = subprocess.run([METIS, "codex", "export", args.run_id, name, "--to", str(files)], cwd=ROOT,
                                capture_output=True, text=True, check=False)
        exported.append(name if _export_ok(result) else f"{name} (export failed: {_export_error(result)})")
    lines = [f"# {challenge.get('title', '').strip()} ({', '.join(challenge.get('categories', []))})", "",
             str(challenge.get("description", "")).strip(), ""]
    if args.format:
        lines.append(f"Contest standard flag format: {args.format}")
    if args.note:
        lines.append(args.note)
    lines.append("Files (in files/): " + (", ".join(exported) if exported else "none (statement only)"))
    (work / "statement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (work / ".run_id").write_text(args.run_id + "\n", encoding="utf-8")
    failed = [item for item in exported if "(export failed" in item]
    if failed:
        print("export failed for: " + ", ".join(failed) + "\nnot starting Codex without the files")
        return 2
    print(f"prepared {work.relative_to(ROOT)}")
    for item in exported:
        print(f"  {item}")
    print(f"next (outside the Claude Code sandbox, in the background): "
          f"sh integrations/codex-lane/codex-solve.sh {work.relative_to(ROOT)} medium")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
