#!/bin/bash
# Compares Apple `container` with Docker for the METIS sandbox (macOS, Apple silicon).
# Read-only towards METIS: it never touches a METIS checkout or database.
# Pulls one public image (python:3.12-slim) into each engine and removes only the
# containers it creates (names start with metis-verify-).
# Usage: bash scripts/verify_apple_container.sh [runs]
# Report: docs/reports/apple-container-eval-2026-11-30.md   (default 10 runs per benchmark)
set -u
RUNS="${1:-10}"
IMG="docker.io/library/python:3.12-slim"
OUT="metis-apple-container-$(date +%Y%m%d-%H%M%S).md"
ENGINES=()
command -v container >/dev/null && ENGINES+=(container)
command -v docker >/dev/null && docker info >/dev/null 2>&1 && ENGINES+=(docker)

now() { perl -MTime::HiRes=time -e 'printf "%.4f\n", time'; }
log() { printf '%s\n' "$*" | tee -a "$OUT"; }
# The flags METIS passes today (src/metis/core/ctf_sandbox.py, Sandbox.command, standard profile).
FLAGS=(--network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128
       --memory=512m --memory-swap=512m --cpus=1 --user=65534:65534 --ipc=none
       "--tmpfs=/work:rw,exec,nosuid,nodev,size=256m,mode=1777"
       "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=64m,mode=1777"
       --workdir=/work --log-driver=none --env=HOME=/work)

log "# METIS sandbox: Apple container vs Docker"
log ""
log "## 0. Environment"
log '```'
{ sw_vers; uname -m; sysctl -n machdep.cpu.brand_string hw.memsize 2>/dev/null
  command -v container >/dev/null && { container --version 2>&1; container system status 2>&1 | head -5; }
  command -v docker >/dev/null && docker version --format 'docker client {{.Client.Version}} server {{.Server.Version}}' 2>&1
  docker context show 2>/dev/null; } | tee -a "$OUT"
