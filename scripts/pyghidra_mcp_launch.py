"""Start pyghidra-mcp on a Ghidra project no other process is using.

A Ghidra project can be open in only one process. Every Claude Code session in this checkout
(including the background spare sessions the Claude daemon pre-starts, and servers left running
after a failed ``/mcp`` reconnect) starts its own pyghidra-mcp, so a single fixed project makes
every server after the first die with ``LockException: Unable to lock project!``.

This launcher picks the first free slot among ``metis``, ``metis-2`` ... ``metis-<MAX_SLOTS>``
under the project directory and ``exec``s pyghidra-mcp on it. A slot is free when both
- our own claim file (``<name>.slot``) can be ``flock``-ed. The descriptor is inherited across
  ``exec`` so the claim lives exactly as long as the server process (and is released by the
  kernel when it exits or is killed), and
- Ghidra's own project lock (the record lock on ``<name>.lock~``) is not held, which also covers a server started
  by an older registration that never took our claim.

Standard library only, because it runs with the interpreter that ran ``scripts/setup.py``.
"""
from __future__ import annotations

import argparse
import fcntl
import os
import sys
from pathlib import Path

MAX_SLOTS = 8
BASE_NAME = "metis"


def slot_name(index: int) -> str:
    return BASE_NAME if index == 1 else f"{BASE_NAME}-{index}"


def ghidra_lock_held(project_dir: Path, name: str) -> bool:
    """True when another process holds Ghidra's project lock.

    Ghidra writes ``<name>.lock`` but takes its FileChannel lock on the companion ``<name>.lock~``
    (observed with Ghidra 12.1.4). Java's channel lock is an fcntl record lock on macOS and Linux,
    so a non-blocking ``lockf`` probe conflicts with it; the probe lock is dropped immediately.
    A leftover ``.lock`` file from a process that is gone does not count.
    """
    lock = project_dir / f"{name}.lock~"
    if not lock.exists():
        return False
    try:
        fd = os.open(lock, os.O_RDWR)
    except OSError:
        return True  # unreadable lock file: treat the slot as taken rather than crash Ghidra later
    try:
        fcntl.lockf(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return True
    else:
        fcntl.lockf(fd, fcntl.LOCK_UN)
        return False
    finally:
        os.close(fd)


def claim_slot(project_dir: Path, max_slots: int = MAX_SLOTS) -> tuple[str, int]:
    """Return (project name, claim descriptor) for the first free slot; the caller keeps the fd open."""
    project_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    for index in range(1, max_slots + 1):
        name = slot_name(index)
        fd = os.open(project_dir / f"{name}.slot", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            continue
        if ghidra_lock_held(project_dir, name):
            os.close(fd)
            continue
        return name, fd
    raise RuntimeError(f"all {max_slots} Ghidra project slots in {project_dir} are in use; "
                       "stop idle pyghidra-mcp processes (`ps -eo pid,ppid,command | grep pyghidra-mcp`)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-path", type=Path, required=True)
    parser.add_argument("server", nargs=argparse.REMAINDER,
                        help="pyghidra-mcp command after `--` (e.g. uv tool run pyghidra-mcp@0.3.0)")
    args = parser.parse_args(argv)
    server = args.server[1:] if args.server[:1] == ["--"] else args.server
    if not server:
        parser.error("missing the pyghidra-mcp command after --")
    try:
        name, fd = claim_slot(args.project_path)
    except (OSError, RuntimeError) as exc:
        print(f"metis pyghidra-mcp launcher: {exc}", file=sys.stderr, flush=True)
        return 1
    os.set_inheritable(fd, True)
    print(f"metis pyghidra-mcp launcher: using Ghidra project '{name}' in {args.project_path}",
          file=sys.stderr, flush=True)
    command = [*server, "--project-path", str(args.project_path), "--project-name", name]
    os.execvp(command[0], command)
    return 1  # unreachable: execvp replaces this process or raises


if __name__ == "__main__":
    raise SystemExit(main())
