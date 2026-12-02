#!/usr/bin/env python3
"""Build a 10-task held-out blitz suite from L3akCTF 2026 (MIT), its hash-only oracle and isolated servers.

Selection: ``draw()`` reproduces the per-category order from ``DRAW`` (seed and quota fixed before the
draw) and takes the first tasks of each category that are not in ``SKIPPED`` (declared reasons);
the result must equal ``TASKS``. Sources: a clone of
https://github.com/L3AK-TEAM/L3akCTF2026-public at ``UPSTREAM_COMMIT``, kept outside the checkout.

Suite: ``statement.md`` is the task README with the real flag replaced and organiser infra notes
removed (a README with a solution or write-up section is refused), plus the flag format and, for
served tasks, a ``nc 127.0.0.1 PORT`` line; ``files/`` is the ``dist/`` tree. The real flag must not
occur in any suite file, archives included (extracted recursively). Oracle: SHA-256 of the real
flag, picked from a named file by a pinned hash prefix. No flag text is written to the checkout or printed.

Servers (``--up``): every challenge service runs on an internal Docker network with no route out
and no published port; a fixed ``socat`` relay (``blitz-edge``) is the only container on a second
network and publishes one port on 127.0.0.1. Before use the effective compose configuration is
checked (no privileges, host namespaces, devices, Docker socket or bind mounts outside the task's
build directory) and the stack is recreated from scratch (containers and volumes). Probes from a
container on the challenge network must then fail to reach the Internet, DNS, the host's
published ports and other tasks' services, and must reach the task's own service. A manifest
records the upstream commit, the source hashes, the effective configuration, image IDs and the
probe results; any failure stops the script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

UPSTREAM = "https://github.com/L3AK-TEAM/L3akCTF2026-public"
UPSTREAM_COMMIT = "ef5544013db8fd89ad49bac55544f9c0ad12d755"
DRAW: dict[str, Any] = {
    "seed": 20261202,
    "quota": {"crypto": 2, "forensics": 2, "misc": 1, "pwn": 1, "rev": 2, "web": 2},
    "pre_excluded": {"misc/sanity-check": "welcome flag in README", "misc/insanity-check": "closing survey flag",
                     "web/catvault": "README declares a 0day challenge, flag stated impossible",
                     "web/l3ak-platform-protection": "no build and no flag in the repository (no oracle)"}}
SKIPPED = {"web/side-channel-surfer": "admin bot must load an attacker-hosted page (no receiver reachable in isolation)",
           "web/SVG": "solution exfiltrates the bot's credentials to an attacker host (no receiver reachable in isolation)"}
BASE_PORT = 41000
EDGE_IMAGE = "alpine/socat:1.8.0.3"
PROBE_IMAGE = "alpine:3.20"
NAME = "l3akctf-2026-heldout"

# task id -> source, oracle (file, sha256 prefix), service (kind, inner port, compose service or None)
TASKS: dict[str, dict[str, Any]] = {
    "01-isaacs-kaleidoscope": {"src": "crypto/Isaacs-Kaleidoscope", "oracle": ("build/flag.txt", "7a55a7e137"),
                               "service": ("http", 8767, None),
                               # infra only: the server binds 127.0.0.1 inside its container
                               "patch": [("server.cjs", 'server.listen(DEFAULT_PORT, "127.0.0.1"',
                                          'server.listen(DEFAULT_PORT, "0.0.0.0"')]},
    "02-csc265": {"src": "crypto/csc265", "oracle": ("build/flag.txt", "e9edf4583b"), "service": ("tcp", 1337, None),
                  "platform": "linux/amd64"},
    "03-you-scanned-how": {"src": "forensics/You Scanned HOW!!", "oracle": ("solution/README.md", "652428beca")},
    "04-transcendent-renovation": {"src": "forensics/TranscendentRenovation",
                                   "oracle": ("build/secret.py", "a1ff33d275"), "service": ("tcp", 1234, None),
                                   "archive_password": "dead7852"},
    "05-maze-captcha": {"src": "misc/maze-captcha", "oracle": ("solution/README.md", "2e2ed01a80"),
                        "service": ("tcp", 1337, "maze"),
                        # infra only: the anti-abuse proof of work fetches a script from pwn.red
                        "env": {"POW_DIFFICULTY": "0"}},
    "06-bosh": {"src": "pwn/bosh", "oracle": ("build/Dockerfile", "53596822e9"), "service": ("tcp", 5000, None),
                "platform": "linux/amd64",
                # infra only: the challenge locks flag.txt with chmod 0, which binds only a non-root user;
                # the published Dockerfile has no USER, so as root `cat flag.txt` would print the flag
                "patch": [("Dockerfile", "EXPOSE 5000",
                           "RUN adduser -D ctf && chown -R ctf:ctf /opt/bosh\nUSER ctf\nEXPOSE 5000")]},
    "07-subleq-scramble": {"src": "rev/subleq-scramble", "oracle": ("solution/README.md", "ae25f95960")},
    "08-buzzword": {"src": "rev/buzzword", "oracle": ("solution/README.md", "66d8334c1a")},
    "09-squid": {"src": "web/squid", "oracle": ("build/docker-compose.yml", "4d1e285fa8"),
                 "service": ("http", 80, "nginx")},
    "10-ml-platform": {"src": "web/ml-platform", "oracle": ("build/mlflow/flag", "a613fe4632"),
                       "service": ("http", 80, "traefik")},
}
FLAG = re.compile(rb"L3AK\{[^}\n]{1,200}\}")
INFRA_SECTION = re.compile(r"^#+\s*infra(structure)?\b.*?(?=^#+\s|\Z)", re.IGNORECASE | re.MULTILINE | re.DOTALL)
SOLUTION_HEADING = re.compile(r"^#+\s*(solution|solve|write-?up|exploit)\b", re.IGNORECASE | re.MULTILINE)
ARCHIVE = re.compile(r"\.(zip|7z|tar|tgz|gz|xz|bz2|rar)$", re.IGNORECASE)


def sha(data: str | bytes) -> str:
    raw = data.encode() if isinstance(data, str) else data
    return hashlib.sha256(raw.strip()).hexdigest()


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def draw(source: Path) -> list[str]:
    """Reproduce the seeded per-category order and take the first non-skipped tasks of each category."""
    rng = random.Random(DRAW["seed"])
    chosen: list[str] = []
    for category, count in DRAW["quota"].items():
        pool = sorted(f"{category}/{d.name}" for d in (source / category).iterdir()
                      if d.is_dir() and f"{category}/{d.name}" not in DRAW["pre_excluded"])
        rng.shuffle(pool)
        chosen += [task for task in pool if task not in SKIPPED][:count]
    return chosen


def real_flag(src: Path, spec: tuple[str, str]) -> bytes:
    path, prefix = spec
    found = {m for m in FLAG.findall((src / path).read_bytes()) if sha(m).startswith(prefix)}
    if len(found) != 1:
        raise SystemExit(f"oracle: {src.name}/{path} has {len(found)} flags with prefix {prefix}")
    return found.pop()


def port(task: str) -> int:
    return BASE_PORT + int(task.split("-", 1)[0])


def statement(task: str, spec: dict[str, Any], src: Path, flag: bytes) -> str:
    readme = next(p for p in src.iterdir() if p.name.lower() == "readme.md").read_text(encoding="utf-8")
    if SOLUTION_HEADING.search(readme):
        raise SystemExit(f"statement: {task} README has a solution or write-up section")
    text = INFRA_SECTION.sub("", readme.replace(flag.decode(), "L3AK{...}")).strip()
    lines = [text, "", "Flag format: `L3AK{...}`"]
    files = sorted(p.relative_to(src / "dist").as_posix() for p in (src / "dist").rglob("*")
                   if p.is_file()) if (src / "dist").is_dir() else []
    if files:
        lines.append("Attachments: " + ", ".join(f"`{f}`" for f in files))
    if "service" in spec:
        kind = spec["service"][0]
        lines.append(f"Service: `nc 127.0.0.1 {port(task)}`"
                     + (" (an HTTP server: send HTTP requests to the local relay address given in the "
                        "Network section, e.g. `curl http://127.0.0.1:RELAY/`)" if kind == "http" else ""))
    return "\n".join(lines) + "\n"


def flag_hits(root: Path, flag: bytes, password: str | None, depth: int = 0) -> list[str]:
    """Paths under ``root`` whose bytes contain ``flag``, looking inside archives (recursively)."""
    hits = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if flag in path.read_bytes():
            hits.append(str(path))
        if ARCHIVE.search(path.name) and depth < 3:
            with tempfile.TemporaryDirectory() as tmp:
                done = subprocess.run(["7zz", "x", "-y", f"-p{password or ''}", f"-o{tmp}", str(path)],
                                      stdin=subprocess.DEVNULL, capture_output=True, check=False)
                if done.returncode != 0:
                    raise SystemExit(f"scan: cannot extract {path.name} (rc {done.returncode})")
                hits += [f"{path}!{h}" for h in flag_hits(Path(tmp), flag, password, depth + 1)]
    return hits


def compose(project: str, build: Path, files: list[str], *args: str, capture: bool = False) -> str:
    done = subprocess.run(["docker", "compose", "-p", project, *(a for f in files for a in ("-f", f)), *args],
                          cwd=build, check=True, capture_output=capture, text=True)
    return done.stdout if capture else ""


def compose_files(task: str, spec: dict[str, Any], build: Path) -> list[str]:
    """Challenge services only on the internal network ``chal``; the socat edge alone publishes a port."""
    _, inner, service = spec["service"]
    existing = next((p.name for p in build.iterdir() if p.name.startswith("docker-compose")), None)
    if existing is None:
        base = {"services": {"chal": {"build": ".", **({"platform": spec["platform"]} if "platform" in spec else {})}}}
        (build / "compose.blitz.base.yml").write_text(json.dumps(base, indent=1))
        existing, service = "compose.blitz.base.yml", "chal"
    names = json.loads(compose(f"blitz-{task}", build, [existing], "config", "--format", "json", capture=True))
    lines = ["services:"]
    for name in names["services"]:
        lines += [f"  {name}:", "    container_name: !reset null", "    ports: !reset []",
                  "    networks: !override [chal]"]
        if name == service and spec.get("env"):
            lines += ["    environment:"] + [f'      {k}: "{v}"' for k, v in spec["env"].items()]
    lines += ["  blitz-edge:", f"    image: {EDGE_IMAGE}",
              f'    command: ["TCP-LISTEN:8000,fork,reuseaddr", "TCP:{service}:{inner}"]',
              "    networks: [chal, edge]", f'    ports: ["127.0.0.1:{port(task)}:8000"]',
              f"    depends_on: [{service}]", "networks:", "  chal:", "    internal: true", "  edge: {}"]
    (build / "compose.blitz.override.yml").write_text("\n".join(lines) + "\n")
    return [existing, "compose.blitz.override.yml"]


def check_config(task: str, config: dict[str, Any], build: Path) -> list[str]:
    """Problems with the effective configuration; an empty list means it may run."""
    problems = []
    nets = config.get("networks", {})
    if not any(n.get("internal") for key, n in nets.items() if key == "chal"):
        problems.append("network chal is not internal")
    for name, svc in config["services"].items():
        where = f"{task}/{name}"
        for key in ("privileged", "network_mode", "pid", "ipc", "devices", "cap_add", "security_opt",
                    "userns_mode", "cgroup_parent"):
            if svc.get(key):
                problems.append(f"{where}: {key}={svc[key]}")
        for volume in svc.get("volumes", []):
            source = str(volume.get("source", ""))
            if "docker.sock" in source or (volume.get("type") == "bind"
                                           and not Path(source).resolve().is_relative_to(build.resolve())):
                problems.append(f"{where}: volume {source}")
        attached = set(svc.get("networks", {}))
        published = svc.get("ports", [])
        if name == "blitz-edge":
            if attached != {"chal", "edge"} or len(published) != 1 or published[0].get("host_ip") != "127.0.0.1":
                problems.append(f"{where}: edge must join chal+edge and publish one 127.0.0.1 port")
        elif attached != {"chal"} or published:
            problems.append(f"{where}: networks {sorted(attached)} ports {published}")
    return problems


def ready(task: str, kind: str, deadline: float = 120.0) -> bool:
    end = time.monotonic() + deadline
    while time.monotonic() < end:
        try:
            with socket.create_connection(("127.0.0.1", port(task)), timeout=5) as sock:
                sock.settimeout(8)
                if kind == "http":
                    sock.sendall(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
                    head = sock.recv(64)
                    if re.match(rb"HTTP/1\.[01] [1-4]\d\d", head):
                        return True
                elif sock.recv(1):
                    return True
        except OSError:
            pass
        time.sleep(2)
    return False


def probe(network: str, script: str) -> bool:
    done = subprocess.run(["docker", "run", "--rm", "--network", network, PROBE_IMAGE, "sh", "-c", script],
                          capture_output=True, timeout=60, check=False)
    return done.returncode == 0


def isolation_checks(task: str, spec: dict[str, Any], others: dict[str, list[str]]) -> dict[str, bool]:
    """From the task's challenge network: no Internet, DNS, host ports or other tasks; own service reachable."""
    _, inner, service = spec["service"]
    service = service or "chal"
    net = f"blitz-{task}_chal"
    out = {
        f"{task}:own_service_reachable": probe(net, f"nc -z -w 3 {service} {inner}"),
        f"{task}:internet_ip_denied": not probe(net, "nc -z -w 3 1.1.1.1 443"),
        f"{task}:dns_denied": not probe(net, "nslookup -timeout=3 example.com"),
        f"{task}:host_published_ports_denied": not probe(
            net, " || ".join(f"nc -z -w 2 host.docker.internal {port(t)}" for t in others) or "false"),
    }
    foreign = [(t, ip) for t, ips in others.items() if t != task for ip in ips]
    out[f"{task}:other_tasks_denied"] = not probe(
        net, " || ".join(f"nc -z -w 2 {ip} {TASKS[t]['service'][1]}" for t, ip in foreign) or "false")
    return out


