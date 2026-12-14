# TC-041 · CR r9 batch 2 — identity, concurrency, projections, the deselected proof

- slug: uniorchestra, id: TC-041, owner [Dev]
- raised [Leader] 2026-12-11 from CR r9 @ `9eecd18` (majors 3-7)
- depends on: TC-040 (same area; do not start until it is merged)
- repo `andrewunijaya-ship-it/uniorchestra`, `main` only

## M9-3 — `strict` independence is satisfied by one endpoint under two names

`provider_count` counts provider **names**. Two providers pointing at the same `base_url` (or one provider
declared twice under different names) satisfies `strict` while the correlation the rule exists to prevent
is fully present.

Required:
- provider identity = `(base_url normalised, api_key fingerprint)`, not the operator-supplied name;
- `provider_count` counts **distinct endpoints**; two names on one endpoint = 1, and `strict` refuses;
- the roster page and `model validate` name the collision (`'fast' and 'pro' both point at
  https://api.deepseek.com/v1`);
- test: two providers, same base_url, five distinct model ids -> `strict` refuses, `provider_count == 1`,
  the note is emitted.

## M9-4 — concurrent SLA sweeps deliver the same alert twice

Two sweep processes both read an unalerted row and both emit. Required: **claim then deliver** — a single
`UPDATE ... WHERE sla_alerted_at IS NULL RETURNING id` decides the winner; the loser delivers nothing.
Test with two connections sweeping the same 4 h-old row: exactly one alert decision, one delivery attempt.

## M9-5 — lock expiry uses the caller's clock and there is no fence

A slow client or skewed clock can let a second owner acquire an expired-by-server-time-but-not-by-client
lock while the first still believes it holds it.

Required:
- expiry decided in SQL against `now()` (database clock), never the caller's `datetime.now()`;
- a **fencing token**: monotonically increasing per lock row, returned with the `Lock`; every write that
  depends on the lock carries the token and is refused (`StaleFence`) when the row has moved on;
- test: acquire, force expiry server-side, acquire again from another owner, then attempt a write with the
  first owner's fence -> `StaleFence`, and the second owner's write succeeds.

## M9-6 — the three context projections are never wired into the reviewer prompt

`team_review/context.py` builds coder/reviewer/arbiter projections, but the reviewer prompt is assembled
without them, so the isolation and the `context_hash` describe a bundle that is never delivered.

Required: assemble the reviewer messages **from** the projection, hash exactly what is sent, and add a
test that the prompt body contains the projected fields and no field excluded by the projection
(specifically: no other reviewer's verdict, no `issue_body` for the coder role).

## M9-7 — the only test that proves the roster hash moves is permanently deselected

`addopts = -m "not live"` deselects it in every CI step, and `-m live` needs a key. The rule "a roster
change moves the hash" therefore has no executing proof.

Required: make the hash-movement proof hermetic (mock transport, no key), keep the live test for the real
provider path, and confirm in CI logs that the hermetic one runs.

## Nits

The nine nits in CR r9 §8 — close what is cheap inside these files; list the rest with a reason.

## Acceptance

AC1 two-names-one-endpoint is refused in `strict` and counted as 1. AC2 duplicate alert impossible under two
concurrent sweeps (pasted output). AC3 stale fence refused after steal (pasted output). AC4 the reviewer
prompt is built from the projection and the hash covers what was sent. AC5 the roster-hash proof runs in
CI without a key (paste the job line). AC6 hermetic suite green.
