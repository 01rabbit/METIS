"""Read-only Ghidra status for ``metis doctor``.

``scripts/setup.py`` installs Ghidra by default and records the result in
``.metis-state/ghidra.json``. The record is a hint, not proof: the paths it names are re-checked
here. Ghidra is optional and never affects METIS readiness.
"""
from __future__ import annotations

import json
import os
import platform
import re
from pathlib import Path
from typing import Any

SETUP_HINT = "run python3 scripts/setup.py (Ghidra is installed by default; --no-ghidra skips it)"


def _native_platform() -> str | None:
    arch = {"arm64": "arm_64", "aarch64": "arm_64", "x86_64": "x86_64", "amd64": "x86_64"}.get(
        platform.machine().lower())
    prefix = {"darwin": "mac", "linux": "linux"}.get(platform.system().lower())
    return f"{prefix}_{arch}" if arch and prefix else None


def _version(install: Path) -> str | None:
    try:
        text = (install / "Ghidra" / "application.properties").read_text(errors="replace")
    except OSError:
        return None
    match = re.search(r"^application\.version=(\S+)$", text, re.MULTILINE)
    return match.group(1) if match else None


def _has_decompiler(install: Path, platform_name: str | None) -> bool:
    if platform_name is None:
        return False
    feature = install / "Ghidra" / "Features" / "Decompiler"
    return any(path.is_file() and os.access(path, os.X_OK)
               for path in (feature / "build" / "os" / platform_name / "decompile",
                            feature / "os" / platform_name / "decompile"))


def ghidra_status(state_file: Path = Path(".metis-state/ghidra.json")) -> dict[str, Any]:
    try:
        recorded = json.loads(state_file.read_text())
    except (OSError, ValueError):
        return {"installed": False, "hint": SETUP_HINT}
    if not isinstance(recorded, dict) or not recorded.get("install_dir"):
        return {"installed": False, "error": recorded.get("error") if isinstance(recorded, dict) else None,
                "hint": SETUP_HINT}
    install = Path(str(recorded["install_dir"]))
    version = _version(install)
    return {"installed": version is not None and version == recorded.get("version"),
            "version": version, "install_dir": str(install),
            "decompiler": _has_decompiler(install, _native_platform()),
            "mcp": recorded.get("mcp"), "error": recorded.get("error")}
