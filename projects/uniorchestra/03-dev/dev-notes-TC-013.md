# TC-013 dev notes — GitLab poller

Status: complete on `main`. No new dependencies and no live GitLab calls were made
during development or testing. The webhook route is unchanged; polling is a second
adapter that feeds the same `events.parse` → `events.ingest` path.

## What changed

- `uniorchestra/poller.py` — `Poller(client, conn)` and `poll_once(projects=None,
  now=None) -> PollSummary`.
- `uniorchestra/db.py` — `poll_cursor(project_id, kind, cursor_at)` added to
  `SCHEMA`. `CREATE TABLE IF NOT EXISTS` means existing databases pick it up the
  next time `db.connect()` opens them; no ALTER is needed.
- `uniorchestra/gitlab.py` — `GitLabClient.get_response()` returns the raw response
  so the poller can inspect `429` and `Retry-After` before using a page. The existing
  raising `_get()` behaviour is untouched.
- `uniorchestra/__main__.py` — `poll` subcommand with `--once`, `--interval`,
  `--project` (repeatable) and `--db`.
- `tests/test_poller.py` — 9 new tests, all with `httpx.MockTransport`.

## Payload derivation (API object → webhook shape)

### Merge request (`GET /projects/:id/merge_requests`)

| GitLab API field | Webhook payload field |
| --- | --- |
| constant | `object_kind = "merge_request"` |
| `author.username`, `author.name` | `user.username`, `user.name` |
| `project_id` (fallback: registry GitLab id) | `project.id` |
| registry `path_with_namespace` | `project.path_with_namespace` |
| `iid` | `object_attributes.iid` |
| derived action (see below) | `object_attributes.action` |
| `state` | `object_attributes.state` |
| `sha`, `last_commit.id`, `diff_refs.head_sha`, `merge_commit_sha` (first present) | `object_attributes.last_commit.id` |

### Pipeline (`GET /projects/:id/pipelines`)

| GitLab API field | Webhook payload field |
| --- | --- |
| constant | `object_kind = "pipeline"` |
| `user.username`, `user.name` or `author.*` | `user.username`, `user.name` |
| `project_id` (fallback: registry GitLab id) | `project.id` |
| registry `path_with_namespace` | `project.path_with_namespace` |
| `id` | `object_attributes.id` |
| `status` (passed through unchanged) | `object_attributes.status` |
| `sha` | `object_attributes.sha` |
| `ref = refs/merge-requests/<iid>/head` | `merge_request.iid` (when present) |

### Issue (`GET /projects/:id/issues`)

| GitLab API field | Webhook payload field |
| --- | --- |
| constant | `object_kind = "issue"` |
| `author.username`, `author.name` | `user.username`, `user.name` |
| `project_id` (fallback: registry GitLab id) | `project.id` |
| registry `path_with_namespace` | `project.path_with_namespace` |
| `iid` | `object_attributes.iid` |
| derived action (see below) | `object_attributes.action` |
| `state` | `object_attributes.state` |

### Action derivation

The list endpoints do not return the webhook `action` field, so it is derived:

- merge request: `merged` → `merge`, `closed` → `close`. For an opened MR, a
  first observation with `updated_at <= created_at` → `open`; an MR already in
  the event log, or one whose `updated_at` is later than `created_at` → `update`.
- issue: `closed` → `close`; otherwise the same first-observation
  `open`/`update` rule applies.
- pipeline: no action is invented; `status` is copied through unchanged and
  `events.state_for` maps it (`running` → `TESTING`, `success` →
  `INTEGRATING.AWAITING_CI`, `failed` → `CODING.EDITING`).

### Stable synthetic UUID

```
poll:<kind>:<object_id>:<updated_at>:<state>
```

`kind` is `merge_request`, `pipeline` or `issue`; `object_id` is the MR/issue
`iid` and the pipeline `id`. The value is deterministic, so re-reading the same
object version hits the existing `UNIQUE(project_id, event_uuid)` index and is
reported as `duplicate` instead of being stored twice.

## Cursor rules

- One row per `(project_id, kind)` in `poll_cursor`. Advancing merge requests does
  not move pipelines or issues.
- A project with no cursor is polled without `updated_after` (full backfill).
- Each kind is fetched page by page, following `x-next-page`, until the header is
  empty or the page is empty. Every page in the kind must complete before the
  cursor is written.
- The new cursor is the maximum `updated_at` returned across that kind's pages.
- A `429`, another HTTP error, a non-JSON response or a non-list response leaves
  the cursor unchanged. Invalid individual objects are skipped without aborting
  the page; valid objects on that page are still ingested.
- `429` reads `Retry-After` (delta seconds or an HTTP date), stops the whole run
  cleanly, and appends one `poll_rate_limited` decision with `wait_seconds` and
  the cursor that was not advanced. Other request failures append `poll_failed`
  and stop that kind only.
- Only active, non-archived projects are polled. Deactivated and archived projects
  produce zero HTTP requests and are counted in `skipped_inactive`.

## CLI

```
python -m uniorchestra poll --once
python -m uniorchestra poll --interval 300
python -m uniorchestra poll --once --project group/repo --project group/other
```

`--once` runs a single pass. Without it the command repeats every `--interval`
seconds (default 300) until interrupted. The GitLab host and token come from the
settings store; no token means a clean exit with an error message.

## Tests

`./.venv/Scripts/python.exe -m pytest -q` → **267 passed**. That is the 258
pre-existing tests plus 9 new cases in `tests/test_poller.py`:

- merge requests spanning two pages are all ingested, following `x-next-page`;
- the second poll sends the advanced `updated_after` value;
- re-polling the same objects stores zero new events and zero state decisions;
- a deactivated project receives no HTTP request;
- an archived project is skipped;
- a `429` with `Retry-After: 7` stops the run, keeps the cursor and records
  `poll_rate_limited` with `wait_seconds = 7`;
- an unknown object shape is skipped while valid objects on the same page are
  ingested and later kinds still run;
- cursors are per `(project, kind)`, so a moved MR cursor does not skip pipelines;
- polled MR/pipeline objects reach the same decision stages as the webhook path.

Every test uses `httpx.MockTransport` and there are no sleeps.

## What is missing / out of scope

- **Notes and comments**: the poller does not call the notes API. Note ingestion
  still exists on the webhook path (`object_kind = "note"`), so comment events
  have no polling equivalent yet. This is the main webhook/poller parity gap.
- **Real-time latency**: polling is interval-based; the webhook remains the
  low-latency path once a public endpoint exists.
- **Retry scheduling**: a `429` stops the run and records the wait, but the CLI
  does not automatically reschedule against `Retry-After`; it waits the normal
  `--interval`.
- **Per-project intervals and fleet-wide rate-limit budgeting** are not
  implemented.
- **Deletions** are not observed: polling sees current objects only, not deleted
  MRs/issues.
- No live GitLab integration test was added; the task forbids live calls.
