# TC-040 · CR r9 batch 1 — price the review, fail closed, never advance unrecorded

- slug: uniorchestra, id: TC-040, owner [Dev]
- raised [Leader] 2026-12-11 from `04-cr/2026-12-11-code-review-r9.md` @ `9eecd18`
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## B9-1 (BLOCKER) — price from tokens, never from the payload

`hello_world.py:731` passes `review_cost=float(_field(job, "review_cost", 0.0))`; `review_stage.py:423`
compares that against the remaining allocation and `reviewer.py:581` charges it. With the shipped default
the gate is `0.0 > remaining` — never true — so `review_budget_exhausted` cannot fire and reviews are free.

Required:
- roster gains per-provider rates: `providers.<name>.usd_per_1k_in` / `usd_per_1k_out`;
- `Reviewer.report` computes `cost` from the `usage` it already collects;
- `run_review` sums the four report costs and charges **that**;
- `review_cost` is a pre-flight *estimate* only; if the roster has no rate configured and the estimate is
  `0.0`, refuse with a `LLMConfigError`-shaped typed error (fail closed, never free);
- M9-8 in the same change: a job-supplied `review_budget` that JSON cannot carry must not raise — coerce or
  reject with a typed error.

## M9-1 — APPROVED advances when the verdict row was not written

When `persisted is False`, the state must go `REVIEWING.ESCALATED / verdict_not_recorded`, never
`APPROVED`. Advance only on `persisted is True`.

## M9-2 — a job payload can switch the review off

`--no-review` must be a privileged decision: only the operator path (`--no-review` on the CLI) may set it;
a job payload asking for `review=false` is refused with `review_disable_not_allowed` and the job
escalates. `review_skipped` stays recorded with the reason and the actor.

## M9-9 — a re-run repeats the four model calls and the charge

One review attempt per `(job_id, patch_hash)`: the second run returns the stored verdict with
`review_reused`, zero model calls (prove with the transport counter) and zero additional charge.

## Tests

- priced run: stub client returns usage; assert charge equals the computed cost and the allocation
  decreases by exactly that; second run adds nothing;
- no rate configured -> typed refusal, no verdict, no charge;
- `persisted is False` -> `REVIEWING.ESCALATED / verdict_not_recorded`;
- payload `review=false` -> `review_disable_not_allowed`, escalated; CLI `--no-review` -> `review_skipped`;
- same `(job, patch)` twice -> one verdict, `review_reused`, 0 extra calls.

## Acceptance

AC1 the four costs and the charge agree to the cent in a pasted run. AC2 budget exhaustion is reachable
(set allocation below cost -> `review_budget_exhausted`). AC3 nothing advances without a persisted
verdict. AC4 hermetic suite green. AC5 live re-run of `job hello-world` shows a non-zero `review consumed`
in the verdict payload.
