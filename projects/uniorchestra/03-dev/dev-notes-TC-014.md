# TC-014 dev notes — orca HTTP service, dispatch loop and team agent

Status: complete on `main`. No new dependencies were added. No live GitLab,
model or network calls were made during development or testing.

## What changed

- `uniorchestra/orca/server.py` — `create_orca_app(db_path)` and the in-process
  `OrcaService` that wires the existing pure core together.
- `uniorchestra/agent.py` — `TeamAgent`, `JobResult` and `patch_executor`.
  `patch_executor(job)` collects the engine's decisions into
  `JobResult.decisions` as `{"stage", "reason_code", "inputs"}` entries and
  needs no database path. `sqlite_decision_sink(db_path, correlation_id)` is
  retained for in-process callers that want to persist as the engine runs; it
  is no longer on the default path.
- `uniorchestra/orca/server.py` — `POST /orca/jobs/{job_id}/result` accepts the
  transported `decisions` array, validates it (exact shape, JSON inputs, at
  most `MAX_RESULT_DECISIONS = 200`), appends the rows under the job's
  correlation in engine order, and only then writes `ORCA/job_result`.
- `uniorchestra/why.py` — `ORCA` is no longer a pipeline state. Summaries
  report pipeline `steps` and control-plane rows separately in `control`;
  a chain with only control rows reports `current_state == "QUEUED"`.
- `tests/test_orca_wiring.py` — 10 tests, all using `fastapi.testclient` and an
  injected clock; no sleeps and no subprocesses.

## Route table

| Method | Path | Body / query | Result |
| --- | --- | --- | --- |
| `POST` | `/orca/teams/register` | `TeamRegistrationIn` | team view; upsert by `team_id` |
| `POST` | `/orca/teams/{team_id}/heartbeat` | `{load?}` | refreshed team; `404` if unknown |
| `POST` | `/orca/jobs` | `{correlation_id, required_capabilities[], model_tier?, subject}` | `200` with `job_id` + routed team, or `409` with `reasons` and the still-pending `job_id` |
| `POST` | `/orca/jobs/pull?team_id=X` | query `team_id` | `200 {job, lease}`, `204` when nothing qualifies, `404` for an unknown team |
| `POST` | `/orca/jobs/{job_id}/renew` | — | `200 {lease}`; `409` when the lease is no longer active |
| `POST` | `/orca/jobs/{job_id}/result` | `{status, detail, decisions[]}` | `200`; `409` on a duplicate/terminal result; `422` on an unknown status or malformed decision |
| `POST` | `/orca/jobs/{job_id}/ack` | — | `200 {lease}`; a second ack is a no-op with no new decision |
| `GET` | `/orca/fleet` | — | `queue.snapshot(registry)` → `{teams[], totals{}}` |
| `GET` | `/orca/jobs/{job_id}` | — | `{state, lease, decisions[], ...}` |
| `GET` | `/healthz` | — | liveness probe |

The state is in `app.state`: `service`, `registry`, `queue`, `leases` /
`lease_store`, `jobs`, and `tick`. `app.state.tick(now)` (also `app.tick` and
the module-level `tick(app, now)`) drives the dispatch sweep without a
background thread. SQLite is used only for the existing hash-chained decision
log via `decisions.append`; no new tables were added.

`POST /orca/jobs` enqueues first and then routes immediately. If
`orca.router.route` raises `NoTeamAvailable`, the job stays `pending`, an
`ORCA/no_team` decision records the rejection reasons, and the caller gets a
`409` whose body contains both top-level `reasons` and `detail.reasons`.

## Decision codes

Every row written by this service has stage `ORCA` and the job's
`correlation_id`.

| Reason code | When |
| --- | --- |
| `job_queued` | `POST /orca/jobs` stores the job |
| `job_routed` | enqueue, pull-after-park, or tick re-route selects a team |
| `lease_issued` | a team pulls the job and receives a lease |
| `lease_renewed` | `POST /orca/jobs/{job_id}/renew` extends an active lease |
| `job_result` | a result is accepted (`done`, `failed` or `blocked_on_ci`) |
| `job_acked` | the result lease is accepted; duplicate acks write nothing |
| `lease_expired` | `tick()` sweeps an active lease past its TTL |
| `no_team` | routing found no qualifying team (enqueue, pull or tick) |

## Dispatch and leases

- A lease is issued only on pull, matching Diagram D. Routing before pull is
  a reservation; the job remains `pending` until the team asks for it.
- `tick(now)` calls the existing `InMemoryLeaseStore.sweep`, which expires and
  requeues each overdue lease exactly once. The service then writes
  `lease_expired` and re-routes the now-pending job. The immediate retry
  prefers a different team, falling back to the same team if it is the only
  candidate, so a crashed team's job can be completed elsewhere without ever
  duplicating the job.
