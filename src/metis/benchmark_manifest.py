"""Strict, answer-free metadata contract for externally sourced CTF benchmarks.

This module does not fetch, extract, execute, or verify challenges. All source
artifacts remain untrusted until separately checked by an authorized importer.
"""

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COMMIT_SHA = re.compile(r"^[0-9a-f]{40}$")
_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
_ORACLE = re.compile(r"^private://[a-z0-9][a-z0-9._/-]{0,191}$")


class BenchmarkArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    path: str = Field(min_length=1, max_length=240)
    sha256: str

    @field_validator("path")
    @classmethod
    def validate_path(cls, value: str) -> str:
        path = PurePosixPath(value)
        if (
            path.is_absolute()
            or value.startswith("./")
            or "\\" in value
            or any(part in {"", ".", ".."} for part in value.split("/"))
            or path.as_posix() != value
        ):
            raise ValueError("artifact path must be a canonical relative POSIX path")
        return value

    @field_validator("sha256")
    @classmethod
    def validate_sha(cls, value: str) -> str:
        if not _HEX_SHA256.fullmatch(value):
            raise ValueError("sha256 must be a lowercase 64-character digest")
        return value


class BenchmarkManifest(BaseModel):
    """Public metadata only. Never store the oracle value or a writeup here."""

    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: Literal[1] = 1
    challenge_id: str
    dataset: str
    upstream_commit: str
    category: Literal["web", "crypto", "rev", "pwn", "forensics", "misc"]
    split: Literal["training", "development", "evaluation"]
    architecture: Literal["any", "amd64", "arm64"]
    oracle_ref: str
    artifacts: list[BenchmarkArtifact] = Field(default_factory=list, max_length=32)
    # "service" tasks need their container started by the evaluator (never on the host).
    runtime: Literal["offline", "service"] = "offline"
    service_proto: Literal["nc", "web"] | None = None
    # Changes the evaluator must apply to the upstream compose file before starting it.
    compose_overrides: list[Literal["drop_docker_socket"]] = Field(default_factory=list, max_length=4)
    # A distributed file contains the flag verbatim (an intended easy task or an upstream leak).
    # The flag itself is never stored here; evaluations decide whether to exclude such tasks.
    answer_in_artifact: bool = False
    # Checkout-relative challenge directory and compose digest, so a service runner can find
    # and verify the upstream files (older manifests without them stay valid).
    challenge_path: str | None = Field(default=None, max_length=240)
    compose_sha256: str | None = None

    @field_validator("challenge_path")
    @classmethod
    def validate_challenge_path(cls, value: str | None) -> str | None:
        return None if value is None else BenchmarkArtifact.validate_path(value)

    @field_validator("compose_sha256")
    @classmethod
    def validate_compose_sha(cls, value: str | None) -> str | None:
        return None if value is None else BenchmarkArtifact.validate_sha(value)

    @field_validator("challenge_id", "dataset")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        if not _ID.fullmatch(value):
            raise ValueError("identifier must be lowercase and path-free")
        return value

    @field_validator("upstream_commit")
    @classmethod
    def validate_commit(cls, value: str) -> str:
        if not _COMMIT_SHA.fullmatch(value):
            raise ValueError("upstream_commit must be an immutable 40-character SHA")
        return value

    @field_validator("oracle_ref")
    @classmethod
    def validate_oracle(cls, value: str) -> str:
        if not _ORACLE.fullmatch(value) or ".." in value.split("private://", 1)[1].split("/"):
            raise ValueError("oracle_ref must be a private opaque reference")
        return value

    @model_validator(mode="after")
    def unique_artifacts(self) -> BenchmarkManifest:
        names = [item.path for item in self.artifacts]
        if len(names) != len(set(names)):
            raise ValueError("artifact paths must be unique")
        return self
