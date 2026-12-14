# 03-dev · delivery notes — Phase 1 + project registry

- card: TC-003 (Phase-1 slice) + TC-011 (account/project registry)
- repo: `andrewunijaya-ship-it/uniorchestra` · branch `main` only (D7 / ADR-003)
- commit: `e29cdf8` — "TC-001/TC-003: phase-1 control plane (read-only)"
- CI: run 48477189173, `ci` workflow, success in 22s (pytest on push)
- local suite: `30 passed` in 1.85s (`./.venv/Scripts/python.exe -m pytest -q`)
- provenance: **written in-session by [Leader] as acting [Dev]**. The `07-dev` role runs on
  the opencode backend and was not launched for this round. This is not a role-signed
  delivery: there is no [CR] pass and no [QA] run (gap register G-15, G-16).

## What was built

| Module | Responsibility |
|---|---|
| `uniorchestra/settings_store.py` | host/token/webhook secret; token is write-only and masked |
| `uniorchestra/gitlab.py` | the only GitLab-URL-aware module; injectable transport for tests |
| `uniorchestra/projects.py` | account link, project sync, active/deactivated toggle |
| `uniorchestra/events.py` | webhook parse → observed spec state, dedupe, inactive gating |
| `uniorchestra/decisions.py` | append-only hash chain (`prev_hash` → `hash`), verify |
| `uniorchestra/why.py` | chain reconstruction + stuck reason; CLI formatter |
| `uniorchestra/app.py` | FastAPI routes, dashboard, JSON API, webhook receiver |
| `templates/` | dashboard, settings, why (server-rendered, no JS build) |

## Test evidence (mapped to the card's ACs)

| AC | Test |
|---|---|
| link + import, bad token 401 | `tests/test_projects.py::test_link_creates_account_and_projects`, `::test_bad_token_surfaces_auth_error` |
| token never exposed | `tests/test_settings.py::test_token_is_stored_but_never_exposed`, `::test_api_settings_does_not_leak_secret` |
| sync does not reactivate | `::test_link_is_idempotent_and_keeps_operator_choice`, `::test_resync_updates_metadata_but_not_activation` |
| inactive project gated | `tests/test_webhook.py::test_inactive_project_is_recorded_and_ignored` |
| dedupe | `::test_duplicate_event_is_stored_once` |
| chain integrity | `tests/test_audit.py::test_chain_links_and_increments`, `::test_tampering_is_detected` |
| why chain + stuck | `tests/test_why.py` (7 tests) |

Manual evidence: `docs/screenshots/dashboard-full.png`, `why-mr7.png`,
`dashboard-390.png`; server measured `scrollWidth == clientWidth` at 749px and 390px.

## Deviations recorded, not hidden

1. **Approximate state mapping.** GitLab webhooks carry no evidence for `REBASING`,
   `DOCUMENTING` or `PRE_REVIEWING`. Those states are unreachable from webhooks alone;
   rows that infer a state carry `confidence: approximate` in `inputs`. G-08.
2. **No auth.** The dashboard has no login (G-01). Bound to 127.0.0.1 by default.
3. **Plaintext token** in SQLite (G-02); **HTTP only** (G-03).
4. **Approval assumed before merge.** `mr_approved` maps to `REVIEWING.FINAL_REVIEWING`
   even though GitLab approval rules are not read (no write/read of approval state yet).

## Next card in this directory

TC-004 (`team_patch`) — blocked on G-06 (Postgres for leases) and on TC-002's service
contracts. TC-005 (router) likewise. Phase 2 cannot start on SQLite.
