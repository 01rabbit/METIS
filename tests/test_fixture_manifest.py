"""Synthetic, non-security fixtures for offline evaluation integrity."""
import pytest

from metis.evaluation.fixture_manifest import (
    freeze,
    manifest_digest,
    reconcile,
    validate_inputs,
)


def test_manifest_is_order_independent() -> None:
    first = freeze([("b", b"two"), ("a", b"one")])
    second = freeze([("a", b"one"), ("b", b"two")])
    assert first == second
    assert manifest_digest(first) == manifest_digest(second)
    validate_inputs(first, [("a", b"one"), ("b", b"two")])


@pytest.mark.parametrize("inputs", [
    [],
    [("a", b"one"), ("a", b"two")],
    [("", b"one")],
    [(" a", b"one")],
])
def test_invalid_manifest(inputs: list[tuple[str, bytes]]) -> None:
    with pytest.raises(ValueError):
        freeze(inputs)


@pytest.mark.parametrize("inputs", [
    [("a", b"changed")],
    [("a", b"one"), ("b", b"extra")],
    [("b", b"one")],
    [],
])
def test_changed_inputs(inputs: list[tuple[str, bytes]]) -> None:
    with pytest.raises(ValueError):
        validate_inputs(freeze([("a", b"one")]), inputs)


def test_reconcile_explicit_exclusion() -> None:
    reconcile(freeze([("a", b"one"), ("b", b"two")]), ["a"], {"b": "invalid fixture"})


@pytest.mark.parametrize(("evaluated", "exclusions"), [
    (["a", "a"], {}),
    ([], {}),
    (["a"], {"a": "duplicate"}),
    (["a", "unknown"], {}),
    ([], {"a": " "}),
])
def test_reconcile_rejects_inconsistent_coverage(
    evaluated: list[str], exclusions: dict[str, str]
) -> None:
    with pytest.raises(ValueError):
        reconcile(freeze([("a", b"one")]), evaluated, exclusions)
