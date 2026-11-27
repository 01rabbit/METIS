"""Install the host-side tools METIS uses against network targets (``scripts/setup.py --host-tools``).

The sandbox image runs with no network, so tools that must reach a challenge service (often
behind the contest VPN) run on the host instead: nmap, ffuf, sqlmap, coap-client (libcoap),
mosquitto_sub/pub, tcpdump/tshark and jwt_tool. hashcat lives only here: on macOS it uses the
GPU through Metal, and its OpenCL kernel build does not fit the sandbox's 512 MB.

On macOS the GUI tools a person uses next to the agents are installed as Homebrew casks:
Tunnelblick (OpenVPN client that can run the 2.6 series contests require), Wireshark, Burp Suite,
Audacity, Sonic Visualiser and SageMath. CyberChef is unpacked as an offline web page.

Standard library only, because it runs before the project environment exists.

Trust decisions:
- macOS: Homebrew installs the formulae and casks and verifies their downloads. Nothing runs
  with sudo. Each item is installed on its own, so one failure does not block the rest.
- CyberChef is downloaded over HTTPS, checked against a pinned SHA-256 and extracted with the
  same path checks as Ghidra.
- Linux: nothing is installed system-wide. The matching ``apt`` command is printed for the user.
- jwt_tool is cloned at a pinned commit; the clone is checked against that commit ID. Its Python
  dependencies come from the hash-locked ``web`` extra (uv.lock), installed by setup.py.
- Challenge programs are still never executed on the host; these tools only talk to granted
  network endpoints.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ghidra_setup  # sibling bootstrap module: verified download and safe extraction

BREW_FORMULAE = ("nmap", "ffuf", "sqlmap", "libcoap", "mosquitto", "hashcat", "wireshark", "tcpdump")
BREW_CASKS = ("tunnelblick", "wireshark-app", "burp-suite", "audacity", "sonic-visualiser", "sage")
APT_PACKAGES = ("nmap", "ffuf", "sqlmap", "libcoap3-bin", "mosquitto-clients", "hashcat", "tshark",
                "tcpdump", "openvpn", "wireshark", "audacity", "sonic-visualiser")
# Commands the formulae/packages above provide, reported by `metis doctor`.
HOST_COMMANDS = ("nmap", "ffuf", "sqlmap", "coap-client", "mosquitto_sub", "mosquitto_pub", "hashcat",
                 "tshark", "tcpdump")
CYBERCHEF_VERSION = "v11.5.0"  # 2026-09-18
CYBERCHEF_ZIP = "CyberChef_8cd426dd4f40f1423912d5fad91b578a86a65112.zip"
CYBERCHEF_URL = f"https://github.com/gchq/CyberChef/releases/download/{CYBERCHEF_VERSION}/{CYBERCHEF_ZIP}"
CYBERCHEF_SHA256 = "f6478925d3eaa16ec08626a85f5b85eed10d531a5e18700615fed7ecb024cccf"
CYBERCHEF_MAX_BYTES = 200 * 1024 * 1024
JWT_TOOL_REPO = "https://github.com/ticarpi/jwt_tool.git"
JWT_TOOL_COMMIT = "3bc7407cf2222d6a821dcc19c776e5a1b1cb9a9b"  # v2.3.0 (2025-05-01)
COMMAND_TIMEOUT_SECONDS = 1800


def default_home() -> Path:
    configured = os.environ.get("METIS_TOOLS_DIR")
    return Path(configured).expanduser() if configured else Path.home() / ".local" / "share" / "metis"


def install_packages(run=subprocess.run, which=shutil.which) -> dict:
    """Install the host packages with Homebrew, or say which apt packages to install."""
    brew = which("brew")
    if brew:
        installed: list[str] = []
        failed: list[str] = []
        for kind, names in (("--formula", BREW_FORMULAE), ("--cask", BREW_CASKS)):
            for name in names:
                if run([brew, "list", kind, name], capture_output=True, text=True, timeout=120,
                       check=False).returncode == 0:
                    continue
                print(f"METIS: installing {name} with Homebrew", flush=True)
                done = run([brew, "install", kind, name], check=False, timeout=COMMAND_TIMEOUT_SECONDS)
                (installed if done.returncode == 0 else failed).append(name)
        result: dict = {"manager": "brew", "installed": installed}
        if failed:
            result["failed"] = failed
        return result
    if which("apt-get"):
        command = "sudo apt-get install -y " + " ".join(APT_PACKAGES)
        print("METIS: install the host tools with: " + command, flush=True)
        return {"manager": "apt", "action_required": command}
    return {"manager": None, "action_required": "install " + ", ".join(HOST_COMMANDS) + " manually"}


def install_jwt_tool(root: Path, home: Path, run=subprocess.run) -> dict:
    """Clone jwt_tool at the pinned commit and put a `jwt_tool` wrapper into .venv/bin."""
    target = home / "jwt_tool"
    if not (target / ".git").is_dir():
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--quiet", JWT_TOOL_REPO, str(target)], check=True, timeout=600)
    head = run(["git", "-C", str(target), "rev-parse", "HEAD"], capture_output=True, text=True,
               check=True, timeout=60).stdout.strip()
    if head != JWT_TOOL_COMMIT:
        run(["git", "-C", str(target), "fetch", "--quiet", "origin", JWT_TOOL_COMMIT], check=True, timeout=600)
        run(["git", "-C", str(target), "-c", "advice.detachedHead=false", "checkout", "--quiet",
             JWT_TOOL_COMMIT], check=True, timeout=60)
        head = run(["git", "-C", str(target), "rev-parse", "HEAD"], capture_output=True, text=True,
                   check=True, timeout=60).stdout.strip()
    if head != JWT_TOOL_COMMIT:
        raise RuntimeError(f"jwt_tool checkout is at {head}, expected {JWT_TOOL_COMMIT}")
    # jwt_tool keeps its config and logs in ~/.jwt_tool, which Claude Code's Bash sandbox cannot
    # write; give it a home inside the checkout's private state directory instead.
    state = root / ".metis-state" / "jwt_tool"
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    wrapper = root / ".venv" / "bin" / "jwt_tool"
    wrapper.write_text(f'#!/bin/sh\nHOME="{state}" exec "{root / ".venv" / "bin" / "python"}" '
                       f'"{target / "jwt_tool.py"}" "$@"\n')
    wrapper.chmod(0o755)
    return {"jwt_tool": str(target), "commit": head, "wrapper": str(wrapper)}


def install_cyberchef(home: Path, opener=None) -> dict:
    """Unpack the pinned offline CyberChef build; open its HTML file in a browser."""
    target = home / "cyberchef" / CYBERCHEF_VERSION
    pages = sorted(target.glob("CyberChef_*.html")) if target.is_dir() else []
    if not pages:
        archive = home / CYBERCHEF_ZIP
        home.mkdir(parents=True, exist_ok=True)
        kwargs = {"opener": opener} if opener is not None else {}
        ghidra_setup.download_verified(CYBERCHEF_URL, archive, CYBERCHEF_SHA256, limit=CYBERCHEF_MAX_BYTES,
                                       **kwargs)
        staging = target.with_name(target.name + ".tmp")
        shutil.rmtree(staging, ignore_errors=True)
        ghidra_setup.safe_extract(archive, staging, limit=4 * CYBERCHEF_MAX_BYTES)
        shutil.rmtree(target, ignore_errors=True)
        staging.rename(target)
        archive.unlink(missing_ok=True)
        pages = sorted(target.glob("CyberChef_*.html"))
    if not pages:
        raise RuntimeError("the verified CyberChef archive did not contain CyberChef_*.html")
    return {"cyberchef": str(pages[0])}


def ensure_host_tools(root: Path, home: Path | None = None) -> dict:
    """Install host tools; failures are reported, not raised (they are optional for readiness)."""
    result: dict = {}
    home = (home or default_home()).expanduser().resolve()
    try:
        result["packages"] = install_packages()
        result.update(install_cyberchef(home))
        if shutil.which("git") is None:
            raise RuntimeError("git not found; install it to fetch jwt_tool")
        result.update(install_jwt_tool(root, home))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        result["error"] = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
        print("METIS: host tool setup did not complete: " + result["error"], flush=True)
    return result
