# TC-002 · System design: services, contracts, deployment, 2.G

- slug: uniorchestra
- id: TC-002
- owner: [Design] → CR
- due: 2026-12-12
- parent: TC-000 · follows TC-001

## Scope

Turn the normative spec into a buildable design. Deliverables in `02-design/`:

- `architecture.en.md` — process/deployment decomposition: `orca-server` (registry, router, event bus, decision log, cost ledger, health/lease), `gitlab-adapter`, `team-agent` (hosts `team_patch` / `team_review` / `team_autopilot`), `decision-view` (2.G), `ledger-service` (calibration + correlation + reconciliation). One responsibility per process; each with a stated failure mode and restart behaviour.
- `service-contracts.md` — orca HTTP/gRPC surface (`/teams/register`, work pull, lease renew, result ack, health), adapter interface (`TypedEvent`, dedupe key, rate cap), team contract (`canHandle / capacity / health / execute / cancel`), lease protocol (TTL 30m, heartbeat 30s, expiry → requeue), artifact envelope (hash, version, lineage).
- `adr/` — ADR-001 stack (resolves OD-2), ADR-002 persistence split (decision log vs cost ledger vs calibration ledger; no cross-store foreign keys, reconciliation instead), ADR-003 transport (long-poll vs stream), ADR-004 identity (mTLS between orca and teams, token scopes for GitLab), ADR-005 2.G rendering approach (server-rendered vs SPA).
- `deployment.md` — the §5A.3 topology: one orca control plane, N heterogeneous teams, self-registration, NAT-friendly pull, data-plane egress per team, HA pair option, air-gapped team behaviour.
- `2g-view-ux.md` — Level 0-3 folding rules per status, correlation timeline modes A/B/C, calibration badges, conflict matrix, one-click adjudication, budget realloc rendering.
- `sequences/` — job journey, CI feedback loop, `team_review` escalation, lease expiry and requeue.

## Acceptance criteria

- AC1: every component in `architecture.en.md` maps to at least one `AC-Pn-nn` row; unmapped ACs are listed as gaps.
- AC2: no GitLab concept appears in the orca or team contract documents — a forbidden-token list (`merge_request`, `pipeline`, `approval_rule`, `label`, `project_id`) must return zero hits in those two files.
- AC3: the lease design states, with numbers, what happens on team crash, team reboot, network partition, orca restart, and job longer than TTL.
- AC4: each ADR states the decision, the alternatives, the consequence, and which OD item it resolves or leaves open.
- AC5: `2g-view-ux.md` covers every presentation AC (AC-P3-11..18, AC-P4-11..20, AC-P5-11..20, AC-P6-11..20) with a component per level.
- AC6: `deployment.md` shows how a new team is added with config + one command and zero orca changes.

## Out of scope

Code, migrations, CI configuration (TC-003…TC-010); re-litigating spec clauses (raise to `conflict-register.md` instead).

## Gate / notes

- Blocked on OD-2 (stack) for ADR-001, and OD-6 (tenancy) for the data model. Everything else starts immediately.
- A design that puts GitLab parsing inside orca fails [CR] under D4 — that is the bet this project is testing.
