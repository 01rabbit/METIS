#!/usr/bin/env python3
"""Install or repair this METIS checkout so it works wherever it is located.

Safe to re-run at any time. After moving or copying the folder (same Mac or a
new one) run:

    python3 scripts/setup.py --all

which (re)creates the project-local Python environment, re-points the Claude
Code integration at the new location, and (re)builds the dynamic-analysis
sandbox image when the container engine does not have it yet.

Every run also installs a pinned, checksum-verified Ghidra for static reverse
engineering and registers pyghidra-mcp for Claude Code (see scripts/ghidra_setup.py).
Pass --no-ghidra to skip it.

--host-tools (part of --all) installs the tools that must reach network targets
from the host, because the sandbox has no network: nmap, ffuf, sqlmap,
coap-client, mosquitto clients, hashcat and a pinned jwt_tool (see
scripts/host_tools.py). Analysis tools for files live in the sandbox image.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ghidra_setup  # sibling bootstrap module, stdlib only
import host_tools  # sibling bootstrap module, stdlib only

SANDBOX_PATTERN = "/.venv/bin/metis sandbox *"
# Commands Claude Code must run outside its Bash sandbox: the container engine socket for
# `metis sandbox`, and direct UDP for `metis remote udp|coap|snmp` (the sandbox proxy only
# carries TCP). METIS itself enforces the scope of each: declared artifacts, granted endpoints.
EXCLUDED_SUBCOMMANDS = ("sandbox", "remote udp", "remote coap", "remote snmp")


def run_uv_sync(command: list[str], root: Path, environment: dict[str, str]) -> None:
    """Run ``uv sync``; retry once with uv's bundled roots when the system trust store is unusable.

    Some sandboxes make the macOS trust store unreadable (``invalid peer certificate``). The retry
    only switches the certificate source; TLS verification is never disabled, and variables the
    user set themselves are respected.
    """
    user_set = "UV_SYSTEM_CERTS" in os.environ or "UV_NATIVE_TLS" in os.environ
    first = _run_tee(command, root, environment)
    if first[0] == 0:
        return
    if user_set or "invalid peer certificate" not in first[1]:
        raise subprocess.CalledProcessError(first[0], command)
    print("METIS: uv could not use the system certificate store; retrying once with "
          "UV_SYSTEM_CERTS=false UV_NATIVE_TLS=false (TLS verification stays on).", flush=True)
    retry_env = {**environment, "UV_SYSTEM_CERTS": "false", "UV_NATIVE_TLS": "false"}
    second = _run_tee(command, root, retry_env)
    if second[0] == 0:
        return
    print(f"METIS: uv sync failed twice. First attempt (exit {first[0]}) and retry "
          f"(exit {second[0]}) output are shown above.", file=sys.stderr, flush=True)
    raise subprocess.CalledProcessError(second[0], command)


def _run_tee(command: list[str], root: Path, environment: dict[str, str]) -> tuple[int, str]:
    process = subprocess.Popen(command, cwd=root, env=environment, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, errors="replace")
    assert process.stdout is not None
    lines: list[str] = []
    for line in process.stdout:
        print(line, end="", flush=True)
        lines.append(line)
    return process.wait(), "".join(lines)


def shebang_target(script: Path) -> str | None:
    try:
        with script.open("rb") as stream:
            first = stream.readline(4096).decode(errors="replace").strip()
    except OSError:
        return None
    return first[2:].strip().split()[0] if first.startswith("#!") and len(first) > 2 else None


def environment_is_stale(root: Path) -> bool:
    """True when .venv exists but was created at another path (folder moved or copied)."""
    venv_dir = root / ".venv"
    if not venv_dir.exists():
        return False
    target = shebang_target(venv_dir / "bin" / "metis")
    if target is None:
        return True
    interpreter = Path(target)
    return not str(interpreter).startswith(str(venv_dir) + os.sep) or not interpreter.exists()


def bootstrap_uv(root: Path) -> str:
    executable = shutil.which("uv")
    if executable:
        return executable
    bootstrap = root / ".metis-bootstrap"
    python = bootstrap / "bin" / "python"
    stale = bootstrap.exists() and (
        not python.exists()
        or subprocess.run([str(python), "-c", "pass"], capture_output=True, check=False).returncode != 0)
    if stale:
        print("METIS: rebuilding the uv bootstrap environment (folder was moved).", flush=True)
        shutil.rmtree(bootstrap)
    if not python.exists():
        venv.EnvBuilder(with_pip=True).create(bootstrap)
    uv = bootstrap / "bin" / "uv"
    if not uv.exists():
        subprocess.run([str(python), "-m", "pip", "install", "uv==0.13.5"], cwd=root, check=True)
    return str(uv)


def configure_claude_code(root: Path) -> dict:
    """Copy the Claude Code integration and re-point path-dependent local settings."""
    source = root / "integrations" / "claude-code"
    target = root / ".claude"
    target.mkdir(exist_ok=True)
    for name in ("skills", "agents", "commands"):
        shutil.copytree(source / name, target / name, dirs_exist_ok=True)
    # Blue Team skills stay canonical under blue/skills; link them so their relative
    # references to blue/docs, detections and playbooks keep resolving.
    linked = []
    for skill in sorted((root / "blue" / "skills").glob("*/SKILL.md")):
        link = target / "skills" / skill.parent.name
        if link.is_symlink() or not link.exists():
            if link.is_symlink():
                link.unlink()
            link.symlink_to(Path("..") / ".." / "blue" / "skills" / skill.parent.name, target_is_directory=True)
            linked.append(skill.parent.name)
    settings_path = target / "settings.local.json"
    settings = json.loads(settings_path.read_text()) if settings_path.exists() else {}
    sandbox = settings.setdefault("sandbox", {})
    excluded = sandbox.setdefault("excludedCommands", [])
    binary = str(root / ".venv" / "bin" / "metis")
    suffixes = [f"/.venv/bin/metis {name} *" for name in EXCLUDED_SUBCOMMANDS]
    current = [f"{binary} {name} *" for name in EXCLUDED_SUBCOMMANDS]
    stale = [item for item in excluded if item.startswith("/") and item not in current
             and any(item.endswith(suffix) for suffix in suffixes)]
    excluded[:] = [item for item in excluded if item not in stale]
    for name, absolute in zip(EXCLUDED_SUBCOMMANDS, current):
        for pattern in (f".venv/bin/metis {name} *", f"./.venv/bin/metis {name} *", absolute):
            if pattern not in excluded:
                excluded.append(pattern)
    settings_path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
    domains = sandbox.get("network", {}).get("allowedDomains", [])
    return {"copied": ["skills", "agents", "commands"], "linked_blue_skills": linked, "removed_stale_paths": stale,
            "sandbox_excluded_commands": excluded, "allowed_domains_kept": domains}


def ensure_sandbox(root: Path, rebuild: bool, ca_cert: Path | None = None) -> None:
    metis = str(root / ".venv" / "bin" / "metis")
    status = json.loads(subprocess.run([metis, "sandbox", "status"], cwd=root, capture_output=True,
                                       text=True, check=True).stdout)
    if not status["engine_available"]:
        print("METIS: container engine not reachable (" + str(status.get("engine_error")) + "); start "
              "OrbStack/Docker and re-run with --sandbox. Skipping the sandbox image.", flush=True)
        return
    if status["configured"] and status.get("image_present") and not rebuild:
        print("METIS: sandbox image already present for this engine.", flush=True)
        return
    print("METIS: building the sandbox image for this machine (this can take a while)...", flush=True)
    command = [metis, "sandbox", "build"]
    if ca_cert is not None:
        command.extend(["--ca-cert", str(ca_cert)])
    subprocess.run(command, cwd=root, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dev", action="store_true", help="include the test/type/lint tools")
    parser.add_argument("--browser", action="store_true",
                        help="include Playwright for `metis web open --render` and install Chromium")
    parser.add_argument("--claude-code", action="store_true",
                        help="copy integrations/claude-code into .claude and re-point local settings to this path")
    parser.add_argument("--sandbox", action="store_true",
                        help="build the sandbox image if this machine's container engine lacks it")
    parser.add_argument("--rebuild-sandbox", action="store_true", help="always rebuild the sandbox image")
    parser.add_argument("--host-tools", action="store_true",
                        help="install nmap, ffuf, sqlmap, coap-client, mosquitto, hashcat and jwt_tool "
                             "on the host (Homebrew on macOS; prints the apt command on Linux)")
    parser.add_argument("--all", action="store_true", help="--dev --claude-code --sandbox --host-tools")
    parser.add_argument("--ca-cert", type=Path,
                        help="PEM CA of a TLS-intercepting proxy, trusted by pip only while building the sandbox")
    parser.add_argument("--no-ghidra", action="store_true",
                        help="skip installing Ghidra and registering pyghidra-mcp (installed by default)")
    parser.add_argument("--ghidra-dir", type=Path,
                        help="directory that holds (or will hold) the Ghidra install "
                             "(default: $METIS_GHIDRA_DIR or ~/.local/share/metis/ghidra)")
    args = parser.parse_args()
    if args.all:
        args.dev = args.claude_code = args.sandbox = args.host_tools = True
    if os.name != "posix":
        raise SystemExit("Use Linux/macOS, or run this repository inside WSL on Windows.")
    if sys.version_info < (3, 8):  # noqa: UP036 -- this bootstrap precedes the project Python install.
        raise SystemExit("Python 3.8+ is required to bootstrap uv; uv will provide Python 3.12.")
    root = ROOT
    if environment_is_stale(root):
        print("METIS: .venv was created at another location; recreating it here.", flush=True)
        shutil.rmtree(root / ".venv")
    executable = bootstrap_uv(root)
    environment = os.environ.copy()
    environment.setdefault("UV_CACHE_DIR", str(root / ".metis-cache/uv"))
    environment.setdefault("UV_SYSTEM_CERTS", "true")
    command = [executable, "sync", "--locked", "--python", "3.12"]
    if args.dev:
        command.extend(["--extra", "dev"])
    if args.browser:
        command.extend(["--extra", "browser"])
    # Keep jwt_tool's dependencies once it is installed, even on runs without --host-tools,
    # because `uv sync` removes extras that are not requested.
    if args.host_tools or (root / ".venv" / "bin" / "jwt_tool").exists():
        command.extend(["--extra", "web"])
    run_uv_sync(command, root, environment)
    if args.browser:
        subprocess.run([str(root / ".venv/bin/playwright"), "install", "chromium"], cwd=root, check=True)
    state = root / ".metis-state"
    state.mkdir(exist_ok=True, mode=0o700)
    # Opening the state migrates older absolute artifact paths to relocatable ones.
    subprocess.run([str(root / ".venv/bin/python"), "-c",
                    ("from pathlib import Path; from metis.core.codex_session import CodexSession; "
                    "CodexSession(Path('.metis-state/metis.sqlite'))")], cwd=root, check=True)
    if args.claude_code:
        print("METIS: Claude Code integration: " + json.dumps(configure_claude_code(root), ensure_ascii=False),
              flush=True)
    if args.sandbox or args.rebuild_sandbox:
        ensure_sandbox(root, args.rebuild_sandbox, args.ca_cert)
    if args.host_tools:
        print("METIS: host tools: " + json.dumps(host_tools.ensure_host_tools(root), ensure_ascii=False),
              flush=True)
    if not args.no_ghidra:
        home = args.ghidra_dir.expanduser() if args.ghidra_dir else None
        print("METIS: Ghidra: " + json.dumps(ghidra_setup.ensure_ghidra(root, executable, home),
                                             ensure_ascii=False), flush=True)
    subprocess.run([str(root / ".venv/bin/python"), "-m", "metis.cli", "doctor"], cwd=root, check=True)
    print("METIS is ready in this checkout. Start with ./start (or ./start --agent claude).")


if __name__ == "__main__":
    main()
