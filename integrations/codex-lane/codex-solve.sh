#!/bin/sh
# Run Codex as an independent solver on one prepared problem directory (Daybreak only).
#
#   [METIS_KB_PROFILE=mod|jp|beginner|intl] sh integrations/codex-lane/codex-solve.sh DIR [low|medium|high]
#
# DIR comes from codex_prep.py: statement.md, .run_id and the exported files in DIR/files/. The run's MUNIN
# brief (verified cards, reference cards, CVE leads) is attached to the prompt automatically.
# Codex runs with its own workspace-write sandbox (writes only inside DIR, network blocked).
# Claude Code's sandbox cannot write ~/.codex, so start this command outside it.
# Result: DIR/codex-answer.json; log: DIR/codex.log.
set -eu
WORKDIR=$(cd "$1" && pwd)
EFFORT=${2:-medium}
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
[ -f "$WORKDIR/statement.md" ] || { echo "statement.md missing in $WORKDIR" >&2; exit 2; }
BRIEF=""
if [ -f "$WORKDIR/.run_id" ]; then
  RUN_ID=$(cat "$WORKDIR/.run_id")
  BRIEF=$(cd "$ROOT" && ./.venv/bin/metis memory brief "$RUN_ID" ${METIS_KB_PROFILE:+--contest "$METIS_KB_PROFILE"} --text 2>/dev/null || true)
fi
PROMPT="$(cat "$HERE/preamble.txt")
METIS virtualenv python (capstone, pyelftools, cryptography): $ROOT/.venv/bin/python

--- statement.md ---
$(cat "$WORKDIR/statement.md")

--- MUNIN (leads, not evidence) ---
$BRIEF

--- exported challenge files (files/) ---
$(ls -la "$WORKDIR/files" 2>/dev/null || echo none)"
start=$(date +%s)
codex exec --skip-git-repo-check --ephemeral -s workspace-write \
  -c model_reasoning_effort="$EFFORT" \
  -C "$WORKDIR" -o "$WORKDIR/codex-answer.json" "$PROMPT" </dev/null >"$WORKDIR/codex.log" 2>&1
echo "codex finished in $(( $(date +%s) - start ))s -> $WORKDIR/codex-answer.json"
cat "$WORKDIR/codex-answer.json"
