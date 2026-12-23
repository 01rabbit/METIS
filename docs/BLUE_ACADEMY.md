# Blue Academy: offline timestamp drills

This standalone pilot does not modify the Blue intake gate, contest state, MUNIN or platform submissions. Use a fresh private SQLite file per experiment, with trusted local files and synthetic events only. Python 3.12+, Pydantic 2. From the checkout:

```sh
export PYTHONPATH=src
python -m metis.blue.academy /path/to/private.db learn lesson.json
python -m metis.blue.academy /path/to/private.db trial fresh.json
python -m metis.blue.academy /path/to/private.db report
python -m metis.blue.academy /path/to/private.db matched
python -m metis.blue.academy /path/to/private.db mistakes
python -m metis.blue.academy /path/to/private.db fast fresh.json
```

## Keep three workflows separate

* **MUNIN** (`metis.core.ctf_knowledge`) retrieves technique cards as leads to test. Do not retrieve cards for drills or index lessons, answers or scores as cards. A correct UTC comparison cannot establish that two event clocks were synchronized.
* **[Blue knowledge intake](../blue/docs/knowledge-intake.md)** reviews independently written Markdown and checks the review and attestation before applying a draft. Neither a `source_id` nor a passing trial substitutes for that review. Do not use intake drafts or snapshots as lessons, or send Academy output to intake.
* **Academy** checks a synthetic example and activates an existing rule only in the selected experiment database. Never point it at another store. The baseline receives the question and trial timestamps; study adds only fixed hints. Neither receives the lesson example, source ID or answer key. The clock score measures code, not model learning.

## Comparing batches

`report` retains its pooled baseline. Use `matched` on an existing Academy database for a read-only comparison with the same five columns, sorted by rule set then arm. Here the baseline rule set labels its comparison group, not hints seen by the model. Each group uses the same pair IDs across all three arms, based on the recorded study and clock rules, not today's lessons. Compare arms **within** a group; different groups can contain different problems.

Pairs missing an arm, guess or duration, with inconsistent answer keys, nonempty baseline rules or missing or conflicting study/clock rules are omitted from all three arms. `INVALID` and `ABSTAIN` remain scored misses. No matches yields `[]`.

## Manual review

`mistakes` reads the same complete groups as `matched`. Each JSON object counts incorrect decisions (`misses`) by comparison rule set (`rules`), `arm`, `expected` and `guess`. Two arms missing one pair count separately. An empty list means no matched misses; check `matched` for sample sizes. The pooled `report` is unchanged.

`topic` suggests what to inspect, not why a decision failed: check output format for `INVALID`, coverage for `ABSTAIN`, missing zones for an expected `UNKNOWN`, equal instants for a tie discrepancy, otherwise UTC ordering. Review clock coverage separately from model errors. No model call, lesson creation or automatic adoption. Use new synthetic examples for practice, never the evaluation pairs.

## Synthetic inputs

`lesson.json` is a self-authored synthetic card, not source text:

```json
{"source_id": "self-synthetic-demo-clock", "example": {"a": "2026-01-01T10:00:00+09:00", "b": "2026-01-01T03:00:00Z"}, "verified_order": "A", "rule": "utc"}
```

New lesson IDs must begin with `self-synthetic-` followed by an ASCII letter or digit, then optionally ASCII letters, digits, `_` or `-` (64 characters total maximum). This is the author's declaration, not proof of origin. Never relabel external material. Existing rows are not rewritten or certified; start a fresh experiment if provenance is uncertain.

Use UTF-8 JSON files of at most 4096 bytes. The CLI rejects unknown or repeated fields, including inside `example`, before opening the database. Do not include raw text, annotations or answer keys in trial inputs.

`fresh.json`:

```json
{"a": "2026-04-30T20:00:00-05:00", "b": "2026-05-01T00:59:59Z"}
```

Use whole seconds, ISO T, Z or offsets up to ±13:59; omit offset for unknown reference. `utc` requires different offsets; `missing-zone` requires an unknown reference and UNKNOWN. Lessons activate fixed rules after an example check; no skill synthesis or weight updates. Keep provenance externally by source_id. SQLite retains timestamps, source IDs and results. Duplicate and reversed equivalent pairs are rejected between learn/trial in one DB. This is not semantic deduplication. Run serially. Fast is an untracked practice lookup; never count previously practiced pairs as held out.

Trial sends only fixed prompts and timestamps to localhost Ollama gemma4:12b, not Hermes. Separate calls, baseline first, then hints; invalid output counts as wrong. Clock uses SQLite, scored independently by Python. Assumes synchronized event clocks, not receipt times or evidence of causality. Report columns: arm, rule set, total, correct, mean internal milliseconds excluding process startup. Compare only matched cases; baseline pools batches. This is not a competition benchmark. Fast and report require no model.

`trial` commits the normalized pair to `attempts` before the first model call. Even if delivery is uncertain or the process stops, neither `trial` nor `learn` can reuse it in that database. Use a fresh pair instead. Scores are saved together only after all three arms finish; interrupted trials add nothing to `report` or `matched`. Existing results still block reuse. Retire inputs from older interrupted runs manually: there is no way to recover unrecorded attempts.
