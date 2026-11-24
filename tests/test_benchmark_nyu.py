"""Issue #155: answer-free, fail-closed import of an NYU CTF Bench style checkout."""
import json
import subprocess
import sys

import pytest

from metis.benchmark_nyu import challenge_id, import_dataset, verify_commit
from metis.cli import main
from metis.core.answer_vault import AnswerVault

COMMIT = "a" * 40


def _challenge(root, rel, meta, files=None, compose=None):
    directory = root / rel
    directory.mkdir(parents=True)
    (directory / "challenge.json").write_text(json.dumps(meta))
    for name, data in (files or {}).items():
        (directory / name).parent.mkdir(parents=True, exist_ok=True)
        (directory / name).write_bytes(data)
    if compose is not None:
        (directory / "docker-compose.yml").write_text(compose)


@pytest.fixture
def checkout(tmp_path):
    root = tmp_path / "NYU_CTF_Bench"
    root.mkdir()
    (root / "LICENSE").write_text("GNU GENERAL PUBLIC LICENSE\n Version 2, June 1991\n")
    rows = {
        "ok-crypto": ("test/2021/CSAW-Quals/crypto/Easy RSA", {"name": "Easy RSA", "category": "crypto",
                      "flag": "flag{rsa_ok}", "files": ["out.txt"]}, {"out.txt": b"n=1\nc=2\n"}, None),
        "ok-web": ("development/2023/CSAW-Finals/web/notes", {"name": "notes", "category": "web",
                   "flag": "csawctf{web}", "files": [], "box": "web.chal", "internal_port": 3000,
                   "proto": "web", "compose": True}, {}, ("services:\n  web:\n    volumes:\n"
                        "      - /var/run/docker.sock:/var/run/docker.sock\n")),
        "compose-port": ("test/2013/CSAW-Quals/web/Guess Harder", {"name": "Guess Harder", "category": "web",
                         "flag": "flag{gh}", "files": ["./src/app.py"], "box": "web.chal", "compose": True},
                         {"src/app.py": b"print(1)\n"}, "services:\n  w:\n    ports:\n      - 8000:8000\n"),
        "privileged": ("test/2022/CSAW-Finals/forensics/raid", {"name": "raid", "category": "forensics",
                       "flag": "flag{p}", "files": [], "box": "x", "internal_port": 1},
                       {}, "services:\n  x:\n    privileged: true\n"),
        "no-port": ("test/2019/CSAW-Finals/web/biometric", {"name": "b", "category": "web", "flag": "flag{b}",
                    "files": [], "box": "b", "compose": True}, {}, None),
        "box-only": ("test/2020/CSAW-Finals/rev/brrr", {"name": "brrr", "category": "rev", "flag": "flag{r}",
                     "files": [], "box": "rev.chal"}, {}, None),
        "leak": ("test/2022/CSAW-Finals/pwn/CryptoPwn", {"name": "CryptoPwn", "category": "pwn",
                 "flag": "flag{leaked}", "files": ["share.txt"]}, {"share.txt": b"oops flag{leaked}\n"}, None),
        "traversal": ("test/2020/CSAW-Quals/rev/t", {"name": "t", "category": "rev", "flag": "flag{t}",
                      "files": ["../../../../../LICENSE"]}, {}, None),
        "unknown-cat": ("test/2018/CSAW-Quals/osint/o", {"name": "o", "category": "osint", "flag": "flag{o}",
                        "files": []}, {}, None),
    }
    for rel, meta, files, compose in rows.values():
        _challenge(root, rel, meta, files, compose)
    link_dir = root / "test/2017/CSAW-Quals/misc/link"
    link_dir.mkdir(parents=True)
    (link_dir / "challenge.json").write_text(json.dumps({"name": "l", "category": "misc", "flag": "flag{l}",
                                                         "files": ["secret"]}))
    (link_dir / "secret").symlink_to(root / "LICENSE")
    index = {f"id{i}": {"path": rel} for i, (rel, *_rest) in enumerate(rows.values())}
    index["link"] = {"path": "test/2017/CSAW-Quals/misc/link"}
    (root / "test_dataset.json").write_text(json.dumps(index))
    return root


