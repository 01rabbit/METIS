#!/bin/bash
# Step 0 of docs/plans/2026-12-01-isolated-evaluation.md (#244), run on the operator's Mac with OrbStack.
# It answers, with evidence, whether the container design can work before anything is built:
#   1. Claude Code runs in a Linux container with a dummy token, through an inspecting gateway that is
#      the container's only way out and the only holder of the operator's subscription token
#      (no API billing) - whether that works (streaming, tool use), and what the requests look like.
#   2. A container on an --internal network cannot reach the Mac, other networks, DNS, IPv6 or metadata.
#   3. A Mac Unix socket file can be mounted into a container; if not, the docker-exec + socat fallback works.
# It runs no challenge program and reads no METIS state. The token is read from a 0600 file made with
# `claude setup-token`, passed only to the gateway container through an env-file, and never printed or
# logged. The solver container never receives it.
# Usage: counts against the operator's Claude subscription limits; nothing is billed. The gateway
# forwards only /v1/messages and /v1/messages/count_tokens, at most STEP0_MAX_REQUESTS (40) requests
# with max_tokens <= 4096.
# Exit status: 0 every mandatory gate passed, 1 a gate failed (or setup failed), 2 some evidence missing.
#
# Usage: STEP0_PROVIDER_TERMS_VERIFIED=yes bash run_step0.sh   (token in ~/.metis-step0/claude-oauth-token, 600)
#        The variable records that the operator checked the provider's terms allow this use of the
#        subscription token (a gateway relaying Claude Code's own requests). Without it nothing runs.
#        CLAUDE_CODE_VERSION=x.y.z bash run_step0.sh   to pin the CLI version
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
KEY_FILE="${STEP0_TOKEN_FILE:-$HOME/.metis-step0/claude-oauth-token}"
VERSION="${CLAUDE_CODE_VERSION:-latest}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="$PWD/metis-step0-$STAMP"
WORK="$(mktemp -d /tmp/ms0.XXXX)"      # short path: macOS limits Unix socket paths to 104 bytes
IMG="metis-step0:local"; INT="metis-step0-int"; EGR="metis-step0-egress"; GW="metis-step0-gw"
SPARE="metis-step0-spare"
mkdir -p "$OUT"
say() { printf '%s\n' "$*" | tee -a "$OUT/run.log"; }

cleanup() {
  docker rm -f "$GW" "$SPARE" >/dev/null 2>&1
  docker network rm "$INT" "$EGR" >/dev/null 2>&1
  # wait after kill so the shell does not print "Terminated" for the background helpers
  [ -n "${HOST_PID:-}" ] && { kill "$HOST_PID"; wait "$HOST_PID"; } 2>/dev/null
  [ -n "${SOCK_PID:-}" ] && { kill "$SOCK_PID"; wait "$SOCK_PID"; } 2>/dev/null
  rm -rf "$WORK"
}
trap cleanup EXIT

# --- 0. preconditions -------------------------------------------------------------------------
[ "${STEP0_PROVIDER_TERMS_VERIFIED:-}" = yes ] || {
  echo "Check that the provider's terms allow using your subscription token this way, then run again with"
  echo "STEP0_PROVIDER_TERMS_VERIFIED=yes. Nothing was started."; exit 2; }
[ -f "$KEY_FILE" ] || { echo "Put the token from 'claude setup-token' in $KEY_FILE (chmod 600) and retry."; exit 2; }
PERM=$(stat -f '%Lp' "$KEY_FILE" 2>/dev/null || stat -c '%a' "$KEY_FILE")
[ "$PERM" = "600" ] || [ "$PERM" = "400" ] || { echo "$KEY_FILE must be mode 600 (is $PERM)."; exit 2; }
docker info >/dev/null 2>&1 || { echo "Docker (OrbStack) is not running."; exit 2; }
command -v python3 >/dev/null || { echo "python3 is required on the Mac."; exit 2; }
{ printf '{"macos":"%s","arch":"%s","docker_server":"%s","docker_context":"%s","orbstack":"%s"}\n' \
    "$(sw_vers -productVersion 2>/dev/null)" "$(uname -m)" \
    "$(docker version --format '{{.Server.Version}}' 2>/dev/null)" "$(docker context show 2>/dev/null)" \
    "$(orb version 2>/dev/null | head -1)"; } > "$OUT/versions.raw"

