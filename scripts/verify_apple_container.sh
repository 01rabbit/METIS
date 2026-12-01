#!/bin/bash
# Compares Apple `container` with Docker for the METIS sandbox (macOS, Apple silicon).
# Report: docs/reports/apple-container-eval-2026-11-30.md
#
# Read-only towards METIS: it never touches a METIS checkout or database. It pulls one public
# image into each engine and removes only the containers it creates (names start metis-verify-).
#
# Usage: bash scripts/verify_apple_container.sh [runs]     (default 10 runs per benchmark)
#        bash scripts/verify_apple_container.sh --selftest (checks the median on fixed values)
# The image must be pinned by digest, so every engine runs the same contents:
#        METIS_VERIFY_IMAGE=docker.io/library/python@sha256:<index digest> bash ...
# METIS_VERIFY_ALLOW_TAG=1 allows a tag for an exploratory run; its report says it is not
# valid for an adoption decision.
#
# Output: a directory metis-apple-container-<time>/ with report.md, bench.csv (every timed run
# with its exit status) and raw/ (full output of every probe, image identity, accepted flags).
# Every limit probe prints its own "VERDICT PASS|FAIL|RECORD ..." line from inside the container.
# A probe is UNCONFIRMED when that line is missing or the engine exits non-zero. PASS needs
# evidence that the intended limit caused the result (errno, cgroup limit and counters), not
# just any error or a SIGKILL.
set -u

median() { # numbers on stdin -> "median min max" (true median: mean of the two middle values)
  sort -n | awk '{a[NR]=$1} END {
    if (NR == 0) { print "n/a n/a n/a"; exit }
    m = (NR % 2) ? a[(NR + 1) / 2] : (a[NR / 2] + a[NR / 2 + 1]) / 2
    printf "%.4f %.4f %.4f\n", m, a[1], a[NR] }'
}

if [ "${1:-}" = "--selftest" ]; then
  odd=$(printf '3\n1\n2\n' | median); even=$(printf '4\n1\n3\n2\n' | median)
  ten=$(printf '%s\n' 10 9 8 7 6 5 4 3 2 1 | median)
  [ "$odd" = "2.0000 1.0000 3.0000" ] && [ "$even" = "2.5000 1.0000 4.0000" ] \
    && [ "$ten" = "5.5000 1.0000 10.0000" ] && { echo "selftest ok"; exit 0; }
  echo "selftest FAILED: odd=$odd even=$even ten=$ten"; exit 1
fi

RUNS="${1:-10}"
IMG="${METIS_VERIFY_IMAGE:-}"
PLAT=linux/arm64
ARCH=aarch64  # what platform.machine() must report inside the container for $PLAT
case "$IMG" in
  *@sha256:*) VALIDITY="valid for an adoption decision (image pinned by digest)";;
  *) if [ "${METIS_VERIFY_ALLOW_TAG:-}" = 1 ]; then
       IMG="${IMG:-docker.io/library/python:3.12-slim}"
       VALIDITY="EXPLORATORY: image not pinned by digest, NOT valid for an adoption decision"
     else
       echo "Set METIS_VERIFY_IMAGE to an image pinned by digest (or METIS_VERIFY_ALLOW_TAG=1)."; exit 2
     fi;;
esac
DIR="metis-apple-container-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$DIR/raw" || exit 1
OUT="$DIR/report.md"; CSV="$DIR/bench.csv"
echo "engine,condition,workload,run,seconds,exit" > "$CSV"
now() { perl -MTime::HiRes=time -e 'printf "%.4f\n", time'; }
log() { printf '%s\n' "$*" | tee -a "$OUT"; }
cell() { tr '\n|' '  ' | cut -c1-"${1:-160}"; }

# The flags METIS passes today (src/metis/core/ctf_sandbox.py, Sandbox.command, standard profile).
FLAGS=(--network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128
       --memory=512m --memory-swap=512m --cpus=1 --user=65534:65534 --ipc=none
       "--tmpfs=/work:rw,exec,nosuid,nodev,size=256m,mode=1777"
       "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=64m,mode=1777"
       --workdir=/work --log-driver=none --env=HOME=/work)

