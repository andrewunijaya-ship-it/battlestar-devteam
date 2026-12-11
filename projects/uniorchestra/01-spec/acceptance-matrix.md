# UniOrchestra — acceptance matrix

`TC-001R` · [Spec] · 2026-12-10 · companion to `uniorchestra-spec.en.md`

## How to read this matrix

- **Rows.** All 114 acceptance criteria from `Final_1..6` (§10, §24, §35, §47, §58, §71), renumbered
  `AC-P1-01` … `AC-P6-20` in corpus order. The check text is a condensed English rendering; the
  normative wording is the matching section of `uniorchestra-spec.en.md` (`US-1.10.x`, `US-2.24.x`,
  `US-3.35.x`, `US-4.47.x`, `US-5.58.x`, `US-6.71.x`).
- **Status vocabulary.** `IMPLEMENTED` — a named test, route or CLI command exercises it;
  `PARTIAL` — the named behaviour exists but the row states exactly what is missing;
  `NOT_IMPLEMENTED` — no code was found; `NOT_APPLICABLE` — out of scope with a reason.
  No row is `NOT_APPLICABLE`: the corpus exempts none of the 114.
- **Evidence rule.** Evidence is `tests/<file>::<test>` for pytest, an HTTP route for a web surface,
  or a CLI command. A status without evidence is invalid and would be `NOT_IMPLEMENTED`; every
  `IMPLEMENTED`/`PARTIAL` row below names something that exists in the product clone.
- **Not the dev notes' word.** Each row was checked against `C:\Users\Admin\work\uniorchestra`
  (read-only, `main` @ `3906d2a`) and the full suite was run before grading: **361 passed**.
  Where a dev note and the code disagreed, the code won and the row says so (e.g. `AC-P5-07`).
- **Card.** The delivery card whose code carries the evidence; `—` means no card delivered it.

## Summary

| Status | Count |
|---|---:|
| IMPLEMENTED | 45 |
| PARTIAL | 22 |
| NOT_IMPLEMENTED | 47 |
| NOT_APPLICABLE | 0 |
| **Total** | **114** |

| Part | ACs | IMPLEMENTED | PARTIAL | NOT_IMPLEMENTED |
|---|---:|---:|---:|---:|
| P1 | 18 | 8 | 4 | 6 |
| P2 | 18 | 6 | 5 | 7 |
| P3 | 18 | 5 | 3 | 10 |
| P4 | 20 | 14 | 4 | 2 |
| P5 | 20 | 7 | 3 | 10 |
| P6 | 20 | 5 | 3 | 12 |

