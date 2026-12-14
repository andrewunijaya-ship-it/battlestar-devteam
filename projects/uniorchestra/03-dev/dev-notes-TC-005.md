# TC-005 dev notes - `orca` control-plane core (part A)

Status: part A complete on `main`. Pure library only: no server, no storage, no
network and no new dependencies.

Spec sources (read-only, not copied into this repo): `Final_1.md` section 11
(A-4.3 contract, A-4.4 lease, A-4.5 handoff, I11) and
`Report_for_User_view.md` diagrams C, D and E. Task card:
`TC-005-orca-router-leases.md`.

## What exists

Package `uniorchestra/orca/`:

- **`contract.py`**
  - `TeamRegistration`: `team_id`, `capabilities`, `model_tier` (`low|std|high`),
    `os`, `slots`, `budget_cap`, `budget_used`, `endpoint`, `registered_at`,
    `last_heartbeat`, `health` (`ok|half|down`), `circuit_open`, plus live
    `load` (busy slots) refreshed by heartbeats.
  - `Job`: `job_id`, `required_capabilities`, optional `model_tier`, payload.
  - `TeamContract`: runtime-checkable Protocol with exactly the five A-4.3
    members (`can_handle`, `capacity`, `health`, `execute`, `cancel`).
    `TEAM_CONTRACT_MEMBERS` exposes the frozen set for tests and callers.
- **`registry.py`**
  - `TeamRegistry.register` upsert; re-registration replaces capabilities and
    endpoint while refreshing the heartbeat and keeping first-seen
    `registered_at`.
  - `heartbeat(team_id, load=None)` refreshes time/load; unknown ids return
    `False` and are never created.
  - `expire(now, timeout=90s)` removes teams past the heartbeat window.
  - `get`, `list`, `by_capability`, `by_capabilities`.
- **`router.py`**
  - `route(job, teams)` returns `RouteDecision(team_id, reasons, score)` or
    raises `NoTeamAvailable` (I11: never a silent drop).
  - Hard filters in order: capability subset, free slots, budget headroom
    (`budget_used < budget_cap`), circuit state, health. Healthy teams always
    beat half-health teams; half is used only when no healthy team qualifies;
    down teams are excluded.
  - Tier rule: a job that asks for a tier is served highest-first
    (`high > std > low`); a job without a tier takes the lowest qualifying
    tier (cost discipline).
  - Deterministic tie-break: lowest load ratio, then tier rank, then
    lexicographic `team_id`.
- **`leases.py`**
  - `LeaseStore` Protocol and `InMemoryLeaseStore`.
  - `issue(job_id, team_id, ttl=30m)`: one active lease per job; a repeat
    issue returns the existing lease, and only an expired lease is replaced.
  - `renew(job_id, at)`: extends from `at`.
  - `extend_for_ci(job_id, at)`: only while the queue reports
    `AWAITING_CI`/`blocked_on_ci`; otherwise refused.
  - `sweep(now)`: active leases at or past expiry become `expired` and the job
    is requeued exactly once through the injected queue callback.
  - `ack(job_id)`: releases the lease and marks the result accepted; repeated
    ack is a no-op.
- **`queue.py`**
  - States `pending`, `leased`, `blocked_on_ci` (alias `AWAITING_CI`), `done`,
    `failed`; counters `pending`, `in_flight` (leased only), `blocked_on_ci`,
    `done`, `failed`, `total`.
  - `spillback`/`requeue` always returns a job to `pending` (unknown jobs are
    enqueued, terminal jobs are untouched), preserving
    `total = pending + in_flight + blocked_on_ci + done + failed`.
  - A CI wait frees the worker slot: only `leased` jobs contribute to
    `team_load`.
  - `snapshot(teams)` produces one row per team (capabilities, capacity, load,
    free slots, tier, budget) plus fleet totals.

## Acceptance-criteria map

| AC | Where it is covered |
| --- | --- |
| AC1 self-registration / timeout | `registry.py`; `test_orca_registry.py` (`test_new_team_is_visible_without_restart`, `test_expire_removes_only_teams_past_the_window`) |
| AC2 capability and budget routing | `router.py`; `test_orca_router.py` (mismatch, over-budget, down, circuit, slots) |
| AC3 crash / lease expiry / reroute | `leases.py`, `queue.py`; `test_crashed_team_job_completes_on_another_team` |
| AC4 restart / re-register / ack once | `registry.py` upsert, `leases.ack` idempotence; registry and lease tests |
| AC5 partition / renew or requeue / idempotency | lease idempotent issue, `renew`, `sweep` exactly once; lease tests |
| AC6 CI jobs do not consume slots | `queue.py`; `test_awaiting_ci_does_not_consume_a_worker_slot` |
| AC7 spillback never drops a job | `queue.spillback`; 100-dispatch invariant test |
| AC8 no foreign vocabulary | `test_orca_vocabulary.py` scans every `orca/*.py` for the forbidden tokens |
| AC9 one-screen ops snapshot | `queue.snapshot(teams)`; `test_snapshot_has_one_row_per_team_and_fleet_totals` |

## Deliberately missing (later task cards)

- HTTP transport and `POST /teams/register` (server wiring).
- Postgres / durable lease and queue stores.
- Worker processes, long-poll or stream delivery, mTLS.
- Handoff decision-log rows and the 2.G ops UI (the `RouteDecision.reasons`
  and queue snapshot are the data those layers will consume).
- Real model calls, git traffic, credentials and cost accounting.

## Tests

`./.venv/Scripts/python.exe -m pytest -q` -> **175 passed**:
125 pre-existing Phase-1 / team_patch tests plus **50 new** `tests/test_orca_*.py`
tests. No sleeps, no network, no new dependencies.