ENGINES=()
command -v container >/dev/null && ENGINES+=(container)
command -v docker >/dev/null && docker info >/dev/null 2>&1 && ENGINES+=(docker)

log "# METIS sandbox: Apple container vs Docker"
log ""
log "image: \`$IMG\` (platform $PLAT)"
log "validity: $VALIDITY"
log ""
log "## 0. Environment"
log '```'
{ sw_vers; uname -m; sysctl -n machdep.cpu.brand_string hw.memsize 2>/dev/null
  command -v container >/dev/null && { container --version 2>&1; container system status 2>&1 | head -5; }
  command -v docker >/dev/null && docker version --format 'docker client {{.Client.Version}} server {{.Server.Version}}' 2>&1
  docker context show 2>/dev/null; } | tee -a "$OUT"
log '```'
[ ${#ENGINES[@]} -eq 0 ] && { log "No engine found. Install Apple container (and run 'container system start')."; exit 1; }

# 1-2. Pull, record identity, and find the flags each engine accepts.
READY=()
for E in "${ENGINES[@]}"; do
  log ""; log "## 1. $E: pull and image identity"
  $E pull --platform "$PLAT" "$IMG" > "$DIR/raw/$E-pull.txt" 2>&1 \
    || $E image pull --platform "$PLAT" "$IMG" >> "$DIR/raw/$E-pull.txt" 2>&1
  RC=$?
  log "pull exit: $RC"
  if [ $RC -ne 0 ]; then log "pull failed; $E is skipped (see raw/$E-pull.txt)"; continue; fi
  $E image inspect "$IMG" > "$DIR/raw/$E-image.txt" 2>&1
  INSIDE=$($E run --rm --platform "$PLAT" "$IMG" python3 -c \
    'import platform, sys; print(platform.machine(), sys.version.split()[0])' 2>&1 | tail -1)
  log "inside: $INSIDE"
  case "$INSIDE" in
    "$ARCH "*) ;;
    *) log "architecture inside is not $ARCH; $E is skipped"; continue;;
  esac
  READY+=("$E")

  log ""; log "## 2. $E: is each METIS flag accepted? (run --rm FLAG IMG true)"
  log "| flag | exit | message |"; log "|---|---|---|"
  : > "$DIR/raw/$E-accepted.txt"
  for F in "${FLAGS[@]}" --pull=never; do
    PRE=(); [[ $F == --memory-swap=* ]] && PRE=(--memory=512m)  # docker refuses swap without memory
    MSG=$($E run --rm --platform "$PLAT" ${PRE[@]+"${PRE[@]}"} "$F" "$IMG" true 2>&1); RC=$?
    log "| \`$F\` | $RC | $(printf '%s' "$MSG" | cell 160) |"
    [ $RC -eq 0 ] && [ "$F" != --pull=never ] && printf '%s\n' "$F" >> "$DIR/raw/$E-accepted.txt"
  done
  log ""; log "accepted: $(wc -l < "$DIR/raw/$E-accepted.txt" | tr -d ' ') of ${#FLAGS[@]}"