## Part I — `team_patch` (§10)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P1-01` | Artifact binding: a modified `Patch` makes `TestReport` refuse with `stale_input`. | **IMPLEMENTED** | `uniorchestra/team_patch/artifacts.py` bind/verify; `tests/test_team_patch_engine.py::test_mutated_patch_makes_test_report_stale_and_rolls_back` | TC-004 |
| `AC-P1-02` | Information isolation: `coder` cannot see the issue text, only `Plan`. | **NOT_IMPLEMENTED** | none — `team_patch/engine.py` consumes an already-built `Patch`; no context assembly or prompt exists to withhold the issue text | — |
| `AC-P1-03` | Idempotency: a retry inside the same `coder` round produces no new diff. | **NOT_IMPLEMENTED** | none — `engine.py` increments `coder_round` on every rollback and keys nothing on `(job_id, round)`; no test | — |
| `AC-P1-04` | Budget isolation: `coder` over its allocation cannot take `planner` budget. | **NOT_IMPLEMENTED** | none — `team_patch` has no budget accounting; the only budget module is `team_review/budget.py` | — |
| `AC-P1-05` | Rollback cap: the 4th `coder` round triggers `HANDOFF` or `FAILED`. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_fourth_coder_round_goes_to_handoff_never_a_fifth` | TC-004 |
| `AC-P1-06` | Dual-model review: `reviewer.model_id ≠ coder.model_id`. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_reviewer_and_coder_models_must_differ` | TC-004 |
| `AC-P1-07` | CI through the bus: a CI call produces a `ci.trigger` trace and `action_key`. | **PARTIAL** | missing the bus call and the `action_key`; `engine.py::_on_tests` only models timeout/retry, and `grep action_key` finds no producer | TC-004 |
| `AC-P1-08` | Rebase lock: two jobs cannot rebase the same branch at once. | **NOT_IMPLEMENTED** | none — no lock manager exists; `orca/` has leases but no resource locks (`ship:rebase`) | — |
| `AC-P1-09` | Docs enforced: a public API change without docs produces `block`. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_public_api_without_docs_blocks_back_to_editing` | TC-004 |
| `AC-P1-10` | Lint ordering: lint runs after docs and `patch_hash` is stable. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_lint_only_runs_from_final_reviewing`, `::test_lint_requires_the_stable_patch_digest` | TC-004 |
| `AC-P1-11` | Commit binding: `CommitRef.patch_hash ≠ Patch.diff_hash` is refused. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_commit_bound_to_a_different_patch_is_refused` | TC-004 |
| `AC-P1-12` | No auto-merge: after PR creation the state is `AWAITING_CI`, not `SUCCEEDED`. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_pr_opens_into_awaiting_ci_never_succeeded` | TC-004 |
| `AC-P1-13` | Approval binding: a change to `PR.body_hash` invalidates the approval. | **PARTIAL** | `engine.py::_on_pr` carries `approval_id` and enters `blocked_on_approval`, but no approval record or `context_hash` verification exists | TC-004 |
| `AC-P1-14` | CI wait holds no slot: during `AWAITING_CI` the worker can take other work. | **IMPLEMENTED** | `tests/test_team_patch_engine.py::test_awaiting_ci_does_not_hold_a_worker_slot`; `tests/test_orca_queue.py::test_awaiting_ci_does_not_consume_a_worker_slot` | TC-004 / TC-005 |
| `AC-P1-15` | Poison isolation: two consecutive failures enter the DLQ without affecting others. | **PARTIAL** | `tests/test_team_patch_engine.py::test_two_consecutive_failures_poison_the_job` marks the job `poison`; there is no team/global DLQ object, so cross-job isolation is unproven | TC-004 |
| `AC-P1-16` | Replay safety: `audit` replay rebuilds internal state without re-running agents. | **NOT_IMPLEMENTED** | none — no replay path; `recon/invariants.py` records I3 as NOT_APPLICABLE because no replay marker exists | — |
| `AC-P1-17` | Complete chain: `correlation_id` shows 9 sub-states from firewall to merge. | **PARTIAL** | `tests/test_views.py::test_loop_count_from_repeated_editing_rows`, `tests/test_why.py::test_full_chain_in_order` show pipeline rows, but the chain is 10 working states (C1) and has no firewall/merge assertions | TC-015 |
| `AC-P1-18` | Autopilot observable: an autopilot job uses the same bus and emits `team_internal`. | **NOT_IMPLEMENTED** | none — `grep -ri autopilot uniorchestra/` returns nothing | — |

