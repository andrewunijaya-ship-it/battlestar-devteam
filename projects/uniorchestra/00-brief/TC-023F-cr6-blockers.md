# TC-023F · Close CR r6 blockers: project-id ambiguity, CSV injection, `--out` truncation

- slug: uniorchestra
- id: TC-023F
- owner: [Dev] (opencode)
- raised: [CR] round 6, `04-cr/2026-12-10-code-review-r6.md` — 3 BLOCKER / 6 MAJOR / 11 NIT
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## B6-1 — the writer can write to a different project than the one it names

`gitlab_write.py::_project` matches **registry row id first**, then falls back to `gitlab_id`. With
registry rows `1/acme-alpha/50` and `2/acme-second/3`, a caller passing the GitLab id `2` gets
`acme-second`'s GitLab id `3`, passes both guard checks **against the wrong row**, and writes to a
project it never named.

Required:
- One id per name, resolved strictly: rename the parameter to `gitlab_project_id` and match
  `WHERE gitlab_id = ?` only — no fallback, no OR.
- `project_write_optin()` keeps taking the registry row id; rename its parameter to `registry_id`.
- Every public writer method documents which id it takes in one line.
- Tests: two projects whose registry id equals the other's GitLab id -> the call either hits the named
  project or raises; assert zero HTTP calls in the refusing case.

## B6-2 — CSV export carries spreadsheet formulas

Every column goes through `csv.DictWriter` raw. A decision input beginning `=`, `+`, `-` or `@` opens as
a formula in Excel/Sheets.

Required: one helper applied to every `str` cell on the CSV path only — prefix a single quote when the
first character is one of `= + - @` (and after a leading tab/space). JSONL unchanged. Test with an
inputs value `=HYPERLINK(...)` and one beginning `+`/`@`.

## B6-3 — `--out` can truncate the database it just read

`--out` is opened with `Path(out).open("w")`, parents auto-created, no comparison against the DB path.
`--out data/uniorchestra.db` destroys the decision log.

Required:
- Refuse when the resolved `--out` equals the resolved DB path (same file, including via symlink).
- Refuse to create parent directories silently: require the parent to exist, or accept `--mkdir`.
- Refuse a path outside the working tree unless `--force-path` is given.
- Test all three refusals and confirm the DB is byte-identical afterwards (hash before/after).

## Majors to close in the same change set

- **M6-1** the write cap is a module global; make it an object owned by the run and injected
  (`WriteBudget(max_writes, used)`), reset per run, and state the exhaustion behaviour.
- **M6-2** the protected-branch set is a literal `main`/`master`; protect the project's own
  `default_branch` from the registry row as well.
- **M6-3** the local job path skips writing decisions when *any* `GIT` row exists for the correlation;
  filter by job id instead, so a second job under one correlation keeps its own decisions.
- **M6-4** two job ids can collide on one branch because only 12 characters are kept; derive the branch
  suffix from `sha256(job_id)[:12]` (with the readable prefix retained) and test a deliberate
  prefix-collision pair.

## Acceptance criteria

- AC1: passing a registry id to a write method cannot resolve to a different project; the refusal makes
  no HTTP call.
- AC2: CSV cells beginning `= + - @` are neutralised; JSONL is untouched.
- AC3: `--out` equal to the DB path is refused and the DB is unchanged (hash compared).
- AC4: the write budget is per-run and its exhaustion is a typed refusal.
- AC5: the project's default branch is protected even when it is not `main`.
- AC6: two jobs under one correlation each keep their own decisions; colliding job-id prefixes get
  distinct branches.
- AC7: full suite green (435 + new).

## Done when

pytest passes, pushed, and `docs/dev-notes-TC-023F.md` pastes: a wrong-id refusal with zero calls, the
CSV neutralisation output, and the DB hash before/after the refused `--out`.
