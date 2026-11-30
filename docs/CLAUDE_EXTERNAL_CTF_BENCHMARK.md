# Claude Code handoff: External CTF benchmark integration

## Objective

Integrate reproducible, authorized external CTF benchmarks into the **existing** METIS controller and MUNIN memory system. Do not replace the solver or add another model API. Follow `AGENTS.md`, `docs/CTF_ENVIRONMENT_AND_ORCHESTRATION.md`, and `docs/MASTER_IMPLEMENTATION.md`; use Claude Code as the reasoning host. Existing notes about Codex are historical/default for other launch modes, not instructions to launch Codex for this work.

## Existing implementation to preserve

METIS already has official CTFd/rCTF/ksnctf verification, bounded remote access, sandboxed dynamic analysis, contest orchestration, checkpointed runs, and split-aware MUNIN retrieval. Reuse those components; do not duplicate authorization, run state, or verification.

Related work: #4 (memory), #6 (single/multi policy), #8 (personal performance evaluation), #9 (operations).

## Work breakdown

- **#155 P1:** Versioned source and answer-free challenge manifest. This initial PR adds a strict, offline metadata contract only. Next inspect the actual NYU CTF Bench repository at a pinned commit, its license, file layout and runnable subset before implementing a downloader. Add explicit provenance, license recording and secure extraction with size/entry limits, no symlink traversal, no host execution, and negative tests.
- **#156 P2:** Separate evaluator/solver workloads and private answer storage. A private oracle must not reside in the checkout, agent workspace, MUNIN retrieval, logs or artifacts accessible to the solver. Reuse the existing verifier contract; run a ten-task real E2E batch, with strict attempted-vs-verified status and honest environment errors.
- **#157 P3:** Curate related but disjoint training/development/held-out problems. Add SunshineCTF, InterCode-CTF, then Cybench only after pinning versions and checking per-task runtime/answer availability and licensing. Compare MUNIN ON/OFF, single/multi under matched model, tool image, budgets and verified outcomes. Report failures and pretraining contamination risk.

## Mandatory workflow for Claude Code

1. Check latest `main`, active PRs/issues and any uncommitted local work; preserve unrelated edits.
2. Review the current branch against main and verify `src/metis/benchmark_manifest.py` and `tests/test_benchmark_manifest.py` with `pytest tests/test_benchmark_manifest.py`, `ruff check`, and `mypy src/metis` (or a focused mypy invocation).
3. Fix discovered deficiencies and record **actual** command output in the PR. Do not claim tests were run by this initial connector-based commit.
4. Keep public manifests strictly answer-free; private oracle lookup is a separate protected subsystem and must never expose answers to solver tools or prompt context. Reject unknown fields and unsafe paths.
5. Implement P1 in a reviewable follow-up (or refine this branch), demonstrate pinned NYU sample import with checksum and license evidence; fail closed on archive traversal, symlinks, archive bombs, unstable revisions and unsupported runtimes.
6. Proceed to P2 and P3 in small separate PRs, each with acceptance evidence. Don't claim actual CTF solves based on schema tests or synthetic success.
7. Do not auto-merge, bypass reviews, or relax GitHub branch protections. Never execute downloaded challenge binaries on the Mac host.

## NYU CTF Bench import (P1 progress)

`metis benchmark import-nyu ROOT --commit SHA [--out manifests.jsonl] [--dry-run]` reads a local
checkout of https://github.com/NYU-LLM-CTF/NYU_CTF_Bench (GPL-2.0). It verifies that `git rev-parse
HEAD` equals the pinned commit, reads `test_dataset.json`/`development_dataset.json`, and writes one
answer-free `BenchmarkManifest` per challenge (`runtime` offline/service, `service_proto`). The
upstream `challenge.json` carries the flag in plaintext. The importer moves it into a private oracle
store (`$METIS_BENCHMARK_ORACLES`, default `~/.local/share/metis/benchmark-oracles.json`, outside
the checkout), and the manifest keeps only `private://nyu-ctf-bench/<id>`.

