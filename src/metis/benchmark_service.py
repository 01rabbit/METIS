"""Isolated service runner for benchmark tasks (ADR 0006).

Operator-only. It starts one task's upstream services on a per-run Docker network
created with ``--internal`` (no egress, no published ports). A forwarder container
built from the METIS sandbox image is the only bridge: it publishes one port on the
host loopback and relays to the challenge service. The endpoint is then granted to
the run through the existing ``remote``/``web`` grant paths. Solvers never get Docker
access, and the runner never prints container logs, ``inspect`` output or
environment variables (the flag lives inside the service).

Upstream compose files are not run as-is. ``plan_services`` accepts a small subset
and refuses anything that would widen the container's reach.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

import yaml  # type: ignore[import-untyped]

from metis.benchmark_manifest import BenchmarkManifest

_COMPOSE_NAMES = ("docker-compose.yml", "docker-compose.yaml")
_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,62}$")
_ALIAS = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]{0,252}$")
_IMAGE = re.compile(r"^[a-z0-9][a-z0-9./_:@-]{0,254}$")
_ENV_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,127}$")
_DOCKER_SOCKET = "/var/run/docker.sock"
# Keys that are copied into `docker run` or only describe the service.
_SUPPORTED = {"image", "build", "ports", "expose", "environment", "command", "entrypoint", "networks",
              "hostname", "working_dir", "user", "tty", "stdin_open", "init", "volumes", "security_opt"}
# The runner always sets no-new-privileges; any other option (seccomp or AppArmor profiles,
# "unconfined") would change the container's confinement and is refused.
_SECURITY_OPT_OK = {"no-new-privileges", "no-new-privileges:true", "no-new-privileges=true"}
# Keys with no effect on isolation; accepted and ignored.
_IGNORED = {"container_name", "restart", "depends_on", "labels", "healthcheck", "logging", "stop_signal",
            "stop_grace_period", "platform", "deploy", "read_only", "mem_limit", "cpus", "pids_limit"}
_TOP_LEVEL = {"version", "services", "networks", "name"}
MEMORY = "1g"
CPUS = "2"
PIDS = 256
FORWARDER_SCRIPT = r"""
import os, socket, threading
target = (os.environ["METIS_TARGET_HOST"], int(os.environ["METIS_TARGET_PORT"]))
listener = socket.socket(); listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
listener.bind(("0.0.0.0", int(os.environ["METIS_LISTEN_PORT"]))); listener.listen(64)
def pump(src, dst):
    try:
        while data := src.recv(65536):
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
def serve(client):
    try:
        upstream = socket.create_connection(target, timeout=10)
    except OSError:
        client.close(); return
    upstream.settimeout(None)
    threading.Thread(target=pump, args=(client, upstream), daemon=True).start()
    pump(upstream, client)
while True:
    conn, _ = listener.accept()
    threading.Thread(target=serve, args=(conn,), daemon=True).start()
