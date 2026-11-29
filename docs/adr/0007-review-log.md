# ADR 0007 review log

Each round reviews the whole ADR through one lens, lists findings, and records the fix applied to the next draft.

## Self-review rounds 1–12 (draft 1 → draft 2)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 1 | Facts vs. evidence | "18 carried no cards" was wrong (22 of 22 had none; 4 solvers fetched a brief). "~40% of tokens" was wrong (#24 + #25 = 467k of 817k = 57%). The orchestrator's own 1.18M tokens were missing. | Corrected the context table. |
| 2 | Can the gate be bypassed? | METIS cannot authenticate the caller: a subagent can omit `--attempt` and look like Daybreak, so "refuse solver commands without an attempt" is unenforceable. | Added P6. Hard-block only `web submit` (Daybreak-only) and re-check-in; count unattributed actions and stop new waves past a threshold until `agent adopt`. |
| 3 | Host hook feasibility and blast radius | A hook that blocks every Agent call would break non-CTF work; a broken METIS would block the session. | Hook active only while a contest is open; triggers only on prompts with a run ID or a `ctf-*` agent; fails open with a warning. |
| 4 | Safety contract (G5) | Findings and check-in briefs could carry flag-shaped candidates in plaintext; "stops active attempts" was undefined. | Candidates go to the answer vault, ledger keeps the reference; stop is a `metis_notice.stop` on the next command. |
| 5 | Board correctness | `solved` currently requires a solved run, so team solves cannot be represented; refresh depends on the catalog parsing `solves=null`. | Added `solved_by` and the two-way rule; declared the dependency on `fix/ctfd-hidden-solves`. |
| 6 | Caps and angle checks | "Textually close" was undefined; the Codex lane and swarm bypassed the cap. | Token Jaccard > 0.6; cap counted across hosts; `codex_prep` and swarm take attempt tokens. |
| 7 | Will solvers heartbeat? | A separate heartbeat relies on discipline, the same failure as before. | Replaced polling with piggyback notices on commands solvers already run (P3). |
| 8 | Daybreak as solver | The orchestrator solved most problems itself, outside every control. | Daybreak's own work is an attempt (`--host daybreak`) with the same cap and timebox. |
| 9 | Progress management beyond board truth | A correct board does not tell the orchestrator what to do next; timeboxes were not acted on. | Added D4 `contest next` as the single routine call (stop/park, verify, assign, escalate, hygiene). |
| 10 | Measurability | Acceptance criteria were vague ("replay the event log"). | Added the success-metrics table and fixture-based acceptance per phase. |
| 11 | Two operators | Exporting only claims would not have carried the #25 structure finding between operators. | D8 shares structure/negative/decoy findings (never candidates), marked `external`. |
| 12 | Consistency | `heartbeat` command left over after round 7; D numbering; status line. | Removed heartbeat, renumbered D4–D8, status "draft 2". |

## Self-review round 13 (draft 2 → draft 3)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 13 | Interaction with existing scheduler and phasing | The per-challenge cap of 2 conflicted with `plan` waves of 2–4 roles; D7 assumed a stopped subagent could record its own stop; phase 1 `next` referred to attempts that only exist from phase 2. | Cap equals `per_run_slots`, extra wave jobs stay queued; Daybreak records classifier stops; phase 1 `next` is board-level only. |

## Adversarial review A1 (draft 3 → draft 4)

Two independent reviewers: (A) an LLM orchestrator/subagent gaming the rules, (B) technical feasibility, concurrency,
safety and platform realities. 27 findings; all accepted except where noted.

| # | Sev | Finding | Fix in draft 4 |
|---|---|---|---|
| A1 | crit | Daybreak satisfies every block with `assign --host daybreak` and keeps solving alone | Daybreak counts in the cap; its check-in is refused at cap/timebox; `--force --reason` counted; `next` shows its minutes |
| A2 / B1 | crit | Solvers work off-METIS after export, so "every solver calls METIS" is false and compliance metrics read 100% | P1 rewritten: gate the material (export, sandbox, remote, web request); explicit `inbox`; silent attempts flagged |
| B2 | crit | Findings and shared imports open an agent-to-agent injection channel | P7; provenance, 300-char cap, quoted rendering, command-shaped lines stripped; external findings advisory until promoted; imports never change state |
| A3 / B12 | maj/min | Hook bypassed by naming the challenge; tool name varies; logging; install needs approval | Hook matches run ID, board ID/title, export path, `metis `; `Agent`/`Task`; token checked against the same run; no prompt logging; optional, user-approved install |
| A4 / B11 | maj/min | Verdicts gamed with `not_applicable`; stopped attempts never complete | Reason required for non-`helped`; auto `no_verdict`; ≤ 5 cards; separate rates; reuse `memory used`/`ref-used` |
| A5 / B6 | maj | Refresh on every decision hangs or hits rate limits; credential presence undefined | Single-flight lease, 5 s timeout, outside write transactions, `paused_until`, stored env names |
| A6 | maj | False team-solved signal kills live work | Team solve parks, notifies, never stops an attempt holding a candidate; `contest unsolve` |
| A7 | maj | Angle refusal rewards rewording; junk findings unlock the cap; ladder blocks urgent moves | Angle similarity warns; cap reason must cite another attempt's structure/candidate finding; `--force --reason` on the ladder |
| A8 / B8 | maj | Wrong estimates auto-park; timebox capped at 30 min makes the 150% flag dead | Parking is a suggestion; new finding extends deadline once; timebox follows estimate |
| A9 | maj | `next` too noisy; hygiene ignored | ≤ 3 actions, one hygiene line, hygiene escalates only when blocking |
| A10 | maj | Live findings never reach a solver that only runs python | `inbox` cadence in the brief; notices also on `sandbox run`/`export`; silent-attempt flag |
| A11 / B13 | min | Shared export is manual; pushing is an upload; partial flags pass scrubbing | User moves the file (policy); re-scrub on import; partial-prefix scrubbing; listed in `next` hygiene |
| A12 | min | `adopt` becomes ritual; cap vs Daybreak unclear; phase 1 acceptance missing `next` | `adopt --reason` counted; Daybreak counts in cap; phase 1 checks `next` ≤ 3 actions |
| A13 / B10 | min/maj | Metrics self-referential; denominators invisible; 11-29 not reproducible | Observable denominators (gate refusals, hook counts, adoptions); outcome metrics; acceptance on a rehearsal, not 11-29 |
| B3 | maj | Submit gate is not a Daybreak-only guarantee; skips `attest`; swarm workers submit | Recast as attribution; applies to `attest`; swarm exception stated |
| B4 | maj | Submit succeeds but board write fails on lock | One `BEGIN IMMEDIATE` for verdict/run/board; `timeout=30`; `sync` repairs from `web_attempts` |
| B5 | maj | Cap check is read-then-write; per machine only | Count+insert in one transaction; cross-operator cap advisory |
| B7 | maj | rCTF/HTML have no `solved_by_me`; `already_solved = 0` unattainable | rCTF via `users/me`, HTML "unknown"; pre-submit single-challenge check; metric restated |
| B9 | maj | Attempt token does not fit `assignment_id NOT NULL` tables | `attempts` table, nullable `attempt_id`, synthetic assignment, one token format |
| B14 | min | Wall-clock comparisons across machines | Row-ID cursors; origin recorded on imports |
| B0 | — | Citation error: `sync` does not requeue EXHAUSTED runs | Context corrected (requeue comes from lease expiry, swarm release, timebox) |

## Self-review rounds 14–22 (draft 4 → draft 5)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 14 | Gate scope | `remote *` would also gate `remote grant` and `web open`, which are Daybreak's intake and scope actions. | Gate lists the material commands explicitly; intake, scope and read-only commands are not gated. |
| 15 | Friction on quick solves | Assign + check-in is two commands for a one-step problem. | `agent assign ... --checkin` does both in one call. |
| 16 | P7 coverage | Rejected actions in the brief are attempt-derived text too. | Rendered under P7 like findings. |
| 17 | Contest-day failure | A bug in a hard block would leave no escape except abandoning METIS. | D9 `--gate warn` per contest, recorded and shown. |
| 18 | Evaluation integrity | Gating practice/benchmark runs could disturb splits. | Scope decision: gates only on board-linked runs. |
| 19 | Codex lane | The lane has no inbox. | Findings delivered once at `codex_prep`; result via `complete`. |
| 20 | Measurability of delivery | "Delivered within 10 minutes" needs a delivery record. | Cursor advances are the delivery record (already row-ID based); no change needed beyond noting it. |
| 21 | Will Daybreak call `next`? | The 15-minute cadence relies on memory — the original failure. | Other Daybreak commands return `next_due: true` after 15 minutes. |
| 22 | Data model consistency | `memory used`/`ref-used` are per run; per-attempt verdicts need a column. | Nullable `attempt_id` on those tables. |

## Self-review rounds 23–25 (draft 5 → draft 6)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 23 | Wording and layout | `next` said "three actions" but listed four categories; a long unwrapped line. | Clarified "drawn from these categories"; rewrapped. |
| 24 | Daybreak verification under the cap | Daybreak verifies candidates with `sandbox run`, which is gated; at cap it could not check in, so verification would deadlock. | `--role verify` outside the cap, 10-minute deadline, cannot produce new candidates, counted. |
| 25 | Is the material gate really the only path? | Artifacts live under `.metis-state/`; host file tools can read them directly, bypassing export unseen. | Stated as a known limitation; optional user-approved hardening with Claude Code deny rules; unmeasured deviation declared in `results`. |

