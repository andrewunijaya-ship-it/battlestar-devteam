# TC-012 · Token scope diagnostics — make a 403 actionable, don't dead-end the link

- slug: uniorchestra
- id: TC-012
- owner: [Dev] (opencode) → CR
- raised: 2026-12-10, from a real owner attempt against `https://gitlab.com`
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Symptom (observed, not hypothetical)

Owner pasted a fine-grained GitLab token at `https://gitlab.com`. The app calls
`GET /api/v4/user` first and got:

```
GitLab 403: insufficient_granular_scope
```

so no account was linked and no projects were imported. GitLab's own docs confirm
`GET /user` requires the **User: Read** permission on a fine-grained token; a classic
token needs `read_api` or `api`. The token is genuine — the permission is missing.

## Scope

1. `gitlab.py`: when `/user` returns 403 with `insufficient_granular_scope` (or 403
   `insufficient_scope`), fall back to `GET /api/v4/personal_access_tokens/self` to read
   the token's owner, scopes/permissions and expiry. If that also fails, surface a typed
   `TokenScopeError` carrying the required permission names.
2. `projects.link_account`: if the account can be identified from the self endpoint,
   continue: link the account and import `/projects` with whatever the token can read.
   Record a decision `account_linked_partial` with the permissions found.
3. Settings route: convert the failure into a page-level message that names the fix —
   "add **User: Read** to the fine-grained token, or use a classic token with **read_api**"
   — and never echo the token.
4. Do not persist a token that failed both probes; leave the previous good token in place.

## Acceptance criteria

- AC1: `/user` 403 (`insufficient_granular_scope`) + `/personal_access_tokens/self` 200 →
  account linked, projects imported, decision records the permissions.
- AC2: both probes 403 → the response body names `User: Read` and the `read_api`
  alternative; no account row is written; the previous token is unchanged.
- AC3: the error path logs no token material (assert the token string never appears in
  the decision inputs or the response).
- AC4: tests use `httpx.MockTransport` with recorded 403/200 bodies; no network.
- AC5: existing 30 tests stay green.

## Out of scope

OAuth device flow, token rotation, per-project permission checks.