## Part II — sequence + `team_review` (§24)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P2-01` | Sequence complete: a `correlation_id` shows 9 sub-states + `team_review` + approval from webhook to merge. | **PARTIAL** | `uniorchestra/views/fold.py` renders pipeline + control rows per correlation; `team_review` and approval rows are never written into a correlation | TC-015 |
| `AC-P2-02` | CI loop closed: `ci.finished` feeds back into `TESTING`/`AWAITING_CI` and transitions correctly. | **PARTIAL** | transitions exist (`tests/test_team_patch_engine.py::test_ci_red_rolls_back_to_editing`); no `ci.finished` ingestion path — `events.py` accepts pipeline webhooks but never drives the engine | TC-004 |
| `AC-P2-03` | CI idempotent: a duplicate `ci.finished` produces no duplicate `TestReport`. | **NOT_IMPLEMENTED** | none — no `(ci_run_id, patch_hash)` action key; the duplicate-result test covers `ORCA/job_result`, not `ci.finished` | — |
| `AC-P2-04` | Hash binding: a modified `Patch` makes `team_review` `INTAKE` refuse with `stale_input`. | **IMPLEMENTED** | `tests/test_team_review_intake.py::test_hash_mismatch_is_stale_input`, `::test_hash_mismatch_on_any_upstream_artifact_is_stale` | TC-006 |
| `AC-P2-05` | Information isolation: `correctness_reviewer` cannot see `LintReport`. | **IMPLEMENTED** | `tests/test_team_review_context.py::test_correctness_never_sees_lint_report_but_sees_test_report` | TC-006 |
| `AC-P2-06` | Model diversity: no two models in `ReviewVerdict.model_pair` are identical. | **PARTIAL** | `tests/test_team_review_independence.py::test_strict_duplicate_raises_by_default` enforces it, but only one model id is configured (D9); degraded mode labels duplicates instead of refusing | TC-006 |
| `AC-P2-07` | Parallel review: four reviewers run in parallel, total ≤ slowest + arbiter. | **NOT_IMPLEMENTED** | none — reviewers are pure functions with no orchestration or concurrency | — |
| `AC-P2-08` | Arbitration: 2 approve / 2 block → `ESCALATED`. | **IMPLEMENTED** | `tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates` | TC-006 |
| `AC-P2-09` | Feedback cap: a third review still `request_changes` → `ESCALATED`. | **IMPLEMENTED** | `tests/test_team_review_protocol.py::test_third_review_request_escalates` | TC-006 |
| `AC-P2-10` | No security downgrade: `security_reviewer` over budget → `ESCALATED`. | **IMPLEMENTED** | `tests/test_team_review_budget.py::test_security_overrun_escalates_and_does_not_downgrade` | TC-006 |
| `AC-P2-11` | Approval binding: a change to `ReviewVerdict.hash` invalidates the approval. | **NOT_IMPLEMENTED** | `ReviewVerdict.hash` exists (`team_review/contract.py`), but there is no approval record binding it | — |
| `AC-P2-12` | Human merge: after `APPROVED` the job waits for a human, not `SUCCEEDED`. | **PARTIAL** | `tests/test_orca_wiring.py::test_patch_executor_stops_at_green_ci_without_a_human_merge` proves the merge boundary inside `team_patch` (green CI still `AWAITING_CI`); no `team_review.APPROVED` → merge transition exists to test | TC-014 |
| `AC-P2-13` | Escalation SLA: 4h without response after `ESCALATED` → on-call. | **NOT_IMPLEMENTED** | none — no timer or escalation scheduler | — |
| `AC-P2-14` | Poison job: two consecutive `ESCALATED` → DLQ. | **NOT_IMPLEMENTED** | none — `team_review` has no round history store or DLQ | — |
| `AC-P2-15` | Replay safety: `audit` replay rebuilds the `ReviewVerdict` without re-running reviewers. | **NOT_IMPLEMENTED** | none — no replay path | — |
| `AC-P2-16` | Complete chain: 2.G shows the four reports plus the arbiter conclusion. | **NOT_IMPLEMENTED** | none — no `team_review` node in `views/` | — |
| `AC-P2-17` | Budget isolation: `correctness` over budget cannot take `security` budget. | **PARTIAL** | `tests/test_team_review_budget.py::test_non_arbiter_cannot_reallocate` + per-role hard caps; `reallocate()` still accepts `security` as a source | TC-006 |
| `AC-P2-18` | Feedback summary: feedback to `team_patch` is ≤5 reasons and ≤200 characters. | **IMPLEMENTED** | `tests/test_team_review_protocol.py::test_feedback_caps_reasons_and_characters` | TC-006 |