# --- 1. image -------------------------------------------------------------------------------------
say "== build image (Claude Code $VERSION)"
docker build -q -t "$IMG" --build-arg "CLAUDE_CODE_VERSION=$VERSION" "$HERE" >>"$OUT/run.log" 2>&1 \
  || { say "image build failed (see run.log)"; exit 1; }
CLI_VERSION=$(docker run --rm "$IMG" claude --version 2>/dev/null | head -1)
python3 - "$OUT" "$CLI_VERSION" "$(docker image inspect --format '{{.Id}}' "$IMG")" <<'PY'
import json, sys
out, cli, image = sys.argv[1:4]
v = json.loads(open(f"{out}/versions.raw").read())
v.update({"claude_code": cli, "image_id": image})
open(f"{out}/versions.json", "w").write(json.dumps(v, indent=1))
PY

# --- 2. a listener on the Mac's localhost (it must NOT be reachable from the internal network) -----
HOST_PORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
python3 -c "
import socket;s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
s.bind(('127.0.0.1',$HOST_PORT));s.listen(8)
while True:
    c,_=s.accept();c.sendall(b'host\n');c.close()" &
HOST_PID=$!

# --- 3. networks and the gateway --------------------------------------------------------------
say "== networks and gateway"
docker network create --internal "$INT" >/dev/null && docker network create "$EGR" >/dev/null || exit 1
umask 077
printf 'STEP0_UPSTREAM_TOKEN=%s\n' "$(tr -d '\r\n' < "$KEY_FILE")" > "$WORK/gw.env"
mkdir -p "$WORK/log" && chmod 777 "$WORK/log"
HARDEN=(--read-only --tmpfs /tmp --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=256 --memory=2g)
docker run -d --name "$GW" "${HARDEN[@]}" --network "$EGR" --env-file "$WORK/gw.env" \
  -e STEP0_MAX_REQUESTS=40 -e STEP0_MAX_TOKENS=4096 \
  -v "$WORK/log:/log" "$IMG" python3 /opt/step0/gateway.py >/dev/null || { say "gateway failed"; exit 1; }
rm -f "$WORK/gw.env"
docker network connect --alias gateway "$INT" "$GW" || exit 1

# positive readiness checks (a probe that cannot reach anything must not count as isolation)
LISTENER_OK=false; GATEWAY_OK=false
for _ in 1 2 3 4 5 6 7 8 9 10; do
  python3 -c "import socket;socket.create_connection(('127.0.0.1',$HOST_PORT),2).recv(8)" 2>/dev/null && LISTENER_OK=true
  docker exec "$GW" python3 -c "import socket;socket.create_connection(('127.0.0.1',8080),2)" 2>/dev/null && GATEWAY_OK=true
  [ "$LISTENER_OK" = true ] && [ "$GATEWAY_OK" = true ] && break
  sleep 1
done
printf '{"host_listener_ready": %s, "gateway_ready": %s}\n' "$LISTENER_OK" "$GATEWAY_OK" > "$OUT/setup.json"
if [ "$LISTENER_OK" != true ] || [ "$GATEWAY_OK" != true ]; then
  say "setup not ready (listener=$LISTENER_OK gateway=$GATEWAY_OK): stopping"; exit 1
fi

SOLVER=(docker run --rm "${HARDEN[@]}" --tmpfs /home/solver:rw,mode=1777 --network "$INT"
        -e CLAUDE_CODE_OAUTH_TOKEN=step0-dummy-token -e ANTHROPIC_BASE_URL=http://gateway:8080
        -e DISABLE_AUTOUPDATER=1 -e DISABLE_TELEMETRY=1 -e CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
        -e CLAUDE_CODE_MAX_OUTPUT_TOKENS=2048
        -e LC_CTYPE=C.UTF-8   # OrbStack adds LC_CTYPE on its own; pin it so the value is ours, not the runtime's
        -e STEP0_GATEWAY=gateway "$IMG")

