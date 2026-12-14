# TC-008 · Calibration ledger, correlation queries, reconciliation

- slug: uniorchestra
- id: TC-008
- owner: [Dev] → CR → QA
- due: 2027-01-13 (Phase 4)
- parent: TC-000 · gated on TC-003, TC-006

## Scope

The measurement and repair layer (Part IV §36-§42, Part V §48-§58, Part VI §59-§71):

- Calibration ledger: immutable `sample`, `blind_review`, `comparison` records; stratified 5% sampling (`random | stratum_fill | incident_triggered`); lifecycle with expiry and re-draw; consistency metrics (agreement, false-negative weighted 3×) recomputable from `formula_version` + window; monthly report; auto-actions with evidence links, 7-day auto-execute, 30-day rollback, pause after 2 rollbacks.
- Correlation queries: `decision → calibration` (forward), `action → samples/decisions` (reverse), `correlation_id → full chain`; index-backed, no full scans; L7-L11 invariants validated on write; `tenant_id` mandatory.
- Reconciliation: daily run over the 12 invariants, 6 inconsistency classes, severity routing, alert idempotence across consecutive days, auto-fix whitelist (`missing_reference`, `hash_mismatch` never auto-fixed), handling state machine with SLA, `false_positive` needing 2 confirmations + pattern, auto-pause of the affected automation until `fixed` + 2 clean runs; daily and monthly reports.

## Acceptance criteria

- AC1: every stratum `(reviewer, verdict, severity)` reaches `min_per_stratum`; incident-related verdicts are sampled 100% and do not consume the random quota (AC-P4-01, AC-P4-09).
- AC2: a `sample` record cannot be edited — corrections create a new record (AC-P4-02).
- AC3: `comparison_id → verdict_id → prompt_version → model_id` is traversable in one query (AC-P4-03).
- AC4: historical metrics recompute identically from stored `formula_version` and window (AC-P4-04).
- AC5: every `action` row carries `triggered_by.ledger_sample_ids`; an action with no evidence is refused (AC-P4-06).
- AC6: unconfirmed threshold change executes at day 7 with an alert; no improvement in 30 days rolls back; two rollbacks pause auto-adjustment (AC-P4-07, AC-P4-08).
- AC7: forward, reverse and chain queries return complete sets, use indexes (query plan asserted) and reject a missing `tenant_id` (AC-P5-01…07).
- AC8: reconciliation covers all 12 invariants, classifies into the 6 classes, maps severity to routing, and creates no duplicate alert for the same inconsistency on consecutive days (AC-P6-01…04).
- AC9: `missing_reference` and `hash_mismatch` are refused by the auto-fix path, with a test that attempts it (AC-P6-05).
- AC10: `false_positive` requires two confirmations, a written reason, and a pattern entry (AC-P6-08).
- AC11: a critical alert pauses the corresponding automation and resumes only after `fixed` + 2 clean reconciliations (AC-P6-09).
- AC12: monthly report contains root-cause distribution and false-negative highlighting (AC-P4-05, AC-P6-10).

## Out of scope

Reviewer execution (TC-006), view components (TC-007 — this card supplies data), prompt tuning decisions themselves (owner/Leader).

## Gate / notes

- Human blind review is a staffing dependency, not a code one: without named reviewers this layer records samples but cannot calibrate. Say so in the hand-off; do not simulate human verdicts as evidence.
