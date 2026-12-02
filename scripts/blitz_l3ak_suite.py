#!/usr/bin/env python3
"""Build a 10-task held-out blitz suite from L3akCTF 2026 (MIT), its hash-only oracle and local servers.

The tasks were drawn per category with a fixed seed (see ``DRAW``); a drawn task was skipped only for
the declared reasons in ``SKIPPED``. Sources come from a clone of
https://github.com/L3AK-TEAM/L3akCTF2026-public kept outside the checkout (``--source``).

Suite: ``statement.md`` (the README with the real flag, organiser infra notes and solution text
removed, plus the flag format and a ``nc 127.0.0.1 PORT`` line for served tasks) and ``files/``
(the ``dist/`` tree). Oracle: SHA-256 of the real flag, picked from a named file by a pinned hash
prefix. Infra: one compose project per served task, published on 127.0.0.1 only; blitz reaches it
through its per-task relay, so a solver can reach only its own task's server. No flag text is
written to the checkout or printed.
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

DRAW = {"seed": 20261202, "quota": {"crypto": 2, "forensics": 2, "misc": 1, "pwn": 1, "rev": 2, "web": 2},
        "pre_excluded": {"misc/sanity-check": "welcome flag in README", "misc/insanity-check": "closing survey flag",
                         "web/catvault": "README declares a 0day challenge, flag stated impossible",
                         "web/l3ak-platform-protection": "no build and no flag in the repository (no oracle)"}}
SKIPPED = {"web/side-channel-surfer": "admin bot must load an attacker-hosted page (no receiver reachable in isolation)",
           "web/SVG": "solution exfiltrates the bot's credentials to an attacker host (no receiver reachable in isolation)"}
BASE_PORT = 41000

# task id -> source, oracle (file, sha256 prefix), service (kind, inner port, compose service or None), platform
TASKS: dict[str, dict] = {
    "01-isaacs-kaleidoscope": {"src": "crypto/Isaacs-Kaleidoscope", "oracle": ("build/flag.txt", "7a55a7e137"),
                               "service": ("http", 8767, None),
                               # infra only: the server binds 127.0.0.1 inside its container
                               "patch": [("server.cjs", 'server.listen(DEFAULT_PORT, "127.0.0.1"',
                                          'server.listen(DEFAULT_PORT, "0.0.0.0"')]},
    "02-csc265": {"src": "crypto/csc265", "oracle": ("build/flag.txt", "e9edf4583b"), "service": ("tcp", 1337, None),
                  "platform": "linux/amd64"},
    "03-you-scanned-how": {"src": "forensics/You Scanned HOW!!", "oracle": ("solution/README.md", "652428beca")},
    "04-transcendent-renovation": {"src": "forensics/TranscendentRenovation",
                                   "oracle": ("build/secret.py", "a1ff33d275"), "service": ("tcp", 1234, None)},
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
FLAG = re.compile(r"L3AK\{[^}\n]{1,200}\}")
INFRA_SECTION = re.compile(r"^#+\s*infra(structure)?\b.*?(?=^#+\s|\Z)", re.IGNORECASE | re.MULTILINE | re.DOTALL)


def sha(text: str) -> str:
    return hashlib.sha256(text.strip().encode()).hexdigest()


def real_flag(src: Path, spec: tuple[str, str]) -> str:
    path, prefix = spec
    found = {m for m in FLAG.findall((src / path).read_text(encoding="utf-8", errors="replace"))
             if sha(m).startswith(prefix)}
    if len(found) != 1:
        raise SystemExit(f"oracle: {src.name}/{path} has {len(found)} flags with prefix {prefix}")
    return found.pop()


def port(task: str) -> int:
    return BASE_PORT + int(task.split("-", 1)[0])


def statement(task: str, spec: dict, src: Path, flag: str) -> str:
    readme = next(p for p in src.iterdir() if p.name.lower() == "readme.md").read_text(encoding="utf-8")
    text = INFRA_SECTION.sub("", readme.replace(flag, "L3AK{...}")).strip()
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


def compose_files(task: str, spec: dict, build: Path) -> list[str]:
    _, inner, service = spec["service"]
    bind = [f"127.0.0.1:{port(task)}:{inner}"]
    platform = {"platform": spec["platform"]} if "platform" in spec else {}
    existing = next((p for p in build.iterdir() if p.name.startswith("docker-compose")), None)
    if existing is None:
        doc = {"services": {"chal": {"build": ".", "ports": bind, "restart": "unless-stopped", **platform}}}
        (build / "compose.blitz.yml").write_text(json.dumps(doc, indent=1))
        return ["compose.blitz.yml"]
    env = "".join(f"      {k}: \"{v}\"\n" for k, v in spec.get("env", {}).items())
    override = (f"services:\n  {service}:\n    container_name: !reset null\n    ports: !override\n"
                f"      - \"{bind[0]}\"\n" + (f"    environment:\n{env}" if env else ""))
    (build / "compose.blitz.override.yml").write_text(override)
    return [existing.name, "compose.blitz.override.yml"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path,
                        default=Path.home() / ".local/share/metis/blitz/sources/l3akctf-2026")
    parser.add_argument("--out", type=Path, default=Path.home() / ".local/share/metis/blitz")
    parser.add_argument("--up", action="store_true", help="build and start the served tasks")
    parser.add_argument("--down", action="store_true", help="stop the served tasks")
    args = parser.parse_args()
    name = "l3akctf-2026-heldout"
    suite, infra = args.out / "suites" / name, args.out / "infra" / name
    projects = {t: infra / t for t, s in TASKS.items() if "service" in s}
    if args.down:
        for task, build in projects.items():
            files = json.loads((build / ".blitz-compose.json").read_text())
            subprocess.run(["docker", "compose", "-p", f"blitz-{task}", *(a for f in files for a in ("-f", f)),
                            "down", "--volumes", "--remove-orphans"], cwd=build, check=False)
        return 0
    for path in (suite, infra):
        if path.exists():
            shutil.rmtree(path)
    oracle: dict[str, list[str]] = {}
    for task, spec in TASKS.items():
        src = args.source / spec["src"]
        flag = real_flag(src, spec["oracle"])
        oracle[task] = [sha(flag)]
        target = suite / task
        (target / "files").mkdir(parents=True)
        (target / "statement.md").write_text(statement(task, spec, src, flag), encoding="utf-8")
        if (src / "dist").is_dir():
            shutil.copytree(src / "dist", target / "files", dirs_exist_ok=True)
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
    leaked = [t for t in TASKS if any(sha(m) in oracle[t] for p in (suite / t).rglob("*") if p.is_file()
                                      for m in FLAG.findall(p.read_bytes().decode("latin-1")))]
    if leaked:
        raise SystemExit(f"real flag present in suite files: {leaked}")
    oracle_path = args.out / "oracles" / f"{name}.json"
    oracle_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    oracle_path.write_text(json.dumps({"suite": name, "accepted_sha256": oracle, "accepted_sha256_casefold": {}}))
    oracle_path.chmod(0o600)
    if args.up:
        for task, build in projects.items():
            files = json.loads((build / ".blitz-compose.json").read_text())
            subprocess.run(["docker", "compose", "-p", f"blitz-{task}", *(a for f in files for a in ("-f", f)),
                            "up", "-d", "--build"], cwd=build, check=True)
    print(json.dumps({"suite": str(suite), "tasks": len(TASKS), "oracle": str(oracle_path),
                      "served": {t: port(t) for t in projects}, "draw": DRAW, "skipped": SKIPPED}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
