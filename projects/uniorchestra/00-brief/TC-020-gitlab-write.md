# TC-020 · GitLab write adapter — branches, commits and merge requests (Phase 2)

- slug: uniorchestra
- id: TC-020
- owner: [Dev] (opencode)
- raised: 2026-12-10, D15 — owner directed Phase 2 after Phase 1 sign-off
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

Phase 1 never wrote to GitLab — that was the guarantee. Phase 2 requires the team to open real merge
requests against the `hello-world` scratch project, which means a write path. It must be impossible to
write by accident: opt-in per project, idempotent operations, and no route that can touch a project the
operator has not opted in.

## Scope

1. `uniorchestra/gitlab_write.py` — a `GitLabWriter` reusing `GitLabClient`'s transport/headers:
   - `ensure_branch(project_id, branch, ref="main")` — create; `400 Branch already exists` is success.
   - `put_file(project_id, path, branch, content, message)` — `POST` when the file does not exist on
     that branch, `PUT` when it does; 400 "already exists" from POST triggers one PUT retry.
   - `open_mr(project_id, source, target, title, description, labels=None)` — create; a 409/400
     "already exists for ... branches" response returns the existing MR instead of failing.
   - Every method raises `GitLabWriteError` carrying status + message; the token never appears in it.
2. **Opt-in registry** — new table `project_write_optin(project_id PRIMARY KEY, enabled_at, enabled_by)`
   in `db.SCHEMA` (CREATE TABLE IF NOT EXISTS, no ALTER needed). No opt-in row means every write
   method refuses before any HTTP call.
3. Guards, enforced in the writer, not in callers:
   - project must exist, be `active = 1`, not `archived`, and have an opt-in row;
   - branch name must match `^[a-zA-Z0-9._/-]{1,200}$` and must not be `main`/`master`;
   - target branch must be the project's default branch;
   - a per-process write counter cap (`MAX_WRITES_PER_RUN`, default 20) to stop a loop from spamming.
4. Dashboard: a per-project "allow merge requests" toggle on `/projects` (writes/removes the opt-in
   row, appends `REGISTRY/project_write_optin` / `_revoked` decisions). Clearly labelled as the Phase 2
   door.
5. Tests `tests/test_gitlab_write.py` (MockTransport, no network):
   - refusal without opt-in, on an inactive project, on an archived project — assert **zero** HTTP calls;
   - branch exists -> success; branch name `main` -> refused; bad characters -> refused;
   - file POST then PUT retry on 400; content hash stable;
   - MR create; duplicate MR returns the existing iid; labels passed through;
   - write cap reached -> refused with the cap named;
   - token never appears in any error message or decision input.

## Acceptance criteria

- AC1: no write is possible without an opt-in row, and the refusal happens before any request.
- AC2: the three operations are idempotent enough to re-run a job without duplicating a branch, a commit
  or an MR.
- AC3: the dashboard toggle grants and revokes, with a decision row for each.
- AC4: the token never leaks into an exception, a log line or a decision.
- AC5: full suite green (403 + new).

## Out of scope

Running a real job (TC-021), the executor's content, labels policy, review-bot interaction, A/B harness.

## Done when

pytest passes, pushed, and `docs/dev-notes-TC-020.md` pastes: a refusal-with-no-HTTP proof, a
create/update/MR sequence against the mock, and the toggle's decision rows.
