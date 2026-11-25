"""Move this METIS environment to another folder or machine.

    # on the old machine
    python3 scripts/migrate.py pack [--with-vault] [--with-claude-memory] [--out FILE]

    # on the new machine, after `tar xzf FILE && cd METIS`
    python3 scripts/migrate.py restore
    python3 scripts/setup.py --all

`pack` writes one tar.gz with the whole checkout, hidden state included. It leaves
out rebuildable environments and caches. Two things live outside the checkout and
can be added on request: the answer vault (plaintext flags) and Claude Code's
auto-memory for this project. `restore` puts them back in place on the new machine,
re-keyed to the new path. The archive holds credentials and flags: copy it over a
local link (USB drive, AirDrop, a direct cable), never through cloud or anonymous
storage.

Runs on the system python3 (3.8+), before the project environment exists.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRAS = ".migration-extras"
# Rebuildable or machine-bound: setup.py recreates them on the new machine.
EXCLUDED_DIRS = {".venv", ".metis-cache", ".metis-bootstrap", "__pycache__", ".pytest_cache",
                 ".ruff_cache", ".mypy_cache"}
EXCLUDED_PATHS = {".claude/worktrees"}


def answer_vault() -> Path:
    """Same rule as metis.core.answer_vault.default_vault (kept import-free on purpose)."""
    configured = os.environ.get("METIS_ANSWER_VAULT")
    if configured:
        return Path(configured)
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "metis" / "answers.json"


def claude_memory(root: Path) -> Path:
    """Claude Code keys a project's memory by its absolute path with non-alphanumerics as '-'."""
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root)) / "memory"


def _excluded(relative: Path) -> bool:
    parts = relative.parts
    if any(part in EXCLUDED_DIRS for part in parts):
        return True
    text = relative.as_posix()
    return any(text == path or text.startswith(path + "/") for path in EXCLUDED_PATHS)


def pack(root: Path, out: Path, *, with_vault: bool, with_memory: bool) -> dict:
    if str(out.resolve()).startswith(str(root.resolve()) + os.sep):
        raise SystemExit("write the archive outside the checkout (e.g. --out ~/METIS-migration.tgz)")
    extras = root / EXTRAS
    if extras.exists():
        shutil.rmtree(extras)
    included = []
    try:
        if with_vault:
            vault = answer_vault()
            if vault.is_file():
                extras.mkdir(mode=0o700)
                shutil.copy2(vault, extras / "answers.json")
                included.append("answer vault")
            else:
                print(f"METIS: no answer vault at {vault}; skipped", flush=True)
        if with_memory:
            memory = claude_memory(root)
            if memory.is_dir():
                extras.mkdir(mode=0o700, exist_ok=True)
                shutil.copytree(memory, extras / "claude-memory")
                included.append("Claude Code memory")
            else:
                print(f"METIS: no Claude Code memory at {memory}; skipped", flush=True)
        if extras.exists():
            (extras / "manifest.json").write_text(json.dumps({
                "source_path": str(root), "created": datetime.datetime.now().isoformat(timespec="seconds"),
                "included": included}, ensure_ascii=False, indent=2))
        out.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "wb") as handle, tarfile.open(fileobj=handle, mode="w:gz") as archive:
            def keep(info: tarfile.TarInfo) -> tarfile.TarInfo | None:
                relative = Path(info.name).relative_to(root.name) if info.name != root.name else Path(".")
                return None if relative != Path(".") and _excluded(relative) else info
            archive.add(root, arcname=root.name, filter=keep)
    finally:
        # The extras hold plaintext answers; never leave a copy behind in the checkout.
        if extras.exists():
            shutil.rmtree(extras)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    return {"archive": str(out), "bytes": out.stat().st_size, "sha256": digest, "extras": included}


def restore(root: Path, *, force: bool) -> dict:
    extras = root / EXTRAS
    if not extras.is_dir():
        return {"restored": [], "note": "no " + EXTRAS + " in this checkout; nothing to restore"}
    restored, skipped = [], []
    vault_copy = extras / "answers.json"
    if vault_copy.is_file():
        target = answer_vault()
        if target.exists() and not force:
            skipped.append(f"answer vault (exists at {target}; use --force to replace)")
        else:
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            shutil.copy2(vault_copy, target)
            target.chmod(0o600)
            restored.append(f"answer vault -> {target}")
    memory_copy = extras / "claude-memory"
    if memory_copy.is_dir():
        target = claude_memory(root)
        target.mkdir(parents=True, exist_ok=True)
        for source in sorted(memory_copy.rglob("*")):
            if not source.is_file():
                continue
            destination = target / source.relative_to(memory_copy)
            if destination.exists() and not force:
                skipped.append(f"memory {destination.name} (exists)")
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        restored.append(f"Claude Code memory -> {target}")
    if not skipped:
        shutil.rmtree(extras)
    return {"restored": restored, "skipped": skipped,
            "extras_removed": not skipped,
            "next": "python3 scripts/setup.py --all"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    pack_parser = commands.add_parser("pack", help="write one tar.gz of this checkout for another machine")
    pack_parser.add_argument("--out", type=Path,
                             default=Path.home() / f"METIS-migration-{datetime.date.today():%Y%m%d}.tgz")
    pack_parser.add_argument("--with-vault", action="store_true",
                             help="include the answer vault (plaintext flags) from outside the checkout")
    pack_parser.add_argument("--with-claude-memory", action="store_true",
                             help="include Claude Code's auto-memory for this project")
    restore_parser = commands.add_parser("restore", help="put packed extras in place on this machine")
    restore_parser.add_argument("--force", action="store_true", help="replace existing vault/memory files")
    args = parser.parse_args()
    if args.command == "pack":
        result = pack(ROOT, args.out.expanduser(), with_vault=args.with_vault, with_memory=args.with_claude_memory)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("METIS: the archive contains credentials and flags. Move it over a local link "
              "(USB drive, AirDrop, direct cable), not cloud or anonymous storage, and delete it afterwards.")
    else:
        print(json.dumps(restore(ROOT, force=args.force), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