"""


@dataclass
class ServiceSpec:
    name: str
    image: str | None = None
    build_context: str | None = None
    dockerfile: str | None = None
    ports: list[int] = field(default_factory=list)
    environment: dict[str, str] = field(default_factory=dict)
    command: list[str] | None = None
    entrypoint: list[str] | None = None
    aliases: list[str] = field(default_factory=list)
    hostname: str | None = None
    working_dir: str | None = None
    user: str | None = None
    tty: bool = False
    stdin_open: bool = False
    init: bool = False


@dataclass
class ServicePlan:
    services: list[ServiceSpec]
    target: str
    port: int
    proto: str


def _words(value: Any, what: str) -> list[str] | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value.split()
    if isinstance(value, list) and all(isinstance(item, (str, int)) for item in value):
        return [str(item) for item in value]
    raise ValueError(f"unsupported {what} form")


def _port(value: Any) -> int:
    text = str(value).split("/")[0]
    container = text.rsplit(":", 1)[-1]
    if not container.isdigit() or not 0 < int(container) < 65536:
        raise ValueError(f"unsupported port entry {value!r}")
    return int(container)


def _service(name: str, raw: Any, context_root: PurePosixPath) -> ServiceSpec:
    if not _NAME.fullmatch(name) or not isinstance(raw, dict):
        raise ValueError(f"invalid service {name!r}")
    unknown = set(raw) - _SUPPORTED - _IGNORED
    if unknown:
        raise ValueError(f"service {name!r} uses unsupported keys: {', '.join(sorted(unknown))}")
    spec = ServiceSpec(name=name)
    if "image" in raw:
        if not isinstance(raw["image"], str) or not _IMAGE.fullmatch(raw["image"]):
            raise ValueError(f"service {name!r} has an invalid image")
        spec.image = raw["image"]
    build = raw.get("build")
    if build is not None:
        context, dockerfile = (build, None) if isinstance(build, str) else (
            (build.get("context", "."), build.get("dockerfile")) if isinstance(build, dict)
            and set(build) <= {"context", "dockerfile"} else (None, None))
        if not isinstance(context, str):
            raise ValueError(f"service {name!r} has an unsupported build section")
        joined = PurePosixPath(context_root, context)
        if context.startswith("/") or ".." in PurePosixPath(context).parts:
            raise ValueError(f"service {name!r} build context leaves the challenge directory")
        spec.build_context = joined.as_posix()
        if dockerfile is not None:
            if not isinstance(dockerfile, str) or dockerfile.startswith("/") or ".." in PurePosixPath(dockerfile).parts:
                raise ValueError(f"service {name!r} has an invalid dockerfile path")
            spec.dockerfile = dockerfile
    if spec.image is None and spec.build_context is None:
        raise ValueError(f"service {name!r} has neither image nor build")
    for key in ("ports", "expose"):
        entries = raw.get(key) or []
        if not isinstance(entries, list):
            raise TypeError(f"service {name!r} {key} must be a list")
        spec.ports += [_port(item) for item in entries]
    environment = raw.get("environment") or {}
    if isinstance(environment, list):
        environment = {str(item).partition("=")[0]: str(item).partition("=")[2] for item in environment}
    if not isinstance(environment, dict) or not all(_ENV_KEY.fullmatch(str(key)) for key in environment):
        raise ValueError(f"service {name!r} has an invalid environment")
    spec.environment = {str(key): "" if value is None else str(value) for key, value in environment.items()}
    command = raw.get("command")
    spec.command = (["/bin/sh", "-c", command] if isinstance(command, str)
                    else _words(command, "command"))
    entrypoint = raw.get("entrypoint")
    spec.entrypoint = _words(entrypoint, "entrypoint")
    networks = raw.get("networks") or {}
    if isinstance(networks, dict):
        for entry in networks.values():
            if entry is None:
                continue
            if not isinstance(entry, dict) or not set(entry) <= {"aliases"}:
                raise ValueError(f"service {name!r} uses unsupported network options")
            aliases = entry.get("aliases") or []
            if not isinstance(aliases, list) or not all(isinstance(a, str) and _ALIAS.fullmatch(a) for a in aliases):
                raise ValueError(f"service {name!r} has invalid network aliases")
            spec.aliases += aliases
    elif not isinstance(networks, list):
        raise TypeError(f"service {name!r} has invalid networks")
    for volume in raw.get("volumes") or []:
        source = volume.get("source") if isinstance(volume, dict) else str(volume).split(":", 1)[0]
        if source != _DOCKER_SOCKET:
            raise ValueError(f"service {name!r} mounts {source!r}; only the docker socket is dropped")
    security = raw.get("security_opt") or []
    if not isinstance(security, list) or any(str(item) not in _SECURITY_OPT_OK for item in security):
        raise ValueError(f"service {name!r} sets security_opt beyond no-new-privileges")
    for key in ("hostname", "working_dir", "user"):
        value = raw.get(key)
        if value is not None:
            if not isinstance(value, (str, int)) or not re.fullmatch(r"[A-Za-z0-9_./:-]{1,128}", str(value)):
                raise ValueError(f"service {name!r} has an invalid {key}")
            setattr(spec, key, str(value))
    for key in ("tty", "stdin_open", "init"):
        if key in raw:
            setattr(spec, key, raw[key] is True)
    return spec


def plan_services(compose: dict[str, Any] | None, meta: dict[str, Any], challenge_path: str) -> ServicePlan:
    """Translate an upstream compose document (or a bare Dockerfile task) into a checked plan."""
    root = PurePosixPath(challenge_path)
    if compose is None:
        port = meta.get("internal_port") or meta.get("port")
        if port is None:
            raise ValueError("service task has neither a compose file nor a port")
        services = [ServiceSpec(name="challenge", build_context=root.as_posix(), ports=[_port(port)],
                                aliases=[meta["box"]] if isinstance(meta.get("box"), str)
                                and _ALIAS.fullmatch(meta["box"]) else [])]
    else:
        if not isinstance(compose, dict) or set(compose) - _TOP_LEVEL:
            raise ValueError("compose file uses unsupported top-level keys")
        raw_services = compose.get("services")
        if not isinstance(raw_services, dict) or not 1 <= len(raw_services) <= 8:
            raise ValueError("compose file must define one to eight services")
        services = [_service(name, raw, root) for name, raw in raw_services.items()]
    declared = meta.get("internal_port") or meta.get("port")
    port = _port(declared) if declared is not None else None
    box = meta.get("box") if isinstance(meta.get("box"), str) else None
    candidates = [s for s in services if (port is not None and port in s.ports)
                  or (box is not None and (box in s.aliases or box == s.name))]
    target = candidates[0] if candidates else (services[0] if len(services) == 1 else None)
    if target is None:
        raise ValueError("cannot tell which service is the challenge endpoint")
    if port is None:
        if not target.ports:
            raise ValueError("challenge service declares no port")
        port = target.ports[0]
    proto = str(meta["proto"]) if meta.get("proto") in {"nc", "web"} else (
        "web" if str(meta.get("category", "")).lower() == "web" else "nc")
    return ServicePlan(services=services, target=target.name, port=port, proto=proto)


def load_plan(root: Path, manifest: BenchmarkManifest) -> tuple[ServicePlan, dict[str, Any]]:
    """Read the verified upstream files for a service manifest."""
    from metis.benchmark_nyu import _inside

    if manifest.runtime != "service" or manifest.challenge_path is None:
        raise ValueError("manifest is not a service task with a recorded challenge path; re-run import-nyu")
    directory = _inside(root.resolve(), manifest.challenge_path)
    meta = json.loads((directory / "challenge.json").read_text(encoding="utf-8"))
    compose_file = next((directory / name for name in _COMPOSE_NAMES if (directory / name).is_file()), None)
    compose = None
    if compose_file is not None:
        data = compose_file.read_bytes()
        if manifest.compose_sha256 != hashlib.sha256(data).hexdigest():
            raise ValueError("compose file does not match the manifest digest")
        compose = yaml.safe_load(data.decode("utf-8"))
    elif manifest.compose_sha256 is not None:
        raise ValueError("compose file recorded in the manifest is missing")
    return plan_services(compose, meta, manifest.challenge_path), meta


def _label(run_id: str) -> str:
    return "metis.run=" + run_id


def service_run_args(spec: ServiceSpec, image: str, network: str, run_id: str) -> list[str]:
    """`docker run` arguments for one challenge service: internal network only, bounded, no mounts."""
    args = ["run", "-d", "--name", f"metis-svc-{run_id[:12]}-{spec.name}", "--network", network,
            "--network-alias", spec.name, "--label", _label(run_id), "--label", "metis.role=service",
            "--security-opt=no-new-privileges", f"--pids-limit={PIDS}", f"--memory={MEMORY}",
            f"--memory-swap={MEMORY}", f"--cpus={CPUS}", "--restart=no"]
    for alias in spec.aliases:
        args += ["--network-alias", alias]
    for key, value in spec.environment.items():
        args += ["-e", f"{key}={value}"]
    if spec.hostname:
        args += ["--hostname", spec.hostname]
    if spec.working_dir:
        args += ["--workdir", spec.working_dir]
    if spec.user:
        args += ["--user", spec.user]
    if spec.tty:
        args.append("-t")
    if spec.stdin_open:
        args.append("-i")
    if spec.init:
        args.append("--init")
    if spec.entrypoint is not None:
        args += ["--entrypoint", spec.entrypoint[0] if spec.entrypoint else ""]
    args.append(image)
    if spec.entrypoint and len(spec.entrypoint) > 1:
        args += spec.entrypoint[1:]
    if spec.command is not None:
        args += spec.command
    return args


def forwarder_run_args(sandbox_image: str, run_id: str, target: str, port: int) -> list[str]:
    """`docker run` arguments for the relay: loopback publish, read-only, no capabilities."""
    return ["run", "-d", "--name", f"metis-fwd-{run_id[:12]}", "--label", _label(run_id),
            "--label", "metis.role=forwarder", "--network", "bridge", "-p", f"127.0.0.1::{port}",
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65534:65534",
            "--pids-limit=64", "--memory=128m", "--cpus=0.5",
            "-e", f"METIS_TARGET_HOST={target}", "-e", f"METIS_TARGET_PORT={port}",
            "-e", f"METIS_LISTEN_PORT={port}", "--entrypoint", "python3", sandbox_image, "-I", "-c",
            FORWARDER_SCRIPT]


class ServiceRunner:
    """Start, track and stop the isolated services of benchmark runs."""

    def __init__(self, database: Path, *, engine: str = "docker", runner=None):
        if engine not in {"docker", "podman"}:
            raise ValueError("engine must be docker or podman")
        self.database, self.engine = database, engine
        self._run = runner or self._subprocess
        database.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(database) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS benchmark_services (
                run_id TEXT PRIMARY KEY, engine TEXT NOT NULL, network TEXT NOT NULL,
                host_port INTEGER, proto TEXT, endpoint TEXT, created REAL NOT NULL)""")

    def _subprocess(self, args: list[str], timeout: int = 900) -> str:
        from metis.core.ctf_sandbox import _engine_environment

        result = subprocess.run([self.engine, *args], capture_output=True, text=True, timeout=timeout,
                                env=_engine_environment(), check=False)
        if result.returncode != 0:
            # Never echo container output; the engine's own error is enough to diagnose.
            raise ValueError(f"{self.engine} {args[0]} failed: {result.stderr.strip()[-300:]}")
        return result.stdout.strip()

    def _image(self, spec: ServiceSpec, root: Path, run_id: str) -> str:
        """Prefer the upstream prebuilt image; build from the verified checkout only without one."""
        if spec.image is not None:
            try:
                self._run(["pull", spec.image])
                return self._run(["image", "inspect", "--format", "{{.Id}}", spec.image], 60)
            except ValueError:
                if spec.build_context is None:
                    raise
        from metis.benchmark_nyu import _inside

        assert spec.build_context is not None

        context = _inside(root.resolve(), spec.build_context)
        tag = f"metis-svc-{run_id[:12]}-{spec.name.lower()}:local"
        args = ["build", "-t", tag]
        if spec.dockerfile:
            args += ["-f", str(_inside(context, spec.dockerfile))]
        self._run([*args, str(context)], 3600)
        return self._run(["image", "inspect", "--format", "{{.Id}}", tag], 60)

    def serve(self, root: Path, manifest: BenchmarkManifest, run_id: str) -> dict[str, Any]:
        from metis.core.codex_session import CodexSession
        from metis.core.ctf_sandbox import load_config

        CodexSession(self.database).context(run_id)  # the run must exist
        with sqlite3.connect(self.database) as db:
            if db.execute("SELECT 1 FROM benchmark_services WHERE run_id=?", (run_id,)).fetchone():
                raise ValueError(f"services already running; stop them first: metis benchmark stop {run_id}")
        sandbox = load_config(self.database)
        if not sandbox or not sandbox.get("image"):
            raise ValueError("the forwarder uses the METIS sandbox image; run `metis sandbox build` first")
        plan, _meta = load_plan(root, manifest)
        network = f"metis-svc-{run_id[:12]}"
        images = {spec.name: self._image(spec, root, run_id) for spec in plan.services}
        with sqlite3.connect(self.database) as db:
            db.execute("INSERT INTO benchmark_services (run_id,engine,network,proto,created) VALUES (?,?,?,?,?)",
                       (run_id, self.engine, network, plan.proto, time.time()))
        try:
            self._run(["network", "create", "--internal", "--label", _label(run_id), network], 60)
            for spec in plan.services:
                self._run(service_run_args(spec, images[spec.name], network, run_id), 120)
            forwarder = f"metis-fwd-{run_id[:12]}"
            self._run(forwarder_run_args(sandbox["image"], run_id, plan.target, plan.port), 120)
            self._run(["network", "connect", network, forwarder], 60)
            published = self._run(["port", forwarder, f"{plan.port}/tcp"], 60).splitlines()[0]
            host_port = int(published.rsplit(":", 1)[1])
            endpoint = self._grant(run_id, plan.proto, host_port)
        except BaseException:
            self.stop(run_id)
            raise
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE benchmark_services SET host_port=?, endpoint=? WHERE run_id=?",
                       (host_port, endpoint, run_id))
        return {"run_id": run_id, "challenge_id": manifest.challenge_id, "proto": plan.proto,
                "endpoint": endpoint, "services": [spec.name for spec in plan.services],
                "images": images}

    def _grant(self, run_id: str, proto: str, port: int) -> str:
        if proto == "web":
            from metis.core.ctf_web import WebWorkflow

            url = f"http://127.0.0.1:{port}"
            WebWorkflow(self.database).attach_service(run_id, url)
            return url
        from metis.core.ctf_remote import RemoteWorkflow

        RemoteWorkflow(self.database).grant(run_id, "127.0.0.1", port, replace=True)
        return f"127.0.0.1:{port}"

    def stop(self, run_id: str) -> dict[str, Any]:
        """Remove every container and the network labelled for this run, then revoke the grant."""
        with sqlite3.connect(self.database) as db:
            row = db.execute("SELECT network, endpoint FROM benchmark_services WHERE run_id=?",
                             (run_id,)).fetchone()
        removed: list[str] = []
        try:
            ids = self._run(["ps", "-aq", "--filter", "label=" + _label(run_id)], 60).split()
            if ids:
                self._run(["rm", "-f", *ids], 120)
                removed = ids
            networks = self._run(["network", "ls", "-q", "--filter", "label=" + _label(run_id)], 60).split()
            if networks:
                self._run(["network", "rm", *networks], 60)
        except ValueError as exc:
            return {"run_id": run_id, "status": "unconfirmed", "reason": str(exc)[:300]}
        if row and row[1]:
            self._revoke(run_id, row[1])
        with sqlite3.connect(self.database) as db:
            db.execute("DELETE FROM benchmark_services WHERE run_id=?", (run_id,))
        return {"run_id": run_id, "status": "stopped", "containers_removed": len(removed)}

    def _revoke(self, run_id: str, endpoint: str) -> None:
        if endpoint.startswith("http://"):
            return  # web origins are scoped to the run and become unreachable once stopped
        host, port = endpoint.rsplit(":", 1)
        with sqlite3.connect(self.database) as db:
            db.execute("UPDATE remote_endpoints SET revoked=1 WHERE run_id=? AND host=? AND port=?",
                       (run_id, host, int(port)))