## Part III — prompts + 2.G `team_review` (§35)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P3-01` | Input whitelist: no reviewer prompt contains an invisible artifact; `[REDACTED]` is visible. | **IMPLEMENTED** | `uniorchestra/team_review/context.py` (`REDACTED`, `WHITELISTS`); `tests/test_team_review_context.py::test_whitelists_are_exactly_the_contract`, `::test_only_whitelisted_values_survive` | TC-006 |
| `AC-P3-02` | Structured output: a parse failure yields `request_changes(parse_error)`. | **NOT_IMPLEMENTED** | none — no prompt builder or output parser; `Report` is constructed directly | — |
| `AC-P3-03` | Explainable scoring: an expanded verdict shows every `scoring.components` dimension. | **NOT_IMPLEMENTED** | none — `Report` (`team_review/contract.py:112`) has no `scoring` field | — |
| `AC-P3-04` | Prompt versioning: `ReviewVerdict` records four `prompt_version`s + the arbiter's. | **PARTIAL** | each `Report` carries one `prompt_version` (`contract.py:124`); `ReviewVerdict` aggregates none | TC-006 |
| `AC-P3-05` | Fixed temperature: reviewer ≤0.1, security =0.0. | **NOT_IMPLEMENTED** | none — no model invocation or temperature setting anywhere (`grep temperature` empty) | — |
| `AC-P3-06` | Rules first: protected path / label / secret patterns decide before the LLM. | **NOT_IMPLEMENTED** | none — no rule engine for protected paths, labels or secret patterns | — |
| `AC-P3-07` | No security downgrade: over-budget security reviewer escalates. | **IMPLEMENTED** | `tests/test_team_review_budget.py::test_security_overrun_escalates_and_does_not_downgrade` | TC-006 |
| `AC-P3-08` | Four-way parallel: total ≤ max(four) + arbiter, never serial. | **NOT_IMPLEMENTED** | none — no scheduler; arbiter takes a report sequence | — |
| `AC-P3-09` | Arbitration: 2/2 → `ESCALATED`; ≥3 approve with no high → `APPROVED`. | **IMPLEMENTED** | `tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates`, `::test_three_approve_one_medium_request_changes_approves` | TC-006 |
| `AC-P3-10` | Arbiter does not overreach: no full diff in the prompt, no new findings. | **PARTIAL** | `team_review/arbiter.py` accepts only reports and derives reasons from their findings; no prompt exists to enforce the constraint and no check rejects a new finding | TC-006 |
| `AC-P3-11` | Folding levels: `APPROVED` L0; `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` L1. | **NOT_IMPLEMENTED** | none — `views/fold.py` folds `team_patch` only | — |
| `AC-P3-12` | Conflict matrix: visible on `ESCALATED` with the conflicting pair highlighted. | **PARTIAL** | `team_review/arbiter.py` conflict matrix; `tests/test_team_review_arbiter.py::test_conflict_matrix_contents`; not rendered by any view | TC-006 |
| `AC-P3-13` | Action reachable: human action buttons one click away on `ESCALATED`. | **NOT_IMPLEMENTED** | none — no team_review UI | — |
| `AC-P3-14` | Override constraint: `override_approve` only in `ESCALATED`, reason ≥50 characters. | **NOT_IMPLEMENTED** | none — no adjudication action exists | — |
| `AC-P3-15` | context_hash link: the approval gate's `context_hash` links to the `ReviewVerdict`. | **NOT_IMPLEMENTED** | none — no approval view or link | — |
| `AC-P3-16` | Calibration loop: blind samples reach `calibration_ledger` and the monthly report. | **IMPLEMENTED** | `tests/test_ledger_sampling.py::test_write_plan_persists_the_sampled_rows`; `tests/test_ledger_metrics.py::test_monthly_report_has_strata_false_negatives_and_trend` | TC-016 |
| `AC-P3-17` | False-negative alert: a rate >5% raises the reviewer's approve threshold automatically. | **IMPLEMENTED** | `uniorchestra/ledger/metrics.py::_recommended_actions`; `uniorchestra/ledger/actions.py::apply_due_actions`; `tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | TC-016 |
| `AC-P3-18` | Complete chain: 2.G shows `handoff.requested` → `human_override` end to end. | **NOT_IMPLEMENTED** | none — no handoff or override nodes in `views/` | — |

