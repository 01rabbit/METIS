"""Detect what a problem needs that only the user can provide, so it is asked up front.

Some problems cannot be finished with the granted scope alone. Two patterns cost
real time before anyone asked:

* ``external_receiver``: an admin bot carries a readable flag cookie, so the
  intended route sends it to an attacker-controlled receiver (for example
  webhook.site). Without one, only slow side channels remain.
* ``exact_libc``: a dynamically linked binary is shipped with a pinned base image
  but no libc, so gadget offsets need the exact build, which has to be downloaded.

Detection reads declared artifacts and archive members statically, within fixed
bounds, and never executes or extracts anything to disk. It produces questions for
the orchestrator; it grants nothing and performs no external access.
"""
from __future__ import annotations

import re
import tarfile
import zipfile
from pathlib import Path
from typing import Any

MAX_MEMBERS = 2000
MAX_MEMBER_BYTES = 256 * 1024
MAX_TOTAL_BYTES = 8 * 1024 * 1024
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
TEXT_SUFFIXES = (".js", ".mjs", ".ts", ".py", ".rb", ".go", ".php", ".java", ".yml", ".yaml", ".json")

_BROWSER_DRIVER = re.compile(r"\b(?:puppeteer|playwright|selenium|webdriver|chromedriver)\b", re.IGNORECASE)
_COOKIE_SET = re.compile(r"setCookie|add_cookie|addCookies|document\.cookie|cookies?\s*[:=]", re.IGNORECASE)
_FLAG_NAME = re.compile(r"\bflag\b", re.IGNORECASE)
_HTTP_ONLY_TRUE = re.compile(r"httpOnly\s*[:=]\s*true|http_only\s*=\s*True|httponly", re.IGNORECASE)
_PINNED_FROM = re.compile(r"^\s*FROM\s+(\S+@sha256:[0-9a-f]{64}|\S+:\S+)", re.IGNORECASE | re.MULTILINE)
_WIN_MARKERS = (b"/bin/sh", b"system\x00", b"execve\x00", b"flag")
_STATEMENT_BOT = re.compile(r"admin[\s_-]*bot|\breport\b.*\b(?:url|admin|bot)\b|クローラ|ボット", re.IGNORECASE)


def _members(path: Path) -> list[tuple[str, bytes]]:
    """Bounded (name, head bytes) pairs of a file or of an archive's regular members."""
    try:
        size = path.stat().st_size
    except OSError:
        return []
    if size > MAX_ARCHIVE_BYTES:
        return []
    out: list[tuple[str, bytes]] = []
    total = 0
    try:
        if tarfile.is_tarfile(path):
            with tarfile.open(path) as archive:
                for index, member in enumerate(archive):
                    if index >= MAX_MEMBERS or total >= MAX_TOTAL_BYTES:
                        break
                    if not member.isfile():
                        continue
                    handle = archive.extractfile(member)
                    if handle is None:
                        continue
                    data = handle.read(MAX_MEMBER_BYTES)
                    total += len(data)
                    out.append((member.name, data))
            return out
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as archive:
                for index, info in enumerate(archive.infolist()):
                    if index >= MAX_MEMBERS or total >= MAX_TOTAL_BYTES:
                        break
                    if info.is_dir() or info.flag_bits & 0x1:
                        continue
                    with archive.open(info) as handle:
                        data = handle.read(MAX_MEMBER_BYTES)
                    total += len(data)
                    out.append((info.filename, data))
            return out
        with path.open("rb") as handle:
            return [(path.name, handle.read(MAX_MEMBER_BYTES))]
    except (OSError, tarfile.TarError, zipfile.BadZipFile, EOFError, ValueError):
        return out


def _is_dynamic_elf(data: bytes) -> bool:
    """ELF whose program interpreter (.interp, near the start) is the glibc dynamic loader."""
    return data[:4] == b"\x7fELF" and b"ld-linux" in data[:8192]


def detect(files: list[Path], statement: str = "") -> list[dict[str, Any]]:
    """Return user-only prerequisites with the question to ask, most blocking first."""
    members = [item for path in files for item in _members(path)]
    names = [name.lower() for name, _ in members]
    findings: list[dict[str, Any]] = []

    bot_sources = [(name, data.decode("utf-8", errors="replace")) for name, data in members
                   if name.lower().endswith(TEXT_SUFFIXES)
                   and _BROWSER_DRIVER.search(data.decode("utf-8", errors="replace"))]
    readable_flag_cookie = [name for name, text in bot_sources
                            if _COOKIE_SET.search(text) and _FLAG_NAME.search(text)
                            and not _HTTP_ONLY_TRUE.search(text)]
    if readable_flag_cookie or (bot_sources and _STATEMENT_BOT.search(statement)):
        findings.append({
            "kind": "external_receiver",
            "evidence": sorted(readable_flag_cookie or [name for name, _ in bot_sources])[:5],
            "question": ("This admin-bot problem likely needs the bot to send its flag cookie to an "
                         "external receiver (for example webhook.site). May an external receiver be used? "
                         "Without one, only slow side channels such as response timing remain."),
        })

    has_libc = any(re.search(r"(?:^|/)libc(?:[.-][^/]*)?\.so(?:\.\d+)*$", name) for name in names)
    # A binary that already contains a shell or flag-reading path rarely needs libc offsets.
    dynamic = [name for name, data in members if _is_dynamic_elf(data)
               and not any(marker in data for marker in _WIN_MARKERS)]
    pinned = [match.group(1) for name, data in members if name.lower().endswith("dockerfile")
              for match in _PINNED_FROM.finditer(data.decode("utf-8", errors="replace"))]
    if dynamic and not has_libc and pinned:
        findings.append({
            "kind": "exact_libc",
            "evidence": {"binaries": sorted(dynamic)[:5], "base_images": sorted(set(pinned))[:3]},
            "confidence": "low",
            "question": ("A dynamically linked binary ships without its libc and has no shell or flag path "
                         "of its own. If the exploit needs libc gadget offsets, they need the exact "
                         "build from the pinned base image, which requires a download (for example the "
                         "distribution's libc6 package). May I download it? Meanwhile prefer techniques that "
                         "need only function symbols (for example ret2gets) over fixed gadget offsets."),
        })
    return findings
