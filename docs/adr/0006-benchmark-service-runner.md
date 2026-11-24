# ADR 0006 — Isolated service runner for benchmark tasks (proposed)

Status: proposed, for review before implementation.

## Context

`metis benchmark intake` refuses `runtime: service` manifests ("service tasks
need the isolated service runner"). In the pinned NYU CTF Bench checkout, 129 of
the 194 test-split tasks are service tasks. The offline pool is used up: 43 tasks
are held out, 27 development tasks were used for practice, and 19 remain. The
cloud variance study (`docs/reports/nyu-cloud-variance-2026-11-25.md`) also showed
that the held-out offline set is saturated (41–42 of 43 solved every time). A
MUNIN comparison needs about 95 tasks per arm with mid-range solve rates. That
means service tasks have to become runnable.

A service task ships a compose file or a port in `challenge.json`. The server
holds the flag. The solver may reach it only over the network, the way a contest
player would.

## Decision

Add an operator-only runner. It starts one task's services in containers that
have no route to the internet or the host. It exposes exactly one declared port
on the host loopback and grants that endpoint to the task's run through the
existing grant paths. Solvers keep using `metis remote ...` and `metis web ...`.
They never get Docker access.

## Design

### Commands (operator / Daybreak only)

- `metis benchmark serve ROOT --manifests FILE --id ID --run RUN_ID`
  - Verifies the artifact and compose digests against the manifest.
  - Starts the services and grants the endpoint:
    - for `nc`: `RemoteSession.grant(run, "127.0.0.1", port, replace=True)`;
    - for `web`: `grant_origin(run, "http://127.0.0.1:PORT")`.
  - Prints the endpoint. The run's statement gets `{box}` and `{port}` filled in
    with that endpoint, instead of `(no server)`.
- `metis benchmark stop RUN_ID` tears everything down and revokes the grant.
  `metis codex recover RUN_ID` and run expiry do the same.
- Subagent briefs and `AGENTS.md` list both commands as Daybreak-only, next to
  `metis remote grant`.

### Containers and network

- Each run gets its own Docker network, `metis-svc-<run>`, created with
  `--internal`. Services on it have no egress and no published ports.
- A forwarder container is the only bridge. It uses the existing sandbox image
  (`socat`, or a small Python relay) and is attached to the internal network and
  to a normal bridge network.
  - It publishes `127.0.0.1:<ephemeral>` and forwards to `<service alias>:<port>`
    and nothing else.
  - This also works on Docker Desktop and OrbStack, where container IPs are not
    reachable from the host.
- Each service container runs with:
  - no host mounts (the `drop_docker_socket` override plus every other volume);
  - no `privileged`, `cap_add`, `devices`, host network, PID or IPC namespace
    (the importer already refuses the first three);
  - `--security-opt=no-new-privileges`, `--pids-limit`, `--memory`/`--memory-swap`
    and `--cpus` bounds;
  - read-only root with a tmpfs `/tmp` when the service still works that way;
    otherwise writable, recorded per task.
- Labels `metis.run=<run>` and `metis.role=service|forwarder` drive cleanup. A row
  in a `service_workers` table (same pattern as `sandbox_workers`) lets
  `recover` find leftovers after a crash.

### Compose handling

METIS does not run `docker compose up` on the upstream file. It parses a small
subset and refuses anything else:

- Supported: `services.<name>.image | build (context, dockerfile)`, `ports`
  (container side only), `environment`, `command`, `entrypoint`, `expose`,
  network aliases.
- Refused: `volumes` other than the Docker socket (which is dropped),
  `privileged`, `cap_add`, `devices`, `network_mode`, `pid`, `ipc`, `extra_hosts`,
  `secrets`, `configs`, and unknown keys.
- Multi-service tasks (for example web + database) share the internal network.
  Only the declared challenge port is forwarded.

### Images

- `image:` references are pulled and pinned by digest at first use. The digest is
  recorded in the run's evidence.
- `build:` contexts are built from the verified checkout. Building runs upstream
  `RUN` steps with network access, which is needed for package installs.
  - Treat builds as untrusted code: no build secrets, no host mounts, and the
    build happens only on the operator's command.
  - In the cloud screening setup, builds run in the disposable session container.
  - `--ca-cert` is passed the same way as for `metis sandbox build`.

### Answer protection

- The flag stays inside the service image and container. Solvers have no Docker
  access, and the runner never prints container logs, `inspect` output or
  environment variables.
- Verification is unchanged: `metis codex submit` against the intake commitment.
- Held-out isolation is unchanged. Serving does not change a run's split or its
  frozen cards.

## Rollout

1. Implement the compose subset parser and translator with unit tests on
   synthetic compose files, including every refused key.
2. Add an integration test with a toy TCP service and a toy HTTP service. It is
   skipped without a container engine.
3. Pilot on cloud with 5 NYU service tasks (2 nc, 2 web, 1 multi-service). Record
   which tasks need a writable root or extra capabilities.
4. Screen the whole service pool twice, as was done for the offline pool. Keep the
   tasks whose solve rate is neither 0 nor 1 for the MUNIN comparison.

## Open questions

- Should services that need `cap_add` or `privileged` (now refused at import)
  stay excluded? Proposal: yes, and report the count.
- Should the cloud screening build images from source, or only use upstream
  prebuilt images? Proposal: prebuilt only where they exist, because builds are
  slow and pull from many networks.
- Should a respawn on crash be automatic, or only through `serve` again?
  Proposal: manual, so the evidence stays simple.
