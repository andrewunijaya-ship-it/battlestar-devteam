# TC-011 · GitLab account linking + project activation (spec delta)

- slug: uniorchestra
- id: TC-011
- owner: [Leader] scope → [Dev] build → [CR]/[QA] pending
- due: delivered 2026-12-10
- parent: TC-000 · owner request, 2026-12-10 (OD-4 answer)
- status: **implemented, unreviewed** (no CR, no QA run)

## Spec delta (read first)

The six-part spec has no project registry and no account-linking surface. Its orca
`registry` registers **teams** and its router matches **capabilities**. What the owner
asked for is a different object: the set of GitLab projects the fleet is allowed to
look at, with an operator-controlled active/deactivated flag.

They are complementary, not alternatives:

| Object | Registered by | Decides |
|---|---|---|
| team | team agent self-registration (spec §5A.3) | who can run work |
| project | operator, after linking a token (this card) | what work is in scope at all |

Deactivation therefore must gate ingest *and* dispatch; gating only ingest would let the
router dispatch to a project the operator deliberately parked.

## Scope

- Settings hold `gitlab.host`, `gitlab.token`, `gitlab.webhook_secret`. The token is
  write-only: settable, maskable, never returned by a GET.
- Saving a token validates it against `/api/v4/user`, links the account, and imports
  every project visible to it (idempotent upsert; activation state is never overwritten by
  a later sync).
- Dashboard lists the account(s), the project list with per-project active/deactivated
  toggle, the webhook endpoint, chain status, and recent decisions.
- Every link, sync, activation and deactivation writes a decision row.

## Acceptance criteria

- AC1: pasting a token links the account and imports the project list; a bad token returns 401 and stores nothing.
- AC2: the token never appears in any response body or page; only `glpat-d…abcd` style masking.
- AC3: re-syncing does not reactivate a deactivated project (asserted).
- AC4: an event for a deactivated project is stored and recorded `event_ignored_inactive`, and produces no observed state.
- AC5: toggling a project writes `project_activated` / `project_deactivated` with the path and GitLab id.
- AC6: account linking writes `account_linked` with counts of projects seen/created.
- AC7: archived ≠ deactivated: an archived project still ingests (operator may want history).

## Out of scope

Per-project budgets, per-project team assignment, dispatch gating (Phase 2, TC-005),
tenant-scoped visibility (D12), any GitLab write.

## Evidence

Commit `e29cdf8` on `main`; tests `tests/test_projects.py`, `tests/test_webhook.py`,
`tests/test_settings.py` (30 passed); screenshots `docs/screenshots/dashboard.png`,
`why-mr7.png`; demo `scripts/seed_demo.py`.