## Part IV — ledger + 2.G folding (§47)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P4-01` | Stratified sampling: every `(reviewer, verdict, severity)` stratum has ≥5 samples. | **IMPLEMENTED** | `tests/test_ledger_sampling.py::test_every_stratum_reaches_min_per_stratum` | TC-016 |
| `AC-P4-02` | Samples immutable: modification refused, correction appends. | **IMPLEMENTED** | `tests/test_ledger_store.py::test_store_exposes_no_update_or_delete_path`, `::test_sample_dataclass_is_frozen`, `::test_correction_appends_a_superseding_row` | TC-016 |
| `AC-P4-03` | Bidirectional traceability: `comparison_id` → `verdict_id` → `prompt_version` → `model_id`. | **IMPLEMENTED** | `uniorchestra/ledger/queries.py`; `tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibration_state` | TC-016 |
| `AC-P4-04` | Metrics recomputable from `formula_version` + `window`. | **IMPLEMENTED** | `tests/test_ledger_metrics.py::test_recompute_matches_stored_formula_version` | TC-016 |
| `AC-P4-05` | False negatives highlighted separately with 3× weight. | **IMPLEMENTED** | `tests/test_ledger_metrics.py::test_hand_computed_agreement_and_weighted_false_negative` | TC-016 |
| `AC-P4-06` | Actions evidenced: every action carries `triggered_by.ledger_sample_ids`. | **IMPLEMENTED** | `tests/test_ledger_actions.py::test_action_without_evidence_is_refused` | TC-016 |
| `AC-P4-07` | Timeout fallback: a threshold change unconfirmed for 7 days auto-executes with an alert. | **IMPLEMENTED** | `tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | TC-016 |
| `AC-P4-08` | Rollback safe: no improvement in 30 days rolls back; two rollbacks pause auto-adjustment. | **IMPLEMENTED** | `tests/test_ledger_actions.py::test_thirty_days_without_improvement_rolls_back`, `::test_two_rollbacks_in_a_row_pause_auto_adjust` | TC-016 |
| `AC-P4-09` | Incident mandatory: incident verdicts sampled at 100% outside the quota. | **IMPLEMENTED** | `tests/test_ledger_sampling.py::test_incidents_are_sampled_100_percent_and_do_not_consume_quota` | TC-016 |
| `AC-P4-10` | Expiry re-draw: `EXPIRED` samples re-drawn and `expired_count` recorded. | **IMPLEMENTED** | `tests/test_ledger_sampling.py::test_expired_sample_is_redrawn_as_a_new_row`, `::test_expire_requires_the_expiry_window` | TC-016 |
| `AC-P4-11` | Default fold: `SUCCEEDED` L0; `FAILED`/`HANDOFF` L1. | **IMPLEMENTED** | `tests/test_views.py::test_succeeded_defaults_to_level_0`, `::test_failed_defaults_to_level_1` | TC-015 |
| `AC-P4-12` | Loops visible: `↻ 3 轮` at L1, expands to each round. | **IMPLEMENTED** | `tests/test_views.py::test_loop_count_from_repeated_editing_rows`; `templates/job_view.html` L1 `↻ {{ s.count }}` | TC-015 |
| `AC-P4-13` | Failure point: each round's rollback reason inlined at L2. | **IMPLEMENTED** | `views/fold.py::StateNode.reason`; `templates/job_view.html` L2 reason column | TC-015 |
| `AC-P4-14` | CI wait separated and excluded from team duration. | **IMPLEMENTED** | `tests/test_views.py::test_ci_wait_is_excluded_from_team_minutes` | TC-015 |
| `AC-P4-15` | Budget transparent: `budget_used` at L2, overrun highlighted, reallocation source named. | **PARTIAL** | `views/fold.py::_budget_badge` + `templates/job_view.html` budget card show `$used/$cap`; no per-agent breakdown, overrun flag or reallocation source | TC-015 |
| `AC-P4-16` | Over-round marker: `coder_round > max` renders `↻ N 轮 ✗ 超上限` in red. | **PARTIAL** | `fold.py` exposes `loop` and `failed` per state; no threshold comparison or over-limit marker | TC-015 |
| `AC-P4-17` | Aligned with `team_review` fold markers and interaction. | **NOT_IMPLEMENTED** | none — no `team_review` fold exists to align with | — |
| `AC-P4-18` | Handoff node shows `reason` + `context_bundle` summary. | **NOT_IMPLEMENTED** | none — `fold.py` has no handoff node | — |
| `AC-P4-19` | Artifacts traceable: each sub-state links to its artifact JSON. | **PARTIAL** | L2 shows `evidence_hash`, L3 shows decision `inputs_json` (`job_view.html`); no artifact object link | TC-015 |
| `AC-P4-20` | Complete chain `firewall` → `merge`, with independent folds. | **PARTIAL** | `fold.py::kind_of` separates control/state rows and `tests/test_why.py::test_text_rendering_includes_control_rows` covers control display; no `team_review` fold, so independence is untestable | TC-015 |

## Part V — correlation + `budget_realloc` (§58)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P5-01` | Forward query: a `decision_id` returns `sampled`, `blind_review`, `comparison`, `triggered_actions`. | **IMPLEMENTED** | `uniorchestra/ledger/queries.py::decision_to_calibration`; `tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibration_state` | TC-016 |
| `AC-P5-02` | Reverse query: an `action_id` returns `affected_samples` and `affected_decisions`. | **IMPLEMENTED** | `tests/test_ledger_queries.py::test_reverse_query_returns_samples_and_decisions` | TC-016 |
| `AC-P5-03` | Chain query: a `correlation_id` returns all decisions plus calibration links. | **IMPLEMENTED** | `tests/test_ledger_queries.py::test_chain_query_returns_decisions_and_calibration` | TC-016 |
| `AC-P5-04` | Index hit: forward/reverse queries do not scan the tables. | **IMPLEMENTED** | `tests/test_ledger_queries.py::test_query_plans_do_not_scan_ledger_tables` | TC-016 |
| `AC-P5-05` | Invariant check: L7–L11 validated at write and violations refused. | **IMPLEMENTED** | `ledger/store.py::link_decision` refuses a second verdict (L10); `ledger/actions.py::record_action` refuses a missing sample id (L9); `tests/test_ledger_store.py::test_sample_requires_a_verdict_id`, `::test_blind_review_requires_an_existing_sample`, `::test_comparison_requires_a_blind_review` (L7/L8); L11 at query layer (`tests/test_ledger_queries.py::test_missing_tenant_is_refused`) | TC-016 |
| `AC-P5-06` | Reconciliation alert: a daily mismatch writes a `reconciliation_alert`. | **IMPLEMENTED** | `uniorchestra/recon/report.py::run_reconciliation`; `tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert` | TC-017 |
| `AC-P5-07` | Cross-tenant isolation: a query without `tenant_id` is refused. | **IMPLEMENTED** | `tests/test_ledger_queries.py::test_missing_tenant_is_refused` (three call sites), `tests/test_ledger_store.py::test_tenant_isolation_on_reads` | TC-016 |
| `AC-P5-08` | 2.G badge: a sampled decision shows `🔍`, `false_negative` in red. | **NOT_IMPLEMENTED** | none — no calibration badge in `templates/` | — |
| `AC-P5-09` | Auto expand: the calibration section auto-expands on `false_negative`. | **NOT_IMPLEMENTED** | none — no calibration section in the view | — |
| `AC-P5-10` | Dashed frame: calibration nodes framed in the chain view. | **NOT_IMPLEMENTED** | none — no chain view with calibration nodes | — |
| `AC-P5-11` | L0 no row: `budget_realloc` occupies no main-chain row. | **NOT_IMPLEMENTED** | `views/fold.py::kind_of` classifies a `budget_realloc` row (stage `team_patch`) as a normal state row | — |
| `AC-P5-12` | L1 marker: inline `↻ N 轮 💰 挪用 $X`. | **PARTIAL** | `fold.py::_budget_badge` renders `realloc $0.03` or `$used/$cap` on the L0 line; no per-round 💰 marker | TC-015 |
| `AC-P5-13` | L2 expansion: budget detail plus transfer history. | **PARTIAL** | `templates/job_view.html` budget card shows the latest budget decision only; no per-agent detail or history | TC-015 |
| `AC-P5-14` | Overrun highlight: `used > allocated` renders `⚠ 超额`. | **NOT_IMPLEMENTED** | none — no comparison of used against allocated | — |
| `AC-P5-15` | Source marked: the source agent shows `← 被挪用 $X`. | **NOT_IMPLEMENTED** | none — no per-agent budget rows | — |
| `AC-P5-16` | Two transfers visible: integrator overdraft + reserve top-up shown completely. | **NOT_IMPLEMENTED** | none — transfer history is not rendered | — |
| `AC-P5-17` | Failure visible: `realloc_failed` shows reason + downgrade. | **NOT_IMPLEMENTED** | none | — |
| `AC-P5-18` | Standalone view: a budget view shows the cross-job picture. | **NOT_IMPLEMENTED** | none — only `/jobs` and `/timeline` routes exist | — |
| `AC-P5-19` | Decision JSON: every transfer expands to the full decision record. | **PARTIAL** | L3 renders `inputs_json` for every row (`job_view.html`); no per-transfer expansion or `budget_realloc` schema rendering | TC-015 |
| `AC-P5-20` | Audit link: the transfer links to `cost_ledger.llm.routed`. | **NOT_IMPLEMENTED** | none — `grep cost_ledger uniorchestra/` returns nothing | — |