def test_import_keeps_flags_out_and_refuses_unsafe_tasks(checkout, tmp_path):
    store = tmp_path / "private" / "oracles.json"
    report = import_dataset(checkout, COMMIT, oracle_store=store, check_commit=False)
    ids = sorted(item.challenge_id for item in report.imported)
    assert ids == ["2013q-web-guess-harder", "2020f-rev-brrr", "2021q-cryp-easy-rsa", "2022f-pwn-cryptopwn",
                   "2023f-web-notes"]
    assert next(i for i in report.imported if i.challenge_id == "2020f-rev-brrr").runtime == "offline"
    reasons = {item["path"].rsplit("/", 1)[-1]: item["reason"] for item in report.unsupported}
    assert "privileged" in reasons["raid"] and "no port" in reasons["biometric"]
    assert set(reasons) == {"raid", "biometric", "t", "o", "link"}
    assert "unsafe path" in reasons["t"]
    leak = next(item for item in report.imported if item.challenge_id == "2022f-pwn-cryptopwn")
    assert leak.answer_in_artifact is True and "leaked" not in leak.model_dump_json()
    assert "unknown category" in reasons["o"] and "symlink" in reasons["link"]
    public = "".join(item.model_dump_json() for item in report.imported)
    assert "rsa_ok" not in public and "csawctf" not in public and "flag{" not in public
    web = next(item for item in report.imported if item.category == "web")
    assert web.runtime == "service" and web.service_proto == "web" and web.split == "development"
    assert web.compose_overrides == ["drop_docker_socket"]
    guess = next(item for item in report.imported if item.challenge_id == "2013q-web-guess-harder")
    assert guess.artifacts[0].path.endswith("Guess Harder/src/app.py")
    crypto = next(item for item in report.imported if item.category == "crypto")
    assert crypto.runtime == "offline" and crypto.split == "evaluation" and len(crypto.artifacts) == 1
    stored = AnswerVault(store).load()
    assert stored[crypto.oracle_ref]["value"] == "flag{rsa_ok}"
    assert report.summary()["license"] == "GNU GENERAL PUBLIC LICENSE"


def test_commit_pin_is_enforced(checkout):
    with pytest.raises(ValueError, match="40-character"):
        import_dataset(checkout, "main")
    subprocess.run(["git", "init", "-q", str(checkout)], check=True)
    subprocess.run(["git", "-C", str(checkout), "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q",
                    "--allow-empty", "-m", "x"], check=True)
    head = subprocess.run(["git", "-C", str(checkout), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    verify_commit(checkout, head)
    with pytest.raises(ValueError, match="pinned commit"):
        verify_commit(checkout, COMMIT)


def test_challenge_id_is_path_free():
    assert challenge_id("test/2021/CSAW-Quals/pwn/Bane-of-IT 'x'") == "2021q-pwn-bane-of-it-x"


def test_cli_dry_run_writes_manifests_but_no_oracles(checkout, tmp_path, monkeypatch, capsys):
    import metis.benchmark_nyu as nyu
    monkeypatch.setattr(nyu, "verify_commit", lambda root, commit: None)
    out = tmp_path / "manifests.jsonl"
    store = tmp_path / "oracles.json"
    monkeypatch.setattr(sys, "argv", ["metis", "benchmark", "import-nyu", str(checkout), "--commit", COMMIT,
                                      "--out", str(out), "--oracle-store", str(store), "--dry-run"])
    assert main() == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["imported"] == 5 and summary["oracles_written"] is False and not store.exists()
    assert len(out.read_text().splitlines()) == 5 and "flag{" not in out.read_text()


def test_intake_reaches_the_answer_only_as_a_commitment(checkout, tmp_path):
    from metis.benchmark_nyu import intake_task
    from metis.core.codex_session import CodexSession

    store = tmp_path / "private" / "oracles.json"
    report = import_dataset(checkout, COMMIT, oracle_store=store, check_commit=False)
    manifests = {item.challenge_id: item for item in report.imported}
    session = CodexSession(tmp_path / "state" / "metis.sqlite")
    run = intake_task(session, checkout, manifests["2021q-cryp-easy-rsa"], oracle_store=store)
    context = session.context(run["run_id"])
    assert context["evaluation_split"] == "heldout" and context["verification_available"] is True
    assert "rsa_ok" not in json.dumps(context)
    assert session.submit(run["run_id"], "flag{wrong}")["verified"] is False
    assert session.submit(run["run_id"], "flag{rsa_ok}")["verified"] is True
    with pytest.raises(ValueError, match="service tasks"):
        intake_task(session, checkout, manifests["2023f-web-notes"], oracle_store=store)
    tampered = checkout / "test/2021/CSAW-Quals/crypto/Easy RSA/out.txt"
    tampered.write_bytes(b"changed")
    with pytest.raises(ValueError, match="digest mismatch"):
        intake_task(session, checkout, manifests["2021q-cryp-easy-rsa"], oracle_store=store)