- `blocked_on_ci` does not consume a worker slot: `queue.team_load` only counts
  `leased` jobs, and the service derives registry load from the queue before
  every route. A second job can therefore route while the first waits on CI.
- `patch_executor` stops at green `CIStatus`; it deliberately does not emit a
  `human_merge`. The final engine state for the stub pipeline is
  `INTEGRATING.AWAITING_CI` (10 engine decisions), because only a human may
  complete the job. A caller that wants the happy-path terminal result can
  inject a simple executor returning `JobResult(status="done")`. The ten
  decisions are returned in `JobResult.decisions` as `PLANNING`,
  `CODING.REBASING`, `CODING.EDITING`, `REVIEWING.PRE_REVIEWING`, `TESTING`,
  `CODING.DOCUMENTING`, `REVIEWING.FINAL_REVIEWING`,
  `INTEGRATING.COMMITTING`, `INTEGRATING.PR_OPENING`,
  `INTEGRATING.AWAITING_CI`, so `why` can explain a wired job instead of
  reporting only `ORCA` control rows.

## Decision transport (TC-014G)

The control plane owns the decision log; the agent ships its decisions with the
result. A team agent is a separate process on a separate OS with its own data
plane (spec §5A.3), so it must not need the orca's SQLite file.

- `JobResult.decisions` is a list of `{"stage", "reason_code", "inputs"}`
  entries in engine order. `patch_executor(job)` always populates it.
- `TeamAgent.report` includes that list in the `/result` body.
- `OrcaService.report_result` validates the whole array up front
  (`MAX_RESULT_DECISIONS = 200`, exact keys, non-empty strings, object inputs,
  JSON-serialisable inputs). Invalid input is a `422` before the queue state or
  the log changes. A valid array is appended under the job's `correlation_id`
  in order, then `ORCA/job_result` is written.
- Decisions are persisted at most once per job (`JobMeta.decisions_recorded`),
  so a later accepted result cannot duplicate the stage rows; a duplicate
  `awaiting_ci` result is rejected with `409` like any other duplicate.
- `sqlite_decision_sink` remains for direct in-process use but is not required
  by the default path.

## Single-writer limitation

The registry, queue, lease store and `jobs` dict are in-process Python
objects. This service is correct for **one orca process** (the current Phase-1
assumption). It is not safe to run two orca workers against the same fleet:
there is no cross-process queue lock, no shared lease table, and the in-memory
`jobs` dict is not shared. The hash-chained decision log is serialised with
SQLite `BEGIN IMMEDIATE`, so it remains internally consistent, but that does
not make the control plane multi-writer.

Moving to Postgres means implementing the existing `LeaseStore` protocol
(plus the queue and registry) against shared tables and keeping the same
`issue/renew/sweep/ack` semantics. The HTTP layer does not need to change.

## What is missing / out of scope

- **Postgres lease/queue store** — the in-memory store is the only
  implementation used by this service.
- **Auth on the orca API** — registration, pull, result and ack are
  unauthenticated. mTLS or bearer tokens are a later task.
- **Real executor** — `patch_executor` uses deterministic stub artifacts and
  makes no model, network or GitLab calls. It does not drive a real coder,
  reviewer, CI or merge.
- **Background dispatcher** — the tick is a method tests drive. A production
  deployment still needs a scheduler loop around `app.state.tick(now)`.
- **Fleet-level HA / multi-writer** — see the single-writer limitation above.
- **Live integrations** — no live GitLab or model calls were made.

## Tests

`./.venv/Scripts/python.exe -m pytest -q` → **284 passed**. That is the 280
TC-014/TC-014F tests plus four new cases:

- `test_result_transport_without_db_path_persists_stages_and_why` — a plain
  `patch_executor` ships the ten stage decisions; the server persists them in
  engine order then `ORCA/job_result`, `why.control` holds the control rows,
  `current_state` is `INTEGRATING.AWAITING_CI`, and the stuck text names the
  human merge;
- `test_malformed_transported_decision_is_422_with_no_partial_rows` — missing,
  mistyped or unknown-shape entries are `422` and write nothing;
- `test_transported_decision_cap_is_enforced_without_writes` — more than 200
  entries is `422` with no partial rows;
- `test_second_awaiting_ci_result_is_rejected_without_new_rows` — the second
  result is `409` and adds no rows.

`test_patch_executor_stops_at_green_ci_without_a_human_merge` now asserts the
returned decision list shape, and `test_duplicate_result_is_rejected_...`
asserts a duplicate terminal result adds neither `job_result` nor stage rows.
`test_in_process_decision_sink_still_works_when_used_directly` covers the
retained `sqlite_decision_sink`.
