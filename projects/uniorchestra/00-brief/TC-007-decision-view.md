# TC-007 · Decision view 2.G — Level 0-3, correlation timeline, adjudication

- slug: uniorchestra
- id: TC-007
- owner: [Dev] → CR → QA
- due: 2027-01-06 (Phase 3)
- parent: TC-000 · gated on TC-003 (data), OD-2

## Scope

The single human-facing surface of the system (Part III §33-§34, Part IV §43-§46, Part V §53-§57, Part VI §67-§70):

- Folding: Level 0 one primary-chain line; Level 1 sub-state summary (`↻ 3 轮`, budget badge, wait time); Level 2 per-state detail (workflow, gate, artifacts, budget); Level 3 raw artifact JSON.
- Defaults: `SUCCEEDED` → Level 0; `FAILED` / `HANDOFF` / `REQUEST_CHANGES` / `BLOCKED` / `ESCALATED` → Level 1.
- Correlation timeline: mode A single chain; mode B chain + calibration (dashed nodes, `🔍` badges, `false_negative` auto-expand); mode C global timeline across correlations with filters and current-chain highlight.
- Conflict matrix for `ESCALATED` reviews, one-click reach to the human decision, `override_approve` (reason ≥50 chars, ESCALATED only).
- Rendering of `budget_realloc` (inline `💰 挪用 $X`, over-quota `⚠`, borrowed-from marker, two-step borrow-and-replenish case).

## Acceptance criteria

- AC1: folding defaults match the status table; a `SUCCEEDED` job opens at Level 0 and an `ESCALATED` one at Level 1 (AC-P3-11, AC-P4-11).
- AC2: loop count, failure point and CI wait time are visible at Level 1/2; `AWAITING_CI` time is excluded from team elapsed time (AC-P4-12, AC-P4-14).
- AC3: every sub-state links to its artifact JSON (Level 3) and to the decision row that produced it (AC-P4-19).
- AC4: mode A is the default; mode B exposes the calibration chain with dashed styling and no duplicated content (IDs only) (AC-P5-08…10, AC-P6-11…19).
- AC5: `false_negative` expands the calibration section automatically and is visually distinct (red), not just text (AC-P5-09).
- AC6: mode C renders 1000 events over a 90-day window in under 2s with filters (reviewer, prompt_version, classification, time) (AC-P6-20).
- AC7: `ESCALATED` shows the conflict matrix with the conflicting pair highlighted, and the human action is one click away (AC-P3-12…14).
- AC8: `budget_realloc` never occupies a primary-chain row; over-quota and borrowed-from markers render inline; decision JSON expands (AC-P5-11…19).
- AC9: no state, badge or symbol differs from the `team_review` rendering conventions (AC-P4-17).

## Out of scope

Any dashboard beyond 2.G and the digest; ledger computation (TC-008); auth design beyond what TC-002/TC-010 set.

## Gate / notes

- This is the only UI in scope. A "management dashboard" is a separate card; do not grow this one.
- Performance AC (2s / 1000 events) is measured in a real browser against seeded data, with the harness committed.
