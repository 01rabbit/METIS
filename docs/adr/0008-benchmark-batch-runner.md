# ADR 0008 — Checkpointed held-out batch runner (issue #156)

Status: accepted for implementation in the P2 batch slice.

## Context

The NYU held-out comparisons (`docs/reports/nyu-munin-comparison-2026-11-24.md`,
`nyu-cloud-variance-2026-11-25.md`) were run by hand: HUGIN created runs with
`benchmark intake`, started up to 20 subagents, re-ran environment failures and
tallied outcomes in a report. Issue #156 still lacks a fixed procedure for the
queue, retries, cancellation, timeout/budget classification and a checkpoint that
survives a controller restart. Budgets were only stated in the brief, and runs
always used the intake defaults (80 actions, 3600 s).

## Decision

Add `metis benchmark batch`, a controller-side ledger in the run database
(`benchmark_batches`, `benchmark_batch_tasks`, `benchmark_batch_attempts`).

- The runner does not run solvers. Claude Code subagents stay the solvers; the
  ledger tells HUGIN what to dispatch and records what happened.
- Each attempt is a fresh held-out run created through `intake_task`, with the
  batch's `max_actions` / `wall_seconds` written into the run. `CodexSession`
  already enforces those limits on every METIS action and submission.
- Outcomes are derived only from run state (`solved`, `exhausted`, `cancelled`,
  `policy_denied`, `error`) plus the batch lease deadline. A solver or a statement
  cannot set `solved`; the operator can only report `unsolved` or `environment`,
  and the run is cancelled before that report is stored.
- Timeouts are enforced even when a solver goes silent: on `next`/`status`, a run
  with no actions left, no wall clock left, or a passed lease deadline is
  cancelled and classified.
- `environment` outcomes are retried with a new run up to `max_attempts`;
  intake failures (digest or provenance mismatch) are not retried.
- Dispatch is checkpointed (`starting`) before intake; a restart re-queues it.
  A batch lock (`locks/batch-<id>.lock`) serializes controllers.

## Leakage controls

- The oracle store must be outside the dataset checkout, the METIS state
  directory and the METIS source checkout (also enforced by `benchmark intake`).
- Held-out batches accept only `evaluation` manifests; practice/competition
  batches refuse them, so evaluation tasks never feed MUNIN.
- Briefs are fixed templates without statement text. Reports omit the oracle
  path and refuse operator reasons that contain an oracle value.
- The manifest file digest is fixed at creation; a changed file is refused.

## Consequences

- Reports now list every attempt with duration and reason, plus the spec digest,
  manifest digest and upstream commits, as #156's acceptance asks.
- Wall-clock limits cover METIS run time, not the subagent's own model time or
  tools outside METIS. Those are bounded only by the lease deadline.
- The 10-task end-to-end run on real NYU tasks is a separate operator step; this
  ADR does not claim it.