## Part VI — reconciliation + cross-correlation (§71)

| AC id | Check | Status | Evidence | Card |
|---|---|---|---|---|
| `AC-P6-01` | Coverage: all 12 invariants checked, 100%. | **PARTIAL** | `recon/invariants.py::INVARIANTS` registers all 12 spec refs plus 4 schema checks, but only 7 are executable; 9 are NOT_APPLICABLE with reasons, so only I14/L7/L8 of the 12 run | TC-017 |
| `AC-P6-02` | Classification: each inconsistency falls into one of the 6 classes. | **PARTIAL** | `recon/classify.py::CLASSES` has 6 names but the vocabulary differs: `duplicate_effect`, `stale_state`, `clock_skew` replace `duplicate`, `state_violation`; no `amount_mismatch` | TC-017 |
| `AC-P6-03` | Severity mapping per §60.2, critical routed on-call. | **PARTIAL** | `recon/classify.py::SEVERITY_BY_CLASS` uses `info/warning/critical` and collapses the spec's `high/medium/low`; `ROUTE_BY_CLASS` routes on-call/ticket | TC-017 |
| `AC-P6-04` | Alert idempotency: consecutive days do not open a second alert. | **IMPLEMENTED** | `tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert` | TC-017 |
| `AC-P6-05` | Auto-fix whitelist: only whitelisted classes; `missing_reference`/`hash_mismatch` never. | **IMPLEMENTED** | `tests/test_recon_alerts.py::test_missing_reference_and_hash_mismatch_refuse_auto_fix`, `::test_orphaned_record_auto_fix_deletes_the_synthetic_row`, `::test_duplicate_effect_auto_fix_deletes_the_duplicate` | TC-017 |
| `AC-P6-06` | State machine: legal transitions only, illegal refused. | **IMPLEMENTED** | `tests/test_recon_alerts.py::test_legal_state_machine_path_and_assignment`, `::test_illegal_transition_jumps_raise` | TC-017 |
| `AC-P6-07` | SLA tracking: breach escalates and is highlighted daily. | **IMPLEMENTED** | `tests/test_recon_report.py::test_sla_breach_is_flagged_on_later_run`; `recon/alerts.py::is_sla_breached` | TC-017 |
| `AC-P6-08` | false_positive: ≥2 confirmations + `fp_reason` + `fp_patterns`. | **IMPLEMENTED** | `tests/test_recon_alerts.py::test_false_positive_requires_two_confirmations_and_a_reason`, `::test_false_positive_pattern_suppresses_later_runs` | TC-017 |
| `AC-P6-09` | Automatic pause: a critical alert pauses automation, resumes after fixed + 2 clean runs. | **NOT_IMPLEMENTED** | none — `recon/classify.py` names a route but no pause/resume control exists (and there is no auto-merge/auto-approve to pause) | — |
| `AC-P6-10` | Root-cause analysis in the monthly report. | **NOT_IMPLEMENTED** | none — `grep root_cause uniorchestra/recon/` returns nothing | — |
| `AC-P6-11` | Default mode A: 2.G opens on the single chain, no calibration chain. | **NOT_IMPLEMENTED** | none — `/jobs` has no view-mode switch | — |
| `AC-P6-12` | Inline badge: `🔍` after the decision, no extra line. | **NOT_IMPLEMENTED** | none | — |
| `AC-P6-13` | Mode B: clicking the badge expands the calibration chain, dashed/indented. | **NOT_IMPLEMENTED** | none | — |
| `AC-P6-14` | `false_negative` auto-expands in mode B and can be collapsed. | **NOT_IMPLEMENTED** | none | — |
| `AC-P6-15` | Mode C: global timeline of all correlations + calibration by time. | **NOT_IMPLEMENTED** | `/timeline/{correlation_id}` is single-correlation only | — |
| `AC-P6-16` | Current correlation highlighted in mode C. | **NOT_IMPLEMENTED** | none | — |
| `AC-P6-17` | Filter by `reviewer` / `prompt_version` / `classification` / window. | **NOT_IMPLEMENTED** | `/jobs` filters `state`, `project`, `correlation`, `kind` only (`tests/test_views.py::test_state_and_project_filters_are_substring_case_insensitive`) | — |
| `AC-P6-18` | Jump from calibration events to decision / blind review / action. | **NOT_IMPLEMENTED** | none | — |
| `AC-P6-19` | No duplicated data: the calibration chain references IDs only. | **NOT_IMPLEMENTED** | no cross-correlation view exists; the reference-only property is a design of the ledger (`ledger/queries.py`) but is not exercised by a view | — |
| `AC-P6-20` | Performance: mode C, 90 days, 1000 events, <2s. | **NOT_IMPLEMENTED** | nearest evidence `tests/test_views.py::test_fold_500_decisions_and_list_route_under_one_second` covers the `team_patch` fold, not mode C | — |

## What the numbers mean

- The Phase-1 slice plus the owner's project registry is real and tested: ingest, decision log,
  audit, `why`, project activation, `team_patch` as a pure library, the `orca` control plane,
  `team_review` as a pure library, the calibration ledger and reconciliation.
- The unimplemented set is concentrated in four places: (1) anything that needs a model call or a
  prompt (`AC-P3-02`…`AC-P3-06`, `AC-P2-07`), (2) anything that needs a persistent approval store
  (`AC-P1-13`, `AC-P2-11`, `AC-P3-15`), (3) the 2.G cross-cutting views for `team_review`,
  calibration badges and `budget_realloc`, and (4) reconciliation's runtime controls
  (auto-pause, root-cause analysis).
- Three rows are graded against a corpus number that the corpus itself contradicts
  (`AC-P1-17` 9 vs 10 sub-states, `AC-P6-01` 12 invariants, `AC-P6-03` 4-level severity):
  the row records the implementation's actual state and the conflict register records the
  contradiction. Do not read a `PARTIAL` there as a defect until C1/C3 is ruled.

*Matrix generated from the corpus and the read-only product tree on 2026-12-10. Every number in
this file is derived from `Final_1..6`; none was estimated.*
