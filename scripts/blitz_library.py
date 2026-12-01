#!/usr/bin/env python3
"""Maintain the blitz library of confirmed solves.

harvest: add the confirmed sessions of finished blitz runs (the controller's oracle decides
which session solved a task; flag values are redacted). cards: let a local Ollama model write
a short card (technique, when to use, tags) for entries that have none. embed: store an embedding
of each entry for ranking.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from metis.evaluation import blitz_prep
from metis.evaluation.blitz import base_task, load_oracle, matches

DEFAULT_LIBRARY = Path.home() / ".local/share/metis/blitz/library"


def harvest_runs(runs: list[Path], oracle_path: Path, library: Path) -> dict[str, list[str]]:
    oracle = load_oracle(oracle_path)
    added: dict[str, list[str]] = {}
    for run in runs:
        private = json.loads((run / "private-run.json").read_text())
        suite = Path(private["timeline"]["suite"])
        best: dict[str, tuple[float, str]] = {}
        flags: list[str] = []
        for record in private["attempts"]:
            base = base_task(record["task"])
            for at, candidate in record["candidates"]:
                text = candidate.removeprefix("scan:")
                if candidate.startswith("scan:") or not matches(text, oracle.get(base, set())):
                    continue
                flags.append(text)
                if base not in best or at < best[base][0]:
                    best[base] = (at, record["task"])
        for base, (_, session) in sorted(best.items()):
            work = run / "work" / session
            triage_file = work / "TRIAGE.md"
            entry = blitz_prep.harvest(library, task=base, source=run.name,
                                       statement=(suite / base / "statement.md").read_text(encoding="utf-8"),
                                       triage_text=triage_file.read_text() if triage_file.exists() else "",
                                       stream=run / "streams" / f"{session}.jsonl", work=work, flags=flags)
            if entry is not None:
                added.setdefault(run.name, []).append(base)
    return added


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    h = sub.add_parser("harvest")
    h.add_argument("runs", type=Path, nargs="+")
    h.add_argument("--oracle", type=Path, required=True)
    h.add_argument("--library", type=Path, default=DEFAULT_LIBRARY)
    k = sub.add_parser("cards")
    k.add_argument("--library", type=Path, default=DEFAULT_LIBRARY)
    k.add_argument("--model", default="gemma4:12b")
    k.add_argument("--overwrite", action="store_true")
    e = sub.add_parser("embed")
    e.add_argument("--library", type=Path, default=DEFAULT_LIBRARY)
    e.add_argument("--model", default=blitz_prep.EMBED_MODEL)
    e.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.command == "harvest":
        args.library.mkdir(parents=True, exist_ok=True, mode=0o700)
        result: object = harvest_runs(args.runs, args.oracle, args.library)
    elif args.command == "embed":
        result = blitz_prep.embed_entries(args.library, model=args.model, overwrite=args.overwrite)
    else:
        result = blitz_prep.make_cards(args.library, model=args.model, overwrite=args.overwrite)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
