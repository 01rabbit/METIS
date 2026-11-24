"""Issue #175: an output cap is not reported as a damaged archive; derive unpacks typical distributions."""
import bz2
import gzip
import io
import tarfile

import pytest

from metis.core.codex_session import CodexSession
from metis.core.ctf_artifacts import inspect_bytes


def _tar_gz(size: int) -> bytes:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as archive:
        payload = bytes(range(256)) * (size // 256)
        info = tarfile.TarInfo("dist/app.py")
        info.size = len(payload)
        archive.addfile(info, io.BytesIO(payload))
    return gzip.compress(raw.getvalue())


def test_cap_and_truncation_have_distinct_messages():
    blob = _tar_gz(120_000)
    with pytest.raises(ValueError, match=r"exceeds max_bytes=65536; the input is not damaged.*1048576"):
        inspect_bytes(blob, "gzip", {})
    assert inspect_bytes(blob, "gzip", {"max_bytes": 1_048_576})["size"] > 120_000
    with pytest.raises(ValueError, match="truncated: no end-of-stream"):
        inspect_bytes(blob[: len(blob) // 2], "gzip", {"max_bytes": 1_048_576})
    with pytest.raises(ValueError, match="exceeds the 1048576-byte decode limit"):
        inspect_bytes(gzip.compress(b"\0" * 2_000_000), "gzip", {"max_bytes": 1_048_576})
    with pytest.raises(ValueError, match="bzip2 output exceeds max_bytes=65536"):
        inspect_bytes(bz2.compress(b"a" * 100_000), "bzip2", {})


def test_derive_unpacks_a_typical_distribution_without_options(tmp_path):
    archive = tmp_path / "chal.tar.gz"
    archive.write_bytes(_tar_gz(120_000))
    session = CodexSession(tmp_path / "state" / "metis.sqlite")
    run_id = session.intake(title="Distribution", description="decode", paths=[archive])["run_id"]
    name = session.context(run_id)["challenge"]["artifacts"][0]
    derived = session.derive(run_id, name, "gzip")
    assert derived["ok"], derived
    listing = session.artifact(run_id, derived["artifact"], "tar_list")
    assert listing["ok"] and "dist/app.py" in str(listing["result"])
