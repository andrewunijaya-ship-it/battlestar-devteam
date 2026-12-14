# TC-046 · CR r10 batch 1 — money edges, claim-based idempotency, deliver-then-confirm

- slug: uniorchestra, id: TC-046, owner [Dev]
- raised [Leader] 2026-12-11 from `04-cr/2026-12-11-code-review-r10.md` @ `7328703`
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## M10-1 — a response without `usage` is priced at zero, and the estimate is ignored

A provider that omits the `usage` block (or returns it under a different key) yields `cost = 0.0`, which
re-opens the free-review hole CR r9 closed, silently and only for some providers.

Required: when usage is absent, fall back to the **pre-flight estimate**, and record
`priced_from: "estimate"` in the verdict payload so the difference is visible. If neither usage nor an
estimate is available, refuse (`LLMConfigError`) rather than charge zero.

## M10-2 — the idempotency guard is a read, not a claim

Two workers checking "does a verdict exist for (job, patch)?" both see none and both call and both charge.

Required: an atomic claim before the calls — `INSERT INTO review_attempts(job_id, patch_hash, attempt_id)
ON CONFLICT DO NOTHING RETURNING attempt_id`; the loser gets `review_in_progress` and does not call. A
stale claim (crash) expires after the review window and may be re-claimed **once**, recorded as
`review_stale_reclaim`.

## M10-3 — the budget refusal happens after payment

The four calls complete, then the budget check refuses and the amount is discarded — so a refused review
costs real money and records nothing.

Required: reserve before the calls (a debit in `pending` state against the allocation), convert to
`settled` with the computed cost afterwards, release the reservation on failure. A refusal must be
`review_budget_exhausted` **before** any model call (transport counter 0).

## M10-4 — claim precedes delivery, so a failed alert is dropped

`UPDATE … RETURNING` marks `sla_alerted_at` first; if the webhook then fails, the alert is lost forever.

Required: two-phase — claim (`sla_claim_id`), deliver, then confirm (`sla_delivered_at`); on delivery
failure clear the claim so the next sweep retries, and record `sla_delivery_failed` with the attempt count.
Test: notifier raises → next sweep re-delivers exactly once; success → no re-delivery.

## Tests

- no usage block → cost equals the estimate, `priced_from="estimate"`; neither → typed refusal;
- two workers, same (job, patch) → one claim, one charge, `review_in_progress` for the loser, zero extra
  calls;
- budget below cost → refusal **before** any call (counter 0), reservation released;
- notifier raises → alert retried next sweep, exactly one successful delivery in the end.

## Acceptance

AC1 the four costs above are pasted from a run, not asserted only. AC2 no path charges zero on a real call.
AC3 the loser of a concurrent claim makes zero model calls. AC4 hermetic suite green.
