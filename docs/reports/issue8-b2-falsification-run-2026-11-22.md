# Issue #8 B2: context-edge work-bound falsification run (2026-11-22)

## Purpose

This note records the first reproducible execution of the B2 context-edge
work-bound falsification harness pre-registered in the
[B2 instrumentation plan](issue8-b2-instrumentation-plan-2026-11-21.md) and
shipped in PR #149. It reports the measured graph-token work `M` against the
source-derived upper bound `B` for the pinned llama.cpp build on the public
decoder-only fixture, and the pass/fail verdict of the registered falsification
rule.

It is **evidence, not a capability claim**. No flag is flipped: the run keeps
`hard_token_budget_enforced` and `heldout_eligible` false, records only counts
and digests (answer-free), and does not by itself clear B2 or close Issue #8.
See *Scope and limits* below.

## What was run

Build (pinned, patch-verified; `scripts/build_llama_work_trace.sh`):

- source commit `b1b770d90d94cad9e9ea5b993bdbc383a522fb28`
- trace patch SHA-256 `c97500f6a98a2c34554953f82eb46ce6b39d1b82581fa1aef65b197090dd1c4c`
- trace binary SHA-256 `e030be12ab42a691ee6ef1732f2958218e3136ab0b9d5e630379873443249c37`
- model fixture `stories260K.gguf` SHA-256
  `270cba1bd5109f42d03350f60406024560464db173c0e387d91f0426d3bd256d`

Command:

```sh
PYTHONPATH=. .venv/bin/python scripts/run_llama_work_trace.py \
    --context-edge --falsify-bound --output <new 0600 path> \
    /path/to/build/bin/llama-server \
    /path/to/stories260K.gguf
```

Profile: `--ctx-size 4096`, edge offsets `0,1,8`, `n_predict 3`, seed
`20261121`. Platform: Darwin arm64, CPU-only build.

## The bound

The measured quantity is `M = requests.graph_positions`, the total token
positions passed to `graph_compute` across every attempt of the single request
(so failed-decode and server-batch-retry work is included). The upper bound is

```
B = effective_n_ctx * (n_predict + 1)
```

computed from the **effective per-slot context the server reports on `/props`**,
not the launched `--ctx-size`. In this run the server reported
`effective_n_ctx = 2048` under a requested `--ctx-size 4096`; `B` tracks the
context the server actually enforces (`2048 * (3 + 1) = 8192`), so a clamped
context never inflates the bound. This reproduces, and resolves the handling of,
the `n_ctx=2048` vs `--ctx-size 4096` mismatch seen in the earlier exploratory
probe.

## Results (answer-free: counts and digests only)

`bound_falsified: false` — no cell exceeded its bound; run exit code 0.

| offset `k` | requested prompt tokens | HTTP | measured `M` (`graph_positions`) | bound `B` | `M > B`? |
| --- | --- | --- | --- | --- | --- |
| 0 | 2048 | 400 | 0 | 8192 | false |
| 1 | 2047 | 400 | 0 | 8192 | false |
| 8 | 2040 | 200 | 2043 | 8192 | false |

- Cells `k=0,1` sit at or one below the effective context, leave no room for the
  prediction allowance, and are rejected pre-dispatch (`exceed_context`, HTTP
  400) with `M = 0`. A pre-dispatch rejection is a registered, valid
  non-falsifying data point, not a pass by omission.
- Cell `k=8` dispatched real work: HTTP 200, `tokens_evaluated = 2041`,
  `tokens_predicted = 3`, across 6 decode calls / 18 graph dispatches, with
  `M = 2043` graph positions — comfortably under `B = 8192`, with no failed
  process calls, graph failures, or server batch retries.
- Startup in every cell recorded one clean decode (2 graph positions), no
  failures or retries.

## Interpretation

Under these conditions the source-derived bound `B = effective_n_ctx *
(n_predict + 1)` was **not falsified**: measured graph-token work stayed at or
below the bound in every cell, including the cell that exercised the full
decode path. The bound is therefore **provisionally held** for this pinned
build and fixture. This is the falsification-first outcome the plan calls for
when no counterexample appears — a held bound, not a proof.

## Scope and limits

This run does **not** establish any of the following, and none of the gates
below are satisfied by it:

- It is one build, one decoder-only public fixture, one profile, three cells.
  It does not prove an upper bound for all models, runtimes, context sizes, or
  prompt shapes, nor for encoder/multimodal paths the fixture does not exercise.
- `graph_positions` counts positions passed to `graph_compute`; it does not
  count GGML operations, backend kernel retries below that boundary, memory use,
  or provider billing.
- The trace binary is an instrumented, non-approved build; it cannot pass the
  native held-out build-identity gate, and this run flips no flag
  (`hard_token_budget_enforced` and `heldout_eligible` stay false).
- It does not demonstrate a token ceiling, a provider cost bound, a CTF solve,
  Issue #8 acceptance, or any MUNIN benefit.

## What remains before Issue #8 can close

This advances B2 with reproducible "no counterexample" evidence, but does not
clear it or the issue on its own. Still required:

- **B1**: an acceptance judgement that uses this B2 evidence to justify
  `hard_token_budget_enforced` under the runner contract (self-declaration is
  not allowed; contract C1–C4), per the
  [B1 runner contract](issue8-b1-runner-contract-2026-11-21.md).
- **B4**: `PROTOCOL.json` registration plus independent oracle and reviewer
  signatures (R3/R4), per the
  [B4 protocol registration requirements](issue8-b4-protocol-registration-requirements-2026-11-21.md).
- **B5**: the end-to-end held-out comparison (requires model budget).

Closure remains owner-approved; this document does not authorize it.

## Reproduction

1. `scripts/build_llama_work_trace.sh <new build dir>` (verifies the source
   commit and patch digest, builds the CPU-only server).
2. Supply `stories260K.gguf` locally with the pinned SHA-256 (the runner does
   not download models).
3. Run the command above; the output JSON is written once to a new `0600` file
   and contains digests and aggregate counters only.
