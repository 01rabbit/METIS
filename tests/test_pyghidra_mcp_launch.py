import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pyghidra_mcp_launch", ROOT / "scripts" / "pyghidra_mcp_launch.py")
assert _spec and _spec.loader
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

# A child process that holds a lock until told to exit, like a running pyghidra-mcp would.
_HOLDER = """
import fcntl, os, sys
fd = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT, 0o600)
(fcntl.flock if sys.argv[2] == "flock" else fcntl.lockf)(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
print("held", flush=True)
sys.stdin.read()
"""


@pytest.fixture
def hold():
    holders: list[subprocess.Popen] = []

    def start(path: Path, kind: str) -> None:
        proc = subprocess.Popen([sys.executable, "-I", "-c", _HOLDER, str(path), kind],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        assert proc.stdout and proc.stdout.readline().strip() == "held"
        holders.append(proc)

    yield start
    for proc in holders:
        proc.communicate(timeout=10)


def test_first_slot_keeps_the_existing_project_name(tmp_path):
    name, fd = L.claim_slot(tmp_path)
    os.close(fd)
    assert name == "metis"


def test_a_slot_claimed_by_another_server_is_skipped(tmp_path, hold):
    hold(tmp_path / "metis.slot", "flock")
    name, fd = L.claim_slot(tmp_path)
    os.close(fd)
    assert name == "metis-2"


def test_a_project_ghidra_already_has_open_is_skipped(tmp_path, hold):
    # e.g. a server from an older registration, which never took a .slot claim
    hold(tmp_path / "metis.lock~", "lockf")
    name, fd = L.claim_slot(tmp_path)
    os.close(fd)
    assert name == "metis-2"


def test_a_stale_ghidra_lock_file_does_not_block_the_slot(tmp_path):
    (tmp_path / "metis.lock").write_text("#Ghidra Lock File\n")
    (tmp_path / "metis.lock~").write_text("")
    name, fd = L.claim_slot(tmp_path)
    os.close(fd)
    assert name == "metis"


def test_a_slot_is_free_again_once_its_holder_exits(tmp_path):
    name, fd = L.claim_slot(tmp_path)
    os.close(fd)
    again, fd = L.claim_slot(tmp_path)
    os.close(fd)
    assert name == again == "metis"


def test_all_slots_in_use_is_reported(tmp_path, hold):
    for index in range(1, 3):
        hold(tmp_path / f"{L.slot_name(index)}.slot", "flock")
    with pytest.raises(RuntimeError, match="all 2 Ghidra project slots"):
        L.claim_slot(tmp_path, max_slots=2)


def test_launcher_execs_the_server_with_the_chosen_project_and_keeps_the_claim(tmp_path):
    probe = (
        "import fcntl, os, sys\n"
        "fd = os.open(os.path.join(sys.argv[3], 'metis.slot'), os.O_RDWR)\n"
        "try:\n"
        "    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); held = 'free'\n"
        "except OSError:\n"
        "    held = 'claimed'\n"
        "print(' '.join(sys.argv[1:]), held)\n"
    )
    result = subprocess.run(
        [sys.executable, "-I", str(ROOT / "scripts" / "pyghidra_mcp_launch.py"),
         "--project-path", str(tmp_path), "--", sys.executable, "-I", "-c", probe, "server"],
        capture_output=True, text=True, timeout=30, check=True)
    assert result.stdout.split() == ["server", "--project-path", str(tmp_path), "--project-name", "metis",
                                     "claimed"]
    assert "using Ghidra project 'metis'" in result.stderr


def test_launcher_fails_cleanly_without_a_server_command(tmp_path):
    with pytest.raises(SystemExit):
        L.main(["--project-path", str(tmp_path)])
    with pytest.raises(SystemExit):
        L.main(["--project-path", str(tmp_path), "--"])

