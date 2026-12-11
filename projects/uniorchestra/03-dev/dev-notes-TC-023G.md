# TC-023G — host-scoped project resolution, safe `_send`, POSIX CI

Repo: `andrewunijaya-ship-it/uniorchestra` · branch: `main` · no PR.
Code commit: `72d997a` · CI run: `48532382413`.

## What changed

### B7-1 — resolve by host + GitLab id, 409 on ambiguity

`GitLabWriter._project()` now joins `projects` to `accounts` and resolves with

```sql
WHERE accounts.host = ? AND projects.gitlab_id = ?
```

The host comes from `settings.gitlab.host` (falling back to the writer client's
host when a writer is built programmatically). More than one matching row raises
`GitLabWriteError(409, ...)` and names every matching `path_with_namespace`; the
query never orders and picks. The opt-in helpers still take the local
`registry_id`. Writer methods still take `gitlab_project_id`.

The two-account fixture (both hosts holding GitLab id `7`) shows that only the
configured host's opt-in is consulted:

```text
two accounts, same gitlab_id=7
  host A: https://gitlab.example acme/seven-a registry_id=1 opted_in=True
  host B: https://gitlab.other beta/seven-b registry_id=2 opted_in=False
  writer for https://gitlab.example: created=True http_calls=1
  HTTP paths: ['/api/v4/projects/7/repository/branches']
  writer for https://gitlab.other: refused status=403 http_calls=0
  message: project beta/seven-b is not opted in for writes; enable 'allow merge requests' on /projects first
  same-host duplicate: refused status=409 http_calls=0
  message: project with GitLab id 7 is ambiguous on host https://gitlab.example: acme/seven-a, acme/seven-a-duplicate
```

The reverse direction is also covered: opting host B in lets a host-B writer
write host B's row, without borrowing host A's authorization.

### M6-6 — `_send` only accepts `/api/v4` paths on the configured host

`_send` parses the value with `urlsplit`; a non-empty scheme or netloc is
refused, as is any path not starting with `/api/v4`. The path is passed to the
existing `host/api/v4` client base, the built request is checked against the
configured host, and only then is it sent. All internal call sites now pass the
`/api/v4/...` form.

```text
M6-6 _send rejections
  'https://evil.example/collect': refused status=400 http_calls=0 | refusing non-path GitLab URL 'https://evil.example/collect'
  '//evil.example/collect': refused status=400 http_calls=0 | refusing non-path GitLab URL '//evil.example/collect'
  '/projects/7/repository/branches': refused status=400 http_calls=0 | refusing GitLab path '/projects/7/repository/branches': must start with /api/v4
```

### M6-5 — attribution from the linked account

The live path calls `settings_store.operator_name(conn)` (`__main__.py:92`) and
stamps its result as the job `actor` (`__main__.py:101`, merged into persisted
rows at `__main__.py:122`). That label is no longer a manual-only setting:

- `projects.link_account` records `accounts.username` in `settings.operator.name`
  on the first link, inside the same transaction as the account/projects writes.
- `settings_store.operator_name` also falls back to the account username for the
  configured host, so pre-existing registries get real attribution too.
- An explicitly set `operator.name` is never overwritten by a relink.

Tests: `test_first_link_records_the_account_username_as_operator_name`,
`test_operator_name_falls_back_to_the_configured_hosts_account`; the existing
local-job actor test still passes.

### Nits

- **N7-1** — `opted_in()` now answers `project_optin(...) is not None` after a
  non-opt-in resolution, so a registered but not opted-in project returns
  `False` instead of raising or returning a vacuous `True`.
- **N7-3** — `_guard_output` refuses an existing directory with the normal
  `OutputPathError` / exit 2 path instead of reaching `path.open("w")`.
- **N7-4** — `_guard_output` refuses `--out` equal to the DB's `-wal`, `-shm`
  or `-journal` sidecar names.
- **N7-5** — `WriteBudgetExceeded` now says
  `write budget for this run exhausted (used of max)`, so an injected budget is
  no longer mislabelled as the module cap.

### POSIX CI (D16 R2)

`.github/workflows/ci.yml` already ran on `ubuntu-latest`; it now also has an
explicit step that runs the symlink refusal test and prints its result. The full
suite runs with `-rs` so any skip would be printed.

CI run **`48532382413`** (`main`, code sha `72d997a2`), job `test`:

```text
test  Full suite
  461 passed, 1 warning in 14.11s

test  POSIX symlink refusal test executes (must not skip)
  python -m pytest -q -rs tests/test_report_and_export.py::test_out_symlink_to_db_is_refused
  .                                                                        [100%]
  1 passed, 1 warning in 0.06s
```

The Windows host still skips that test (`os.symlink` needs a privilege this box
lacks); the POSIX runner executes it, which is exactly the resolution path QA
needs for D16 R2.

## Verification

Local (Windows):

```text
pytest -q -rs
460 passed, 1 skipped, 1 warning in 45.91s
SKIPPED [1] tests\test_report_and_export.py:341: symlinks are not available on this platform
```

CI (ubuntu, Python 3.12): `461 passed`, `0 skipped` — the extra pass is the
symlink test that skips on Windows.

## Acceptance-criteria map

| AC | Evidence |
| --- | --- |
| AC1 host-scoped resolution; foreign id untouched; ambiguity 409 with no HTTP | `test_project_resolution_is_host_scoped_for_a_colliding_gitlab_id`, `test_same_host_duplicate_gitlab_id_is_409_with_zero_calls`; transcript above |
| AC2 `_send` refuses absolute / protocol-relative / off-prefix with zero transport calls | `test_send_refuses_absolute_protocol_relative_and_off_prefix_urls`; transcript above |
| AC3 attribution is real or documented | first-link `operator.name` + account fallback + tests above |
| AC4 CI proves the symlink test executes; run id quotable | run `48532382413`, explicit step `1 passed` |
| AC5 full suite green (450 + new), no new skips on POSIX | local `460 passed, 1 skipped`; CI `461 passed`, no skip |
