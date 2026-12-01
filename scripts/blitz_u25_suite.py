#!/usr/bin/env python3
"""Build the frozen MOD U-25 2026 blitz suite and its hash-only oracle, outside the checkout.

Suite: one directory per task with ``statement.md`` (answer placeholders replaced by a
neutral example) and ``files/`` (the distributed files from ``writeups/mod-u25-2026`` plus the
git-ignored ones kept in ``.metis-state/mod-u25-2026-dist``). Analyses and write-ups are not
copied.

Oracle: SHA-256 of every accepted string per task. Sources are the local answer vault
(``mod-u-25-2026-本番/<n>-…md#flag``, accepted by the contest's CTFd on 2026-11-29) and, for the
tasks without a vault entry or with a second published form, the official answer PDF
selected by page and hash prefix. No flag text is written by this script or to the checkout.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WRITEUPS = ROOT / "writeups" / "mod-u25-2026"
EXTRA = ROOT / ".metis-state" / "mod-u25-2026-dist"
PDF = WRITEUPS / "official" / "防衛省サイバーコンテストU-25学生大会_解答例_v1.0.pdf"
PLACEHOLDER = re.compile(r"⟦answer:[^⟧]*⟧")
# task -> [(pdf page, sha256 prefix)] from the official answer examples.
OFFICIAL = {"22": [(160, "742d48e4")], "25": [(124, "773dc24b")], "26": [(197, "7d065874")],
            "29": [(31, "37c788aa")], "3": [(143, "ee2c4caa")], "24": [(75, "910dca94")]}


def sha(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def build_suite(out: Path) -> list[str]:
    ids = []
    for task in sorted(p for p in WRITEUPS.iterdir() if p.is_dir() and re.match(r"\d\d-", p.name)):
        target = out / task.name
        target.mkdir(parents=True)
        statement = (task / "statement.md").read_text(encoding="utf-8")
        statement = PLACEHOLDER.sub("FLAG{EXAMPLE}", statement)
        (target / "statement.md").write_text(statement, encoding="utf-8")
        files = target / "files"
        files.mkdir()
        if (task / "files").is_dir():
            shutil.copytree(task / "files", files, dirs_exist_ok=True)
        if (EXTRA / task.name / "files").is_dir():
            shutil.copytree(EXTRA / task.name / "files", files, dirs_exist_ok=True)
        ids.append(task.name)
    return ids


CASE_FREE = re.compile(r"大文字小文字は問わない")


def build_oracle(ids: list[str], vault: Path, suite: Path) -> dict[str, dict[str, list[str]]]:
    data = json.loads(vault.read_text(encoding="utf-8"))
    by_number: dict[str, set[str]] = {}
    folded: dict[str, set[str]] = {}

    def add(number: str, flag: str) -> None:
        by_number.setdefault(number, set()).add(sha(flag))
        folded.setdefault(number, set()).add(sha(flag.lower()))

    for key, entry in data.items():
        match = re.match(r"mod-u-25-2026-本番/(\d+)-.*#flag$", key)
        if match:
            add(match.group(1), entry["value"])
    text = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True,
                          check=True).stdout.split("\f")
    for number, picks in OFFICIAL.items():
        for page, prefix in picks:
            for flag in re.findall(r"(?:FLAG|flag)\{[^}\s]{2,100}\}", text[page - 1]):
                if sha(flag).startswith(prefix):
                    add(number, flag)
    exact: dict[str, list[str]] = {}
    casefold: dict[str, list[str]] = {}
    for task in ids:
        number = str(int(task.split("-", 1)[0]))
        if number not in by_number:
            continue
        exact[task] = sorted(by_number[number])
        if CASE_FREE.search((suite / task / "statement.md").read_text(encoding="utf-8")):
            casefold[task] = sorted(folded[number])
    return {"accepted_sha256": exact, "accepted_sha256_casefold": casefold}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/metis/blitz")
    parser.add_argument("--vault", type=Path, default=Path.home() / ".local/share/metis/answers.json")
    args = parser.parse_args()
    suite = args.out / "suites" / "mod-u25-2026"
    if suite.exists():
        shutil.rmtree(suite)
    ids = build_suite(suite)
    oracle = build_oracle(ids, args.vault, suite)
    oracle_path = args.out / "oracles" / "mod-u25-2026.json"
    oracle_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    oracle_path.write_text(json.dumps({"suite": "mod-u25-2026", **oracle}, indent=1))
    oracle_path.chmod(0o600)
    missing = [t for t in ids if t not in oracle["accepted_sha256"]]
    print(json.dumps({"suite": str(suite), "tasks": len(ids), "oracle": str(oracle_path),
                      "with_oracle": len(oracle["accepted_sha256"]), "without_oracle": missing,
                      "case_insensitive": sorted(oracle["accepted_sha256_casefold"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
