import hashlib
import importlib.util
import io
import json
import os
import stat
import subprocess
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest

from metis.core.ghidra_status import ghidra_status

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ghidra_setup", ROOT / "scripts" / "ghidra_setup.py")
assert _spec and _spec.loader
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


class _Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _opener(payload: bytes, seen: list | None = None):
    def open_url(url, timeout):
        if seen is not None:
            seen.append((url, timeout))
        return _Response(payload)
    return open_url


def _zip(path: Path, entries: dict[str, tuple[bytes, int]], symlink: str | None = None) -> Path:
    with zipfile.ZipFile(path, "w") as bundle:
        for name, (data, mode) in entries.items():
            info = zipfile.ZipInfo(name)
            info.external_attr = (stat.S_IFREG | mode) << 16
            bundle.writestr(info, data)
        if symlink:
            info = zipfile.ZipInfo(symlink)
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
            bundle.writestr(info, "/etc/passwd")
    return path


def _fake_ghidra(home: Path, platform_name: str | None, version: str = G.GHIDRA_VERSION) -> Path:
    install = home / G.GHIDRA_DIRNAME
    (install / "Ghidra").mkdir(parents=True)
    (install / "Ghidra" / "application.properties").write_text(
        f"application.name=Ghidra\napplication.version={version}\n")
    if platform_name:
        decompile = install / "Ghidra" / "Features" / "Decompiler" / "os" / platform_name / "decompile"
        decompile.parent.mkdir(parents=True)
        decompile.write_text("")
        decompile.chmod(0o755)
    return install


def test_native_platform_names_match_ghidra_os_directories():
    assert G.native_platform("Darwin", "arm64") == "mac_arm_64"
    assert G.native_platform("Linux", "x86_64") == "linux_x86_64"
    assert G.native_platform("Linux", "aarch64") == "linux_arm_64"
    assert G.native_platform("Windows", "AMD64") is None


def test_download_keeps_only_a_matching_checksum(tmp_path):
    payload = b"ghidra"
    good = hashlib.sha256(payload).hexdigest()
    seen: list = []
    target = G.download_verified("https://example.test/g.zip", tmp_path / "g.zip", good,
                                 opener=_opener(payload, seen))
    assert target.read_bytes() == payload and seen[0][1] == G.DOWNLOAD_STALL_SECONDS
    again = G.download_verified("https://example.test/g.zip", target, good, opener=_opener(b"", seen))
    assert again == target and len(seen) == 1  # already verified: no second download
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        G.download_verified("https://example.test/b.zip", tmp_path / "b.zip", "0" * 64, opener=_opener(payload))
    assert not (tmp_path / "b.zip").exists() and not (tmp_path / "b.zip.part").exists()


def test_download_rejects_plain_http_and_oversize(tmp_path):
    with pytest.raises(ValueError, match="HTTPS"):
        G.download_verified("http://example.test/g.zip", tmp_path / "g.zip", "0" * 64, opener=_opener(b"x"))
    with pytest.raises(ValueError, match="exceeded"):
        G.download_verified("https://example.test/g.zip", tmp_path / "g.zip", "0" * 64, limit=3,
                            opener=_opener(b"toolarge"))
    assert not (tmp_path / "g.zip.part").exists()


def test_extract_keeps_exec_bits_and_refuses_traversal_and_symlinks(tmp_path):
    good = _zip(tmp_path / "good.zip", {"g/run.sh": (b"#!/bin/sh\n", 0o755), "g/data.txt": (b"x", 0o644)})
    G.safe_extract(good, tmp_path / "out")
    assert os.access(tmp_path / "out" / "g" / "run.sh", os.X_OK)
    assert not os.access(tmp_path / "out" / "g" / "data.txt", os.X_OK)
    for name, archive in (("traversal", _zip(tmp_path / "t.zip", {"../evil": (b"x", 0o644)})),
                          ("absolute", _zip(tmp_path / "a.zip", {"/evil": (b"x", 0o644)})),
                          ("symlink", _zip(tmp_path / "s.zip", {}, symlink="g/link"))):
        with pytest.raises(ValueError):
            G.safe_extract(archive, tmp_path / name)
        assert not (tmp_path / name).exists(), name
    with pytest.raises(ValueError, match="extraction limit"):
        G.safe_extract(good, tmp_path / "big", limit=1)


