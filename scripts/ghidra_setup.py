"""Install a pinned, checksum-verified Ghidra for METIS and register pyghidra-mcp.

Used by ``scripts/setup.py`` (on by default, ``--no-ghidra`` to skip). Standard library only,
because it runs before the project environment exists.

Trust decisions:
- The Ghidra release zip and the Gradle distribution used to build native decompilers are pinned
  by SHA-256; a mismatch aborts before anything is extracted or executed.
- Downloads are HTTPS only, bounded in size and time, and written to a ``.part`` file that is
  renamed only after verification.
- Extraction rejects absolute paths, ``..`` components and symlinks, and installs into a
  temporary directory that is renamed into place only when complete.
- pyghidra-mcp is pinned to an exact version. An existing registration of the same name (for
  example the user's own user-scope server) is left untouched.
- pyghidra-mcp starts through ``scripts/pyghidra_mcp_launch.py``, which picks a Ghidra project no
  other server holds, so concurrent Claude sessions do not fail on the project lock.
- Ghidra parses challenge binaries statically on the host; it never executes them. Dynamic
  execution stays in ``metis sandbox``.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

GHIDRA_VERSION = "12.1.4"
GHIDRA_ZIP = "ghidra_12.1.4_PUBLIC_20260921.zip"
GHIDRA_URL = ("https://github.com/NationalSecurityAgency/ghidra/releases/download/"
              f"Ghidra_{GHIDRA_VERSION}_build/{GHIDRA_ZIP}")
GHIDRA_SHA256 = "ddac49f903da9d5bac833e5cc79395098b9c33cfd3279be5f31bd00387d2d4db"
GHIDRA_DIRNAME = f"ghidra_{GHIDRA_VERSION}_PUBLIC"
# Gradle that Ghidra 12.1.4's bundled wrapper downloads; the wrapper ships without a checksum.
GRADLE_SHA256 = "acd53f1edaf02f1a8ff99879f8a34b302661a057d9b063ae9e35b552f804d20a"
PYGHIDRA_MCP = "pyghidra-mcp@0.3.0"
MCP_NAME = "pyghidra-mcp"
MAX_DOWNLOAD_BYTES = 700 * 1024 * 1024
MAX_EXTRACT_BYTES = 2 * 1024 * 1024 * 1024
DOWNLOAD_TIMEOUT_SECONDS = 1800  # whole download, enforced with a monotonic deadline
DOWNLOAD_STALL_SECONDS = 60  # each blocking connect/read; bounds how far the deadline can be overrun
NATIVE_BUILD_TIMEOUT_SECONDS = 1200
MIN_JAVA_MAJOR = 21


def default_home() -> Path:
    configured = os.environ.get("METIS_GHIDRA_DIR")
    return Path(configured).expanduser() if configured else Path.home() / ".local" / "share" / "metis" / "ghidra"


def native_platform(system: str | None = None, machine: str | None = None) -> str | None:
    """Ghidra's ``os/<platform>`` directory name for this host, or None when unsupported."""
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    arch = {"arm64": "arm_64", "aarch64": "arm_64", "x86_64": "x86_64", "amd64": "x86_64"}.get(machine)
    prefix = {"darwin": "mac", "linux": "linux"}.get(system)
    return f"{prefix}_{arch}" if arch and prefix else None


def decompiler_path(install: Path, platform_name: str) -> Path | None:
    """The decompiler Ghidra will use: a locally built one wins over a prebuilt one."""
    feature = install / "Ghidra" / "Features" / "Decompiler"
    for candidate in (feature / "build" / "os" / platform_name / "decompile",
                      feature / "os" / platform_name / "decompile"):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def installed_version(install: Path) -> str | None:
    properties = install / "Ghidra" / "application.properties"
    try:
        text = properties.read_text(errors="replace")
    except OSError:
        return None
    match = re.search(r"^application\.version=(\S+)$", text, re.MULTILINE)
    return match.group(1) if match else None