log '```'
[ ${#ENGINES[@]} -eq 0 ] && { log "No engine found. Install Apple container (and run 'container system start')."; exit 1; }

for E in "${ENGINES[@]}"; do
  log ""; log "## 1. $E: pull"
  $E pull "$IMG" >/dev/null 2>&1 || $E image pull "$IMG" >/dev/null 2>&1
  log "pull exit: $?"

  log ""; log "## 2. $E: is each METIS flag accepted? (run --rm FLAG IMG true)"
  log "| flag | exit | message |"; log "|---|---|---|"
  for F in "${FLAGS[@]}" --pull=never --platform=linux/amd64 --platform=linux/arm64; do
    PRE=(); [[ $F == --memory-swap=* ]] && PRE=(--memory=512m)  # docker refuses swap without memory
    RAW=$($E run --rm ${PRE[@]+"${PRE[@]}"} "$F" "$IMG" true 2>&1); RC=$?
    MSG=$(printf '%s' "$RAW" | tr '\n|' '  ' | cut -c1-160)
    log "| \`$F\` | $RC | $MSG |"
  done

  # Only flags the engine accepted are used below, so a missing flag shows as a failed check.
  OK=()
  for F in "${FLAGS[@]}"; do
    PRE=(); [[ $F == --memory-swap=* ]] && PRE=(--memory=512m)
    $E run --rm ${PRE[@]+"${PRE[@]}"} "$F" "$IMG" true >/dev/null 2>&1 && OK+=("$F")
  done
  log ""; log "accepted: ${#OK[@]} of ${#FLAGS[@]}"
  probe() { # name, expected, shell command
    local got; got=$($E run --rm "${OK[@]}" "$IMG" sh -c "$3" 2>&1 | tail -1 | tr '|' ' ' | cut -c1-120)
    log "| $1 | $2 | $got |"
  }
  log ""; log "## 3. $E: is each limit enforced? (all accepted flags together)"
  log "| check | expected | got |"; log "|---|---|---|"
  probe "network none" "BLOCKED" 'python3 -c "import socket;s=socket.socket();s.settimeout(3)
try: s.connect((\"1.1.1.1\",53)); print(\"CONNECTED\")
except OSError as e: print(\"BLOCKED\", e)"'
  probe "interfaces" "lo only" 'ls /sys/class/net | tr "\n" " "'
  probe "read-only root" "denied" 'touch /usr/x 2>&1 && echo WRITABLE || echo denied'
  probe "uid" "65534" 'id -u'
  probe "capabilities" "CapEff 0000000000000000" 'grep CapEff /proc/self/status'
  probe "no-new-privileges" "NoNewPrivs 1" 'grep NoNewPrivs /proc/self/status'
  probe "pids limit" "≤128 started" 'python3 -c "import subprocess
p=[]
try:
  for i in range(300): p.append(subprocess.Popen([\"sleep\",\"5\"]))
except OSError as e: pass
print(len(p), \"started\")"'
  probe "memory 512m" "killed (exit 137)" 'python3 -c "b=b\"x\"*(800*1024*1024); print(\"ALLOCATED\")"; echo exit $?'
  probe "cpu limit" "cpu.max 100000 100000" 'echo "cpu.max=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null || echo none) nproc=$(nproc)"'
  probe "/work exec" "ran" 'printf "#!/bin/sh\necho ran\n" > /work/a && chmod +x /work/a && /work/a'
  probe "/tmp noexec" "denied" 'printf "#!/bin/sh\necho EXECUTED\n" > /tmp/a && chmod +x /tmp/a && (/tmp/a 2>&1 || echo denied)'
  probe "/work 256m" "No space" 'dd if=/dev/zero of=/work/big bs=1M count=300 2>&1 | tail -1'
  probe "ipc none" "no /dev/shm" 'ls -d /dev/shm 2>&1'
  probe "isolation kernel" "(record)" 'uname -r'

  log ""; log "## 4. $E: lifecycle METIS uses (create / start --attach --interactive / inspect / rm -f)"
  N="metis-verify-$$-$E"
  log '```'
  { $E create -i --name "$N" "${OK[@]}" --entrypoint=python3 "$IMG" -I -c 'import sys;print("stdin:",sys.stdin.read())'; echo "create exit $?"
    echo hello | $E start --attach --interactive "$N"; echo "start exit $?"
    $E inspect --format='{{.State.OOMKilled}}' "$N"; echo "inspect-format exit $?"
    $E rm -f "$N"; echo "rm exit $?"
    $E inspect "$N"; echo "inspect-after-rm exit $? (METIS expects 'no such object' or 'no such container')"
    $E version --format '{{json .Server.Version}}'; echo "version-format exit $?"
    $E image inspect --format '{{.Id}}' "$IMG"; echo "image-inspect exit $?"; } 2>&1 | cut -c1-200 | tee -a "$OUT"
  log '```'

  bench() { # name, then run args
    local name=$1; shift; local t s e fails=0 list=()
    for i in $(seq "$RUNS"); do s=$(now); "$@" >/dev/null 2>&1 || fails=$((fails+1)); e=$(now); list+=("$(echo "$e - $s" | bc)"); done
    t=$(printf '%s\n' "${list[@]}" | sort -n | awk '{a[NR]=$1} END{print a[int((NR+1)/2)], a[1], a[NR]}')
    log "| $name | $t | $fails |"
  }
  log ""; log "## 5. $E: benchmark ($RUNS runs; seconds: median min max)"
  log "| workload | median min max | failed runs (must be 0) |"; log "|---|---|---|"
  bench "start+exit (true)" $E run --rm "${OK[@]}" "$IMG" true
  bench "cpu (sha256 x 2e6)" $E run --rm "${OK[@]}" "$IMG" python3 -c 'import hashlib
h=b"x"
for i in range(2000000): h=hashlib.sha256(h).digest()'
  bench "tmpfs io (200MB)" $E run --rm "${OK[@]}" "$IMG" sh -c 'dd if=/dev/zero of=/work/f bs=1M count=200 && cat /work/f > /dev/null'
  bench "amd64 cpu (sha256 x 2e5)" $E run --rm --platform=linux/amd64 "${OK[@]}" "$IMG" python3 -c 'import hashlib
h=b"x"
for i in range(200000): h=hashlib.sha256(h).digest()'
done
for E in "${ENGINES[@]}"; do $E rm -f "metis-verify-$$-$E" >/dev/null 2>&1; done
log ""; log "Done: $OUT"