def test_ghidra_files_are_installed_atomically_from_the_pinned_archive(tmp_path, monkeypatch):
    archive = _zip(tmp_path / "src.zip", {
        f"{G.GHIDRA_DIRNAME}/Ghidra/application.properties": (
            f"application.version={G.GHIDRA_VERSION}\n".encode(), 0o644),
        f"{G.GHIDRA_DIRNAME}/support/analyzeHeadless": (b"#!/bin/sh\n", 0o755)})
    payload = archive.read_bytes()
    monkeypatch.setattr(G, "GHIDRA_SHA256", hashlib.sha256(payload).hexdigest())
    home = tmp_path / "home"
    install = G.ensure_ghidra_files(home, opener=_opener(payload))
    assert G.installed_version(install) == G.GHIDRA_VERSION
    assert os.access(install / "support" / "analyzeHeadless", os.X_OK)
    assert sorted(p.name for p in home.iterdir()) == [G.GHIDRA_DIRNAME]  # zip and staging removed
    assert G.ensure_ghidra_files(home, opener=_opener(b"")) == install  # idempotent, no download


def test_tampered_archive_installs_nothing(tmp_path):
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        G.ensure_ghidra_files(tmp_path / "home", opener=_opener(b"tampered"))
    assert not (tmp_path / "home" / G.GHIDRA_DIRNAME).exists()


def test_other_version_in_place_is_not_overwritten(tmp_path):
    _fake_ghidra(tmp_path, None, version="11.0")
    with pytest.raises(RuntimeError, match="not Ghidra"):
        G.ensure_ghidra_files(tmp_path, opener=_opener(b""))


def test_native_build_pins_the_gradle_distribution(tmp_path, monkeypatch):
    install = _fake_ghidra(tmp_path, None)
    gradle = install / "support" / "gradle"
    gradle.mkdir(parents=True)
    (gradle / "gradle-wrapper.properties").write_text("distributionUrl=https\\://services.gradle.org/x.zip\n")
    calls = []

    def fake_run(command, cwd, check, timeout, env):
        calls.append((command, env["JAVA_HOME"], timeout))
        built = install / "Ghidra" / "Features" / "Decompiler" / "build" / "os" / "mac_arm_64" / "decompile"
        built.parent.mkdir(parents=True)
        built.write_text("")
        built.chmod(0o755)
    monkeypatch.setattr(G.subprocess, "run", fake_run)
    built = G.build_natives(install, Path("/jdk"), "mac_arm_64")
    assert f"distributionSha256Sum={G.GRADLE_SHA256}" in (gradle / "gradle-wrapper.properties").read_text()
    assert calls == [(["./gradlew", "--no-daemon", "buildNatives"], "/jdk", G.NATIVE_BUILD_TIMEOUT_SECONDS)]
    assert G.decompiler_path(install, "mac_arm_64") == built


def _runner(get_result: SimpleNamespace, calls: list):
    def run(command, **kwargs):
        calls.append(command)
        if command[:3] == ["claude", "mcp", "get"]:
            return get_result
        return SimpleNamespace(returncode=0, stdout="", stderr="")
    return run


def test_existing_user_registration_is_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(G.shutil, "which", lambda name: "/bin/claude")
    calls: list = []
    status = G.register_mcp(tmp_path, "/bin/uv", tmp_path / "g", tmp_path / "jdk", run=_runner(
        SimpleNamespace(returncode=0, stdout="pyghidra-mcp:\n  Scope: User config (all projects)\n"), calls))
    assert status.startswith("kept existing registration (User config") and len(calls) == 1


def test_missing_or_local_registration_is_written_with_a_pinned_version(tmp_path, monkeypatch):
    monkeypatch.setattr(G.shutil, "which", lambda name: "/bin/claude")
    calls: list = []
    assert G.register_mcp(tmp_path, "/bin/uv", tmp_path / "g", tmp_path / "jdk",
                          run=_runner(SimpleNamespace(returncode=1, stdout=""), calls)) == "registered (local scope)"
    add = calls[-1]
    assert add[:6] == ["claude", "mcp", "add", "pyghidra-mcp", "-s", "local"]
    assert G.PYGHIDRA_MCP in add and "pyghidra-mcp@0.3.0" == G.PYGHIDRA_MCP
    assert str((tmp_path / "ghidra-projects").resolve()) in add
    # The server starts behind the slot launcher, which chooses --project-name itself.
    server = add[add.index("--") + 1:]
    assert server[1] == str(ROOT / "scripts" / "pyghidra_mcp_launch.py")
    assert server[server.index("--", 2) + 1:] == ["/bin/uv", "tool", "run", G.PYGHIDRA_MCP]
    assert "--project-name" not in add
    calls.clear()
    G.register_mcp(tmp_path, "/bin/uv", tmp_path / "g", tmp_path / "jdk",
                   run=_runner(SimpleNamespace(returncode=0, stdout="  Scope: Local config\n"), calls))
    assert calls[1] == ["claude", "mcp", "remove", "pyghidra-mcp", "-s", "local"] and calls[2][2] == "add"


def test_setup_failure_is_recorded_not_raised_and_doctor_reports_it(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "find_java_home", lambda: None)
    result = G.ensure_ghidra(tmp_path, "/bin/uv", tmp_path / "home")
    assert result["installed"] is False and "Java 21+" in result["error"]
    status = ghidra_status(tmp_path / ".metis-state" / "ghidra.json")
    assert status["installed"] is False and "Java 21+" in status["error"]
    assert ghidra_status(tmp_path / "missing.json")["installed"] is False


