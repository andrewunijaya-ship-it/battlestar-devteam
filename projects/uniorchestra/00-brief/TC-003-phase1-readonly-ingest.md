# TC-003 · Phase 1 — GitLab read-only ingest + decision log + `why`

- slug: uniorchestra
- id: TC-003
- owner: [Dev] → CR → QA
- due: 2026-12-17 (2 weeks from Phase-1 start, per `gitlab.md`)
- parent: TC-000 · gated on TC-001, TC-002, OD-1, OD-2, OD-4

## Scope

The Phase-1 vertical slice and its leadership stop point: **no writes to GitLab, ever**. Deliver:

1. `gitlab-adapter` process — webhook receiver (`issue.*`, `merge_request.*`, `pipeline.*`, `note.*`, `push`), API poller as backfill, `TypedEvent` normalisation, dedupe by event id, rate cap, read-only token use.
2. Decision log store + writer — append-only `decision` rows with `correlation_id`, stage, reason_code, inputs, hashes, `tenant_id`.
3. Step-state reconstruction — from MR, pipeline and merge events, rebuild the nine step states of Part I §4 (PLANNING → AWAITING_CI) as *observed* states with the evidence that produced each.
4. `why <mr>` CLI/API — for a given MR: states passed, who/what decided each, timestamps, artifacts and hashes, current state, and if stuck, the reason with the last blocking evidence.
5. Recorded fixtures for every event type + a replay command that rebuilds state from fixtures with no network.

## Acceptance criteria

- AC1: replaying the fixture set yields, for the sample MR, the expected state chain with one evidence row per state; the chain is asserted in a test, not eyeballed.
- AC2: `why` prints, per state: state name, decider (human/agent/bot), timestamp, artifact hash (or `none`), and the reason the state was entered.
- AC3: a duplicate webhook delivery produces exactly one decision row (dedupe key asserted).
- AC4: the adapter holds a read-only token; an attempted write (MR note) is refused by GitLab and post-processed as `write_forbidden` — the attempt is logged and the test proves no mutation occurred.
- AC5: no request logged against the GitLab API uses POST/PUT/PATCH/DELETE except auth/session endpoints; asserted from the request log, not from code review.
- AC6: `correlation_id` is stable across an adapter restart; events arriving before/after restart join the same chain.
- AC7: state reconstruction is idempotent — replaying twice leaves byte-identical decision rows (no duplicate, no reordering).
- AC8: the Phase-1 stop point is documented: what leadership can ask and what the system answers, with one worked example.

## Out of scope

Dispatch, leases, routing, any team agent (TC-004/005); writing to GitLab; 2.G UI beyond a text/JSON rendering of the chain.

## Gate / notes

- Without OD-4 this card runs against recorded fixtures plus a local GitLab instance; the `why` result on fixtures is the accepted Phase-1 evidence, declared as such.
- This card is the project's first honest deliverable: a decision log that can answer "why" before any automation is switched on.