def java_major(java: Path) -> int | None:
    try:
        result = subprocess.run([str(java), "-version"], capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.search(r'version "(\d+)', result.stderr + result.stdout)
    return int(match.group(1)) if match else None


def find_java_home() -> Path | None:
    """A JDK home with Java 21+: JAVA_HOME, macOS java_home, Homebrew, then PATH."""
    candidates: list[Path] = []
    if os.environ.get("JAVA_HOME"):
        candidates.append(Path(os.environ["JAVA_HOME"]))
    if Path("/usr/libexec/java_home").exists():
        try:
            located = subprocess.run(["/usr/libexec/java_home", "-v", f"{MIN_JAVA_MAJOR}+"],
                                     capture_output=True, text=True, timeout=30, check=False)
            if located.returncode == 0 and located.stdout.strip():
                candidates.append(Path(located.stdout.strip()))
        except (OSError, subprocess.SubprocessError):
            pass
    for brew in ("/opt/homebrew/opt", "/usr/local/opt"):
        for name in ("openjdk@21", "openjdk"):
            candidates.append(Path(brew) / name / "libexec" / "openjdk.jdk" / "Contents" / "Home")
    on_path = shutil.which("java")
    if on_path:
        candidates.append(Path(on_path).resolve().parent.parent)
    for home in candidates:
        java = home / "bin" / "java"
        if java.is_file() and (java_major(java) or 0) >= MIN_JAVA_MAJOR:
            return home
    return None


def download_verified(url: str, destination: Path, sha256: str, limit: int = MAX_DOWNLOAD_BYTES,
                      timeout: float = DOWNLOAD_TIMEOUT_SECONDS, opener=urllib.request.urlopen,
                      stall: float = DOWNLOAD_STALL_SECONDS, clock=time.monotonic) -> Path:
    """Stream ``url`` to ``destination`` and keep it only when its SHA-256 matches.

    ``timeout`` bounds the whole transfer. ``urlopen``'s own timeout only bounds each blocking
    operation, so it is set to ``stall`` and the overall deadline is checked after every chunk.
    """
    if not url.startswith("https://"):
        raise ValueError("only HTTPS downloads are allowed")
    if destination.is_file() and _sha256(destination) == sha256:
        return destination
    partial = destination.with_name(destination.name + ".part")
    digest = hashlib.sha256()
    size = 0
    try:
        deadline = clock() + timeout
        with opener(url, timeout=min(stall, timeout)) as response, partial.open("wb") as stream:
            while chunk := response.read(1024 * 1024):
                if clock() > deadline:
                    raise TimeoutError(f"download did not finish within {timeout:.0f} seconds")
                size += len(chunk)
                if size > limit:
                    raise ValueError(f"download exceeded {limit} bytes")
                digest.update(chunk)
                stream.write(chunk)
        if digest.hexdigest() != sha256:
            raise ValueError(f"SHA-256 mismatch for {url}: got {digest.hexdigest()}")
        partial.replace(destination)
    finally:
        partial.unlink(missing_ok=True)
    return destination


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def safe_extract(archive: Path, target: Path, limit: int = MAX_EXTRACT_BYTES) -> None:
    """Extract a zip, refusing path traversal, symlinks and oversized content; keep exec bits."""
    with zipfile.ZipFile(archive) as bundle:
        members = bundle.infolist()
        if sum(member.file_size for member in members) > limit:
            raise ValueError("archive expands beyond the extraction limit")
        for member in members:
            name = PurePosixPath(member.filename)
            if name.is_absolute() or ".." in name.parts or "\\" in member.filename:
                raise ValueError(f"unsafe path in archive: {member.filename!r}")
            mode = member.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise ValueError(f"symlink in archive: {member.filename!r}")
        for member in members:
            bundle.extract(member, target)
            mode = (member.external_attr >> 16) & 0o777
            if mode and not member.is_dir():
                os.chmod(target / member.filename, mode & 0o755)


def ensure_ghidra_files(home: Path, opener=urllib.request.urlopen) -> Path:
    """Return the Ghidra install directory under ``home``, downloading it when absent."""
    install = home / GHIDRA_DIRNAME
    if installed_version(install) == GHIDRA_VERSION:
        return install
    if install.exists():
        raise RuntimeError(f"{install} exists but is not Ghidra {GHIDRA_VERSION}; move it aside and re-run")
    home.mkdir(parents=True, exist_ok=True)
    archive = home / GHIDRA_ZIP
    print(f"METIS: downloading Ghidra {GHIDRA_VERSION} (~570 MB, SHA-256 pinned)...", flush=True)
    download_verified(GHIDRA_URL, archive, GHIDRA_SHA256, opener=opener)
    staging = Path(tempfile.mkdtemp(prefix=".extract-", dir=home))
    try:
        safe_extract(archive, staging)
        extracted = staging / GHIDRA_DIRNAME
        if installed_version(extracted) != GHIDRA_VERSION:
            raise RuntimeError("the verified archive did not contain the expected Ghidra layout")
        extracted.rename(install)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    archive.unlink(missing_ok=True)
    return install


def build_natives(install: Path, java_home: Path, platform_name: str) -> Path:
    """Build the decompiler for platforms Ghidra does not ship prebuilt (e.g. macOS arm64)."""
    gradle_dir = install / "support" / "gradle"
    properties = gradle_dir / "gradle-wrapper.properties"
    text = properties.read_text()
    if "distributionSha256Sum=" not in text:
        properties.write_text(text.rstrip("\n") + f"\ndistributionSha256Sum={GRADLE_SHA256}\n")
    print(f"METIS: building Ghidra native components for {platform_name} (needs a C/C++ toolchain)...",
          flush=True)
    subprocess.run(["./gradlew", "--no-daemon", "buildNatives"], cwd=gradle_dir, check=True,
                   timeout=NATIVE_BUILD_TIMEOUT_SECONDS, env={**os.environ, "JAVA_HOME": str(java_home)})
    built = decompiler_path(install, platform_name)
    if built is None:
        raise RuntimeError("buildNatives finished but no decompiler was produced")
    return built


LAUNCHER = Path(__file__).resolve().with_name("pyghidra_mcp_launch.py")


def mcp_command(uv: str, install: Path, java_home: Path, project_dir: Path,
                python: str | None = None) -> list[str]:
    """``claude mcp add`` for pyghidra-mcp behind the slot launcher.

    The launcher gives each server its own Ghidra project (metis, metis-2, ...), because a project
    can be open in one process only and every Claude session (spares included) starts a server.
    """
    return ["claude", "mcp", "add", MCP_NAME, "-s", "local",
            "-e", f"GHIDRA_INSTALL_DIR={install}", "-e", f"JAVA_HOME={java_home}",
            "--", python or sys.executable, str(LAUNCHER), "--project-path", str(project_dir),
            "--", uv, "tool", "run", PYGHIDRA_MCP]


def project_dir_for(root: Path) -> Path:
    """Where pyghidra-mcp keeps its Ghidra project: $METIS_GHIDRA_PROJECT_DIR or <checkout>/ghidra-projects.

    Ghidra refuses project paths with any element starting with '.', so the private state
    directory (.metis-state) cannot hold it; such a path is rejected here instead of letting
    the MCP server die on start-up.
    """
    configured = os.environ.get("METIS_GHIDRA_PROJECT_DIR")
    project = (Path(configured).expanduser() if configured else root / "ghidra-projects").resolve()
    dotted = [part for part in project.parts if part.startswith(".")]
    if dotted:
        raise ValueError(f"Ghidra cannot use a project path with '{dotted[0]}' in it ({project}); "
                         "set METIS_GHIDRA_PROJECT_DIR to a directory without dot-prefixed parts")
    return project


def register_mcp(root: Path, uv: str, install: Path, java_home: Path, run=subprocess.run) -> str:
    """Register pyghidra-mcp for this checkout (local scope); keep any user/project registration."""
    if shutil.which("claude") is None:
        return "skipped: claude CLI not found"
    existing = run(["claude", "mcp", "get", MCP_NAME], cwd=root, capture_output=True, text=True,
                   timeout=60, check=False)
    if existing.returncode == 0:
        scope = re.search(r"Scope:\s*(.+)", existing.stdout)
        if not scope or "local" not in scope.group(1).lower():
            return "kept existing registration (" + (scope.group(1).strip() if scope else "unknown scope") + ")"
        run(["claude", "mcp", "remove", MCP_NAME, "-s", "local"], cwd=root, capture_output=True, text=True,
            timeout=60, check=True)
    project_dir = project_dir_for(root)
    project_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    run(mcp_command(uv, install, java_home, project_dir), cwd=root, capture_output=True, text=True,
        timeout=60, check=True)
    return "registered (local scope)"


def ensure_ghidra(root: Path, uv: str, home: Path | None = None) -> dict:
    """Install Ghidra, build missing natives, register MCP and record the result for ``metis doctor``.

    Failures are reported, not raised: Ghidra is optional for METIS readiness.
    """
    if home is None:
        existing = Path(os.environ.get("GHIDRA_INSTALL_DIR", "")).expanduser()
        reuse = os.environ.get("GHIDRA_INSTALL_DIR") and existing.name == GHIDRA_DIRNAME \
            and installed_version(existing) == GHIDRA_VERSION
        home = existing.parent if reuse else default_home()
    # Resolve against the caller's working directory now: MCP registration and doctor run from
    # the checkout, where a relative path would point somewhere else.
    home = home.expanduser().resolve()
    result: dict = {"version": GHIDRA_VERSION, "home": str(home), "installed": False}
    try:
        platform_name = native_platform()
        java_home = find_java_home()
        if java_home is None:
            raise RuntimeError(f"Java {MIN_JAVA_MAJOR}+ not found; install a JDK (macOS: "
                               "`brew install openjdk@21`) and re-run setup")
        install = ensure_ghidra_files(home)
        result.update(installed=True, install_dir=str(install), java_home=str(java_home))
        decompiler = decompiler_path(install, platform_name) if platform_name else None
        if decompiler is None and platform_name:
            decompiler = build_natives(install, java_home, platform_name)
        result["decompiler"] = str(decompiler) if decompiler else None
        result["mcp"] = register_mcp(root, uv, install, java_home)
    except (OSError, ValueError, RuntimeError, http.client.HTTPException, subprocess.SubprocessError,
            zipfile.BadZipFile) as exc:  # HTTPException covers IncompleteRead on a cut-off transfer
        result["error"] = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
        print("METIS: Ghidra setup did not complete: " + result["error"], flush=True)
    state = root / ".metis-state"
    state.mkdir(exist_ok=True, mode=0o700)
    (state / "ghidra.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
