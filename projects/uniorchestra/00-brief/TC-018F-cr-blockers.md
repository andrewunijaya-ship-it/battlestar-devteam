# TC-018F · Fix the four CR blockers (auth, team identity, CI-wait leases, control-plane durability)

- slug: uniorchestra
- id: TC-018F
- owner: [Dev] (opencode)
- raised: [CR] verdict 2026-12-10 — `04-cr/2026-12-10-code-review.md`
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Blockers to close (verbatim from the CR report, with reproduction)

### B-S1 — dashboard has no auth and no CSRF defence
`app.py:46-325`, form POSTs at `76-133`. Any page the operator visits can POST a hidden form to
`/settings/gitlab` with an attacker's host+token; the probe succeeds, the token is stored, and the
product then observes the attacker's GitLab data.

Required:
- `@app.middleware("http")`: reject any non-GET whose `Sec-Fetch-Site` is `cross-site`, or whose
  `Origin` is present and not this host -> 403.
- Single-operator login: a login page posting an operator token (generated into `settings` on first
  boot, `operator.token`), setting an HMAC-signed session cookie. All routes except `/healthz` and
  `/login` require it; unauthenticated -> 303 to `/login`.
- Forms carry a CSRF token bound to the session; a missing/mismatched token -> 403.
- Never render the operator token back.

### B-S2 — orca control API is unauthenticated and carries no team identity
`orca/server.py:785-887`; `POST /result` (855) takes only a body; `report_result` never compares the
caller to `lease.team_id`.

Required:
- Bearer token `orca.api_token` (generated into `settings` on first boot); every `/orca/*` route
  requires it -> 401 otherwise.
- `ResultIn` and `AckIn` carry `team_id`; assert `lease.team_id == body.team_id` -> 409 otherwise.

### B-C1 — a job waiting on CI is expired, requeued, then refuses its own result
Reproduced: `pull -> leased`, `report awaiting_ci -> blocked_on_ci, lease expires 09:30`,
`tick +31min -> expired, state pending`, `late CI result -> 409 "is pending, not leased"`.

Required:
- `sweep` skips leases whose job is in the `AWAITING_CI` state group; it marks them `stale` and
  records an alert/decision instead of requeueing.
- `OrcaService.heartbeat` calls `leases.extend_for_ci(...)` when the heartbeating team holds the
  active lease for a CI-blocked job (US-1.11.2 / A-4.4: the 30 s heartbeat renews the 30 min lease).
- A crashed team's non-CI job must still expire and requeue exactly once (existing behaviour).

### B-C2 — the control plane lives in process memory; a restart destroys in-flight work
Reproduced: restart -> `fleet totals {pending:0,... total:0}`, `pull -> 404 (team unknown)`,
`result -> 404 unknown job`.

Required:
- `jobs` and `leases` tables in `db.SCHEMA`; implement the existing `LeaseStore` protocol as a
  SQLite store (`issue/renew/extend_for_ci/sweep/ack` already specified).
- `OrcaService` loads jobs and leases at boot and writes every transition through.
- Restart test: new app instance on the same db file -> fleet totals preserved, the same team can
  pull its queued work, and a pending result is accepted.

## Majors to close in the same change set (same files, small)

- **M-C3** `agent.py:422-448`: `run_once` never renews the lease while executing; renew on the
  heartbeat interval during execution.
- **M-C4** `orca/server.py:457-496`: `POST /orca/jobs` is not idempotent for a repeated enqueue;
  accept an `idempotency_key` and return the existing job for a repeat.
- **M-D2** `app.py:89,105`: `save_settings` can persist on a partial failure — make probe-then-persist
  hold on every exception path (test it).
- **M-D3** `projects.py:145-159`: `set_active` commits the flag before appending the decision; do both
  in one transaction so a crash cannot leave a flag change with no decision.

## Acceptance criteria

- AC1: cross-site POST -> 403; unauthenticated GET -> redirect to login; authenticated + CSRF works.
- AC2: `/orca/*` without bearer -> 401; result/ack from a different team -> 409.
- AC3: heartbeat every 30 s keeps an `AWAITING_CI` lease alive past 31 min and the late CI result is
  accepted; without heartbeat the job expires and requeues exactly once.
- AC4: restart on the same db preserves fleet totals, leases and jobs; a pre-restart result is
  accepted afterwards.
- AC5: repeated enqueue with the same idempotency key returns one job.
- AC6: a failed token probe leaves the previous token and adds no account row (test the exception
  path, not just the happy path).
- AC7: `set_active` either writes both rows or neither (inject a failure between them).
- AC8: the full suite passes; every test that calls a protected route authenticates through a shared
  fixture, and no test asserts on a 200 that is really a redirect.

## Out of scope

The remaining 19 majors/nits (numbers, timing, poller cursor semantics, recon auto-fix holes) — they
are recorded and will be triaged after the blockers; do not silently fix them here.

## Done when

pytest passes, pushed to main, hand-off line with the commit sha, and the CR reproduction commands
in `docs/dev-notes-TC-018F.md` show the fixed behaviour (paste the actual output).