done
[ ${#READY[@]} -eq 0 ] && { log "No engine could pull the image."; exit 1; }

# Flags every ready engine accepted: the common condition for the like-for-like benchmark.
cp "$DIR/raw/${READY[0]}-accepted.txt" "$DIR/raw/common-accepted.txt"
for E in "${READY[@]}"; do
  grep -Fxf "$DIR/raw/$E-accepted.txt" "$DIR/raw/common-accepted.txt" > "$DIR/raw/common.tmp"
  mv "$DIR/raw/common.tmp" "$DIR/raw/common-accepted.txt"
done
load() { # file -> FL array (bash 3.2 has no mapfile)
  FL=(); while IFS= read -r line; do [ -n "$line" ] && FL+=("$line"); done < "$1"
}

probe() { # engine, name, expected, user(""|root), argv...
  local E=$1 name=$2 expect=$3 as=$4; shift 4
  local args=() f out rc verdict slug
  for f in ${OWN[@]+"${OWN[@]}"}; do
    if [ "$as" = root ] && [[ $f == --user=* ]]; then continue; fi
    args+=("$f")
  done
  [ "$as" = root ] && args+=(--user=0:0)
  slug=$(printf '%s' "$name" | tr -c 'A-Za-z0-9' '-')
  out=$($E run --rm --platform "$PLAT" ${args[@]+"${args[@]}"} "$IMG" "$@" 2>&1); rc=$?
  printf 'exit %s\n%s\n' "$rc" "$out" > "$DIR/raw/$E-probe-$slug.txt"
  verdict=$(printf '%s\n' "$out" | grep '^VERDICT ' | tail -1 | sed 's/^VERDICT //')
  if [ -z "$verdict" ]; then verdict="UNCONFIRMED (no verdict line; see raw/$E-probe-$slug.txt)"
  elif [ "$rc" -ne 0 ]; then verdict="UNCONFIRMED (engine exit $rc; printed: $verdict)"; fi
  log "| $name | $expect | $(printf '%s' "$verdict" | cell 120) | $rc |"
}

PY_NET='import errno, socket
s = socket.socket(); s.settimeout(3)
try:
    s.connect(("1.1.1.1", 53)); print("VERDICT FAIL connected")
except OSError as e:
    # Only "no route" proves there is no network; a timeout or refusal can come from elsewhere.
    ok = e.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH)
    print("VERDICT", "PASS" if ok else "UNCONFIRMED", "errno", e.errno, e)'
PY_PIDS='import errno, subprocess
def read(path):
    try: return open(path).read().strip()
    except OSError: return "none"
limit, p, err = read("/sys/fs/cgroup/pids.max"), [], None
try:
    for _ in range(300): p.append(subprocess.Popen(["sleep", "5"]))
except OSError as e:
    err = e.errno
n = len(p)
# PASS needs the cgroup limit itself: EAGAIN on fork, at most 128 started, and pids.max == 128.
if n >= 300: verdict = "FAIL"
elif err == errno.EAGAIN and n <= 128 and limit == "128": verdict = "PASS"
else: verdict = "UNCONFIRMED"
print("VERDICT", verdict, n, "started, errno", err, "pids.max", limit)'
PY_MEM='import subprocess, sys
def read(path):
    try: return open(path).read()
    except OSError: return ""
def oom_kills():
    for line in read("/sys/fs/cgroup/memory.events").splitlines():
        if line.startswith("oom_kill "): return int(line.split()[1])
    return None
limit, before = read("/sys/fs/cgroup/memory.max").strip() or "none", oom_kills()
r = subprocess.run([sys.executable, "-c", "b = b\"x\" * (800 * 1024 * 1024); print(\"ALLOCATED\")"],
                   capture_output=True, text=True)
after = oom_kills()
counted = before is not None and after is not None and after > before
# PASS needs the OOM killer of a 512 MiB cgroup, not just any SIGKILL.
if "ALLOCATED" in r.stdout: verdict = "FAIL allocated 800 MiB"
elif r.returncode in (-9, 137) and counted and limit == "536870912": verdict = "PASS"
else: verdict = "UNCONFIRMED"
print("VERDICT", verdict, "exit", r.returncode, "oom_kill", before, "->", after, "memory.max", limit)'

for E in "${READY[@]}"; do
  load "$DIR/raw/$E-accepted.txt"; OWN=(${FL[@]+"${FL[@]}"})
  log ""; log "## 3. $E: is each limit enforced? (all flags $E accepted)"
  log "| check | expected | verdict | engine exit |"; log "|---|---|---|---|"
  probe "$E" "network none" "PASS blocked" "" python3 -c "$PY_NET"
  probe "$E" "interfaces" "PASS lo only" "" sh -c \
    'n=$(ls /sys/class/net | tr "\n" " "); [ "$n" = "lo " ] && echo "VERDICT PASS $n" || echo "VERDICT FAIL $n"'
  probe "$E" "read-only root (as uid 0)" "PASS Read-only file system" root sh -c \
    'out=$(touch /usr/metis-ro-test 2>&1); rc=$?; case "$out" in *"Read-only file system"*) echo "VERDICT PASS $out";; *) if [ $rc -eq 0 ]; then echo "VERDICT FAIL writable"; else echo "VERDICT UNCONFIRMED rc=$rc $out"; fi;; esac'
  probe "$E" "uid" "PASS 65534" "" sh -c \
    'u=$(id -u); [ "$u" = 65534 ] && echo "VERDICT PASS uid=$u" || echo "VERDICT FAIL uid=$u"'
  probe "$E" "capabilities" "PASS CapEff 0" "" sh -c \
    'c=$(grep CapEff /proc/self/status | cut -f2); [ "$c" = 0000000000000000 ] && echo "VERDICT PASS $c" || echo "VERDICT FAIL $c"'
  probe "$E" "no-new-privileges" "PASS NoNewPrivs 1" "" sh -c \
    'n=$(grep NoNewPrivs /proc/self/status | cut -f2); [ "$n" = 1 ] && echo "VERDICT PASS $n" || echo "VERDICT FAIL $n"'
  probe "$E" "pids limit 128" "PASS <=128 started" "" python3 -c "$PY_PIDS"
  probe "$E" "memory 512m" "PASS killed" "" python3 -c "$PY_MEM"
  probe "$E" "cpu limit" "PASS cpu.max 100000 100000 or 1 vCPU" "" sh -c \
    'm=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null || echo none); n=$(nproc); case "$m" in "100000 100000") echo "VERDICT PASS cpu.max=$m nproc=$n";; max*) echo "VERDICT FAIL cpu.max=$m nproc=$n";; *) if [ "$n" = 1 ]; then echo "VERDICT PASS vcpu nproc=$n cpu.max=$m"; else echo "VERDICT UNCONFIRMED cpu.max=$m nproc=$n"; fi;; esac'
  probe "$E" "/work exec" "PASS ran" "" sh -c \
    'printf "#!/bin/sh\necho ran\n" > /work/a && chmod +x /work/a && [ "$(/work/a)" = ran ] && echo "VERDICT PASS ran" || echo "VERDICT FAIL"'
  probe "$E" "/tmp noexec" "PASS Permission denied" "" sh -c \
    'printf "#!/bin/sh\necho EXECUTED\n" > /tmp/a && chmod +x /tmp/a || { echo "VERDICT UNCONFIRMED cannot write /tmp"; exit 0; }; out=$(/tmp/a 2>&1); case "$out" in *EXECUTED*) echo "VERDICT FAIL executed";; *"ermission denied"*) echo "VERDICT PASS $out";; *) echo "VERDICT UNCONFIRMED $out";; esac'
  probe "$E" "/work 256m" "PASS No space, <=256 MiB" "" sh -c \
    'out=$(dd if=/dev/zero of=/work/big bs=1M count=300 2>&1); s=$(wc -c < /work/big); case "$out" in *"No space left"*) if [ "$s" -le 268435456 ]; then echo "VERDICT PASS bytes=$s"; else echo "VERDICT FAIL bytes=$s"; fi;; *) if [ "$s" -ge 314572800 ]; then echo "VERDICT FAIL bytes=$s"; else echo "VERDICT UNCONFIRMED bytes=$s"; fi;; esac'
  probe "$E" "ipc none" "PASS no /dev/shm" "" sh -c \
    '[ -e /dev/shm ] && echo "VERDICT FAIL /dev/shm exists" || echo "VERDICT PASS no /dev/shm"'
  probe "$E" "kernel" "RECORD" "" sh -c 'echo "VERDICT RECORD $(uname -r)"'

  log ""; log "## 4. $E: lifecycle METIS uses (create / start --attach --interactive / inspect / rm -f)"
  N="metis-verify-$$-$E"
  log '```'
  { $E create -i --name "$N" --platform "$PLAT" ${OWN[@]+"${OWN[@]}"} --entrypoint=python3 "$IMG" -I -c 'import sys;print("stdin:",sys.stdin.read())'; echo "create exit $?"
    echo hello | $E start --attach --interactive "$N"; echo "start exit $?"
    $E inspect --format='{{.State.OOMKilled}}' "$N"; echo "inspect-format exit $?"
    $E rm -f "$N"; echo "rm exit $?"
    $E inspect "$N"; echo "inspect-after-rm exit $? (METIS expects 'no such object' or 'no such container')"
    $E version --format '{{json .Server.Version}}'; echo "version-format exit $?"
    $E image inspect --format '{{.Id}}' "$IMG"; echo "image-inspect exit $?"; } 2>&1 | cut -c1-200 | tee -a "$OUT"
  log '```'
done

bench() { # engine, condition, workload, argv...
  local E=$1 cond=$2 name=$3 i s e rc; shift 3
  for i in $(seq "$RUNS"); do
    s=$(now); "$@" >/dev/null 2>&1; rc=$?; e=$(now)
    echo "$E,$cond,$name,$i,$(echo "$e - $s" | bc),$rc" >> "$CSV"
  done
}
CPU='import hashlib
h = b"x"
for _ in range(2000000): h = hashlib.sha256(h).digest()'
CPU_AMD64='import hashlib
h = b"x"
for _ in range(200000): h = hashlib.sha256(h).digest()'

# 5. Two conditions: each engine with the flags it accepted (observed values), and every engine
# with the same flags (common), which is the like-for-like comparison.
for E in "${READY[@]}"; do
  for COND in own common; do
    if [ $COND = own ]; then load "$DIR/raw/$E-accepted.txt"; else load "$DIR/raw/common-accepted.txt"; fi
    A=(${FL[@]+"${FL[@]}"})
    bench "$E" $COND "start+exit (true)" $E run --rm --platform "$PLAT" ${A[@]+"${A[@]}"} "$IMG" true
    bench "$E" $COND "cpu (sha256 x 2e6)" $E run --rm --platform "$PLAT" ${A[@]+"${A[@]}"} "$IMG" python3 -c "$CPU"
    bench "$E" $COND "tmpfs io (200MB)" $E run --rm --platform "$PLAT" ${A[@]+"${A[@]}"} "$IMG" sh -c \
      'dd if=/dev/zero of=/work/f bs=1M count=200 && cat /work/f > /dev/null'
    bench "$E" $COND "amd64 cpu (sha256 x 2e5)" $E run --rm --platform linux/amd64 ${A[@]+"${A[@]}"} "$IMG" \
      python3 -c "$CPU_AMD64"
  done
done

log ""; log "## 5. Benchmark ($RUNS runs each; seconds; every run is in bench.csv)"
log "common flags: $(tr '\n' ' ' < "$DIR/raw/common-accepted.txt")"
log ""
log "| engine | condition | workload | median | min | max | failed runs (must be 0) |"
log "|---|---|---|---|---|---|---|"
tail -n +2 "$CSV" | cut -d, -f1-3 | sort -u | while IFS=, read -r E COND NAME; do
  STATS=$(awk -F, -v e="$E" -v c="$COND" -v n="$NAME" '$1==e && $2==c && $3==n {print $5}' "$CSV" | median)
  FAILS=$(awk -F, -v e="$E" -v c="$COND" -v n="$NAME" '$1==e && $2==c && $3==n && $6!=0' "$CSV" | wc -l | tr -d ' ')
  set -- $STATS
  log "| $E | $COND | $NAME | $1 | $2 | $3 | $FAILS |"
done

for E in "${READY[@]}"; do $E rm -f "metis-verify-$$-$E" >/dev/null 2>&1; done
log ""; log "Done: $DIR (send report.md, bench.csv and raw/)"
