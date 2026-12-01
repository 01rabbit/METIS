"""Seeded, stratified selection of offline held-out NYU CTF Bench tasks (answer-free).

usage: python3 select.py MANIFESTS.jsonl SEED [EXCLUDE_IDS_FILE ...] > ids.txt
Pool: evaluation split, offline runtime, no answer in artifacts, at least one artifact,
category crypto/rev/forensics/misc. Quota per category: crypto 3, rev 3, forensics 2, misc 2.
"""
import json
import random
import sys

manifests, seed, *excluded_files = sys.argv[1:]
excluded = {line.strip() for name in excluded_files for line in open(name) if line.strip()}
rows = [json.loads(line) for line in open(manifests) if line.strip()]
pool = [r for r in rows if r["split"] == "evaluation" and r["runtime"] == "offline" and not r["answer_in_artifact"]
        and r["artifacts"] and r["category"] in ("crypto", "rev", "forensics", "misc")
        and r["challenge_id"] not in excluded]
rng = random.Random(int(seed))
for category, count in {"crypto": 3, "rev": 3, "forensics": 2, "misc": 2}.items():
    candidates = sorted(r["challenge_id"] for r in pool if r["category"] == category)
    for identifier in rng.sample(candidates, count):
        print(identifier)
