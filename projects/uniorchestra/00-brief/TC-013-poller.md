# TC-013 · GitLab poller — events without an inbound URL (replaces the webhook test)

- slug: uniorchestra
- id: TC-013
- owner: [Dev] (opencode) → CR
- raised: 2026-12-10, owner: "current url for webhook is invalid, can skip this part first?"
- status: dispatched

## Why this card exists

The webhook path (`POST /webhooks/gitlab`) is built and unit-tested, but it cannot be
exercised on this node: the app is behind NAT, so GitLab has no URL to deliver to. Rather
than fake it, ingest is inverted: poll the GitLab API on a cursor. Identical decision rows,
no inbound exposure, and it doubles as the backfill that G-09 says is missing.

Webhook support stays in the code; it becomes the low-latency path once the deployment has
a public endpoint. Two adapters, one event shape — that is the point of the `TypedEvent`
boundary.

## Scope

1. `uniorchestra/poller.py`
   - `Poller`: for each **active** project only, fetch
     `GET /projects/:id/merge_requests?updated_after=<cursor>&state=all`,
     `GET /projects/:id/pipelines?updated_after=<cursor>`, and
     `GET /projects/:id/issues?updated_after=<cursor>`.
   - Convert each API object into the same payload shape the webhook path produces
     (`object_kind`, `project.path_with_namespace`, `object_attributes`, `user`), then call
     `events.ingest` — one code path for decisions, whichever way the event arrived.
   - Stable synthetic UUID per object+version (e.g. `poll:mr:<iid>:<updated_at>:<state>`)
     so a re-poll is deduped by the existing unique index, not by bookkeeping in memory.
   - Cursor per project+kind in a new `poll_cursor` table (created by the existing
     `CREATE TABLE IF NOT EXISTS` schema — no ALTER needed on existing DBs).
   - 429 handling: honour `Retry-After`, stop the run cleanly and keep the cursor where it
     was; never advance a cursor past events that were not stored.
2. CLI: `python -m uniorchestra poll [--once] [--interval 300] [--project <path>]`.
3. Tests `tests/test_poller.py` with `httpx.MockTransport`:
   pagination across two pages; incremental cursor (second poll only fetches newer);
   re-poll stores nothing twice; deactivated project is skipped entirely; archived project
   still skipped unless reactivated; 429 stops without advancing the cursor; an unknown
   payload shape is skipped without crashing the run.

## Acceptance criteria

- AC1: one poll of a fixture project produces the same decision stages as the equivalent
  webhook events would (`PLANNING`, `CODING.EDITING`, `TESTING`, `INTEGRATING.AWAITING_CI`).
- AC2: a second identical poll adds zero events and zero state decisions (only a
  `poll_noop`-style row is acceptable, at most one per project per run).
- AC3: a deactivated project is not polled at all (assert no request for it).
- AC4: cursor never advances past a failed page or a 429.
- AC5: 258 existing tests stay green; no new dependencies.

## Out of scope

Real-time latency, webhook retries, note/comment ingestion (MR + pipeline + issue only),
per-project intervals, rate-limit budgeting across the fleet.
