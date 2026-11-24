"""Offline fail-closed tests for answer-free benchmark metadata."""

import pytest
from pydantic import ValidationError

from metis.benchmark_manifest import BenchmarkManifest

BASE = {
    "schema_version": 1,
    "challenge_id": "fixture-crypto-1",
    "dataset": "nyu-ctf-bench",
    "upstream_commit": "a" * 40,
    "category": "crypto",
    "split": "evaluation",
    "architecture": "any",
    "oracle_ref": "private://fixture-crypto-1",
    "artifacts": [{"path": "dist/challenge.zip", "sha256": "b" * 64}],
}


def test_valid_metadata_roundtrip() -> None:
    manifest = BenchmarkManifest.model_validate(BASE)
    assert BenchmarkManifest.model_validate_json(manifest.model_dump_json()) == manifest
    assert "flag" not in manifest.model_dump_json().lower()


@pytest.mark.parametrize(
    ("field", "bad"),
    [
        ("upstream_commit", "main"),
        ("upstream_commit", "a" * 39),
        ("oracle_ref", "flag{example}"),
        ("oracle_ref", "private://../secret"),
        ("oracle_ref", "private://x/../y"),
        ("challenge_id", "../escape"),
        ("split", "unknown"),
        ("architecture", "host"),
    ],
)
def test_bad_metadata_rejected(field: str, bad: str) -> None:
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate({**BASE, field: bad})


@pytest.mark.parametrize(
    "path",
    ["/etc/passwd", "../flag", "a/../flag", "a//b", "./foo", "a\\b", "a/./b"],
)
def test_unsafe_paths_rejected(path: str) -> None:
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate(
            {**BASE, "artifacts": [{"path": path, "sha256": "b" * 64}]}
        )


def test_duplicate_artifacts_rejected() -> None:
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate(
            {**BASE, "artifacts": BASE["artifacts"] * 2}
        )


def test_answer_and_unknown_keys_rejected() -> None:
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate({**BASE, "flag": "flag{hidden}"})
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate(
            {**BASE, "artifacts": [{"path": "a", "sha256": "b" * 64, "answer": "x"}]}
        )


def test_unpinned_or_unchecksummed_artifact_rejected() -> None:
    with pytest.raises(ValidationError):
        BenchmarkManifest.model_validate(
            {**BASE, "artifacts": [{"path": "a", "sha256": "missing"}]}
        )
