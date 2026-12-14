# TC-018I · B4-1: a foreign stale lease must not abort the fleet's heartbeat

- slug: uniorchestra
- id: TC-018I
- owner: [Dev] (opencode)
- raised: [CR] round 4, `04-cr/2026-12-10-code-review-r4.md` — B4-1 (1 blocker)
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Leader amendment to TC-018H AC2 (binding)

TC-018H's AC2 said "a foreign heartbeat on a stale lease -> 409 and changes nothing". That AC was
wrong, and CR r4 proved it: the 409 is raised inside the loop that also extends the **caller's own**
leases, so one team's stale lease rejects every other team's heartbeat for the whole grace window.
The AC is replaced by:

> A foreign heartbeat does not touch the lease, is reported per job, and never prevents the caller's
> own leases from being extended or revived. A direct `POST /jobs/{id}/renew` by a non-holder still
> returns 409, because that request is unambiguously about one lease.

## Defect (measured by CR)

`orca/server.py:866-871` (raise inside `for meta in self.jobs.values()` at `:855`) + `agent.py:448-457`
and `:608-611`. Two teams' CI leases went stale; team B, alive and heartbeating, got 409 on every
heartbeat because team A's stale lease was earlier in the map. Consequences measured: team B's own
stale lease was never revived, its job was abandoned at the deadline, its finished result was refused
with "result already recorded", and its agent made zero `pull` calls in three cycles because
`run_once` heartbeats before it pulls and `_last_heartbeat` only advances on success.
Secondary: `registry.heartbeat` and `_persist_team` commit before the loop, so the request persists a
heartbeat and then fails it — neither a rejection nor an acceptance.

## Required change

1. Server (`heartbeat`): collect instead of raise.
   - For each job with a stale lease: if `lease.team_id != team_id`, append
     `{"job_id", "holder", "reason": "foreign_stale_lease"}` to a `rejected` list and `continue`.
   - Finish the loop so the caller's own stale/active leases are still extended/revived.
   - Append one `ORCA/lease_foreign_heartbeat` decision per rejected entry (no token, no subject).
   - Return `200` with `{"rejected": [...], "extended": [...], "revived": [...]}` (shape free, but
     `rejected` must be present even when empty).
2. Agent: `heartbeat` treats a 4xx that is not 401 like the existing 404 branch — log at warning,
   advance `_last_heartbeat`, return — so one unrelated condition cannot stop the pull cycle.
3. Tests:
   - two teams, both CI leases stale, team B heartbeats -> 200, `rejected` names team A's job, team B's
     lease is revived and its late result accepted, and team A's lease is untouched;
   - team B's agent pulls in the same cycle (no idling);
   - direct `/renew` by a non-holder still 409;
   - a heartbeat with nothing stale returns `rejected: []`;
   - the prior single-team revive test still passes.

## Acceptance criteria

- AC1: a foreign stale lease never blocks the caller's own lease maintenance or its pull cycle.
- AC2: the rejection is visible per job in the response and in one decision row per entry.
- AC3: `/renew` by a non-holder remains 409.
- AC4: no token or job subject appears in `lease_foreign_heartbeat` inputs.
- AC5: full suite green (399 + new).

## Done when

pytest passes, pushed to main, hand-off with sha, and `docs/dev-notes-TC-018I.md` pastes the
two-team probe output (both leases stale -> B heartbeats -> B revived, B pulls, A untouched).
