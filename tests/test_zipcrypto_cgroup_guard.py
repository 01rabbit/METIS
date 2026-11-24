"""The ZipCrypto worker's isolation guard accepts cgroup v1 hosts with the same bounds as v2."""
from pathlib import Path

import pytest

from metis.core.ctf_zipcrypto_worker import _CGROUP_GUARD

GIB2 = 2147483648


def _guard():
    namespace: dict = {}
    exec(_CGROUP_GUARD, namespace)  # noqa: S102 - the guard ships as worker source text
    return namespace["cgroup_limits_ok"]


def _write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def _v2(root: Path, **overrides: str) -> None:
    files = {"cgroup.controllers": "cpu memory pids\n", "memory.max": f"{GIB2}\n",
             "memory.swap.max": f"{GIB2}\n", "cpu.max": "400000 100000\n", "pids.max": "128\n",
             "memory.events": "low 0\nhigh 0\nmax 0\noom 0\noom_kill 0\n"}
    files.update(overrides)
    _write(root, files)


def _v1(root: Path, *, swap_accounting: bool = True, cpu_dir: str = "cpu", **overrides: str) -> None:
    files = {"memory/memory.limit_in_bytes": f"{GIB2}\n",
             "memory/memory.oom_control": "oom_kill_disable 0\nunder_oom 0\noom_kill 0\n",
             f"{cpu_dir}/cpu.cfs_quota_us": "400000\n", f"{cpu_dir}/cpu.cfs_period_us": "100000\n",
             "pids/pids.max": "128\n"}
    if swap_accounting:
        files["memory/memory.memsw.limit_in_bytes"] = f"{GIB2}\n"
    files.update(overrides)
    _write(root, files)


def _meminfo(tmp_path: Path, swap_kb: int) -> Path:
    path = tmp_path / "meminfo"
    path.write_text(f"MemTotal:       16000000 kB\nSwapTotal:       {swap_kb} kB\n")
    return path


def test_v2_limits_still_required(tmp_path):
    ok = _guard()
    _v2(tmp_path / "good")
    assert ok(tmp_path / "good", _meminfo(tmp_path, 0))
    _v2(tmp_path / "unbounded", **{"memory.max": "max\n"})
    assert not ok(tmp_path / "unbounded", _meminfo(tmp_path, 0))


@pytest.mark.parametrize("cpu_dir", ["cpu", "cpu,cpuacct"])
def test_v1_with_docker_limits_is_accepted(tmp_path, cpu_dir):
    _v1(tmp_path, cpu_dir=cpu_dir)
    assert _guard()(tmp_path, _meminfo(tmp_path, 4000000))


@pytest.mark.parametrize("override", [
    {"memory/memory.limit_in_bytes": "9223372036854771712\n"},
    {"memory/memory.memsw.limit_in_bytes": "9223372036854771712\n"},
    {"memory/memory.oom_control": "oom_kill_disable 1\nunder_oom 0\n"},
    {"cpu/cpu.cfs_quota_us": "-1\n"},
    {"cpu/cpu.cfs_quota_us": "800000\n"},
    {"pids/pids.max": "max\n"},
])
def test_v1_without_bounds_is_rejected(tmp_path, override):
    _v1(tmp_path, **override)
    assert not _guard()(tmp_path, _meminfo(tmp_path, 0))


def test_v1_without_swap_accounting_needs_a_swapless_host(tmp_path):
    _v1(tmp_path, swap_accounting=False)
    ok = _guard()
    assert ok(tmp_path, _meminfo(tmp_path, 0))
    assert not ok(tmp_path, _meminfo(tmp_path, 4000000))


def test_missing_hierarchy_is_rejected(tmp_path):
    assert not _guard()(tmp_path / "absent", _meminfo(tmp_path, 0))