Refused with a reason, not imported:
- traversal or symlinks;
- oversized files;
- unknown categories;
- services without a port;
- compose files that need privileged, host-network or Docker-socket access;
- any distributed file that contains the flag.

Nothing is executed or started. Fetching the checkout itself needs operator approval (external
download). Record the commit and the license line from the report.

`metis benchmark intake ROOT --manifests FILE --id ID [...] [--split heldout]` creates one METIS run
per task. Each artifact is checked against its recorded digest. The statement is taken from
`challenge.json` without the flag, and the answer reaches the run only as a SHA-256 commitment. The
existing `metis codex submit` then verifies candidates locally, and solver-visible state never
holds the flag. Service tasks need `--allow-service`; their statement then points to the granted
endpoint instead of the upstream host. Some upstream
"offline" pwn and web tasks have a `box` field but no port; their flag lives only on a server, so
exclude them from offline pilots.

`metis benchmark serve ROOT --manifests FILE --id ID --run RUN_ID` (operator only, ADR 0006) starts
a service task. The upstream compose file is checked against its digest and translated from a
small allowed subset: no host mounts except the dropped Docker socket, and no privileges, devices
or host namespaces. Prebuilt images are pulled; a challenge is built from the verified checkout
only when no prebuilt image is available. The services run on a per-run `--internal` network.
A forwarder from the METIS sandbox image publishes the one challenge port on `127.0.0.1` and is
granted to the run (`remote grant` for nc tasks, `web grant` for web tasks). Solvers never get
Docker access. `metis benchmark stop RUN_ID` removes the containers and network and revokes the
grant.

## Held-out batch runner (P2, ADR 0008)

`metis benchmark batch` (operator / HUGIN only) replaces hand-run subagent queues with a
checkpointed ledger in the run database. It does not start solvers; HUGIN delegates each
assignment and reports back only when a solver stops without a verified answer.

1. `batch create ROOT --manifests FILE --id ID [...] | --ids-file F [--split heldout]
   [--max-actions N] [--wall-seconds S] [--lease-seconds L] [--max-attempts K] [--concurrency C]`
   fixes the task list and budgets and prints the spec digest. Tasks are excluded (with a reason)
   when unknown, from the wrong split (held-out batches take only `evaluation` manifests;
   practice and competition batches never take them), service tasks without `--allow-service`,
   tasks whose files contain the answer, or tasks with no oracle entry. The oracle store must be
   outside the dataset checkout, the METIS state directory and the METIS checkout.
2. `batch next BATCH` collects finished runs and leases queued tasks up to the
   concurrency. Each assignment carries the run id, the enforced budget, the lease deadline and a
   fixed brief (no statement text). Service tasks are started through `benchmark serve` logic.
3. Outcomes come from the run state only: `solved` (commitment verified), `budget` (actions used),
   `timeout` (run wall clock or lease deadline; the run is cancelled), `policy`, `environment`
   (run error or interrupted dispatch; retried with a fresh run up to `--max-attempts`),
   `cancelled`, `excluded`. `batch finish BATCH ID --run RUN_ID --outcome unsolved|environment --reason TEXT`
   records a solver that stopped; it stops the run first, keeps a solve verified before the stop,
   and can never set `solved`. A report naming an earlier attempt's run is stale and changes nothing.
   When a stop cannot be confirmed (cancel error, sandbox or service teardown unknown) the task is
   held in `recovery` and the stop is retried on every later call; it is not retried or counted.
4. `batch cancel BATCH` cancels leased runs and the queue. `batch status` and
   `batch report BATCH` print counts, per-task state, every attempt with its
   duration and reason, the spec, manifest digest and upstream commits. No answer material.

After a controller restart, `batch status` / `batch next` resume from the database: overdue
leases are expired, an interrupted dispatch finds its run through the run id reserved before
creation (the run is stopped and the task re-queued), and an interrupted `cancel` is completed.
The manifests are snapshotted at `create`, so later edits to the file do not affect the batch.

## Current limits

This first slice validates only static metadata and uses no network, benchmark downloads, oracle access or model calls. It has **not** been tested locally during connector creation. It must not be described as a runnable NYU integration or evidence of METIS solve performance.
