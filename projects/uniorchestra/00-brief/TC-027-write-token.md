# TC-027 · P4(b): split read and write credentials, mint a project-scoped writer

- slug: uniorchestra
- id: TC-027
- owner: [Dev] (opencode)
- raised: [Leader] 2026-12-10, owner decision **P4 = (b)** — "project access token scoped to `hello-world`"
- depends on: TC-026 (secret at rest) — the new token is stored encrypted from the start
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## A conflict in the answer, resolved rather than papered over

P4(b) says "store the scoped token instead". It cannot be stored **instead**, because a GitLab *project*
access token cannot list the account's projects — and listing them is what fills the dashboard and the
opt-in screen. Storing only the project token would break sync.

Resolution (this is the card): **two credentials, two capabilities.**

| setting | purpose | scope |
|---|---|---|
| `gitlab.token` | sync, poll, read MRs/CI | account-level, should end up `read_api` only |
| `gitlab.write_token` | branch/file/MR writes | **project access token, one project** |

The write path uses `write_token` when present and **refuses to write** if it is absent — no silent
fallback to the account token. The opt-in gate stays as the intent check on top.

The account token's scope is a GitLab UI action the operator must take; the README says so and the
dashboard shows a `token_scopes` warning when the account token still carries write capability.

## Scope

1. **`settings_store`** — `gitlab.write_token` (secret, encrypted per TC-026) + `gitlab.write_token_project`
   (the bound project path) + `token_scopes` (last observed scopes, non-secret).
2. **`gitlab_write.GitLabWriter`** — takes the write token; `__init__` refuses to construct without one
   when a write is attempted (typed `GitLabWriteError`), message names the missing setting, never a value.
   A write attempt with a token bound to project `X` against project `Y` must refuse **before** any HTTP
   call and say which two projects are involved.
3. **`python -m uniorchestra token write-mint --project <path_or_id> --name <token name> [--expires YYYY-MM-DD]`**
   — creates a **project access token** through `POST /projects/:id/access_tokens` using the account
   token, stores the returned secret encrypted under `gitlab.write_token`, records the bound project, and
   prints only `created write token 'name' for acme/x, expires 2027-01-01, masked glpat-****abcd`.
   The secret must never reach stdout, a log line, a decision row or an exception. Its scopes:
   `api` (branch/file/MR work needs it) with `access_level=30` (Developer).
4. **`python -m uniorchestra token scopes`** — reads `PERSONAL_ACCESS_TOKEN`/`self` or `/personal_access_tokens/self`
   and prints the observed scopes + a warning when write scope is still present on the account token.
5. **Tests** — transport-recording tests for: writer refuses with no write token (0 calls); writer refuses
   a project it is not bound to (0 calls); `write-mint` stores an encrypted value and prints a masked line
   with no `glpat-` in stdout/stderr; a minted-token writer uses the write token in `PRIVATE-TOKEN` while
   sync keeps using the account token.

## Live acceptance (the Leader does this after merge, not you)

1. `token write-mint --project haryatimoktar/hello-world --name uniorchestra-writer` — must succeed
   against the real instance and store an encrypted value.
2. `job hello-world` opens a new MR using **only** the project token; `why` still renders the chain.
3. Attempt a write to a second project -> refusal before any HTTP call.

## Acceptance criteria

- AC1: no write token -> typed refusal, 0 HTTP calls.
- AC2: token bound to project A cannot write to project B, proven with 0 calls.
- AC3: mint stores ciphertext; stdout carries a masked form only; `grep -a glpat- data/*.db` finds nothing.
- AC4: sync still uses the account token (the registry keeps updating).
- AC5: full suite green, Postgres tests included.
- AC6: README states the two-token model and that the account token should be reduced to `read_api`.

## Out of scope

Group access tokens, per-job tokens, automatic re-scoping of the account token (GitLab UI action).