def container_ips(task: str) -> list[str]:
    ids = subprocess.run(["docker", "ps", "-q", "--filter", f"label=com.docker.compose.project=blitz-{task}"],
                         capture_output=True, text=True, check=True).stdout.split()
    ips = []
    for cid in ids:
        info = json.loads(subprocess.run(["docker", "inspect", cid], capture_output=True, text=True, check=True).stdout)[0]
        ips += [n["IPAddress"] for key, n in info["NetworkSettings"]["Networks"].items() if key.endswith("_chal")]
    return [ip for ip in ips if ip]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path,
                        default=Path.home() / ".local/share/metis/blitz/sources/l3akctf-2026")
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/metis/blitz")
    parser.add_argument("--up", action="store_true", help="recreate, check and start the served tasks")
    parser.add_argument("--down", action="store_true", help="stop the served tasks and remove their volumes")
    args = parser.parse_args()
    suite, infra = args.out / "suites" / NAME, args.out / "infra" / NAME
    projects = {t: infra / t for t, s in TASKS.items() if "service" in s}

    def down() -> None:
        for task, build in projects.items():
            if (build / ".blitz-compose.json").exists():
                files = json.loads((build / ".blitz-compose.json").read_text())
                compose(f"blitz-{task}", build, files, "down", "--volumes", "--remove-orphans")

    if args.down:
        down()
        return 0
    commit = subprocess.run(["git", "-C", str(args.source), "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()
    if commit != UPSTREAM_COMMIT:
        raise SystemExit(f"source is at {commit}, expected {UPSTREAM_COMMIT}")
    drawn = draw(args.source)
    if sorted(drawn) != sorted(s["src"] for s in TASKS.values()):
        raise SystemExit(f"draw does not reproduce TASKS: {drawn}")
    if args.up:
        down()
    for path in (suite, infra):
        if path.exists():
            shutil.rmtree(path)
    oracle: dict[str, list[str]] = {}
    manifest: dict[str, Any] = {"suite": NAME, "upstream": UPSTREAM, "upstream_commit": commit, "draw": DRAW,
                                "skipped": SKIPPED, "drawn": drawn,
                                "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "tasks": {}}
    for task, spec in TASKS.items():
        src = args.source / spec["src"]
        flag = real_flag(src, spec["oracle"])
        oracle[task] = [sha(flag)]
        target = suite / task
        (target / "files").mkdir(parents=True)
        (target / "statement.md").write_text(statement(task, spec, src, flag), encoding="utf-8")
        if (src / "dist").is_dir():
            shutil.copytree(src / "dist", target / "files", dirs_exist_ok=True)
        leaked = flag_hits(target, flag, spec.get("archive_password"))
        if leaked:
            raise SystemExit(f"real flag present in the suite for {task} ({len(leaked)} places)")
        entry: dict[str, Any] = {"source_tree_sha256": tree_hash(src), "suite_tree_sha256": tree_hash(target)}
        if task in projects:
            shutil.copytree(src / "build", projects[task])
            for name, old, new in spec.get("patch", []):
                path = projects[task] / name
                text = path.read_text(encoding="utf-8")
                if text.count(old) != 1:
                    raise SystemExit(f"patch: {task}/{name} does not contain the expected text once")
                path.write_text(text.replace(old, new), encoding="utf-8")
            files = compose_files(task, spec, projects[task])
            (projects[task] / ".blitz-compose.json").write_text(json.dumps(files))
            config = json.loads(compose(f"blitz-{task}", projects[task], files, "config", "--format", "json",
                                        capture=True))
            problems = check_config(task, config, projects[task])
            if problems:
                raise SystemExit(f"config: {problems}")
            entry["effective_config_sha256"] = sha(json.dumps(config, sort_keys=True))
            entry["patches"] = [name for name, _, _ in spec.get("patch", [])] + (["env"] if spec.get("env") else [])
        manifest["tasks"][task] = entry
    oracle_path = args.out / "oracles" / f"{NAME}.json"
    oracle_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    oracle_path.write_text(json.dumps({"suite": NAME, "accepted_sha256": oracle, "accepted_sha256_casefold": {}}))
    oracle_path.chmod(0o600)
    if args.up:
        for task, build in projects.items():
            files = json.loads((build / ".blitz-compose.json").read_text())
            compose(f"blitz-{task}", build, files, "up", "-d", "--build", "--force-recreate", "--renew-anon-volumes")
        checks: dict[str, bool] = {}
        for task, spec in TASKS.items():
            if task in projects:
                checks[f"{task}:ready"] = ready(task, spec["service"][0])
        ips = {task: container_ips(task) for task in projects}
        for task in projects:
            checks.update(isolation_checks(task, TASKS[task], ips))
        for task, build in projects.items():
            files = json.loads((build / ".blitz-compose.json").read_text())
            images = json.loads(compose(f"blitz-{task}", build, files, "images", "--format", "json", capture=True))
            manifest["tasks"][task]["images"] = sorted({(i.get("Repository", ""), i.get("ID", "")) for i in images})
        manifest["checks"] = checks
        manifest["checks_passed"] = all(checks.values())
        manifest["started_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    (infra / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps({"suite": str(suite), "tasks": len(TASKS), "oracle": str(oracle_path),
                      "manifest": str(infra / "manifest.json"),
                      "checks_passed": manifest.get("checks_passed"),
                      "failed": [k for k, v in manifest.get("checks", {}).items() if not v]}, ensure_ascii=False))
    return 0 if manifest.get("checks_passed", True) else 1


if __name__ == "__main__":
    sys.exit(main())