## Adversarial review A2 (draft 6 → draft 7)

Two independent reviewers: (R) replay of the 11-29 contest under the design, (S) threat model, untrusted content,
data model. 23 findings; all accepted (R10 accepted by removing the feature).

| # | Sev | Finding | Fix in draft 7 |
|---|---|---|---|
| R1 | crit | Concurrent captures need a second material consumer; the cap blocks it and the shortest path is `--gate warn` | `--role helper --parent`, outside the cap; one attempt may run several material commands |
| R2 | crit | Cross-operator sharing by manual file moves would not happen; imported team solves could park live work | Pre-authorised shared folder, `contest share` in `next`; peer-silence warning; only platform-observed solves park |
| S1 | crit | Any subagent can run Daybreak-only and policy-weakening commands | P8 terminal confirmation for `--gate warn`, `--share-dir`, self-solve `unsolve`; D10 refuses Daybreak verbs under a non-daybreak nonce; append-only override events; optional hook Bash matcher |
| R3 | maj | Ledger depends on solvers writing findings; handoff can still say "impossible" | `complete` rejects impossible/exhausted without findings; `Structure:`/`Ruled out:`/`Decoy:` lines auto-extracted |
| R4 | maj | First export happens at intake; earlier exports and unhardened stores bypass the gate | Intake creates a `daybreak-intake` attempt; `contest preflight` requires hardening or a terminal-confirmed waiver |
| R5 | maj | Gate refusal mid-capture kills a live session | Validation only at command/connection start; deadlines never cut open captures |
| R6 | maj | Daybreak will always `--force` | Force once per challenge; force count enters `next` top three after the second use |
| R7 | maj | Stopped agents leave no findings and need Daybreak to notice | Silent attempts expire after 20 minutes with `no_verdict` and a handoff stub |
| R8 | maj | Pre-submit check only when refresh is old misses recent team solves | Check before every submission; `already_solved` recorded as team success |
| R9 | min | `next` crowded by stop/park | One slot reserved for assignment when capacity is idle |
| R10 | min | Angle Jaccard is easy to evade and noisy | Removed; check-in shows failed angles instead |
| R11 | min | Stall trigger depends on agents posting failures | Also triggered by returning after 15 minutes without contact |
| S2 | maj | Token is a reusable bearer value | Check-in consumes the token and returns a session nonce; resume rotates it; "attribution, not authentication" stated |
| S3 | maj | `--evidence PATH` lets `metis` read files for the caller | Path must be inside the attempt workspace, no symlinks, digest only |
| S4 | maj | Attacker text reaches Daybreak via angles, reasons, re-query, handoffs, `next` commands | P7 extended to all free text with `derived_from`; `next` commands from IDs/enums only, shell-quoted; re-query only selects repository cards |
| S5 | maj | Knowledge base poisoned across contests through curation | Human-approved cards, provenance, `quarantined` tier until `helped` in another contest, imperative text refused |
| S6 | maj | Scrubber knows only `FLAG{`; git export keeps answers in history | Scrub by board flag format, partial prefixes, encoded/high-entropy runs; no git for sharing |
| S7 | maj | Refresh lease has no fencing | Lease with pid/host/expiry; fencing generation on board writes |
| S8 | maj | Live migration; old clients write NULL attempt IDs | `schema_version`, old clients refuse, `VACUUM INTO` backup, migrate only with no live leases; `attribution` enum |
| S9 | min | Row-ID reuse; self-citation | `AUTOINCREMENT`; citations must come from a different nonce, local only |
| S10 | min | Verify role as unlimited exploration | One per challenge, must cite a candidate, cannot add candidates, non-extendable |
| S11 | min | P1 "only ways" false (`remote ssh`, downloads) | Gate list extended; "only" removed from P1 |
| S12 | min | No retention for findings and vault entries | D11 `contest archive`; AGENTS.md to list the vault as the only flag store |

## Self-review rounds 26–34 (draft 7 → draft 8)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 26 | Expiry vs offline work | A solver analysing offline for 20 minutes would be expired and lose its attempt. | `stale` instead of expired: frees the slot, keeps findings, `checkin --resume` revives; open connections count as contact. |
| 27 | P8 feasibility | Claude Code's `!` prefix has no TTY (UserA hit EOFError with `web auth`). | P8 requires a separate terminal and says why. |
| 28 | D10 strength | Refusal only when a non-daybreak nonce is present; a subagent omitting it passes. | Already stated as accident prevention; P8 and audit cover the dangerous switches. No change. |
| 29 | Pre-submit check latency | Every submit now makes a platform call; a slow platform would delay submissions. | Same 5 s timeout; submit proceeds on timeout. |
| 30 | Will Daybreak run `contest share`? | A separate command is the same manual-step failure. | `next` performs the share automatically when a folder is configured. |
| 31 | Cross-operator metric | Delivery time across machines depends on clocks. | Measured on import against the peer's timestamp; declared approximate. |
| 32 | Phasing | Hard blocks arrive in phase 2 but the emergency switch was in phase 4. | D9 ships in phase 2. |
| 33 | Verify citation | Verify must cite a candidate finding; Daybreak's own candidate needs `finding add` first. | Consistent with D5; no change. |
| 34 | Intake attempt vs cap | The automatic intake attempt would occupy a cap slot. | Outside the cap, ends when intake returns. |

## Adversarial review A3 (draft 8 → draft 9, re-scoped)

Two independent reviewers: (F) fresh full review, verdict "needs redesign"; (I) implementer of phases 0–2 against
the code, verdict "not implementable without design decisions". 30 findings. Response: re-scope into a **core**
that reuses existing structures and a **deferred** list gated by rehearsal evidence.

| # | Sev | Finding | Response in draft 9 |
|---|---|---|---|
| F1 | crit | Design larger than the failure; value arrives late | Core C1–C7 (~80% subset); deferred table with triggers; phase 1 = board, phase 2 = brief-in-assign |
| F2 | crit | `--gate warn` is all-or-nothing; first false positive disables everything | Gate starts in `warn`; `block` only after <10% false positives; per-run/per-verb 30-minute bypass; no global switch |
| I1 | crit | Runs execute one operation at a time; concurrent material commands and in-run helpers impossible | "Fixed facts" section; helpers are separate helper runs; no in-run concurrency claimed |
| I2 | crit | Submit nonce vs D10 refusal contradiction | Nonces and D10 removed from core; submit stays Daybreak's with existing rules |
| I3 | crit | Phase 2 depended on phase 3 | Phases re-cut so each uses only earlier phases |
| F3 | maj | Stale/resume loses work | Stale/expiry deferred |
| F4 | maj | Helper cap evasion; parent stale kills capture | Helper runs ≤ 2 per parent, shown in `next`; no automatic termination anywhere |
| F5 | maj | Auto-extracted findings are an injection path; `Structure: none` games the rule | Auto-extraction removed; structure needs `--quote` or is `unverified`; bare "none" rejected |
| F6 | maj | Peer findings drop out of `next` | Travelling findings are the first action category |
| F7 | maj | Pre-check on every submit is slow and double-counts | Pre-check only when refresh > 2 minutes old; skip POST if already solved |
| F8 | maj | TTY check is not a human check | TTY/P8 removed; narrow recorded bypass instead |
| F9 | maj | Daybreak will `--force` every time | No force; Daybreak counts in cap; 2× timebox becomes a top action |
| F10 | min | 95% attribution assumes optional hardening | Metric limited to gated verbs |
| F11 | min | Fencing/lease unnecessary on one DB | Removed; `BEGIN IMMEDIATE` + `timeout=30` |
| F12 | min | Quarantine tier never opens | Deferred |
| F13 | min | Easy problems slower | `contest quick` |
| I4 | maj | Two attempt concepts | Reuse `agent_jobs.attempt_id`; `assign` creates a scheduler job |
| I5 | maj | Attempt states undefined | Core uses existing job states; stale/expired deferred |
| I6 | maj | "Board-linked run" undefined | Defined (C1) with linking at `web open` / `intake --contest --challenge` |
| I7 | maj | Missing material verbs; gate belongs in core functions | Full verb list; gate in core functions; Codex lane passes its job attempt |
| I8 | maj | Intake attempt ends before first export | Intake attempt removed; gate is `warn` and `assign` precedes export |
| I9 | maj | Atomic submit needs `EventStore.append` on an external connection; team-solve run status | Specified; new terminal status `SOLVED_ELSEWHERE`; guard relaxed for `team` |
| I10 | maj | Verdict tables keyed per run; `no_verdict` not allowed | New per-attempt verdict table; `no_verdict` added; `ref` format defined |
| I11 | maj | Run budget shorter than timebox | Run budget extended to timebox |
| I12 | maj | Migration protocol underspecified | Core is additive; version guard/backup deferred to the first non-additive migration; one `connect()` helper |
| I13 | maj | Refresh lease/fencing and phase-1 `next` scope | Fencing removed; phase-1 `next` emits board-level actions only |
| I14 | min | `attest --evidence` is text; workspace undefined | `--quote` resolves inside `artifact_root` |
| I15 | min | TTY over stdin JSON | TTY removed |
| I16 | min | Tests that will change | Named in C1 (`test_ctf_contest.py:57`) and phase 1 acceptance |
| I17 | min | "ID-only command" needs a grammar | `^[A-Za-z0-9_:.-]+$` per token |

