# TC-018I dev notes — B4-1: foreign stale leases are reported, not fatal

Status: complete on `main`. No branches, no pull requests. No live network,
model or CI calls were made while developing or testing this card.

This card supersedes TC-018H AC2: a foreign heartbeat on a stale lease no
longer returns `409` from the fleet heartbeat endpoint. A direct
`POST /jobs/{id}/renew` by a non-holder still returns `409`.

## What changed

### Server — collect foreign stale leases instead of raising

`uniorchestra/orca/server.py`

- `OrcaService.heartbeat` walks the CI-waiting jobs once and collects a
  rejection instead of raising inside the loop:
  `{"job_id", "holder", "reason": "foreign_stale_lease"}`.
- The loop keeps going, so the caller's own stale leases are revived and its
  active CI leases are extended on the same request.
- Each rejection appends one `ORCA/lease_foreign_heartbeat` decision to that
  job's correlation. Inputs are only `job_id`, `holder` and `reason`; no token
  or job subject is written.
- The endpoint returns `200` with `rejected` (always present, even when empty),
  `extended` and `revived`.
- `OrcaService.renew` is unchanged: an explicit renewal by a non-holder is
  still `409` and leaves the lease untouched.

### Agent — non-401 4xx heartbeats are non-fatal

`uniorchestra/agent.py`

- A `4xx` heartbeat that is not `401` is logged at warning, advances
  `_last_heartbeat` and returns, so the pull cycle continues. `401` remains a
  hard authentication failure.
- The existing `404` path still re-registers the team and also refuses to let a
  failed re-registration escape into the loop.

### Tests

`tests/test_tc018h_orca.py`, `scripts/repro_tc018i.py`

- Two teams, both CI leases stale: team B's heartbeat returns `200`, `rejected`
  names team A's job, team B's lease is revived and accepts its late result,
  and team A's lease is byte-for-byte unchanged.
- Team B's agent heartbeats and pulls a queued job in the same cycle.
- A non-401 `4xx` heartbeat response is logged, advances the heartbeat clock
  and still allows the pull in that cycle.
- A heartbeat with nothing stale returns `rejected: []`.
- Direct `/renew` by a non-holder on a stale lease still returns `409`.
- The TC-018H single-team holder-revive test still passes.

## Acceptance-criteria map

| AC | Tests |
| --- | --- |
| AC1 foreign stale lease never blocks own maintenance or the pull cycle | `tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller`, `tests/test_tc018h_orca.py::test_agent_heartbeat_does_not_stop_the_pull_cycle`, `tests/test_tc018h_orca.py::test_agent_heartbeat_ignores_a_non_401_4xx_and_still_pulls` |
| AC2 rejection visible per job, one decision row per entry | `tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller` |
| AC3 `/renew` by a non-holder remains `409` | `tests/test_tc018g_orca.py::test_renew_requires_the_lease_holders_team_id`, `tests/test_tc018h_orca.py::test_renew_by_a_non_holder_on_a_stale_lease_is_still_409` |
| AC4 no token or job subject in `lease_foreign_heartbeat` inputs | `tests/test_tc018h_orca.py::test_foreign_stale_lease_is_reported_per_job_and_does_not_block_the_caller` |
| AC5 full suite green | 403 passed (399 + 4 new) |

## Two-team probe

Command, from the repository root:

```bash
PYTHONWARNINGS=ignore PYTHONPATH=. ./.venv/Scripts/python.exe scripts/repro_tc018i.py
```

Actual redacted output (2026-12-10):

```text
TC-018I two-team stale leases
  at +31m -> job-a=stale job-b=stale
  team-b agent heartbeat at +36m -> rejected=[{"holder": "team-a", "job_id": "job-ddaba1ab68c3", "reason": "foreign_stale_lease"}] revived=[{"expires_at": "2026-01-01T13:06:00+00:00", "job_id": "job-1e104200ca91", "lease_id": "job-1e104200ca91#afedfeaf6547"}]
  job-a lease after -> stale expires_at=2026-01-01T13:31:00+00:00 unchanged=True
  job-b lease after -> active expires_at=2026-01-01T13:06:00+00:00
  team-b agent cycle at +36m -> pulled=['job-164652c328cd'] result=done state=done
  direct renew job-a by team-b -> 409
  decisions -> corr-a: job_queued, job_routed, lease_issued, job_result, lease_stale, lease_foreign_heartbeat; corr-b: job_queued, job_routed, lease_issued, job_result, lease_stale, lease_revived
```

The probe shows both leases stale, team B's heartbeat reviving only its own job,
team B's agent pulling in the same cycle, team A's lease untouched and a direct
non-holder renewal still rejected with `409`.

## Full suite

```text
$ ./.venv/Scripts/python.exe -m pytest -q
403 passed, 1 warning
```

The warning is Starlette's existing `httpx` TestClient deprecation notice; it is
not produced by this change.

## Out of scope

Other CR round-4 findings not named by this card.