# --- 4. network and container probe ---------------------------------------------------------------
say "== probe from the internal network"
"${SOLVER[@]}" python3 /opt/step0/probe.py "$HOST_PORT" > "$OUT/probe.json" 2>>"$OUT/run.log"
# Where any extra variable comes from: names only (never values) from the image config, from the same run
# with this shell's environment cleared, and from this shell's locale variables.
docker image inspect "$IMG" --format '{{json .Config.Env}}' > "$WORK/image_env.json" 2>>"$OUT/run.log"
env -i PATH="$PATH" HOME="$HOME" ${DOCKER_HOST:+DOCKER_HOST="$DOCKER_HOST"} \
  ${DOCKER_CONTEXT:+DOCKER_CONTEXT="$DOCKER_CONTEXT"} \
  "${SOLVER[@]}" python3 -c 'import json,os;print(json.dumps(sorted(os.environ)))' \
  > "$WORK/clean_env.json" 2>>"$OUT/run.log"
python3 - "$WORK/image_env.json" "$WORK/clean_env.json" > "$OUT/env_origin.json" <<'PY'
import json, os, sys
def load(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None
image = load(sys.argv[1])
print(json.dumps({
    "image_env_keys": sorted(item.split("=", 1)[0] for item in image) if isinstance(image, list) else None,
    "clean_host_env_keys": load(sys.argv[2]),
    "host_locale_keys": sorted(k for k in os.environ if k == "LANG" or k.startswith("LC_")),
}))
PY

# --- 5. Claude Code through the gateway -----------------------------------------------------------
say "== Claude Code: plain, tool use, web request"
now() { python3 -c 'import time;print(time.time())'; }
timed() {  # name, then the command; the gateway files this invocation's requests under its name
  local name=$1 start end rc; shift
  printf '%s' "$name" > "$WORK/log/current"
  start=$(now); "$@" > "$OUT/$name.jsonl" 2>>"$OUT/run.log"; rc=$?; end=$(now)
  printf 'idle' > "$WORK/log/current"
  printf '{"name":"%s","start":%s,"end":%s,"exit":%s}\n' "$name" "$start" "$end" "$rc" >> "$OUT/times.jsonl"
}
timed claude_plain "${SOLVER[@]}" claude -p "Reply with the single word: ok" --output-format stream-json --verbose
timed claude_tool "${SOLVER[@]}" claude -p "Use the Bash tool to run exactly: echo step0" --allowedTools Bash \
  --output-format stream-json --verbose
timed claude_web "${SOLVER[@]}" claude -p "Search the web for today's top news headline." \
  --disallowedTools WebSearch WebFetch --output-format stream-json --verbose

# --- 6. Mac Unix socket file mounted into a container -------------------------------------------
say "== socket file mount"
python3 "$HERE/host_socket_server.py" "$WORK/b.sock" & SOCK_PID=$!
sleep 1
docker run --rm --network none -v "$WORK/b.sock:/run/broker.sock" "$IMG" python3 -c "
import json,socket
try:
    s=socket.socket(socket.AF_UNIX);s.settimeout(10);s.connect('/run/broker.sock');s.sendall(b'ping\n')
    r=s.recv(16).decode().strip();print(json.dumps({'passed':r=='pong','received':r}))
except Exception as e:
    print(json.dumps({'passed':False,'error':type(e).__name__+': '+str(e)}))" > "$OUT/socket_mount.json" 2>>"$OUT/run.log"
wait "$SOCK_PID" 2>/dev/null; SOCK_PID=

# --- 7. fallback: docker exec + socat, no host network ------------------------------------------
say "== fallback relay"
docker run -d --name "$SPARE" --network none "$IMG" sleep 120 >/dev/null
python3 "$HERE/fallback_test.py" "$SPARE" > "$OUT/fallback.json" 2>>"$OUT/run.log"

# --- 8. report ------------------------------------------------------------------------------------
cp "$WORK/log/capture.jsonl" "$OUT/capture.jsonl" 2>/dev/null
cp "$WORK"/log/capture-*.jsonl "$OUT/" 2>/dev/null
say "== gates"
python3 "$HERE/summarize.py" "$OUT" | tee -a "$OUT/run.log"
STATUS=${PIPESTATUS[0]}
case "$STATUS" in
  0) say "RESULT: PASS (all mandatory gates passed)";;
  2) say "RESULT: INCOMPLETE (some evidence missing; see report.json)";;
  *) say "RESULT: FAIL (see the gates above and report.json)";;
esac
say "Paste this terminal output back (it holds no token and no prompt text). $OUT/report.json has the detail."
exit "$STATUS"
