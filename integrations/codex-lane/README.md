# Codex lane: a second, independent solver for Daybreak

Daybreak (Claude Code) can run OpenAI's Codex CLI next to its Claude subagents on the same
problem. The two lanes fail differently: in rehearsal one Claude solver missed a classical-cipher
problem that Codex solved, and Codex has its own usage quota, so heavy crypto, programming and
static-reversing work can be moved off Claude's limit.

```sh
.venv/bin/python integrations/codex-lane/codex_prep.py RUN_ID --format 'flag{...}'
METIS_KB_PROFILE=jp sh integrations/codex-lane/codex-solve.sh .metis-state/work/codex/<run prefix> medium
```

- `codex_prep.py` exports the run's declared artifacts and writes `statement.md` and `.run_id`.
- `codex-solve.sh` attaches the run's MUNIN brief (`metis memory brief RUN_ID --text`): verified
  cards from METIS's own solves, reference cards from public write-ups, and CVE leads when a local
  index is configured (`METIS_CVE_SEARCH`). The output is `codex-answer.json` with `candidate`,
  `confidence`, `evidence`, `falsifier` and `needs_operator`.
- Codex runs in its own `workspace-write` sandbox: it writes only inside the directory and has no
  network, so live services stay with Daybreak (`metis web request`, `metis remote`).
- The preamble forbids running challenge-supplied programs; dynamic analysis stays in
  `metis sandbox`. Codex's candidate is a proposal like any solver's: Daybreak normalizes the answer
  form and submits.
- Claude Code's sandbox cannot write `~/.codex`, so start `codex-solve.sh` outside it, in the
  background. Check readiness with the Codex plugin's `codex-companion.mjs setup --json`.
- Files in the directory are sent to OpenAI. Use the lane only where the contest allows AI tools.
