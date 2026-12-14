# TC-015F · Job list shows registry rows; job heading shows the state

- slug: uniorchestra
- id: TC-015F
- owner: [Dev] (opencode)
- status: returned by [Leader] 2026-12-10 after rendering the page with real data
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Observed (screenshot `docs/screenshots/jobs-list.png`)

```
67 of 67 correlations shown.
CODING.EDITING   haryatimoktar/hello-world#mr!1   ... rows 3
REGISTRY         project:developer-unijaya/claudecode/poc-smk-p3   ... rows 1
REGISTRY         project:developer-unijaya/...  (×65 more)
```

Two presentation defects, both found by looking at the page rather than the tests:

1. **Registry rows are presented as jobs.** Every project activation/deactivation decision
   (`correlation_id = project:<path>`) and account decision (`account:<host>/<user>`) becomes a
   row in the jobs list. After parking 65 projects, the one real job is buried under 66 rows that
   are not jobs at all.
2. **The job page title is the state** (`CODING.EDITING`) instead of the job's identity, so two
   tabs, or a link shared in chat, are indistinguishable.

## Required change

1. `views/fold.py::load_jobs` — classify correlations:
   - `job` if the id contains `#mr!`, `#issue!`, `#branch!` or `#pipeline!`, or if it has any
     non-`ORCA` state row;
   - `registry` otherwise (account/project/system).
   - `/jobs` lists `job` correlations by default (`?kind=job`), `?kind=registry` shows the rest,
     `?kind=all` shows everything. The count line must say which scope is shown, e.g.
     "1 job (66 registry entries hidden — show all)".
2. `templates/job_view.html` — `<h1>` is the correlation id (or the subject when present), with
   the current state rendered beside it as a badge. The state alone must never be the heading.
   Same for `timeline.html`.
3. Tests (`tests/test_views.py`):
   - 65 `project:` correlations + 1 `#mr!` correlation -> `/jobs` shows 1 row, `?kind=all` shows 66.
   - job view heading contains the correlation id and the state badge text.
   - a correlation with only ORCA rows is still classified `job` (it has a control row) — decide and
     document: ORCA-only ids like `job-<hex>` are jobs; `project:`/`account:` prefixes are registry.

## Acceptance criteria

- AC1: with the real database, `/jobs` shows exactly the job rows; the 66 registry entries are
  reachable via `?kind=registry`, not hidden silently.
- AC2: job and timeline headings identify the job, not its state.
- AC3: 299 existing tests stay green.

## Out of scope

Grouping, pagination beyond what exists, search across registry rows.
