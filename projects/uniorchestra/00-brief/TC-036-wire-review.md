# TC-036 · Connect the brain to the pipeline — review on every dispatched job

- slug: uniorchestra, id: TC-036, owner [Dev]
- raised [Leader] 2026-12-11 — **the last gap between "built" and "running"**
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## The gap, stated exactly

`team_review` now has contracts, isolation, rules-first, parallel reviewers, approval binding,
arbitration, budgets and a real model client. **No job flow calls any of it.** `grep team_review
uniorchestra/team_patch/engine.py uniorchestra/orca/*.py uniorchestra/jobs/*.py` returns nothing, and the
5 % blind sampler is never fed.

So today: a dispatched job opens a merge request and stops. Phase 3 is a library, not a behaviour. This
card wires it.

## Scope

1. **`engine.py` — review stage.** After `INTEGRATING.PR_OPENING` succeeds, the job enters
   `REVIEWING`:
   - build the context bundle (TC-030) from the artifacts already in the chain (`Plan`, `Patch`,
     `TestReport`), hash it, and record `context_hash` before any call;
   - run `team_review.rules` first — a protected path / label / secret hit decides **without** a model
     call and records `rules_decided`;
   - otherwise call the four reviewers in parallel through the TC-028 roster, then the arbiter;
   - persist a `ReviewVerdict` through `ReliabilityStore.record_verdict` with `roster_hash`, the five
     `{id, provider}` pairs and the independence record (including the single-provider sentence).
2. **State transitions.** `REVIEWING` → `REVIEWING.APPROVED` (advance, and the job may then reach
   `INTEGRATING.AWAITING_MERGE`), `REVIEWING.REQUEST_CHANGES` (back to `PATCHING` with the findings
   attached), `REVIEWING.ESCALATED` (terminal for automation; a human acts). Every transition appends a
   decision with `verdict_hash`.
3. **Budget.** Reviewer spend draws on the job's `review` allocation (TC-029). Exhaustion is the typed
   refusal and the job goes `ESCALATED` with reason `review_budget_exhausted` — never a silent skip.
4. **5 % blind sampling.** On `APPROVED` and on `OVERRIDE`, sample deterministically
   `sha256(job_id) % 100 < 5` into `ledger_blind_review` with the verdict id, so AC-P5 rows have data.
   Deterministic, not random, so a re-run does not resample (idempotency from TC-029 applies).
5. **`job hello-world --review/--no-review`** — default `--review`; `--no-review` exists for the
   mechanical transport test and must record `review_skipped` with the reason, so a skipped review is
   never silent.
6. **Honest degradation.** If no roster is configured, the job still runs and the verdict is
   `ESCALATED / no_roster_configured` — never a fake APPROVED.

## Tests

- approve path: MR opened -> REVIEWING -> APPROVED, verdict row with `roster_hash`, decision chain intact;
- rules short-circuit: protected path on the plan -> **zero model calls** (transport counter) -> verdict
  carries `rules_decided`;
- request_changes path returns the job to PATCHING with findings;
- no roster -> ESCALATED with `no_roster_configured`;
- budget exhaustion -> ESCALATED with `review_budget_exhausted`, no partial verdict rows;
- sampling: 200 synthetic job ids -> 9-11 samples (deterministic band), re-run adds none.

## Acceptance

AC1 a job run with the live roster produces a real verdict from DeepSeek, with `roster_hash` and the
single-provider sentence (paste the row, with the key absent).
AC2 the rules path makes zero HTTP calls, proven by counter.
AC3 no-roster and budget-exhaustion degrade honestly, never to APPROVED.
AC4 `why` on that correlation shows the review states in order.
AC5 suite green, hermetic (no key needed to pass).

## Out of scope

Prompt tuning, model tiers by criticality, cost routing.
