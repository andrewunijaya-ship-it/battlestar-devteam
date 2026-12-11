# TC-012 dev notes — token scope diagnostics

Status: complete on `main`. No new dependencies. The happy path for a classic
`read_api` token is unchanged: `/user` succeeds, the account is linked with
`account_linked`, and projects are imported exactly as before.

## What changed

### `uniorchestra/gitlab.py`

- Added `TokenScopeError(GitLabError)` with `required: list[str]`, `host` and the
  inherited `status`.
- `current_user()` now recognises a `403` whose body says
  `insufficient_granular_scope` or `insufficient_scope`. It then probes
  `GET /api/v4/personal_access_tokens/self` and returns the token owner there
  (username from an embedded `user.username`, top-level `username`, or the
  `user_id` fallback), plus `scopes`, `expires_at` and `grant="fine_grained"`.
- If the self probe also fails, `current_user()` raises `TokenScopeError` naming
  `User: Read` and the classic `read_api` alternative.
- Error messages are scrubbed of the token before they leave the client. The
  token is never an exception field, a log argument, or a decision input.

### `uniorchestra/projects.py`

- `link_account()` runs both probes (identity and project list) before writing
  anything. A failure on either probe leaves **no account row and no project
  rows** behind.
- A token whose `/user` call is scope-denied but whose self probe succeeds is
  linked normally and its projects are imported. Its decision is
  `account_linked_partial` and includes the scopes and expiry found on the token.
- If `/projects` itself is refused with `403`, `link_account()` raises
  `TokenScopeError` naming `Project: Read`; nothing is written.
- `_sync_projects()` now consumes an already-fetched project list, which is what
  makes the no-partial-write guarantee on probe failure straightforward.

### `uniorchestra/app.py` — `POST /settings/gitlab`

- Validation order is now **probe first, persist second**. The previous stored
  token stays in place unless the new token passes validation.
- A `TokenScopeError` becomes a `400` with an actionable message:
  - missing user permission: "This token cannot read its own user. Add
    **User: Read** to the fine-grained token, or use a classic token with
    **read_api**."
  - missing project permission: the same message shape naming **Project: Read**.
- The raw GitLab text is logged server-side only (with the token redacted); it is
  not included in the response or in the decision inputs. The `link_failed`
  decision records only host, required permission names and status.

## Exact scopes required

| Probe | Fine-grained token | Classic token |
| --- | --- | --- |
| `GET /api/v4/user` | **User: Read** | `read_api` (or `api`) |
| `GET /api/v4/projects` | **Project: Read** | `read_api` (or `api`) |

`GET /api/v4/personal_access_tokens/self` is the fallback used to identify the
owner when `/user` is scope-denied; it does not replace the permissions above.

## Tests

`./.venv/Scripts/python.exe -m pytest -q` → **258 passed**.

That is the 253 pre-existing tests plus **5 new** cases in
`tests/test_token_scopes.py` covering:

- `/user` 403 `insufficient_granular_scope` + self 200 → partial link, projects
  imported, `account_linked_partial`, scopes recorded.
- The same fallback for the `insufficient_scope` code (parametrised).
- Self identity using `user_id` when no username is present.
- Both probes 403 → `TokenScopeError`, previous token unchanged, no account or
  project rows, response names `User: Read` and `read_api`.
- `/user` 200 + `/projects` 403 → `TokenScopeError` naming `Project: Read`, no
  partial rows.

Every case uses `httpx.MockTransport`; there is no network access. The tests also
assert that the token string never appears in the response body or in any
decision `inputs` JSON.
