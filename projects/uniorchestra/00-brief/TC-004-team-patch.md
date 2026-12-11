# TC-004 · `team_patch` — nine step states, 11 artifacts, gates and caps

- slug: uniorchestra
- id: TC-004
- owner: [Dev] → CR → QA
- due: 2026-12-24 (Phase 2)
- parent: TC-000 · gated on TC-003, OD-1, OD-2

## Scope

Implement the patch pipeline exactly as Part I §4-§8 and §10 define it:

- State machine: `PLANNING`, `CODING.REBASING`, `CODING.EDITING`, `REVIEWING.PRE_REVIEWING`, `TESTING`, `CODING.DOCUMENTING`, `REVIEWING.FINAL_REVIEWING`, `INTEGRATING.COMMITTING`, `INTEGRATING.PR_OPENING`, `INTEGRATING.AWAITING_CI` + `SUCCEEDED` / `HANDOFF` / `FAILED`, table-driven from §6.
- 11 artifacts with schemas from Appendix A and hash binding (I14): `Intent`, `Plan`, `RebaseReport`, `Patch`, `PreReviewReport`, `TestReport`, `DocsPatch`, `LintReport`, `CommitRef`, `PR`, `CIStatus`.
- Gates per §4 (each numbered gate in the spec is a test): acceptance criteria non-empty, target files exist, diff cap, plan strategy; conflict files ⊆ target files; patch hash match; scope check against `out_of_scope`; coverage delta ≥ -0.02; docs required on public API; lint after docs; commit message convention; PR template fields; no auto-merge.
- Caps: `coder_round` 3, rebase 1, CI 1, planner 1, conflict files 5, CI timeout 15m.
- 12 `team_internal` reason codes written on every transition, aggregated by `job_id` + `correlation_id`.

## Acceptance criteria

- AC1: every row of the §6 transition table is exercised by a test, including the three illegal transitions (skipping a state) which must be rejected.
- AC2: mutating `Patch` after `TestReport` makes the report `stale_input`; the job rolls back to the last valid state (AC-1 of Part I §10).
- AC3: the coder cannot see the issue text — only `Plan` (AC-2); asserted by prompt-input capture.
- AC4: a fourth coder round produces `HANDOFF` or `FAILED`, never a fifth attempt (AC-5).
- AC5: reviewer model id ≠ coder model id is enforced and recorded in `model_pair` (AC-6).
- AC6: CI is invoked only via the bus, producing an action key and trace (AC-7).
- AC7: two jobs cannot rebase the same branch concurrently — the second blocks or requeues (AC-8).
- AC8: docs missing on a public-API change blocks; lint runs after docs and the `patch_hash` is stable across the lint step (AC-9, AC-10).
- AC9: `CommitRef.patch_hash` mismatch is refused (AC-11); PR creation leaves the job in `AWAITING_CI`, never `SUCCEEDED` (AC-12).
- AC10: `AWAITING_CI` does not consume a worker slot — a second job executes while the first waits (AC-14).
- AC11: two consecutive failures put the job in the team and global DLQ tagged `poison` (AC-15).
- AC12: `audit` replay rebuilds the nine states without re-running any agent (AC-16).
- AC13: budget isolation — coder overrun cannot borrow from planner; reallocation only by integrator with a `budget_realloc` decision (AC-4).

## Out of scope

Router/leases (TC-005), independent review team (TC-006), 2.G rendering (TC-007).

## Gate / notes

- The nine step states are the spec's explicit claim about ship-it; if the current pipeline's real behaviour disagrees, that is a spec conflict for [Spec], not a licence to implement "what actually happens".
- Model pair depends on OD-3.
