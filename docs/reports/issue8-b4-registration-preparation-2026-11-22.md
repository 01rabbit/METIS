# Issue #8 B4: held-out comparison protocol registration — preparation (2026-11-22)

## Purpose

This note begins the zero-budget part of B4 registration defined by the
[B4 pre-registration requirements](issue8-b4-protocol-registration-requirements-2026-11-21.md).
It delivers a **structurally validated protocol template** and fixes the design
decisions and the exact remaining real-value / independent-party inputs needed
before a protocol can be *registered* (R1–R5) and, later, *run* (R6/B5).

It is **not a registered protocol and not a gain claim.** The template pins no
real model, no real tasks, no reviewer key, and no backend build; its hash is a
structural check, not a registration identity. No model call is involved, and
this document does not authorize B5.

## What was done (R1, structural)

Authored `docs/studies/issue8-b4-comparison-protocol.template.json` and ran:

```sh
python -m metis.evaluation.heldout_protocol prepare \
    docs/studies/issue8-b4-comparison-protocol.template.json
```

`prepare` accepted it (no model or network call) and returned a canonical
template hash and the deterministic balanced schedule:

- template `protocol_sha256`:
  `6d9f6abe59003490643f51c0fe35ab022f7092da12e7303a81effed9f3ca6504`
- schedule: 8 slots = 2 tasks x 2 repetitions x 2 arms, balanced per task/rep.

This confirms the machinery accepts the intended shape. The hash above is **not**
the registration identity: every placeholder below changes it, and pinning the
reviewer key changes it again.

## Fixed design decisions (proposed; owner may revise)

| Field | Value | Rationale |
| --- | --- | --- |
| `measurement` | `real_model` | B5 is a real-model comparison; synthetic runners are not benchmark evidence (R6). |
| `arms` / `baseline` | `full`, `without_memory`; baseline `full` | Memory ablation — the most-developed #8 line (mirrors `issue8-rev-memory-protocol.json`). A single-vs-multi design (`single_agent`) belongs to Issue #6, not #8. |
| `repetitions` | 2 | Minimum paired replication; keeps the matrix small. |
| tasks | 2 (`held_out`, `unseen`) | Minimum paired design. |
| slots | 8 | `2 x 2 x 2`; within the 2,000-slot cap. |
| per-arm budget | 6 calls / 50,000 tokens / 8 actions / 600 s (equal across arms) | `8 x 6 = 48 <= 50` calls and `8 x 600 = 4,800 <= 7,200` s — within the authorized real-model caps; budgets are equal as the validator requires. |
| `seed` | 20261122 | Deterministic schedule/bootstrap seed. |

## Placeholders → real values required before registration

Each item below is a placeholder in the template and must be replaced with a
real value from the named party. Items marked *independent* cannot be supplied
by the operator who runs the comparison without defeating the requirement.

| Template placeholder | Real value needed | Supplied by | Requirement |
| --- | --- | --- | --- |
| `model_pin` = `model-pin-pending` | The exact model identity for B5 | Operator (at registration) | R1 |
| `runtime_pin` = `runtime-pin-pending` | The exact runtime (`bridge` / `native`) | Operator | R1 |
| `control_reviewer_key_sha256` = `null` | SHA-256 of the **independent reviewer's** Ed25519 public key | *Independent reviewer* | R4 (closes G2 pt.2) |
| `llama_backend` = `null` | For a pinned-llama arm: an **approved** runtime build's `binary_sha256` / `model_sha256` (+ optional native manifest), canonical absolute `database_path`, `budget_key`, `token_limit <= slots x budget.tokens`, `max_output_tokens`, `context_reservation: true` | Operator, using an approved build | R1/R6 |
| each task `source_id` / `distribution_sha256` | Real task source IDs and the SHA-256 of each task's committed distribution | Operator | R1/R5 |
| each task `solvability_control_verified` = `false` | `true` only after the independent oracle verifies solvability | *Independent oracle + reviewer* | R3/R4 |
| each `exposure` | Confirmed `unseen` (only `unseen` tasks count toward held-out acceptance) | Operator, signed by reviewer | R5 |
| each `arm_config.prompt_sha256` | SHA-256 of the real frozen arm-prefix prompt | Operator | R1 |
| `memory_card_digests` | SHA-256 of the real frozen prior memory cards | Operator | R1/R5 |

Note the two independence boundaries the tooling cannot self-enforce (G1/G2):
the reviewer must be independent of the operator who runs the comparison (R4),
and the oracle store must be mode `0600`, kept outside every run/artifact root,
and never read by any specialist or by memory retrieval (R3).

## Hard stops still open (not satisfiable in this step)

- **R6 / B1 (capability precondition).** A real-model comparison may dispatch a
  specialist only through a runner that reports `hard_token_budget_enforced`
  true. That flag is still **false** (the B2 falsification run,
  [2026-11-22](issue8-b2-falsification-run-2026-11-22.md), produced "no
  counterexample" evidence but flipped no flag and did not clear B2). Until B1
  is satisfied — and, for a pinned-llama arm, B2 — **no real-model call is
  authorized.** The only llama binary we have built is the instrumented trace
  build (SHA-256 `e030be12…`), which is explicitly non-approved and cannot
  back the `llama_backend` pin.
- **R2 (external pre-call timestamp, closes G1).** The *real* protocol hash must
  be committed in a PR whose CI timestamp precedes the first model call, and the
  first binding's run ID must post-date it. This can only be done once the
  placeholders above are filled.
- **R3 / R4 (independent oracle and reviewer, closes G2).** No production
  reviewer key or signed control package exists yet; `finalize` alone yields
  `control_attestation_status: absent` and null acceptance scores.

## Registration runbook (order is the gate)

1. Fill the template placeholders → final `PROTOCOL.json`; run `prepare`;
   record the real protocol hash. *(R1)*
2. Build the independent oracle and the per-task solvability assertions; store
   the oracle mode `0600` outside artifact roots. *(R3)*
3. Independent reviewer signs the answer-free control manifest with the pinned
   key. *(R4, R5)*
4. Commit the real protocol hash and open a PR; its CI timestamp is the external
   pre-call timestamp; record the commit/run. *(R2)*
5. Confirm R6: the authorized runner reports `hard_token_budget_enforced` true
   (B1, and B2 for the llama arm) — **otherwise stop.**
6. Only then make comparison calls; `finalize-acceptance` with the signed
   manifest and reviewer key; report per R7/R8. *(this is B5; it spends model
   budget)*

## Status

B4 preparation is at step 1 (template validated). Steps 2–4 are zero-budget but
require the independent oracle/reviewer and the operator's real pins; step 5 is
blocked on B1; step 6 is B5 (model budget). Closure of Issue #8 remains
owner-approved and is not authorized by this document.