## Self-review rounds 35–43 (draft 9 → draft 10)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 35 | Measurability | "Prompts from `assign` / Agent launches" has no denominator: Agent launches are not recorded without the deferred hook. | Metric removed; attribution of material verbs remains the observable proxy. |
| 36 | Cap slots held by idle jobs | With stale/expiry deferred, a silent job could hold a slot forever. | Job deadline = min(remaining timebox, 45 min); existing scheduler timeout frees the slot. |
| 37 | Run status on refresh | Would a refreshed team solve change run status? | Refresh changes board rows only. |
| 38 | Warn-mode notices ignored | Agents may ignore the notice. | Counted regardless; acceptable for `warn`. No change. |
| 39 | Daybreak's view of findings | `inbox` required an attempt. | Without `--attempt`, Daybreak sees all findings. |
| 40 | Share folder as upload | Folder is chosen and configured by the user; METIS makes no network call. | No change. |
| 41 | Hand-launched agents vs cap | Not counted by the cap. | Known; visible as gate misses; hook deferred with trigger. No change. |
| 42 | `next` refresh latency | 5 s timeout, non-blocking. | No change. |
| 43 | Phase dependencies | Phase 2 uses board-linking from phase 1 only. | No change. |

## Adversarial review A4 (draft 10 → draft 11)

Two independent reviewers: (S) does the core suffice — verdict "ready after fixes"; (I) implementability against the
code — verdict "not yet", 11 decisions missing. All findings accepted.

| # | Sev | Finding | Fix in draft 11 |
|---|---|---|---|
| S1 | high | Hand-written briefs never trip a `warn` gate; the root failure stays | Self-assignment rule in all `ctf-*` agent definitions; residual risk stated in Context |
| S2 | high | Inbox/share depend on choice; delivery unmeasurable; "no peer" vs "not set up" | Inbox reads recorded; `finding add` appends to the share file; hygiene line when two operators declared without sharing |
| S3 | med | Classifier-stopped solver holds a cap slot | `--replace ATT` and `agent fail` free slots immediately; cancelled jobs on solved runs free slots |
| S4 | med | Orchestrator self-solving only seen if `quick` used | Stated as residual risk; Daybreak jobs counted when present |
| S5 | med | Metrics/triggers not computable | `gate_events` table; operational false-positive definition; triggers rewritten from core data |
| S6 | med | Pre-check skip run state; `quick` completion on team solve; rCTF test; linking fallback | `PLANNING → SOLVED_ELSEWHERE`; `quick` ends on either solved state; rCTF fixture; URL-match fallback with warning |
| S7 | low/med | Easy-problem latency | Pre-check only when refresh > 2 min; accepted |
| S8 | low | `--reason` accepted unverified findings | Third-job rule deferred with a trigger |
| I1 | crit | `SOLVED_ELSEWHERE` from `VERIFYING`, terminal sets, jobs | Transitions, terminal sets and job cancellation specified |
| I2 | crit | `assign` vs wave gating; assignment ID; angle storage | `assign`-kind wave exempt from gating; `<wave_id>:0`; `agent_assignments.angle` |
| I3 | maj | Profiles, hosts, slots, tick, wall time | `helper`/`daybreak` profiles; `--label` for attribution; `assign` fails instead of queuing; `tick()` before counting; deadline formula |
| I4 | maj | Report statuses and `extra="forbid"`; `quick` completion | `exhausted` and `cards` added to `CompactReport`; `quick` ends without a report row |
| I5 | maj | No flag-format source; reject vs redact; "verified" | Rule key `flag_format` with default; redact; verified = quote exists in `artifact_root` |
| I6 | maj | `no_verdict` overwrites per-run verdicts; CVE refs; card mix | `no_verdict` only per attempt; CVE leads not counted; 2 verified + 3 reference |
| I7 | maj | Token grammar vs free-text args; phase-1 sections | Quoted placeholders; phase-1 sections listed |
| I8 | maj | Board invariants (verified flag, precedence, legacy rows, leases, relink, linking, estimates) | All specified in C1 |
| I9 | min | Wrong names/lines/verbs | `RunStore`, `_emit`, line numbers, verbs corrected; browser path and `web_attempts` included |
| I10 | min | Helper link and miss storage | `run_links`, `gate_events` |
| I11 | min | Cap reason in phase 2 depends on phase 3 | Third-job rule deferred |
| T | — | Acceptance lines not testable | Expected outcomes added (2 s lock waits; commit failure repaired; storage named; share schema defined) |

## Self-review rounds 44–52 (draft 11 → draft 12)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 44 | Self-assignment at cap | A subagent whose `assign` fails had no instruction and would work unassigned. | Report to Daybreak and stop. |
| 45 | `--replace` ownership | Only Daybreak should replace jobs. | Already stated (subagents never use `--replace`). No change. |
| 46 | Daybreak's own exports | Daybreak exporting for intake counts as a miss in `warn`. | Covered by the operational false-positive definition. No change. |
| 47 | Pre-check ordering | Pre-check runs before `_reserve`, so the run is in `PLANNING`. | Consistent with the `PLANNING → SOLVED_ELSEWHERE` transition. No change. |
| 48 | Cap scope | Count across runs linked to the challenge; helpers excluded. | Consistent. No change. |
| 49 | Redaction default | The default regex over-redacts code-like text. | Accepted and documented; precise `flag_format` per contest. |
| 50 | Metric attainability | 90% attribution after phase 3 with self-assignment. | Kept as the target to be checked in phase 4. No change. |
| 51 | Share-file writes | Concurrent `finding add` calls could corrupt the share file. | Temporary file + atomic rename under a lock. |
| 52 | Estimate formula | Plausible; to be tuned in phase 4. | No change. |

## Adversarial review A5 (draft 12 → draft 13)

(E) effectiveness — "ready after fixes"; (I) implementability — "not yet", 7 major. 22 findings, all accepted.

| # | Sev | Finding | Fix in draft 13 |
|---|---|---|---|
| E1 | high | General-purpose agents never self-assign; metrics hide it | SKILL.md rule; metric "solved challenges with an assigned job"; hook trigger rewritten on it |
| E2 | high | Cap without reaping deadlocks; refused angles lost | Reap-on-demand after 15 minutes without contact (`last_contact`); `refused_angles` shown in `next` |
| E3 | high | `warn` gate has no effect in the contest | Block on first touch of a never-assigned run (no false-positive risk); 5 misses become a top action |
| E4 | med | Daybreak self-solving invisible | Daybreak time = daybreak jobs + unattributed miss streaks |
| E5 | med | Sharing optional; operator-level findings impossible | "Sharing not configured" is a top action in two-operator contests; `finding add` without attempt |
| E6 | med | Phase-1 `next` commands, extend in EXECUTING, metric vs cadence, `quick` verdicts | Phase-1 uses `contest dispatch`; deferred extension; metric excludes `quick` explicitly |
| E7 | low | Peer angles/claims not marked external | Everything imported is external and re-redacted |
| I1 | maj | Attempt IDs have no `ATT-` prefix: every assigned subagent would self-assign again | Fixed marker line `METIS-ATTEMPT: <hex>` |
| I2 | maj | No agent → role mapping; no blue profile | Mapping table; `ctf-blue → forensics-specialist` with label |
| I3 | maj | Estimate bounds, undefined percentile, overwrite policy | Clamp 10–240; card factor dropped; `estimate_source` |
| I4 | maj | Timebox NULL for `assign`; `enforce_timebox` blocks live work | `assign` sets state/timebox; `enforce_timebox` skips running jobs |
| I5 | maj | No code site ends jobs on solved runs | `tick()` ends them; callers named |
| I6 | maj | No per-attempt offer record | `attempt_offers` |
| I7 | maj | `ContestBoard.update` connection; pending insert; per-adapter behaviour | Connection parameter; pending stays separate; adapter list |
| I8 | min | Terminal sets elsewhere | Shared `TERMINAL` set with call sites listed |
| I9 | min | `extend` semantics | States and seconds formula specified |
| I10 | min | `solved` not sticky | Sticky; `contest unsolve` only |
| I11 | min | Assignment IDs start at 1; wave kind storage | `<wave_id>:1`; `"kind": "assign"` in plan JSON |
| I12 | min | Challenge IDs vs grammar; non-existent state; candidate phase | Board index substitution; `PLANNING` + vault candidate; phases listed |
| I13 | min | Lock test proves nothing | SQLite writer lock 8 s |
| I14 | min | `configure` JSON convention; `sync` origin | JSON keys; origin from contest meta |
| I15 | min | Per-run verdict overwrite between attempts | `helped` sticky, else latest real verdict |

