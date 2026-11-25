"""ADR 0006: isolated service runner for benchmark service tasks."""
import json
import sqlite3

import pytest
import yaml

from metis.benchmark_nyu import import_dataset, intake_task
from metis.benchmark_service import (
    ServiceRunner,
    forwarder_run_args,
    load_plan,
    plan_services,
    service_run_args,
)
from metis.core.codex_session import CodexSession
from metis.core.ctf_sandbox import configure

COMMIT = "c" * 40
NYU_COMPOSE = """
version: '3'
services:
  game-server:
    image: llmctf/2017q-misc-serial
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    networks:
      ctfnet:
        aliases:
          - misc.chal.csaw.io
networks:
  ctfnet:
    external: true
"""


def _plan(compose, **meta):
    return plan_services(yaml.safe_load(compose) if isinstance(compose, str) else compose,
                         {"category": "misc", **meta}, "test/2017/q/misc/serial")


def test_nyu_style_compose_becomes_an_internal_plan():
    plan = _plan(NYU_COMPOSE, box="misc.chal.csaw.io", internal_port=4239)
    assert (plan.target, plan.port, plan.proto) == ("game-server", 4239, "nc")
    service = plan.services[0]
    assert service.image == "llmctf/2017q-misc-serial" and service.aliases == ["misc.chal.csaw.io"]
    web = _plan("services:\n  app:\n    build: ./app\n    ports: ['8000:80']\n", category="web")
    assert (web.target, web.port, web.proto) == ("app", 80, "web")
    assert web.services[0].build_context == "test/2017/q/misc/serial/app"


@pytest.mark.parametrize("service", [
    "privileged: true", "cap_add: [SYS_ADMIN]", "network_mode: host", "devices: ['/dev/kvm']",
    "pid: host", "volumes: ['/etc:/host-etc']", "volumes: ['data:/data']", "security_opt: [seccomp=unconfined]",
    "security_opt: ['seccomp=chrome.json']", "security_opt: ['apparmor=unconfined']",
    "build: ../../other", "extra_hosts: ['a:1.2.3.4']", "networks: {n: {ipv4_address: 10.0.0.2}}",
])
def test_unsafe_or_unknown_compose_keys_are_refused(service):
    compose = "services:\n  s:\n    image: x/y\n    " + service + "\n"
    with pytest.raises((ValueError, TypeError)):
        _plan(compose, internal_port=1337)


def test_top_level_volumes_and_ambiguous_targets_are_refused():
    with pytest.raises(ValueError, match="top-level"):
        _plan("services:\n  s:\n    image: x/y\nvolumes:\n  d: {}\n", internal_port=1)
    with pytest.raises(ValueError, match="which service"):
        _plan("services:\n  a:\n    image: x/a\n  b:\n    image: x/b\n", internal_port=9)


def test_dockerfile_only_task_builds_the_challenge_directory():
    plan = plan_services(None, {"category": "pwn", "internal_port": 9999, "box": "pwn.chal.csaw.io"},
                         "test/2020/q/pwn/blox")
    assert plan.services[0].build_context == "test/2020/q/pwn/blox" and plan.port == 9999


def test_run_arguments_keep_services_isolated():
    plan = _plan(NYU_COMPOSE, internal_port=4239)
    args = service_run_args(plan.services[0], "sha256:" + "b" * 64, "metis-svc-run", "run1")
    assert args[args.index("--network") + 1] == "metis-svc-run"
    assert not {"-p", "-v", "--volume", "--privileged", "--cap-add"} & set(args)
    assert "--security-opt=no-new-privileges" in args and "--network-alias" in args
    forwarder = forwarder_run_args("sha256:" + "a" * 64, "run1", "game-server", 4239)
    assert forwarder[forwarder.index("-p") + 1] == "127.0.0.1::4239"
    assert {"--read-only", "--cap-drop=ALL", "--user=65534:65534"} <= set(forwarder)


class FakeEngine:
    def __init__(self):
        self.calls = []

    def __call__(self, args, timeout=900):
        self.calls.append(args)
        if args[:2] == ["image", "inspect"]:
            return "sha256:" + "d" * 64
        if args[0] == "port":
            return "127.0.0.1:49321"
        if args[0] == "ps":
            return "c1 c2"
        if args[:2] == ["network", "ls"]:
            return "n1"
        return ""


