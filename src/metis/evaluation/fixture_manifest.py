"""Offline fixture integrity checks; not an OS isolation boundary."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Fixture:
    """Metadata for immutable, answer-free input bytes."""

    task_id: str
    size: int
    sha256: str


def freeze(inputs: Iterable[tuple[str, bytes]]) -> tuple[Fixture, ...]:
    """Freeze trusted controller inputs, rejecting duplicate or empty IDs."""
    entries: dict[str, Fixture] = {}
    for task_id, payload in inputs:
        if not task_id or task_id != task_id.strip() or task_id in entries:
            raise ValueError("invalid or duplicate task ID")
        entries[task_id] = Fixture(
            task_id, len(payload), hashlib.sha256(payload).hexdigest()
        )
    if not entries:
        raise ValueError("empty fixture manifest")
    return tuple(entries[key] for key in sorted(entries))


def manifest_digest(manifest: tuple[Fixture, ...]) -> str:
    """Stable digest of the ordered fixture metadata."""
    data = [[entry.task_id, entry.size, entry.sha256] for entry in manifest]
    return hashlib.sha256(
        json.dumps(data, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    ).hexdigest()


def validate_inputs(
    expected: tuple[Fixture, ...], inputs: Iterable[tuple[str, bytes]]
) -> None:
    """Reject missing, additional, duplicate or changed input bytes."""
    if expected != freeze(inputs):
        raise ValueError("fixture manifest mismatch")


def reconcile(
    manifest: tuple[Fixture, ...],
    evaluated: Iterable[str],
    exclusions: Mapping[str, str],
) -> None:
    """Require every expected ID to have exactly one accounted-for outcome.

    An evaluated ID is not evidence of a successful solve. The independent
    verifier must establish outcomes separately.
    """
    expected = {entry.task_id for entry in manifest}
    if not expected or len(expected) != len(manifest):
        raise ValueError("invalid manifest")
    completed = tuple(evaluated)
    observed = set(completed)
    excluded = set(exclusions)
    if len(observed) != len(completed):
        raise ValueError("duplicate evaluation ID")
    if any(not reason.strip() for reason in exclusions.values()):
        raise ValueError("exclusion requires a reason")
    if observed & excluded or observed | excluded != expected:
        raise ValueError("evaluation coverage mismatch")
