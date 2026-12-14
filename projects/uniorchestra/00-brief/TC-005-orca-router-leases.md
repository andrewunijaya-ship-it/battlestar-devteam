# TC-005 · orca control plane — registry, router, leases, requeue

- slug: uniorchestra
- id: TC-005
- owner: [Dev] → CR → QA
- due: 2026-12-24 (Phase 2, parallel with TC-004)
- parent: TC-000 · gated on TC-003, OD-1, OD-2

## Scope

The coordinator, and nothing more than a coordinator. Deliver:

- Registry: `POST /teams/register` (team_id, capabilities, model_tier, os, slots, budget_cap, endpoint); heartbeat tracker; capability index; team removal after heartbeat timeout.
- Router: candidate selection by `required_capabilities`, capacity, `model_tier`, `budget_cap`, health/circuit state; deterministic tie-break; `route_team` decision row per dispatch.
- Lease protocol: issue `{job_id, ttl=30m}`, renew on heartbeat (30s), extend for `AWAITING_CI`, expire → requeue, ack → release. Teams **pull** work; orca never dials a team.
- Control-plane hygiene: small JSON only, no git/model traffic, no model keys, kilobytes per job; fleet ops snapshot in one screen (teams × health/load/capabilities/budget).
- Spillback (I11): a full or blocked team returns the job to the global queue; a dropped job is a defect, not a policy.

## Acceptance criteria

- AC1: a team that registers appears in the router pool without any orca restart or config change; a stopped team leaves the pool after the heartbeat timeout.
- AC2: routing honours every stated criterion — a job requiring `build.ios` is never dispatched to a team without it, and a team over `budget_cap` is not chosen.
- AC3: fault injection — kill a team mid-job; the lease expires and the job completes on another team with no manual step and one `handoff`/requeue decision row.
- AC4: orca restart — in-flight teams keep their results, re-register, and results are acked exactly once (no duplicate completion).
- AC5: network partition — the team's work continues offline; on reconnect the lease renews or the job requeues; no data loss and no double execution (idempotency key asserted).
- AC6: `AWAITING_CI` jobs are tracked separately from worker slots; blocking job count never reduces available slots.
- AC7: spillback test — a team with 0 free slots never silently drops a job; the queue length invariant holds after 100 dispatches.
- AC8: no GitLab vocabulary in orca code or config (forbidden-token grep returns zero in `orca/`).
- AC9: one ops snapshot endpoint renders the fleet table (team, OS/env, health, load, capabilities, budget).

## Out of scope

Pipeline internals (TC-004), review (TC-006), the 2.G UI (TC-007), HA deployment automation (TC-010).

## Gate / notes

- "Orca is control-plane only" is the load-bearing claim of the design: if this card ends up proxying git or holding model credentials, the fleet-scaling argument in `gitlab.md` no longer holds.
- Lease TTL/heartbeat values come from the spec (`Report_for_User_view.md` Diagram D; Part I §4.9); do not tune them without a ruling.
