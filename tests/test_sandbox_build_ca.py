"""`metis sandbox build --ca-cert` hands a proxy CA to the image build as a secret only."""
import pytest

from metis.core import ctf_sandbox

CERT = b"-----BEGIN CERTIFICATE-----\nMIIBsynthetic\n-----END CERTIFICATE-----\n"


def _fake_engine(monkeypatch):
    calls = []

    class Done:
        def __init__(self, stdout=""):
            self.returncode, self.stdout = 0, stdout

    def fake_run(command, **kwargs):
        calls.append(command)
        if command[1:3] == ["image", "inspect"]:
            return Done(stdout="sha256:" + "b" * 64 + "\n")
        return Done()

    monkeypatch.setattr(ctf_sandbox, "engine_available", lambda engine: True)
    monkeypatch.setattr(ctf_sandbox.subprocess, "run", fake_run)
    return calls


def test_ca_cert_is_passed_as_build_secret(tmp_path, monkeypatch):
    calls = _fake_engine(monkeypatch)
    cert = tmp_path / "proxy-ca.crt"
    cert.write_bytes(CERT)
    result = ctf_sandbox.build_image(tmp_path / "state" / "metis.sqlite", platform=None, ca_cert=cert)
    build = next(command for command in calls if command[1] == "build")
    assert build[build.index("--secret") + 1] == "id=proxy_ca,src=" + str(cert.resolve())
    # The bundled context is unchanged, so the recorded digest still matches the repository.
    assert result["context_sha256"] == ctf_sandbox.context_digest()


def test_build_without_ca_cert_has_no_secret(tmp_path, monkeypatch):
    calls = _fake_engine(monkeypatch)
    ctf_sandbox.build_image(tmp_path / "state" / "metis.sqlite", platform=None)
    assert "--secret" not in next(command for command in calls if command[1] == "build")


@pytest.mark.parametrize("content", [b"not a certificate", CERT + b"-----BEGIN " + b"PRIVATE KEY-----\nx\n"])
def test_ca_cert_rejects_non_certificates_and_keys(tmp_path, monkeypatch, content):
    calls = _fake_engine(monkeypatch)
    cert = tmp_path / "proxy-ca.crt"
    cert.write_bytes(content)
    with pytest.raises(ValueError, match="PEM certificates"):
        ctf_sandbox.build_image(tmp_path / "state" / "metis.sqlite", platform=None, ca_cert=cert)
    assert not calls


def test_dockerfile_mounts_the_optional_secret_for_pip():
    dockerfile = (ctf_sandbox.ROOT / "sandbox" / "Dockerfile").read_text()
    assert dockerfile.startswith("# syntax=docker/dockerfile:1")
    assert "--mount=type=secret,id=proxy_ca,required=false" in dockerfile
