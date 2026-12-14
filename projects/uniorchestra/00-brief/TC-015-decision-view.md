# TC-015 · 2.G decision view — Level 0-3 folding and the correlation timeline

- slug: uniorchestra
- id: TC-015
- owner: [Dev] (opencode) → CR
- status: queued behind TC-014
- repo: `andrewunijaya-ship-it/uniorchestra`, `main` only

## Why

The decision log is the product's memory, but today it is a flat list. The spec's 2.G view is
how a human answers "why is this job here?" without reading JSON: one line per job, expandable
to states, then to artifacts, then to raw decision rows — plus a timeline that follows one
`correlation_id` across patch and review.

## Scope (server-rendered, no JS build — consistent with ADR-001)

1. `uniorchestra/views/timeline.py`
   - Group decision rows by `correlation_id`; order by `seq`; classify each row as
     state / system / ingest.
   - `fold(rows) -> FoldedJob` producing the four levels:
     L0 = one line (current state, age, loop count, budget badge, wait time)
     L1 = state summary (sub-states, retries, stuck reason)
     L2 = per-state detail (actor, sha, artifact hash, gate)
     L3 = raw decision rows.
   - Defaults per spec: `SUCCEEDED` opens at L0; `FAILED` / `HANDOFF` / `ESCALATED` at L1.
   - `AWAITING_CI` elapsed time is reported separately and excluded from "team time".
2. Routes on the dashboard app:
   - `GET /jobs` — list with L0 rows, filters: state, project, correlation prefix.
   - `GET /jobs/{correlation_id}` — the folded view; `?level=0..3` deep link.
   - `GET /timeline/{correlation_id}` — vertical timeline with the state nodes, dashed nodes for
     review-only steps, and a `[REDACTED]`-free summary (counts only).
3. Templates: extend the existing design tokens; a job row, a level panel, a timeline rail.
   No new dependencies, no inline JS beyond a `<details>` element.
4. Tests `tests/test_views.py`: folding levels for the five terminal statuses; AWAITING_CI time
   separation; loop counting from `coder_round`; filter correctness; a decision row with
   `confidence: approximate` renders an "approx" marker.

## Acceptance criteria

- AC1: 114-AC traceability is not claimed here; this card covers the presentation ACs
  AC-P3-11..18, AC-P4-11..20 and AC-P6-11..19 that concern folding and timeline.
- AC2: every level is reachable by URL, and the default level matches the status table.
- AC3: the page renders with zero decisions (empty state) and with 500 decisions under 1s in a
  local measurement, stated with the command used.
- AC4: 267+ existing tests stay green.

## Out of scope

Calibration badges and budget realloc detail (TC-016), mode-C global timeline across many
correlations (follow-up), JavaScript interactivity.
