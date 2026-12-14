# TC-018F dev notes — CR blockers and named majors

Status: complete on `main`. No branches, no pull requests. No live GitLab,
model or network calls were made while developing or testing this card.

## What changed

### B-S1 — dashboard auth and CSRF (`uniorchestra/app.py`, `uniorchestra/auth.py`)

- `operator.token` is generated once into `settings` on first boot and is never
  exposed by `public_view`, a template or an API response.
- `GET /login` creates an anonymous CSRF-bearing session; `POST /login` checks
  that CSRF token and the operator token, then rotates to an authenticated
  HMAC-signed session cookie (`uniorchestra_session`).
- A `@app.middleware("http")` guard rejects any non-GET with
  `Sec-Fetch-Site: cross-site` or an `Origin` whose host is not this host (403).
- All routes except `/healthz` and `/login` require an authenticated session;
  unauthenticated requests are sent to `/login` with 303.
- Every form carries a session-bound `csrf_token`; missing/mismatched tokens
  are 403. The login page, dashboard, settings and project forms are covered.

### B-S2 — orca bearer auth and team identity (`uniorchestra/orca/server.py`)

- `orca.api_token` is generated once into `settings` on first boot and is stable
  across restarts.
- Every `/orca/*` route requires `Authorization: Bearer <orca.api_token>` and
  returns 401 otherwise. `/healthz` stays public.
- `ResultIn` and `AckIn` carry `team_id`; result and ack compare it with the
  active lease and return 409 when another team tries to report or ack.

### B-C1 — CI-wait leases (`uniorchestra/orca/leases.py`, `orca/server.py`)

- `sweep` leaves jobs in the AWAITING_CI group in place. An overdue CI lease is
  marked `stale`, an `ORCA/lease_stale` decision is recorded, and the job is not
  requeued. A late CI result is still accepted.
- `OrcaService.heartbeat` calls `leases.extend_for_ci(...)` for each CI-blocked
  job whose active lease belongs to the heartbeating team (30 s heartbeat renews
  the 30 min lease).
- Non-CI leases still expire and requeue exactly once; the second sweep is a
  no-op.

### B-C2 — durable jobs and leases (`uniorchestra/db.py`, `orca/leases.py`, `orca/server.py`)

- `jobs`, `leases` and `teams` tables were added to `db.SCHEMA`.
- `SqliteLeaseStore` implements the existing `LeaseStore` protocol
  (`issue/renew/extend_for_ci/sweep/ack`) with a row per job.
- `OrcaService` rehydrates jobs, queue state, team registrations and leases at
  boot and writes every transition through SQLite. A new app instance on the
  same file preserves fleet totals, pending/leased work and the same team's
  ability to pull queued work or finish a pre-restart lease.

### Named majors

- **M-C3** (`uniorchestra/agent.py`): `run_once` runs the executor on a worker
  and renews the lease on the heartbeat interval while it executes, checking
  both the injected clock and real monotonic time.
- **M-C4** (`orca/server.py`): `POST /orca/jobs` accepts `idempotency_key`; a
  repeat returns the existing job and never inserts a second row.
- **M-D2** (`app.py`, `projects.py`, `settings_store.py`, `decisions.py`):
  probes are read-only; account/project/link decision and the GitLab token are
  written in one transaction, so any failure rolls the whole link back.
- **M-D3** (`projects.py`): `set_active` writes the flag and its REGISTRY
  decision in one transaction; a failure between them rolls both back.

## Acceptance-criteria map

| AC | Tests |
| --- | --- |
| AC1 | `tests/test_tc018f_dashboard.py` — redirect, cross-site 403, missing/wrong CSRF 403, authenticated toggle, token never rendered |
| AC2 | `tests/test_tc018f_orca.py` — bearer 401, wrong-team result/ack 409, correct team accepted |
| AC3 | `tests/test_tc018f_orca.py` — heartbeat keeps CI lease active past 31 min, no-heartbeat CI lease goes stale, crashed non-CI lease requeues once |
| AC4 | `tests/test_tc018f_durability.py` — same-file restart preserves totals/leases/jobs and accepts a pre-restart result |
| AC5 | `tests/test_tc018f_orca.py` — repeated idempotency key returns one job |
| AC6 | `tests/test_tc018f_transactions.py` — probe failure and post-account-write failure leave the old token and no account |
| AC7 | `tests/test_tc018f_transactions.py` — injected decision failure leaves the flag unchanged |
| AC8 | `tests/conftest.py` authenticates the shared dashboard client through the login form; full suite is green |

## Full suite

```text
$ ./.venv/Scripts/python.exe -m pytest -q
383 passed, 1 warning
```

The warning is Starlette's existing `httpx` TestClient deprecation notice; it is
not produced by this change.

## CR reproduction commands and actual output

Run from the repository root:

```bash
PYTHONPATH=. ./.venv/Scripts/python.exe scripts/repro_tc018f.py
```

Actual output (2026-12-10):

```text
B-S1 dashboard auth + CSRF
  unauthenticated GET / -> 303 /login
  cross-site POST -> 403
  form POST without CSRF -> 403
  form POST with CSRF -> 400 (no account linked)
  operator token rendered anywhere -> False

B-S2 orca bearer auth + team identity
  GET /orca/fleet without bearer -> 401
  pull team-a -> 200
  result from team-b -> 409
  result from team-a -> 200

B-C1 CI-wait leases
  heartbeat every 30s: tick= [] state= blocked_on_ci lease= active late_result= 200
  no heartbeat: tick= [] state= blocked_on_ci lease= stale late_result= 200
  crashed non-CI: first_tick_requeued= 1 second_tick_requeued= 0 state= pending routed_team_id= team-b

B-C2 restart durability
  before restart totals = {'pending': 1, 'in_flight': 1, 'blocked_on_ci': 0, 'done': 0, 'failed': 0, 'total': 2}
  after restart totals  = {'pending': 1, 'in_flight': 1, 'blocked_on_ci': 0, 'done': 0, 'failed': 0, 'total': 2}
  pre-restart result -> 200
  same team pulls queued work -> 200 job_is_second = True

M-C4 idempotent enqueue
  first_id == second_id -> True rows = 1

M-D2 probe-then-persist
GitLab link failed for https://gitlab.example: probe rejected
  failed probe -> 400 previous_token_kept = True accounts = 0

M-D3 transactional set_active
  injected decision failure -> active still = 1 decision_rows = []
```

## Out of scope

The remaining 19 majors/nits from the CR report were not changed. In
particular, timing/number formatting, poller cursor semantics and the recon
auto-fix holes remain for separate triage.
