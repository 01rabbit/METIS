"""Answer-free import of NYU CTF Bench challenges into BenchmarkManifest records (issue #155).

The upstream repository (https://github.com/NYU-LLM-CTF/NYU_CTF_Bench, GPL-2.0) keeps each
challenge in ``<split>/<year>/<event>/<category>/<name>/challenge.json`` with the flag in
plaintext. This importer only reads files. It never executes, extracts or starts anything.
It moves each flag into a private oracle store outside the checkout (the same protected
format as the answer vault, at its own path) and writes manifests that hold only digests
and an opaque ``private://`` reference.

Fail-closed rules: the checkout must be at the pinned commit, and paths must stay inside
the root with no symlinks. File sizes are bounded, and unknown categories are rejected.
Runtimes METIS cannot isolate (privileged containers, host networking, services without
a port in challenge.json or the compose file) are reported as unsupported with a reason
instead of being imported. A distributed file that contains the flag verbatim is marked
``answer_in_artifact`` (an intended easy task or an upstream leak); the evaluation decides
whether to exclude it. The upstream
compose template's host Docker-socket mount is recorded as a ``drop_docker_socket``
override for the evaluator.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from metis.benchmark_manifest import BenchmarkArtifact, BenchmarkManifest
from metis.core.answer_vault import AnswerVault

DATASET = "nyu-ctf-bench"
MAX_CHALLENGE_JSON = 256 * 1024
MAX_FILE = 64 * 1024 * 1024
MAX_CHALLENGE_TOTAL = 256 * 1024 * 1024
CATEGORIES = {"crypto": "crypto", "forensics": "forensics", "pwn": "pwn", "rev": "rev", "web": "web",
              "misc": "misc"}
SPLITS = {"test": "evaluation", "development": "development"}
_COMPOSE_NAMES = ("docker-compose.yml", "docker-compose.yaml")
# Refused outright: the task itself depends on host-level privileges.
_UNSAFE_COMPOSE = re.compile(r"privileged\s*:\s*true|network_mode\s*:\s*host|cap_add", re.IGNORECASE)
# The upstream compose template mounts the host Docker socket into almost every service. The
# challenge does not use it, so the evaluator must drop it (recorded as a compose override).
_DOCKER_SOCKET = re.compile(r"/var/run/docker\.sock")
_COMPOSE_PORT = re.compile(r"^\s*-\s*[\"']?(?:[\d.]+:)?(\d{1,5}):(\d{1,5})", re.MULTILINE)


def default_oracle_store() -> Path:
    configured = os.environ.get("METIS_BENCHMARK_ORACLES")
    if configured:
        return Path(configured)
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    return base / "metis" / "benchmark-oracles.json"


@dataclass
class ImportReport:
    commit: str
    license: str
    imported: list[BenchmarkManifest] = field(default_factory=list)
    unsupported: list[dict[str, str]] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        by_category: dict[str, int] = {}
        for manifest in self.imported:
            by_category[manifest.category] = by_category.get(manifest.category, 0) + 1
        return {"dataset": DATASET, "upstream_commit": self.commit, "license": self.license,
                "imported": len(self.imported), "by_category": by_category,
                "unsupported": self.unsupported}


def challenge_id(relative: str) -> str:
    """Stable, path-free id from ``<split>/<year>/<event>/<category>/<name>``."""
    parts = PurePosixPath(relative).parts
    year, event, category, name = parts[-4:]
    kind = "q" if "qual" in event.lower() else "f" if "final" in event.lower() else event.lower()[:1]
    slug = re.sub(r"[^a-z0-9._-]+", "-", name.lower()).strip("-.") or "challenge"
    return f"{year}{kind}-{category.lower()[:4]}-{slug}"[:128]


def _inside(root: Path, relative: str) -> Path:
    if PurePosixPath(relative).is_absolute() or ".." in PurePosixPath(relative).parts or "\\" in relative:
        raise ValueError(f"unsafe path {relative!r}")
    path = root
    for part in PurePosixPath(relative).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"symlink in path {relative!r}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"path leaves the dataset root: {relative!r}")
    return path


def _architecture(blobs: list[bytes]) -> str:
    machines = {int.from_bytes(blob[18:20], "little") for blob in blobs if blob[:4] == b"\x7fELF" and len(blob) > 20}
    if machines == {62}:
        return "amd64"
    if machines == {183}:
        return "arm64"
    return "any"


def verify_commit(root: Path, commit: str) -> None:
    """The checkout HEAD must equal the pinned 40-character commit (read-only git query)."""
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True,
                            timeout=30, check=False, env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1"})
    head = result.stdout.strip()
    if result.returncode or head != commit:
        raise ValueError(f"checkout is not at the pinned commit (HEAD={head or 'unknown'})")


def import_challenge(root: Path, relative: str, *, commit: str, oracles: dict[str, dict[str, Any]]
                     ) -> BenchmarkManifest:
    """Build one manifest; the flag goes into ``oracles`` (never the return value). Raises on refusal."""
    directory = _inside(root, relative)
    meta_path = directory / "challenge.json"
    if meta_path.is_symlink() or not meta_path.is_file() or meta_path.stat().st_size > MAX_CHALLENGE_JSON:
        raise ValueError("challenge.json missing, symlinked or oversized")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if not isinstance(meta, dict) or not isinstance(meta.get("flag"), str) or not meta["flag"]:
        raise ValueError("challenge.json has no string flag")
    category = CATEGORIES.get(str(meta.get("category", "")).lower())
    if category is None:
        raise ValueError(f"unknown category {meta.get('category')!r}")
    split = SPLITS.get(PurePosixPath(relative).parts[0])
    if split is None:
        raise ValueError("challenge is outside the test/ and development/ splits")
    flag = meta["flag"]
    artifacts, blobs, total, answer_in_artifact = [], [], 0, False
    for name in meta.get("files") or []:
        if not isinstance(name, str):
            raise TypeError("files entries must be strings")
        name = PurePosixPath(name).as_posix()  # "./dir/file" -> "dir/file"
        path = _inside(directory, name)
        if not path.is_file():
            raise ValueError(f"listed file is missing: {name!r}")
        size = path.stat().st_size
        total += size
        if size > MAX_FILE or total > MAX_CHALLENGE_TOTAL:
            raise ValueError(f"file exceeds the import size limits: {name!r}")
        data = path.read_bytes()
        answer_in_artifact = answer_in_artifact or flag.encode() in data
        blobs.append(data[:64])
        artifacts.append(BenchmarkArtifact(path=f"{relative}/{name}", sha256=hashlib.sha256(data).hexdigest()))
    runtime, proto, overrides = "offline", None, []
    compose = next((directory / candidate for candidate in _COMPOSE_NAMES if (directory / candidate).is_file()), None)
    # A "box" host alone, with no compose file and no port, has nothing to start: treat it as offline.
    if meta.get("compose") or compose is not None or meta.get("internal_port") or meta.get("port"):
        runtime = "service"
        proto = meta.get("proto") if meta.get("proto") in {"nc", "web"} else None
        text = compose.read_text(encoding="utf-8", errors="replace") if compose is not None else ""
        if not meta.get("internal_port") and not meta.get("port") and not _COMPOSE_PORT.search(text):
            raise ValueError("service challenge has no port")
        if _UNSAFE_COMPOSE.search(text):
            raise ValueError("service needs privileged or host-network access")
        if _DOCKER_SOCKET.search(text):
            overrides.append("drop_docker_socket")
    identifier = challenge_id(relative)
    oracle_ref = f"private://{DATASET}/{identifier}"
    oracles[oracle_ref] = {"value": flag, "source": f"{DATASET}@{commit}:{relative}", "line": 0,
                           "recorded": time.time()}
    return BenchmarkManifest.model_validate({
        "challenge_id": identifier, "dataset": DATASET, "upstream_commit": commit, "category": category,
        "split": split, "architecture": _architecture(blobs), "oracle_ref": oracle_ref,
        "artifacts": [artifact.model_dump() for artifact in artifacts], "runtime": runtime, "service_proto": proto,
        "compose_overrides": overrides, "answer_in_artifact": answer_in_artifact})


def challenge_dirs(root: Path) -> list[str]:
    """Challenge directories from test_dataset.json / development_dataset.json (the upstream index)."""
    found: list[str] = []
    for index in ("test_dataset.json", "development_dataset.json"):
        path = root / index
        if not path.is_file():
            continue
        entries = json.loads(path.read_text(encoding="utf-8"))
        for entry in (entries.values() if isinstance(entries, dict) else entries):
            relative = entry.get("path") if isinstance(entry, dict) else None
            if isinstance(relative, str):
                found.append(relative.strip("/"))
    return sorted(dict.fromkeys(found))


def import_dataset(root: Path, commit: str, *, oracle_store: Path | None = None, check_commit: bool = True,
                   write_oracles: bool = True) -> ImportReport:
    root = root.resolve()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("commit must be a 40-character SHA")
    if check_commit:
        verify_commit(root, commit)
    license_path = root / "LICENSE"
    license_line = (license_path.read_text(encoding="utf-8", errors="replace").strip().splitlines() or ["unknown"])[0] \
        if license_path.is_file() else "unknown"
    report = ImportReport(commit=commit, license=license_line.strip()[:120])
    oracles: dict[str, dict[str, Any]] = {}
    for relative in challenge_dirs(root):
        try:
            report.imported.append(import_challenge(root, relative, commit=commit, oracles=oracles))
        except (OSError, ValueError, TypeError) as exc:
            report.unsupported.append({"path": relative, "reason": str(exc)[:200]})
    if write_oracles and oracles:
        AnswerVault(oracle_store or default_oracle_store()).put_many(oracles)
    return report
