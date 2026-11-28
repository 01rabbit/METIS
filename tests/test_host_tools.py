import importlib.util
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("host_tools", ROOT / "scripts" / "host_tools.py")
assert _spec and _spec.loader
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def test_brew_installs_only_missing_items_one_by_one_and_reports_failures():
    calls: list = []
    present = {"nmap", "hashcat", "burp-suite"}

    def run(command, **kwargs):
        calls.append(command)
        if command[1] == "list":
            return SimpleNamespace(returncode=0 if command[3] in present else 1)
        return SimpleNamespace(returncode=1 if command[3] == "sage" else 0)

    result = H.install_packages(run=run, which=lambda name: "/opt/homebrew/bin/brew" if name == "brew" else None)
    formulae = [name for name in H.BREW_FORMULAE if name not in present]
    casks = [name for name in H.BREW_CASKS if name not in present]
    installs = [command for command in calls if command[1] == "install"]
    assert installs == [["/opt/homebrew/bin/brew", "install", "--formula", name] for name in formulae] + \
        [["/opt/homebrew/bin/brew", "install", "--cask", name] for name in casks]
    assert result["failed"] == ["sage"]
    assert result["installed"] == formulae + [name for name in casks if name != "sage"]
    assert "tunnelblick" in H.BREW_CASKS  # OpenVPN 2.6 client for contest VPNs


def test_linux_prints_the_apt_command_and_never_runs_sudo():
    def run(command, **kwargs):
        raise AssertionError(f"nothing may run on Linux: {command}")

    result = H.install_packages(run=run, which=lambda name: "/usr/bin/apt-get" if name == "apt-get" else None)
    assert result["manager"] == "apt"
    assert result["action_required"].startswith("sudo apt-get install -y ")
    assert "libcoap3-bin" in result["action_required"] and "mosquitto-clients" in result["action_required"]


def _git(head: str, calls: list):
    def run(command, **kwargs):
        calls.append(command)
        if command[0] == "git" and command[1] == "clone":
            (Path(command[-1]) / ".git").mkdir(parents=True)
        if command[-2:] == ["rev-parse", "HEAD"]:
            return SimpleNamespace(returncode=0, stdout=head + "\n")
        return SimpleNamespace(returncode=0, stdout="")
    return run


def test_jwt_tool_is_cloned_at_the_pinned_commit_and_wrapped(tmp_path):
    root = tmp_path / "checkout"
    (root / ".venv" / "bin").mkdir(parents=True)
    calls: list = []
    result = H.install_jwt_tool(root, tmp_path / "home", run=_git(H.JWT_TOOL_COMMIT, calls))
    assert calls[0][:2] == ["git", "clone"] and calls[0][3] == H.JWT_TOOL_REPO
    assert result["commit"] == H.JWT_TOOL_COMMIT
    wrapper = root / ".venv" / "bin" / "jwt_tool"
    assert wrapper.stat().st_mode & 0o111
    assert str(tmp_path / "home" / "jwt_tool" / "jwt_tool.py") in wrapper.read_text()
    assert f'HOME="{root / ".metis-state" / "jwt_tool"}"' in wrapper.read_text()


def test_jwt_tool_on_another_commit_is_moved_to_the_pin_or_rejected(tmp_path):
    root = tmp_path / "checkout"
    (root / ".venv" / "bin").mkdir(parents=True)
    (tmp_path / "home" / "jwt_tool" / ".git").mkdir(parents=True)
    calls: list = []
    with pytest.raises(RuntimeError, match="expected " + H.JWT_TOOL_COMMIT):
        H.install_jwt_tool(root, tmp_path / "home", run=_git("0" * 40, calls))
    assert ["git", "-C", str(tmp_path / "home" / "jwt_tool"), "fetch", "--quiet", "origin",
            H.JWT_TOOL_COMMIT] in calls
    assert not (root / ".venv" / "bin" / "jwt_tool").exists()


def test_host_tool_failures_are_reported_not_raised(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise subprocess.CalledProcessError(1, ["brew", "install"])

    monkeypatch.setattr(H, "install_packages", broken)
    result = H.ensure_host_tools(tmp_path, tmp_path / "home")
    assert "error" in result and "brew" in result["error"]


def _zip_bytes(entries: dict[str, bytes]) -> bytes:
    import io
    import zipfile
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        for name, data in entries.items():
            bundle.writestr(name, data)
    return buffer.getvalue()


class _Response:
    def __init__(self, payload: bytes):
        import io
        self.stream = io.BytesIO(payload)

    def read(self, size=-1):
        return self.stream.read(size)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_cyberchef_is_verified_then_unpacked(tmp_path, monkeypatch):
    import hashlib
    payload = _zip_bytes({"CyberChef_v.html": b"<html>", "assets/main.js": b"x"})
    monkeypatch.setattr(H, "CYBERCHEF_SHA256", hashlib.sha256(payload).hexdigest())
    result = H.install_cyberchef(tmp_path, opener=lambda url, timeout: _Response(payload))
    page = Path(result["cyberchef"])
    assert page.read_bytes() == b"<html>" and page.parent.name == H.CYBERCHEF_VERSION
    assert not (tmp_path / H.CYBERCHEF_ZIP).exists()
    # A second run reuses the unpacked page without downloading.
    assert H.install_cyberchef(tmp_path, opener=None) == result


def test_cyberchef_with_a_wrong_hash_is_rejected(tmp_path):
    payload = _zip_bytes({"CyberChef_v.html": b"<html>"})
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        H.install_cyberchef(tmp_path, opener=lambda url, timeout: _Response(payload))
    assert not (tmp_path / "cyberchef").exists()
