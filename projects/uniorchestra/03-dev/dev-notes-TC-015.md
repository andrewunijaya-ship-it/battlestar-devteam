# TC-015 dev notes — 2.G decision view: Level 0-3 folding and timeline

Status: complete on `main`. Server-rendered only; no JavaScript framework,
no new dependencies, no external assets. No live GitLab, model or network
calls were made during development or testing.

## What changed

- `uniorchestra/views/fold.py` — `load_jobs(conn)` and `fold(conn, id, level)`
  fold the existing hash-chained decision log into L0-L3. The list uses one
  SQLite query; a single job uses one `decisions.list_for_correlation` query.
  Inputs are parsed once per row and no row triggers another query.
- `uniorchestra/app.py` — three server-rendered routes:
  `GET /jobs` (state/project/correlation filters), `GET /jobs/{id:path}`
  (`?level=0..3`, 404 page for an unknown id) and `GET /timeline/{id:path}`.
  Paths use the `:path` converter so project paths with `/` work; links use
  `urllib.parse.quote`, which encodes `#` as `%23` and `!` as `%21`.
- `uniorchestra/templates/jobs.html`, `job_view.html`, `timeline.html` — one
  L0 table, a folded job page with URL-selected levels and a vertical rail.
  The rail gives state rows a filled dot and ORCA control rows a smaller,
  muted, dashed marker. `<details>` is used only for L3 raw rows.
- `uniorchestra/templates/base.html` — additive view classes using the existing
  colour/spacing tokens; the existing dashboard styling is unchanged.
- `uniorchestra/templates/index.html` — "Recent decisions" links to `/jobs`.
- `tests/test_views.py` — 15 tests covering the levels, CI-wait separation,
  loop counting, approximate markers, filters, encoded ids, the 404 path and
  the 500-row performance measurement.

## Level table

| Level | Content | Default when |
| --- | --- | --- |
| L0 | One line per correlation: current state, humanised age, rounds/loop count, team minutes, CI wait minutes, budget badge (only when budget rows exist), row count. | `SUCCEEDED`; in-progress states that are not blocked; QUEUED / control-only jobs. |
| L1 | Ordered sub-state summary (one row per state, loop count and failed status), retry count, stuck reason from the same rules as `why.summarize`. | `FAILED`, `HANDOFF`, `ESCALATED`, `REQUEST_CHANGES`, `BLOCKED`, `INTEGRATING.AWAITING_CI`, ORCA `blocked_on_ci`. |
| L2 | Per-state detail: seq, time, state, reason code, actor, `sha[:10]`, artifact/evidence hash `[:10]`, and an `approx` marker where `inputs.confidence == "approximate"`. | Reached with `?level=2`. |
| L3 | Raw decision rows: seq, time, stage, reason code, kind and pretty-printed inputs JSON inside `<details>`. | Reached with `?level=3`. |

CI wait is measured from the `ci_done` row at `INTEGRATING.AWAITING_CI` (or an
ORCA `blocked_on_ci` result when no `ci_done` exists). It is reported as
`ci_wait_minutes` and subtracted from `team_minutes` for terminal jobs. A
control-only correlation reports state `QUEUED` and the page explains why no
pipeline states exist.

## Acceptance-criteria coverage

This card covers the presentation ACs that concern folding and the timeline,
not the full 114-AC traceability claim:

- AC-P3-11..18 (team_patch presentation): L0 one-line state/rounds/time,
  L1 sub-state summary with loops and handoff/failure visibility, L2 actor,
  SHA and evidence hash, L3 raw decisions, CI wait separated from team time.
- AC-P4-11..20 (team_review presentation, as applicable): the same L0-L3
  shape is used for review stages; `ESCALATED` / `REQUEST_CHANGES` / `BLOCKED`
  open at L1. Conflict-matrix rendering is not added because no review rows
  with that shape exist yet; nothing is invented.
- AC-P6-11..19 (timeline presentation, as applicable): per-correlation rail,
  ordered by `seq`, time deltas between nodes, ORCA control markers visually
  distinct from state nodes, empty state and control-only explanation.

Every level is reachable by URL (`?level=0..3`) and the default matches the
table above. The encoded-id test uses `haryatimokhtar/x#mr!1`, asserts the
quoted `%23` / `%21` form and checks that the page renders.

## Measured numbers

Command: `./.venv/Scripts/python.exe -m pytest -q -s`

- Full suite: **299 passed** (284 existing + 15 new).
- `fold()` on a synthetic 500-row chain: **7.8 ms**.
- `GET /jobs` with that 500-row correlation: **18.2 ms**.

Both measurements are taken with `time.perf_counter()` inside
`test_fold_500_decisions_and_list_route_under_one_second` and are well under
the 1.0 s budget. Local timings vary slightly by machine.

## What is missing / deliberately out of scope

- Calibration badges (TC-016 / calibration ledger).
- Budget realloc detail at Level 2.5. L0 only shows a badge when the decision
  rows already carry `budget_used` / `budget_cap` or a `budget_realloc` row;
  no budget is invented.
- Mode C global timeline across many correlations.
- Conflict-matrix and human-resolution controls for `ESCALATED`; the view
  opens at L1 and shows the reason, but the review decision rows do not exist
  in this build yet.
- JavaScript interactivity beyond `<details>`; no external assets.