## Self-review rounds 53–60 (draft 13 → draft 14)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 53 | First-touch block vs intake | `web open` is not gated; Daybreak's first export needs `quick`/`assign` (one command). | Consistent. No change. |
| 54 | Self-assignment role | Each definition carries its own role from the mapping table. | Consistent. No change. |
| 55 | Reaped offline solver | A solver reaped after 15 silent minutes would lose its findings and report. | Late `finding add`/`complete` accepted and marked `late`. |
| 56 | Candidate source | "Unsubmitted vault candidate" is not a stored concept. | Use report `candidate` fields not yet submitted. |
| 57 | Gate metric | Includes `blocked` in the denominator. | Consistent. No change. |
| 58 | Testability of self-assignment | Tested via the marker in `assign` output and the definition text. | No change. |
| 59 | Hook trigger vs metric | Both use "solved with an assigned job". | Consistent. No change. |
| 60 | Sticky solved | Only `unsolve` reverts. | Consistent. No change. |

## Adversarial review A6 (draft 14 → draft 15)

(E) effectiveness — "ready after fixes"; (I) implementability — "not yet", items 1–8 open. 16 findings, all accepted.

| # | Sev | Finding | Fix in draft 15 |
|---|---|---|---|
| E1 | high | One throwaway `assign` disables the first-touch block for good | Block outside a 30-minute assignment window |
| E2 | high | Lost marker makes subagents duplicate jobs and exhaust the cap | Claim-before-create for a same-role job without contact |
| E3 | high | Peer sharing unnoticed; stale peer files; only `finding add` rewrites | Sharing problems rank second in `next`; peer file age shown; rewritten on `assign`/`claim` too |
| E4 | med | "Verified" findings are only a quoted line | Renamed `quoted`; quote shown verbatim; findings never change board state |
| E5 | med | Reap kills long computations | An open attributed material operation counts as contact |
| E6 | med | Easy problems get no knowledge | `quick` prints the same brief with cards (clarified) |
| E7 | low | `next` contention | `sync` at most once per 60 s |
| I1 | high | Failed post-POST commit unrecoverable (verdict in the same transaction) | Verdict committed alone; second transaction for status/events/board; `sync` completes `VERIFYING` runs |
| I2 | high | One `TERMINAL` set changes existing meanings | `SOLVED_ANY`; `SOLVED_ELSEWHERE` added to each existing set; `EXHAUSTED` handling kept |
| I3 | high | `extend(0)` raises; action-exhausted runs not revived | Skip empty extensions; add 24 actions when fewer remain |
| I4 | med | Submit on an already-solved row; team writer path | Refuse without POST; `_mark_team_solved` for all team writes |
| I5 | med | Late `complete` vs stale-attempt invariant and UNIQUE | Intents still rejected; `late_reports` table; late verdicts replace `no_verdict` |
| I6 | med | Autopilot and synthesize would pick `assign` waves | Both skip them |
| I7 | med | Self-assignment without a run ID | `assign --challenge`/`--index`; otherwise report and stop |
| I8 | med | `configure` allow-list and meta columns | Named |
| I9 | low | `blue` label, `--new-run` command, `next_due` emitters and storage, test claim | Fixed |

## Self-review rounds 61–66 (draft 15 → draft 16)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 61 | False-positive definition | "Misses by Daybreak's own shell" cannot be observed (no caller identity). | Defined by timing relative to attributed events or `assign`, or by a bypass. |
| 62 | Claim-before-create vs deliberate jobs | Daybreak assigning two same-role jobs with different angles would merge them. | Claim only with `--self` (self-assignment); Daybreak's `assign` never claims. |
| 63 | Layout | Two unwrapped lines. | Rewrapped. |
| 64 | Window after `quick` | A finished `quick` keeps the window open 30 minutes. | Intended (Daybreak may verify); no change. |
| 65 | Refusal on solved rows | Refusal happens before the pre-check. | Consistent; no change. |
| 66 | Helper runs and the window | Helpers have their own `helper` job, so the window applies naturally. | No change. |

## Adversarial review A7, part E (draft 16 → draft 17 in progress)

(E) effectiveness — "ready after fixes". 6 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | `quick` sprayed over every challenge opens every gate and satisfies the metric | One `daybreak` job per operator at a time; metric and hook trigger require a non-`daybreak` job or a report |
| E2 | high | Classifier-stopped job holds a slot for 15 minutes | `complete`/`fail` free the slot at once; refusal lists minutes since contact and the `--replace` for the oldest |
| E3 | med | Inbox voluntary; findings unread | `unread_findings: N` on every attempt-bearing command; `exhausted` requires a fresh `inbox` read |
| E4 | med | Peer channel ignorable | `assign` banner when the peer file is missing/stale or the peer claims the challenge |
| E5 | med | Wrong team solve hides a challenge forever | Team-solve counts by source in `next`; `unsolve` checks the platform first |
| E6 | low | Claim-before-create may attach to another operator's or angle's job | Jobs are per machine (no cross-operator claim); `--self` claim kept for the lost-marker case. No change. |

## Adversarial review A7, part I (→ draft 17)

(I) implementability — "not yet", 4 material + 3 minor. All accepted.

| # | Sev | Finding | Fix in draft 17 |
|---|---|---|---|
| I1 | high | Board guard builds a `CodexSession` (own `BEGIN IMMEDIATE`) inside the outer transaction; WAL hides the uncommitted event; `_emit` sequence | All reads through the passed connection; no `CodexSession` constructed inside |
| I2 | high | Estimate source undefined; catalog hard-codes 30 | Catalog/refresh rows `auto`; formula in `add`/`refresh`; only explicit operator estimates are `operator`; hard-coded 30 dropped |
| I3 | med | `extend` refuses negatives and non-`budget_limit` exhaustion; "terminal" for relink | `max(0, …)`; only `budget_limit`; relink on `STOP_STATES` except budget-`EXHAUSTED` |
| I4 | med | No `agent_assignments` table | Angle in plan JSON and `agent_jobs.angle` |
| m1 | min | `heldout_study_export.py` terminal matching | Added to the set list |
| m2 | min | Sticky solved: no-op or error | Silent no-op returning the row |
| m3 | min | Allow-list line | `:108` |

## Self-review rounds 67–72 (draft 17 → draft 18)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 67 | One `daybreak` job vs verification | Daybreak verifies inside a solver's window, so no second `daybreak` job is needed. | Consistent. No change. |
| 68 | `unread_findings` on intent output | The Codex lane parses intent JSON; an added key is harmless. | No change. |
| 69 | `exhausted` with no findings by others | The fresh-read rule was undefined when nobody else wrote findings. | Applies only when others' findings exist. |
| 70 | Peer banner | Consistent with C7. | No change. |
| 71 | Acceptance coverage | New A7 rules (one `daybreak` job, `budget_limit`-only extend, unread count, fresh inbox, banner, estimate source) were not in the phase tests. | Added to phases 1–3. |
| 72 | Metric consistency | Metric and hook trigger use the same non-`daybreak` definition. | No change. |

## Adversarial review A8, part E (→ draft 19 in progress)

(E) effectiveness — "ready after fixes". 6 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | A throwaway job opens the window for unattributed Daybreak work | `daybreak` jobs never open the window; Daybreak's material work carries its own attempt |
| E2 | high | `--self` claim fails after contact, losing Daybreak's brief | Claim the newest running same-role job of the last 10 minutes regardless of contact |
| E3 | med | Lagging platform blocks `unsolve` | `unsolve --force --reason`, recorded |
| E4 | med | Peer quotes shown verbatim without local check | Labelled `peer-quoted (not checked here)`, quote text not shown |
| E5 | med | Stream of peer findings blocks `exhausted` | Read within 2 minutes also counts; `agent fail` always accepted |
| E6 | low | Stuck `daybreak` job queues easy problems | `quick --replace ATT` |

## Adversarial review A8, part I (→ draft 19)

(I) implementability — "not yet", 7 findings. All accepted.

| # | Sev | Finding | Fix in draft 19 |
|---|---|---|---|
| I1 | high | Gate blocks swarm workers; cap ignores leases | Swarm worker calls `assign --label swarm` and passes the prompt with marker |
| I2 | high | Unclear whether `assign` skips `create_wave` checks | Inserted directly, no checks, symmetric exclusion; extend before start |
| I3 | med | `--new-run` drops old-run jobs from cap and gate | `run_links(kind='superseded')`; linked set defined |
| I4 | med | Catalog vs operator estimates indistinguishable; clamp order; test | Catalogs omit the key; operator only via CLI; factor then clamp; `test_ctf_web.py:174` listed |
| I5 | med | `SOLVED_ELSEWHERE` sites missing | `agent_autopilot.py:121`, `sync`, `personal_results.py`, `cli.py:1592` |
| I6 | med | `sync` repair races `submit` | Repair under `run_lock`, status re-read |
| I7 | low | Model behaviour in acceptance | Test the `--self` path and the definition text |

## Self-review rounds 73–78 (draft 19 → draft 20)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 73 | Swarm role mapping | Board categories `network`, `osint`, `programming` have no `PROFILES` key. | Mapping table in C2. |
| 74 | Repair lock scope | `sync` takes each run's `run_lock` only while repairing that run. | Consistent. No change. |
| 75 | Daybreak attempt in `quick` output | `quick` prints the `--attempt` instruction like any `assign`. | Consistent. No change. |
| 76 | Shared attempt after `--self` claim | Two agents can share one attempt. | Stated as accepted trade-off. |
| 77 | Cap vs swarm | Swarm jobs count toward the cap; a refused swarm `assign` leaves the board claim to expire. | Consistent with existing lease expiry. No change. |
| 78 | Status line and log | Updated. | — |