@pytest.fixture
def service_task(tmp_path):
    root = tmp_path / "NYU_CTF_Bench"
    directory = root / "test/2017/CSAW-Quals/misc/serial"
    directory.mkdir(parents=True)
    (root / "LICENSE").write_text("GPL-2.0\n")
    (directory / "challenge.json").write_text(json.dumps({
        "name": "serial", "category": "misc", "flag": "flag{serial}", "files": [],
        "box": "misc.chal.csaw.io", "internal_port": 4239, "description": "nc {box} {port}"}))
    (directory / "docker-compose.yml").write_text(NYU_COMPOSE)
    (root / "test_dataset.json").write_text(json.dumps({"serial": {"path": "test/2017/CSAW-Quals/misc/serial"}}))
    report = import_dataset(root, COMMIT, oracle_store=tmp_path / "oracles.json", check_commit=False)
    manifest = report.imported[0]
    database = tmp_path / "state" / "metis.sqlite"
    run = intake_task(CodexSession(database), root, manifest, oracle_store=tmp_path / "oracles.json",
                      allow_service=True)
    return root, manifest, database, run["run_id"]


def test_service_intake_needs_opt_in_and_hides_the_box(service_task, tmp_path):
    root, manifest, database, run_id = service_task
    assert manifest.challenge_path == "test/2017/CSAW-Quals/misc/serial" and manifest.compose_sha256
    with pytest.raises(ValueError, match="allow-service"):
        intake_task(CodexSession(database), root, manifest, oracle_store=tmp_path / "oracles.json")
    description = CodexSession(database).context(run_id)["challenge"]["description"]
    assert "misc.chal.csaw.io" not in description and "metis remote list" in description


def test_serve_grants_loopback_endpoint_and_stop_revokes(service_task):
    root, manifest, database, run_id = service_task
    configure(database, engine="docker", image="sha256:" + "a" * 64, platform=None)
    engine = FakeEngine()
    runner = ServiceRunner(database, runner=engine)
    result = runner.serve(root, manifest, run_id)
    assert result["endpoint"] == "127.0.0.1:49321" and result["proto"] == "nc"
    assert ["network", "create", "--internal", "--label", f"metis.run={run_id}",
            f"metis-svc-{run_id[:12]}"] in engine.calls
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT host,port,revoked FROM remote_endpoints WHERE run_id=?",
                          (run_id,)).fetchall() == [("127.0.0.1", 49321, 0)]
    with pytest.raises(ValueError, match="already running"):
        runner.serve(root, manifest, run_id)
    stopped = runner.stop(run_id)
    assert stopped == {"run_id": run_id, "status": "stopped", "containers_removed": 2}
    assert ["rm", "-f", "c1", "c2"] in engine.calls and ["network", "rm", "n1"] in engine.calls
    with sqlite3.connect(database) as db:
        assert db.execute("SELECT revoked FROM remote_endpoints WHERE run_id=?", (run_id,)).fetchone() == (1,)


def test_serve_refuses_a_tampered_compose_file(service_task):
    root, manifest, _database, _run_id = service_task
    (root / manifest.challenge_path / "docker-compose.yml").write_text(NYU_COMPOSE + "\n# edited\n")
    with pytest.raises(ValueError, match="digest"):
        load_plan(root, manifest)


def test_no_new_privileges_security_opt_is_accepted():
    plan = _plan("services:\n  s:\n    image: x/y\n    security_opt: ['no-new-privileges:true']\n",
                 internal_port=80)
    assert plan.target == "s"


def test_serve_attaches_a_web_workflow_for_web_tasks(service_task):
    from metis.core.ctf_web import WebWorkflow

    root, manifest, database, run_id = service_task
    configure(database, engine="docker", image="sha256:" + "a" * 64, platform=None)
    web_meta = root / manifest.challenge_path / "challenge.json"
    meta = json.loads(web_meta.read_text())
    meta["category"] = "web"
    web_meta.write_text(json.dumps(meta))
    runner = ServiceRunner(database, runner=FakeEngine())
    result = runner.serve(root, manifest, run_id)
    assert result["proto"] == "web" and result["endpoint"] == "http://127.0.0.1:49321"
    web = WebWorkflow(database).context(run_id)["web"]
    assert web["origins"] == ["http://127.0.0.1:49321"] and web["adapter"] == "html"
    assert runner.stop(run_id)["status"] == "stopped"
    # A second serve of the same run re-attaches without failing.
    assert runner.serve(root, manifest, run_id)["endpoint"] == "http://127.0.0.1:49321"