def test_setup_reuses_a_matching_ghidra_install_dir(tmp_path, monkeypatch):
    install = _fake_ghidra(tmp_path / "tools", G.native_platform())
    monkeypatch.setenv("GHIDRA_INSTALL_DIR", str(install))
    monkeypatch.setattr(G, "find_java_home", lambda: tmp_path / "jdk")
    monkeypatch.setattr(G, "register_mcp", lambda *args: "kept existing registration (User config)")
    result = G.ensure_ghidra(tmp_path, "/bin/uv")
    assert result["install_dir"] == str(install) and result.get("error") is None
    status = ghidra_status(tmp_path / ".metis-state" / "ghidra.json")
    assert status["installed"] is True and status["version"] == G.GHIDRA_VERSION
    assert status["decompiler"] is (G.native_platform() is not None)


def test_doctor_does_not_trust_a_stale_record(tmp_path):
    state = tmp_path / "ghidra.json"
    state.write_text(json.dumps({"version": G.GHIDRA_VERSION, "install_dir": str(tmp_path / "gone")}))
    assert ghidra_status(state)["installed"] is False


def test_setup_exposes_the_opt_out_flag():
    result = subprocess.run(["python3", str(ROOT / "scripts" / "setup.py"), "--help"],
                            capture_output=True, text=True, check=True)
    assert "--no-ghidra" in result.stdout and "--ghidra-dir" in result.stdout


def test_download_enforces_an_overall_deadline(tmp_path):
    ticks = iter([0.0, 10.0, 31.0])  # start, after chunk 1, after chunk 2

    class Slow(_Response):
        def read(self, size=-1):
            return super().read(4)

    def open_url(url, timeout):
        assert timeout == 5  # per-operation bound is the stall limit, not the whole deadline
        return Slow(b"slow-but-steady-stream")
    with pytest.raises(TimeoutError, match="within 30 seconds"):
        G.download_verified("https://example.test/g.zip", tmp_path / "g.zip", "0" * 64, timeout=30,
                            stall=5, opener=open_url, clock=lambda: next(ticks))
    assert not (tmp_path / "g.zip").exists() and not (tmp_path / "g.zip.part").exists()


def test_relative_ghidra_dir_is_resolved_against_the_caller(tmp_path, monkeypatch):
    caller = tmp_path / "caller"
    caller.mkdir()
    (tmp_path / "checkout").mkdir()
    monkeypatch.chdir(caller)
    monkeypatch.delenv("GHIDRA_INSTALL_DIR", raising=False)
    monkeypatch.setattr(G, "find_java_home", lambda: None)
    result = G.ensure_ghidra(tmp_path / "checkout", "/bin/uv", Path("rel/ghidra"))
    assert result["home"] == str(caller.resolve() / "rel" / "ghidra")
    monkeypatch.setenv("METIS_GHIDRA_DIR", "env/ghidra")
    assert G.ensure_ghidra(tmp_path / "checkout", "/bin/uv")["home"] == str(caller.resolve() / "env" / "ghidra")


def test_interrupted_download_is_recorded_not_raised(tmp_path, monkeypatch):
    import http.client

    class Truncated(_Response):
        def read(self, size=-1):
            raise http.client.IncompleteRead(b"partial", 10)

    real = G.ensure_ghidra_files
    monkeypatch.setattr(G, "find_java_home", lambda: tmp_path / "jdk")
    monkeypatch.setattr(G, "ensure_ghidra_files",
                        lambda home: real(home, opener=lambda url, timeout: Truncated(b"")))
    result = G.ensure_ghidra(tmp_path, "/bin/uv", tmp_path / "home")
    assert result["installed"] is False
    assert "IncompleteRead" in result["error"]
    assert json.loads((tmp_path / ".metis-state" / "ghidra.json").read_text())["error"] == result["error"]
    assert not list((tmp_path / "home").glob("*.part"))


def test_project_dir_avoids_dot_prefixed_parts(tmp_path, monkeypatch):
    monkeypatch.delenv("METIS_GHIDRA_PROJECT_DIR", raising=False)
    assert G.project_dir_for(tmp_path) == (tmp_path / "ghidra-projects").resolve()
    monkeypatch.setenv("METIS_GHIDRA_PROJECT_DIR", str(tmp_path / ".metis-state" / "ghidra"))
    with pytest.raises(ValueError, match="dot-prefixed"):
        G.project_dir_for(tmp_path)
    monkeypatch.setenv("METIS_GHIDRA_PROJECT_DIR", str(tmp_path / "elsewhere"))
    assert G.project_dir_for(tmp_path) == (tmp_path / "elsewhere").resolve()
