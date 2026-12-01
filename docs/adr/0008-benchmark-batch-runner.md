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
- An attempt is settled only after its run is confirmed stopped, including runs
  that are already terminal: every settlement goes through the cancel path
  (under the run lock), which must return a terminal state and a sandbox worker
  teardown of `not_running` or `confirmed` (a missing report counts as
  unconfirmed); service teardown must report `stopped`. The intended outcome is
  persisted (`recovery` + `pending_outcome`) before the stop, so a crash after the
  stop re-applies the same intent instead of reading the run as cancelled
  outside the batch. Otherwise the task enters `recovery`: it
  keeps its concurrency slot, is neither retried nor counted, and every later
  `next`/`status` retries the stop. If the stopped run turns out solved (a submit
  won the run lock first), the attempt is recorded as solved.
- The run identity is reserved in the ledger (`starting`, with the run id)
  before `CodexSession.start` creates the run with that id. After a crash, the
  reserved id finds the run if it exists (it is stopped and the attempt is
  recorded as `environment`); if it does not exist, the attempt is dropped and
  the task re-queued. A batch lock (`locks/batch-<id>.lock`) serializes
  controllers.
- `finish` names the attempt's run id. A report for an earlier attempt is stale
  and changes nothing, so a late report cannot end a newer attempt.
- `cancel` only marks the batch cancelled; every later call (including the
  cancel itself) stops the remaining runs and settles every task as cancelled,
  without retries. An interrupted cancel is completed by the next call.
- Manifests are hashed and parsed from one byte snapshot at creation and stored
  per task; dispatch and reports use that snapshot, not the file.

## Leakage controls

- The oracle store must be outside the dataset checkout, the METIS state
  directory and the METIS source checkout (also enforced by `benchmark intake`).
- Held-out batches accept only `evaluation` manifests; practice/competition
  batches refuse them, so evaluation tasks never feed MUNIN.
- Briefs are fixed templates without statement text. Reports omit the oracle
  path and refuse operator reasons that contain an oracle value.

## Consequences

- Reports now list every attempt with duration and reason, plus the spec digest,
  manifest digest and upstream commits, as #156's acceptance asks.
- Wall-clock limits cover METIS run time, not the subagent's own model time or
  tools outside METIS. Those are bounded only by the lease deadline.
- The 10-task end-to-end run on real NYU tasks is a separate operator step; this
  ADR does not claim it.