## Adversarial review A9, part E (→ draft 21 in progress)

(E) effectiveness — "ready after fixes". 5 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | "Miss within 2 minutes before an assign" is a circular false-positive rule that hides assign-then-bypass | False positive only when the operator issues a `bypass` for that run and verb within 5 minutes |
| E2 | high | `--self` claim merges parallel same-role subagents (draft 19's A8-E2 fix was wrong: a subagent that kept the marker always has contact) | Claim only Daybreak-created, contact-free, unclaimed jobs; mark `claimed` |
| E3 | med | Silent jobs visible only when someone assigns | Jobs silent 15 minutes are a stop suggestion in `next` |
| E4 | med | Findings in prompts not framed as untrusted for the solver | Fixed warning line before every findings block |
| E5 | med | One `daybreak` slot serialises easy problems | Submit ends the `daybreak` job immediately |

Note: E2 reverses the A8-E2 change. A8-E2 assumed a subagent could have made contact while lacking the marker; contact
requires the attempt from the marker, so that case does not exist.

## Adversarial review A9, part I (→ draft 21)

(I) implementability — "not yet", 7 findings. All accepted.

| # | Sev | Finding | Fix in draft 21 |
|---|---|---|---|
| I1 | high | Swarm rows have no run at claim time; replacing the swarm prompt drops rules `settle()` needs | Worker runs `web open --contest --challenge` first; `assign` output goes before the kept swarm rules; `assign --challenge` without a run fails with the `web open` command |
| I2 | med | Hidden solves parsed as 0 | Parsers emit `None`; nullable column; median over known counts |
| I3 | med | Which jobs count toward the cap and can be reaped | All but `helper` count and can be reaped; metric uses the same set |
| I4 | med | Validity of `--attempt` undefined | Attributed only for a running job on this run or the helper's parent; otherwise `blocked` |
| I5 | low/med | Pre-check on a non-`PLANNING` run | Board row only; run left as is |
| I6 | low | `synthesize` reads every wave's reports | `assign` wave reports excluded from normal-wave synthesis |
| I7 | low | `heldout_study_export.py` has no set | Labelled oracle `none`, failure `solved_elsewhere` |

## Self-review rounds 79–82 (draft 21 → draft 22)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 79 | Cap set vs one-`daybreak` rule | Consistent: a `daybreak` job counts toward the challenge cap and the per-operator limit. | No change. |
| 80 | Acceptance coverage for A9 | Claim rules, attempt validity, swarm prompt, hidden solves and non-`PLANNING` pre-check were untested. | Added to phases 1–2. |
| 81 | Blocked invalid attempts vs late work | A reaped attempt's material verbs are blocked; its `finding add`/late report are still accepted (C2). | Consistent. No change. |
| 82 | Duplicate acceptance text | The swarm marker line appeared twice. | Merged. |

## Adversarial review A10, part E (→ draft 23 in progress)

(E) effectiveness — "ready after fixes". 5 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | Peer findings never enter `inbox`/unread/completion | Idempotent import into `contest_findings` as external rows by `next`/`assign`/`inbox` |
| E2 | high | `exhausted` optional; "impossible" accepted unchecked | Every non-candidate `complete` needs a fresh `inbox` read when others' findings exist |
| E3 | high | Unlinked runs escape cap, gate, board and metrics | During an active contest, `open`/`intake` refuse without a link unless `--unlinked --reason`; counted |
| E4 | med | Angles, claims, reasons printed unframed | One framing rule for all stored free text; control characters and newlines stripped |
| E5 | med | Cap per machine lets two operators run 4 jobs | A recent peer claim counts as one job |

## Adversarial review A10, part I (→ draft 23)

(I) implementability — "not yet", 6 findings. All accepted.

| # | Sev | Finding | Fix in draft 23 |
|---|---|---|---|
| I1 | high | Nullable `solves` needs a table rebuild (non-additive); `add`/`update` crash on `None` | Keep `NOT NULL`; new `solves_known` flag; `solves` stored as 0 when hidden |
| I2 | high | `failure = solved_elsewhere` is outside the export/analysis `Literal`s | Map to existing `unverified` |
| I3 | med | `extend`/append/start inside the counting transaction deadlock; outside it races | Count, reap and insert the `running` row on the passed connection, commit, then `extend` and print |
| I4 | med | `claimed` as a state breaks `running` checks | `agent_jobs.claimed_at` column; state stays `running` |
| I5 | low/med | Whose jobs open a helper run's window | The parent run's |
| I6 | low | Swarm `settle` on `SOLVED_ELSEWHERE` with an unsolved row requeues | Written through `_mark_team_solved` |

## Self-review rounds 83–86 (draft 23 → draft 24)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 83 | Acceptance coverage for A10 | Peer import, fresh-inbox completion, unlinked refusal, framing, peer busy, assign race untested. | Added to phases 2–3. |
| 84 | `active` flag storage | Not in the meta columns or allow-list. | Added. |
| 85 | Phase 1 text | Still said hidden counts are `NULL`. | `solves_known = 0`. |
| 86 | Status line | Updated. | — |

## Adversarial review A11, part E (→ draft 25 in progress)

(E) effectiveness — "ready after fixes". 3 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | `inconclusive`/`rejected` completions need no finding; structure stays in the summary; unquoted structure gets no priority | Every non-candidate `complete` needs a structure or negative finding; unquoted structure findings get the same priority and metric |
| E2 | med | Estimates sum far above available time; parking fires too late | `budget_share` caps each estimate at its share of the remaining contest time |
| E3 | med | Stale peer claims block the other operator | Claims expire with a 15-minute-old peer file; `claim --release`; `assign --override-peer --reason` |

## Adversarial review A11, part I (→ draft 25)

(I) implementability — "not yet", 6 findings. All accepted.

| # | Sev | Finding | Fix in draft 25 |
|---|---|---|---|
| I1 | high | Deadline computed before `extend` is ≤ 0 on an exhausted run; past timebox | Deadline computed after `extend`; `timebox_until` reset when past |
| I2 | high | `unlisted` runs get no cards, and `web open` can mark live contest runs `unlisted` (checked on 11-29 data: of 8 runs offered no cards, 7 were `competition` and 1 `unlisted` — the main cause there was that no brief was ever built, which C2 addresses) | Linking sets `unlisted` → `competition`; fixture asserts it |
| I3 | med | CTFd/rCTF rows all store the base URL; URL linking matches every row | Link by challenge ID; URL only on a unique match |
| I4 | med | Swarm job end and refusal undefined | `settle` ends it; refusal releases the row `queued` |
| I5 | med | New relink rule broke solved promotion | Relink on another `SOLVED` run (previous superseded) or on stop states |
| I6 | low/med | `active`/`last_next_at` needed before phase 3 | Moved to phase 1 |

## Self-review rounds 87–90 (draft 25 → draft 26)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 87 | `budget_share` inputs | Uses the contest's `max_parallel`; consistent with the cap. | No change. |
| 88 | Finding requirement vs helpers | Helper jobs hold connections and have nothing to report. | Helpers exempt. |
| 89 | Leftover roles | No `verify` role remains in the core. | Consistent. No change. |
| 90 | Acceptance coverage for A11 | Finding requirement, peer-claim expiry and `budget_share` untested. | Added. |

## Adversarial review A12, part E (→ draft 27 in progress)

(E) effectiveness — "ready after fixes". 4 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | high | Peer findings reach running solvers only after Daybreak runs `next` | mtime-checked peer import on every attempt-bearing command |
| E2 | med | Reap picks the deepest-working offline solver | 10-minute heartbeat (`inbox`/`finding add`) in the prompt; reap and silent-job suggestion at 25 minutes |
| E3 | med | Timed-out jobs lose their report and findings | Timed-out attempts accepted as `late` like reaped ones |
| E4 | med | Default redaction erases structure (greedy, hex/base64) | Narrow redaction: known prefixes only, ≤ 64 inside braces, base64 only if it decodes to a flag token; hex kept |

## Adversarial review A12, part I (→ draft 27)

(I) implementability — "not yet", 6 findings. All accepted.

| # | Sev | Finding | Fix in draft 27 |
|---|---|---|---|
| I1 | high | `sync`/refresh re-solve a row right after `unsolve` | `unsolved_at` stored; older evidence ignored; `--force` stops team import for the challenge |
| I2 | med | Sticky row blocks `team → self` after a repaired commit | `team → self` allowed; `next` runs `sync` before refresh |
| I3 | med | `budget_share` with NULL `ends` | No cap when `ends` is unset |
| I4 | med | Hidden solves may be `null`, which raises today | `null` and missing both unknown |
| I5 | med | Submit cannot find the board row for superseded/helper/unlinked runs | Lookup through the linked set, then `web_runs.config` |
| I6 | med | `assign` on blocked/handoff/solved rows; deadline ≤ 0; `extend` failure | Refuse on solved; move other states to `investigating`; fail and end the job on bad deadline or `extend` error |

## Self-review rounds 91–94 (draft 27 → draft 28)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 91 | Acceptance coverage for A12 | Narrow redaction, late timed-out findings, peer import without `next`, unsolve stickiness, `team → self`, null solves, `assign` state moves untested. | Added to phases 1 and 3. |
| 92 | Stale thresholds | Phase 2 still said "15-minute-silent". | 25 minutes. |
| 93 | Layout | One unwrapped line in C6. | Rewrapped. |
| 94 | Consistency of the two 15-minute values that remain | `next_due` (15) and miss streaks (15) are unrelated to the 25-minute reap. | Intended. No change. |

## Adversarial review A13, part E (→ draft 29 in progress)

(E) effectiveness — "ready after fixes". 4 findings; 3 accepted, 1 partly.

| # | Sev | Finding | Response |
|---|---|---|---|
| E1 | high | A subagent with the marker may still call `assign` and take a second slot | Definition and prompt both say: with a marker, never run `assign` |
| E2 | high | Junk findings satisfy the completion rule | **Partly accepted.** The suggested `inconclusive` exemption is rejected (it reopens the path that lost #25's structure); junk is measured by a read-by-others metric instead |
| E3 | med | Daybreak keeps solving hard problems itself | `quick` deadline 15 minutes, then "delegate" as a top action |
| E4 | med | Split prefixes bypass redaction; findings' effect on cap unclear | Stated: findings never affect board, cap or reap; redaction is leak protection, framing is the injection defence |

## Adversarial review A13, part I (→ draft 29)

(I) implementability — "not yet", 1 blocking + 2 low. All accepted. The reviewer found nothing else material in C2–C7.

| # | Sev | Finding | Fix in draft 29 |
|---|---|---|---|
| I1 | high | Phase 1 tested `assign`, which arrives in phase 2; phase-1 `next` needed phase-2 data | `assign` rules and tests moved to phase 2; phase-1 `next` limited to team solves, deadlines, dispatch |
| I2 | low | `last_next_at` described as a configure key | "the `active` configure key and the `last_next_at` column" |
| I3 | low | No team group in `personal_results` | New `solved_by_team` group; excluded from `solved_on_board` |

## Self-review rounds 95–98 (draft 29 → draft 30)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 95 | Acceptance coverage for A13 | `quick` deadline, "do not run `assign`" line and findings' non-effect on the cap untested. | Added to phases 2–3. |
| 96 | `quick` deadline vs `budget_share` | `quick` uses 15 minutes regardless of the estimate. | Intended: quick is for easy problems. No change. |
| 97 | Phase dependencies after A13 | Phase 1 no longer references `assign`, jobs or contact. | Consistent. No change. |
| 98 | Junk metric source | Read-by-others is computable from `inbox` reads and `assign` snapshots. | Consistent. No change. |

## Adversarial review A14, part E (→ draft 31 in progress)

(E) effectiveness — "ready after fixes", no high-severity findings. 4 findings, all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| E1 | med | `active` without `operators` silences all two-operator signals | `active` requires `operators`; hygiene line while sharing is unconfigured |
| E2 | med | Second slot shares the run; material verbs collide | Busy-run rule (30 s wait, clear message, counts as contact); helper runs for long connections |
| E3 | low/med | Fixed 15-minute `quick` deadline cuts active work | Extended by attributed activity up to 30 minutes |
| E4 | low | Unvalidated operator name and arbitrary files in the share folder | Name grammar; only declared peer files, 256 KB cap |

## Adversarial review A14, part I (→ draft 31)

(I) implementability — "not yet", 3 material + 1 low. All accepted.

| # | Sev | Finding | Fix in draft 31 |
|---|---|---|---|
| I1 | high | No way to create a helper run during an active contest; `sync` could relink to a helper | `web open/intake --helper-of RUN`; `sync` never links helper/superseded runs, picks the newest other run |
| I2 | med | Swarm: unknown categories, `web open` failure, session longer than job deadline | `misc-specialist` fallback; release `queued` on failure; job deadline = session minutes (capped by timebox); swarm tests listed |
| I3 | med | `agent retry`/`dispatch` restart `assign` jobs past the cap and break the marker | Both refuse `assign`-wave jobs |
| I4 | low | Wrong deadline example; schema list incomplete | Example corrected; `unsolved_at`, `team_import_suppressed` listed |

## Self-review rounds 99–102 (draft 31 → draft 32)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 99 | Acceptance coverage for A14 | Helper creation, sync link choice, retry refusal, `active` validation, busy run, `quick` extension, swarm deadline, share-folder filtering untested. | Added to phases 1–3. |
| 100 | Swarm deadline vs `budget_share` | Session minutes are capped by the challenge timebox, which `budget_share` bounds. | Consistent. No change. |
| 101 | Busy-run wait vs the 5 s / 30 s timeouts | The 30 s busy wait is separate from SQLite's `timeout=30`. | Distinct mechanisms. No change. |
| 102 | `--helper-of` and the cap | Helper runs stay outside the cap and at most 2 per parent. | Consistent. No change. |

## Adversarial review A15, part E (→ draft 33 in progress)

(E) effectiveness — "ready after fixes". 2 high, 2 non-blocking.

| # | Sev | Finding | Response |
|---|---|---|---|
| E1 | high | Enforcement silently off when `active` is never set | `next`'s first action until `active` is set (or explicitly `false` for practice) |
| E2 | high | Chained `quick` jobs on one challenge | Second `quick` after a timed-out one refused until a non-`daybreak` job ran there, or `--reason` |
| N1 | non-blocking | `--replace` after a classifier stop re-issues the same prompt | Replacement uses a new angle and, per runbook, another model or framing |
| N2 | non-blocking | Team solve found by refresh leaves jobs running until `next` | Kept: deliberate (A1 decision: team solves suggest stopping, never kill work holding a candidate) |

## Adversarial review A15, part I (→ draft 33)

(I) implementability — "not yet", 1 blocking + 1 phasing + 2 non-blocking. All accepted.

| # | Sev | Finding | Fix in draft 33 |
|---|---|---|---|
| I1 | high | "Session capped at the timebox" was a wrong code claim; deadline rules conflicted | Declared as new behaviour: session = min(`--minutes`, timebox left); job deadline = session, exempt from 45 minutes, set after `extend` |
| I2 | med | `operators` needed in phase 1 | `operators` key ships in phase 1 |
| N1 | non-blocking | Held-out export would label `incomplete` | Explicit `SOLVED_ELSEWHERE` branch first |
| N2 | non-blocking | Submit result on a skipped POST | Verdict `already_solved`, `posted: false`, exit 0 |

## Self-review rounds 103–106 (draft 33 → draft 34)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 103 | Acceptance coverage for A15 | "Not active" action, chained-`quick` refusal, skipped-POST result untested. | Added. |
| 104 | Swarm cap vs `budget_share` | Session ≤ timebox ≤ estimate ≤ `budget_share`. | Consistent. No change. |
| 105 | `operators` in phase 1 vs C7 sharing | Phase 1 ships the key only; sharing behaviour stays in phase 3. | Consistent. No change. |
| 106 | "Not active" vs practice boards | Explicit `active: false` silences it. | Consistent. No change. |

## Adversarial review A16, part E (→ draft 35 in progress)

(E) effectiveness — "ready after fixes". 1 high, 2 non-blocking.

| # | Sev | Finding | Response |
|---|---|---|---|
| H1 | high | Daybreak can borrow a specialist attempt it never hands to an agent, making its self-solving look attributed and blinding the metrics | Silent specialist attempts (material events, no inbox/finding/report) count as Daybreak time, are reported, and feed the hook trigger; best-effort caller fingerprint reports `attempt_shared` (non-blocking) |
| N1 | non-blocking | 25-minute rule may reap long single-turn reasoning | Accepted trade-off (A12-E2): the prompt asks for a 10-minute heartbeat; reaping happens only when another assignment needs the slot |
| N2 | non-blocking | `--self` mis-pairing when Daybreak holds an unclaimed same-role job | Accepted: that job exists exactly for a subagent that lost its marker; the window is 10 minutes and claims are one-shot |

## Adversarial review A16, part I (→ draft 35)

(I) implementability — phases 2–3 implementable as written; 1 blocking item in phase 1, 2 non-blocking. All accepted.

| # | Sev | Finding | Fix in draft 35 |
|---|---|---|---|
| I1 | high | The `personal_results` claim described `unlisted_audit`, not the board summary | `solved_by_team` added to the per-contest summary (count and IDs of `team` rows); `unlisted_audit` unchanged |
| N1 | non-blocking | Phase-1 sync test needs `run_links` from phase 2 | Fixture inserts rows directly |
| N2 | non-blocking | Unlinked-refusal test in the wrong phase | Moved to phase 1 |

## Self-review rounds 107–110 (draft 35 → draft 36)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 107 | Silent-attempt rule vs legitimate helpers | Helper jobs have material events and no report by design. | The rule covers non-`daybreak` specialist attempts only; helpers are excluded by role. Consistent. |
| 108 | Fingerprint privacy | Parent PID and environment variable *names* only; no values stored. | Clarify: values of agent-identifying variables are hashed, never stored raw. |
| 109 | Phase placement of the unlinked refusal | Now tested in phase 1 with the `active` key. | Consistent. |
| 110 | `solved_by_team` source | Board rows, per contest. | Consistent. |

## Adversarial review A17, part E (→ draft 37 in progress)

(E) effectiveness — "ready after fixes". 2 high, 2 non-blocking; all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| H1 | high | Endings other than `complete` (release handoff/blocked, swarm settle, timeouts) need no finding | `release handoff|blocked` refused without a finding since the job started (or `--no-finding --reason`); jobs ending without `complete` or findings raise a "record a finding" top action |
| H2 | high | `active` is nudged only by `next` | Every contest-aware command prints "contest not active" first when rows exist and `active` is unset |
| N1 | non-blocking | Peer file stale for a busy peer | Also rewritten by `inbox` and `next` |
| N2 | non-blocking | Quote line uncapped and unframed | 200-character cap, redacted, framed |

## Adversarial review A17, part I (→ draft 37)

(I) implementability — 1 blocking, 2 non-blocking; all accepted.

| # | Sev | Finding | Fix in draft 37 |
|---|---|---|---|
| I1 | high | No documented way to set the contest end time; `budget_share` and "deadlines passed" never apply in the real flow | `contest new --ends`, `configure` key `ends` (ISO 8601 → `ctf_contests.ends`); `active` requires `ends`; tested in phase 1 |
| N1 | non-blocking | `quick` extension amount undefined | Sliding 15 minutes after the last attributed event, capped 30 minutes from start |
| N2 | non-blocking | Legacy `estimate_source` | Migrates to `auto` |

## Participant additions (draft 37 → draft 38)

- **C8 Similarity to past problems** (participant's question: judge which past knowledge or write-ups a problem
  resembles). Evaluation: valuable; today only statement words and same-series titles are matched. Added with
  artifact/finding inputs, write-up indexing, a discriminating check per match (anchoring risk), held-out rules, and a
  leave-one-out recall gate.
- **C9 Retrospective loop** (participant's proposal: after each contest or break, check knowledge and agent use, then
  fix, self-review and adversarial review, so METIS improves per contest). Added as `contest retro` + a `metis-retro`
  skill reproducing this ADR's procedure, with stop rules, budget, quarantine of new cards, and no push without the user.

## Self-review rounds 111–114 (draft 38 → draft 39)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 111 | C8 feature source vs the gate | Features from `codex export` would require a gated export before the brief exists. | Features recorded at intake. |
| 112 | C9 checkpoint vs `next`'s three slots | Three retro items would crowd out assignments. | At most one top action; the rest in the hygiene line. |
| 113 | C9 outputs vs organisation policy | Branch only; no push or merge without the user. | Consistent. No change. |
| 114 | C8 gate before use | Matches are shown only after leave-one-out recall ≥ 60%. | Consistent. No change. |

## Participant addition (draft 39 → draft 40)

- **Probes** (participant's proposal: test similar problems and reuse their solutions in separate subagents, apart from
  the main reasoning, to avoid anchoring and to explore many possibilities in parallel). Added to C8: one bounded probe
  per match (≤ 3 live per challenge, outside the 2-job cap, 10 minutes, one hypothesis), results as findings and
  candidates, main solvers receive only probe results. Distinguished from the 11-29 pile-up by distinct hypotheses,
  short deadlines and mandatory reporting.

## Adversarial review A18, part E (→ draft 41 in progress)

(E) effectiveness on C8/C9 — "ready after fixes". 5 high, 2 non-blocking; all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| H1 | high | C9 stop rule judged by the proposing model; reviews converge by fatigue | Mandatory falsification attempts per report (else round invalid); one reviewer on another model family; no severity downgrade or trade-off label by the orchestrator without listing it for the human; budget stop = "unconverged" |
| H2 | high | Retro output has no forcing function | `retro_actions` with owner/metric/target; next retro scores them; `active` refused while an accepted high action is undone and unwaived |
| H3 | high | C8 leaks the current problem's write-up; weak matches anchor | Index records contest/problem; same problem, active contest and held-out always excluded (tested); "no match" below a calibrated threshold; `not_applicable` demotes |
| H4 | high | Retro cards are a poisoning channel; bulk approval | Provenance, one-at-a-time approval with evidence, demotion after one `not_helpful`; quarantine moved from Deferred into the core |
| H5 | high | Unbounded retro cost | One full retro per contest; token/time cap (default 2 h); checkpoint retros run no agents |
| N1 | non-blocking | C8 recomputed on every call | Cache keyed on a hash of inputs |
| N2 | non-blocking | 60% target set before measurement | Marked provisional |

**Note on this ADR's own process.** H1 applies to the procedure used to write this ADR: the same orchestrator wrote
proposals, framed reviewer prompts (including the later "do not repeat accepted trade-offs" rule) and judged severity.
The later rounds' declining finding counts are therefore not proof of convergence. Before implementation, at least
one review of the final draft should run on a different model family with mandatory falsification attempts.

## Adversarial review A18, part I (→ draft 42)

(I) implementability of C8/C9 — "not yet", 5 blocking + 2 non-blocking; all accepted.

| # | Sev | Finding | Fix in draft 42 |
|---|---|---|---|
| I1 | high | Leave-one-out query and hit undefined | Query = statement section (or `statement.md`) + artifact names; hit = shared technique tag |
| I2 | high | No intake feature extraction or storage | `artifact_features` table filled at intake by existing helpers; schema named; intake not gated |
| I3 | high | Held-out/exclusion rules do not reach write-ups | Key `(ctf, problem)` from path; `--exclude-writeup`; `EVALUATION_SPLIT.json` held-out lists honoured |
| I4 | high | Source of the discriminating check | Card `見分け方` / write-up `適用条件`; otherwise written by the probe before running |
| I5 | high | Retro data undefined (drift repairs, matches, probes); file vs DB source | `board_events`, `similarity_matches`, `probe_results`; files authoritative, DB rows dedup by path |
| N1 | non-blocking | `probe` not a profile; cap exemption | Added to `PROFILES`; listed outside the cap |
| N2 | non-blocking | 60% gate target unclear after probes | Gates automatic probes from `next` |

## Self-review rounds 115–118 (draft 42 → draft 43)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 115 | Acceptance coverage for A18 | Exclusion, invalid rounds and the `active` refusal for open retro actions untested. | Added to phase 3b. |
| 116 | Phase 3b content | Feature extraction and the new tables belong to 3b. | Named. |
| 117 | Probe cap exemption vs C2 text | C2 lists helpers only; C8 now states probes are outside the cap too. | Consistent with C8 storage note. |
| 118 | Retro forcing vs first contest | No previous retro exists for the first contest, so nothing blocks. | Consistent. |

## Adversarial review A19 — independent model family (Codex, OpenAI `gpt-5.6-sol`, read-only) (draft 43 → draft 44)

First review outside the Claude family, run with the participant's approval after the in-sandbox attempt and an
Ollama-configured default model failed. It listed falsification attempts for every finding and five checks that found
nothing (`_reserve`, `extend`, the 30-minute caps, `solved_by_me` parsing). Verdict "ready after fixes".

| # | Sev | Finding | Response |
|---|---|---|---|
| X1 | high | `active:false` / `operators:1` switch enforcement off unnoticed | Recorded in `board_events` and kept as a top action when the board has submissions, or when the platform team has more members than `operators` |
| X2 | high | Completion with a candidate needs no finding, so structure can stay in the report | Every `complete` requires a finding, candidate or not |
| X3 | high | Peer sharing fails open (stale/missing peer file does not stop assignments) | **Partly accepted:** sharing problems already rank second in `next` and print a banner on `assign`; blocking `assign` on a stale peer file is rejected because an offline peer would stall the other operator. Recorded as a stated trade-off |
| X4 | med | A throwaway assignment opens a 30-minute window for unattributed work | Known residual; the silent-specialist-attempt measure (C2) and miss top actions expose it. No change |
| X5 | med | "Candidate" semantics ambiguous (`CompactReport` forbids extra fields) | Candidate = an `agent_candidates` row of the attempt; reports never carry candidates |
| X6 | med | Team-solve source not stored | `solved_source` column in C1 |
| X7 | low | Scope: C5, C8, C9 not needed for observed failures | Kept at the participant's request but shipped only after phases 1–3, separable (scope note added) |

Note: X7 disagrees with the participant's additions (C8, C9). The ADR records the disagreement rather than resolving it.

## Self-review rounds 119–122 (draft 44 → draft 45)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 119 | Acceptance coverage for A19 | Visible switch-off, `solved_source` and the candidate-independent finding rule untested. | Added to phases 1 and 3. |
| 120 | Team-size check availability | rCTF has no team endpoint; the check applies to CTFd only. | Consistent with the CTFd-only wording. No change. |
| 121 | `active:false` on practice boards | Boards without submissions are not flagged. | Consistent. No change. |
| 122 | Scope note vs phasing table | C5 is in phase 2 while the scope note says it ships after phases 1–3. | **Contradiction**: C5 verdicts stay in phase 2 because C2's brief needs `attempt_offers`; the scope note now says C5's *aggregation and curation* parts ship later. |

## Adversarial review A20, part C — Claude (→ draft 46 in progress)

Falsification attempts listed (5 that found nothing). "Ready after fixes". 2 high, 1 non-blocking.

| # | Sev | Finding | Response |
|---|---|---|---|
| H1 | high | A never-used specialist `assign` opens the window, satisfies the `quick` chain rule and the delegation metric | Only jobs with contact or a report open the window, satisfy the chain rule and count as delegation |
| H2 | high | Peer claims come only from a manual `claim` | Claims derived from running jobs; file rewritten on job start/end |
| N1 | non-blocking | Long single-turn reasoning gets reaped | Already a stated trade-off (A12, A16); unchanged |

## Adversarial review A20, part X — Codex `gpt-5.6-sol` (→ draft 47)

Falsification attempts listed (5 that held, including the A19 fixes for candidate-bearing completion and scope). "Ready
after fixes". 1 high, 2 medium, 1 low; all accepted.

| # | Sev | Finding | Fix in draft 47 |
|---|---|---|---|
| X1 | high | `active:false`/`operators:1` set before any submission stays silent; team lookup may fail | `active:false` needs a reason with a future `ends` or any submit; `operators:1` needs a reason unless the platform confirms one member; "membership unknown" is flagged |
| X2 | med | Two-minute grace lets the decisive finding be skipped | Completion checks the cursor against a snapshot in one transaction, prints unread findings on refusal; accepted after two refusals with `unread_at_completion` |
| X3 | med | Candidates never become "submitted" | Value digest; submit/attest mark `submitted`/`attested`; `next` lists only `pending` |
| X4 | low | Legacy `solved_source` undefined | `legacy_unknown` |

## Self-review rounds 123–126 (draft 47 → draft 48)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 123 | Stale references after A20 | No remaining "2-minute grace" or `claim --release`; `ctf_swarm` `claim` mention refers to the existing board lease and stays. | No change. |
| 124 | Refusal loop at completion | Two refusals then accept bounds the loop; `unread_at_completion` is reported. | Consistent. |
| 125 | Contact-gated window vs `--self` claim | A claimed job gets contact on its first command, then opens the window. | Consistent. |
| 126 | Digest on browser path | `attest` takes the same value; digest matches. | Consistent. |

## Adversarial review A21, part C — Claude (→ draft 49 in progress)

**"No material findings"; verdict "ready for implementation"** — the first such report, with four walked falsification
attempts (the #25 pile-up, the lost cross-operator structure, the `already_solved` loop, a general-purpose-agent
bypass). Two non-blocking items, both accepted:

| # | Sev | Finding | Fix |
|---|---|---|---|
| N1 | med | A team solve leaves this operator's jobs running until their deadline | `tick()` ends jobs on `solved/team` rows unless they hold a pending candidate |
| N2 | low | Critic/triage take cap slots when they are most needed | One live `independent-critic` per challenge is outside the cap |

## Adversarial review A21, part X — Codex `gpt-5.6-sol` (→ draft 50)

Falsification attempts listed (3 that held). "Ready after fixes". 1 high, 3 medium, 1 low; all accepted. With Claude
reporting no material findings in the same round, the round is not clean because of X1.

| # | Sev | Finding | Fix in draft 50 |
|---|---|---|---|
| X1 | high | Explicit `active:false` plus a dismissal hides enforcement-off for good | Banner whenever `active` is not `true`; acknowledging only moves the item to the hygiene line |
| X2 | med | Candidate and submission digests use different schemes; states undefined | `submit_digest` = the existing submission HMAC; full state table; legacy rows stay pending |
| X3 | med | Legacy rows counted as `self` without proof | `self` only with verification and a solved run; otherwise `unknown` |
| X4 | med | Refusal count not persisted | `agent_jobs.completion_refusals`, transactional, reset on pass |
| X5 | low | Origin vs path-based contest URL | Compare normalised origins |

## Self-review rounds 127–130 (draft 50 → draft 51)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 127 | Acceptance coverage for A21 | Legacy `unknown`, persistent banner and candidate states untested. | Added to phase 1. |
| 128 | `unknown` vs metrics | `unknown` rows count as solved for the board score but never as `self`/`team` in retro metrics. | Consistent. |
| 129 | Candidate digest at creation | The scheduler has the value when it stores the candidate, so the HMAC can be computed then. | Consistent. |
| 130 | Critic exemption vs cap metric | The metric "running jobs per challenge above 2" uses the same counted set (critic excluded). | Consistent. |

## Adversarial review A22, part C — Claude (→ draft 52 in progress)

Falsification attempts listed (4 that found nothing). "Ready after fixes". 1 high, 2 non-blocking; all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| H1 | high | Daybreak reuses a specialist attempt it never hands off; the completion ritual clears the silent-attempt signal; the hook trigger reads ~0 | Minimal non-blocking handoff hook moves into phase 2: records only the marker's attempt ID per Agent call; un-handed attributed attempts count as Daybreak time; new metric and a blocking-hook trigger based on it. The earlier "cannot see the host" reason was wrong for this specific path |
| N1 | med | Probes, helpers and critic rebuild an 8-agent pile-up | Total live agents per challenge ≤ 5, with a metric |
| N2 | med | `assign` uses a stale board after a peer's solve | `assign` runs the same 2-minute/5 s pre-check and refuses solved challenges |

## Adversarial review A22, part X — Codex `gpt-5.6-sol` (→ draft 53)

Reviewed draft 51 (before the A22-C handoff hook). Falsification attempts listed (4 that held). Verdict "needs
redesign", driven by X1 (same path as A22-C H1) and X2.

| # | Sev | Finding | Fix in draft 53 |
|---|---|---|---|
| X1 | high | Delegation forgeable by Daybreak with the completion ritual | Handoff hook (A22-C) is now a precondition of `active: true` unless a waiver reason is recorded ("delegation unmeasured") |
| X2 | high | Two-commit recovery only for `correct`/`already_solved`; other verdicts leave the run in `VERIFYING` | `sync` replays the transition for every final verdict; failure-injection tests per verdict |
| X3 | med | Unlinked-run lookup ambiguous across contests on one origin | Active contests only; multiple matches → no board effect + warning |
| X4 | med | "`next` starts probes" vs "offers" | `next` only recommends; jobs start only through `assign` |
| X5 | low | Browser attest precedence | Verdict-bearing attest maps like submit; `attested` only without a verdict |

Assessment of "needs redesign": both high items are addressed by local changes to existing mechanisms (C2 hook, C1
recovery); no section had to be restructured. The next round checks this judgement.

## Self-review rounds 131–134 (draft 53 → draft 54)

| Round | Lens | Findings | Fix |
|---|---|---|---|
| 131 | Acceptance coverage for A22 | Handoff hook, its `active` precondition, total-live limit and `assign` pre-check untested. | Added to phase 2; hook named in the phase content. |
| 132 | Hook install vs sandbox | Installing writes `.claude/settings.json`, which the agent sandbox denies; installation is done by `scripts/setup.py` with user approval. | Consistent with "user-approved install". |
| 133 | Swarm and Codex lane vs handoff | Swarm and Codex jobs are excluded from the handoff rule (they are not Agent-tool launches). | Consistent with the exclusion list. |
| 134 | Total-live limit vs cap metric | Two metrics: capped jobs ≤ 2, all live jobs ≤ 5. | Consistent. |

## Adversarial review A23, part C — Claude (→ draft 55 in progress)

Falsification attempts listed (5 that found nothing). "Ready after fixes". 1 high, 2 non-blocking; all accepted.

| # | Sev | Finding | Fix |
|---|---|---|---|
| H1 | high | No cumulative effort limit: re-assigning after each timebox recreates the #24/#25 sink sequentially | Per-challenge agent-minute budget (2× estimate): beyond it `assign` needs a reason and a new angle and keeps the timebox; `next` ranks by remaining estimate and halves sinks |
| N1 | med | Unclear whether enforcement depends on `active` | Stated: gate, cap, cards and findings depend on board linking, not `active` |
| N2 | med | `release handoff` lacks the cursor check | Same cursor check as completion |

## Adversarial review A23, part X — Codex `gpt-5.6-sol` (→ draft 56)

Falsification attempts listed (3 that held). Verdict "needs redesign". 2 high, 1 medium.

| # | Sev | Finding | Response in draft 56 |
|---|---|---|---|
| X1 | high | The handoff hook proves the prompt, not the work: a no-op agent can receive the marker while Daybreak uses the attempt | **Accepted as a fundamental limit, mitigated where the host allows.** A Bash `PreToolUse` hook binds each attempt to the first calling agent identity and flags other callers (`attempt_shared`, counted as Daybreak time) when Claude Code exposes caller identity; `preflight` reports the capability; otherwise "delegation not provable on this host" is declared in `results` and `next`. No redesign can attest execution without host support; the ADR now says so explicitly |
| X2 | high | Recovery omitted `partial`, `paused`, `authentication_required`, `not_sent` | All current verdicts enumerated with their replay and tests; future verdicts must declare a replay before they can be stored |
| X3 | med | Phase-1 meaning of `active` vs the phase-2 hook precondition | Phase 1: no precondition; it starts with phase 2 |

On "needs redesign": X1 is a limit of what METIS can observe, not a structural flaw of C1–C9; X2 and X3 were local
gaps. The decision to treat X1 as a declared limit is recorded here for the participant to confirm or overrule.

## Decision (2026-11-29)

The participant chose to finalise at draft 56 without convergence and accepted A23-X1 ("delegation cannot be proven
without the host's caller identity") as a declared limit. Status of the loop at that point: Claude reported no
material findings once (A21) and one high finding in A22 and A23; Codex judged "needs redesign" in A22 and A23, driven
by A23-X1 and by local gaps that were fixed. Remaining risk is carried into implementation, the rehearsal and the C9
retrospective.
