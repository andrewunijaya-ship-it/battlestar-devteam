# TC-014 · Wiring: orca HTTP service, dispatch loop, team agent

- slug: uniorchestra
- id: TC-014
- owner: [Dev] (opencode) → CR
- status: dispatched 2026-12-10
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

`orca`, `team_patch`, `team_review` and the poller exist as pure libraries that nobody calls.
This card makes the system run: a job enters, the router picks a team, a lease is issued, the
team executes the patch pipeline, the result comes back, the lease is acked — and every step
lands in the decision log with the same `correlation_id`.

Storage stays SQLite (G-06): the lease store is a Protocol with an in-memory/SQLite
implementation, so the Postgres swap is a later, contained change. Single-writer assumption
must be stated in the notes, not hidden.

## Scope

1. `uniorchestra/orca/server.py` — a FastAPI app (`create_orca_app(db_path)`) with:
   - `POST /orca/teams/register` (TeamRegistration), `POST /orca/teams/{team_id}/heartbeat`
   - `POST /orca/jobs` {correlation_id, required_capabilities, model_tier, subject} -> job_id,
     routed immediately; `409`-style result when no team qualifies (`NoTeamAvailable` reasons
     returned, never a 500)
   - `POST /orca/jobs/pull?team_id=` -> job + lease (or `204` when nothing qualifies)
   - `POST /orca/jobs/{job_id}/renew`, `POST /orca/jobs/{job_id}/result`,
     `POST /orca/jobs/{job_id}/ack`
   - `GET /orca/fleet` -> `queue.snapshot()` plus the registry table
   - `GET /orca/jobs/{job_id}` -> state, lease, last decision
   Every transition writes a decision row (`ORCA` stage: `job_queued`, `job_routed`,
   `lease_issued`, `lease_renewed`, `job_result`, `job_acked`, `lease_expired`, `no_team`).

2. `uniorchestra/agent.py` — `TeamAgent(client, registration, executor)`:
   - registers on start, heartbeats on an interval, long-polls for work, executes through an
     injected `executor(job) -> result`, reports, acks; `cancel()` sets a flag the executor can read.
   - Expiry path: if the agent dies before result, the server's sweep requeues the job exactly once.

3. Dispatch loop in the server (a background task or a `tick()` method the tests drive):
   - sweep expired leases -> requeue -> try to re-route (this is what proves the failure path).
   - never drop a job; queue invariants from `orca/queue.py` stay true.

4. Executor adapter: `uniorchestra/agent.py::patch_executor(engine_factory)` that drives a
   `TeamPatchEngine` from a job payload with deterministic stub artifacts (no model, no GitLab),
   returning a `JobResult` with the final state and the decision count.

5. Tests `tests/test_orca_wiring.py` (TestClient, no network, no real sleeps):
   - happy path: enqueue -> route -> pull -> result -> ack; one correlation_id across all
     decisions; job ends `done`, lease `acked`.
   - no qualifying team -> job stays `pending`, `no_team` decision with rejection reasons.
   - agent crash: pull, do not renew, advance the clock past TTL, `tick()` requeues once and a
     second team completes it; total job count unchanged (I11).
   - `AWAITING_CI` job does not consume a slot: enqueue while one job waits -> second job routes.
   - double result submission is rejected; double ack is a no-op.
   - fleet snapshot shape: one row per team with tier/capacity/load/budget.

## Acceptance criteria

- AC1: the happy path runs end to end inside one test, with the decision chain readable by
  `why.summarize` under the job's correlation_id.
- AC2: a crashed agent's job is requeued exactly once and completed by another team.
- AC3: no job is ever lost: `total == pending + in_flight + blocked_on_ci + done + failed`
  after every operation in every test.
- AC4: `NoTeamAvailable` reaches the caller as data (reasons), not as a 500.
- AC5: 267 existing tests stay green; no new dependencies.

## Out of scope

Real model calls, real GitLab writes, Postgres, multi-process deployment, auth on the orca API,
2.G rendering.
