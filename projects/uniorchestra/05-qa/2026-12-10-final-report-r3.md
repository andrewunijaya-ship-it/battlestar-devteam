# UniOrchestra - QA report final run r3

`TC-019` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `4c68e5bd1896e1c35601c8d1186227cf035fdb6a`, read-only
Companion: `05-qa/harness/` (the checks), `05-qa/evidence/final-r3/` (raw output per row)
Normative sources: `01-spec/acceptance-matrix.md`, `01-spec/uniorchestra-spec.en.md`,
`00-brief/gap-register.md`, `00-brief/decisions-2026-12-10.md` (D13), `04-cr/`

## 1. Verdict

**CLEAN** - 67 PASS / 0 FAIL / 0 CONDITION among the 67 delivered rows; 47 OPEN (out of delivered scope).

- Build tested: `4c68e5bd1896e1c35601c8d1186227cf035fdb6a` (`2026-12-10T17:33:33+08:00 TC-018I: report foreign stale leases without aborting heartbeats`)
- Branch `main`, `origin/main` = `4c68e5bd1896e1c35601c8d1186227cf035fdb6a`, tracked tree dirty: False (`False` means `git status --porcelain` was empty)
- Full suite observed: **403 passed, 1 warning in 32.05s** (exit 0) on `tests/` at this sha
- Harness rows: **114** = 67 delivered (45 IMPLEMENTED + 22 PARTIAL) + 47 OPEN (47 NOT_IMPLEMENTED)
- Matrix totals re-derived from the matrix file: IMPLEMENTED 45, PARTIAL 22, NOT_IMPLEMENTED 47
- Run fingerprint: `evidence/final-r3/results.json` sha256 `5b0e5a8c2b42012f` (differs in every run; the reports are rendered from their own evidence)

Sign-off scope is Leader ruling D13: the 67 `IMPLEMENTED`/`PARTIAL` rows are graded; the 47
`NOT_IMPLEMENTED` rows are `OPEN` scope - listed, never `PASS`, never `FAIL`.

## 2. How each row was graded

Each of the 114 rows has exactly one executable check (`harness/rows.py`), and each run
re-executes every one of them itself - no run reads another run's output, JSON or screenshots.

| Check kind | Rows | What it executes |
|---|---:|---|
| `pytest` | 41 | The test node ids the matrix names, as `python -m pytest -q tests/<file>::<test>`; the exit code is the verdict. Where the matrix also names an implementation symbol, the harness greps for it in the product tree. |
| `gap` (PARTIAL) | 8 | The named tests (if any) plus the matrix's stated gap: `present` patterns must exist, `absent` patterns must not. An absent pattern that is found is recorded as a **matrix defect**, not a build failure. |
| `http` | 12 | The real ASGI app started with `uvicorn` on a scratch database and a free loopback port, a real form login with the operator token, then `GET` of the delivered route; status must be 200 and the rendered body must carry the asserted text (HTML-unescaped where the assertion targets JSON). |
| `exec` | 6 | A scripted probe (`harness/exec_checks.py`) that measures counts, vocabularies, signatures or refusals and exits non-zero when the matrix statement does not hold. |
| `open` | 47 | No check. `NOT_IMPLEMENTED` rows are out of delivered scope under D13 and are graded `OPEN`. |

The harness ran under the product clone's own venv (`C:/Users/Admin/work/uniorchestra/.venv`),
with the working directory set to that clone. The clone was read-only for QA: `git status
--porcelain` was empty before and after every run, and no branch, commit or push was made.

**A `PASS` on a `PARTIAL` row means the matrix's `PARTIAL` claim is accurate** - the behaviour it
says exists was demonstrated and the gap it says is missing is still missing. It is not a claim
that the AC is fully satisfied. 22 of the 67 graded rows are in that class.

### Matrix defects recorded in this run

None. Every `present` pattern the matrix claims was found and every `absent` pattern it
claims is missing was still missing at this sha. Two documentary discrepancies are carried
in §7; neither changes a verdict.

## 3. Per-AC table

| AC id | Matrix | Verdict | Evidence (command) | Evidence (path) |
|---|---|---|---|---|
| `AC-P1-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_mutated_patch_makes_test_report_sta...` | `05-qa/evidence/final-r3/AC-P1-01.log` |
| `AC-P1-02` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-02.log` |
| `AC-P1-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-03.log` |
| `AC-P1-04` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-04.log` |
| `AC-P1-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_fourth_coder_round_goes_to_handoff_...` | `05-qa/evidence/final-r3/AC-P1-05.log` |
| `AC-P1-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_reviewer_and_coder_models_must_differ` | `05-qa/evidence/final-r3/AC-P1-06.log` |
| `AC-P1-07` | PARTIAL | **PASS** | `scripted probe + pattern scan` | `05-qa/evidence/final-r3/AC-P1-07.log` |
| `AC-P1-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-08.log` |
| `AC-P1-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_public_api_without_docs_blocks_back...` | `05-qa/evidence/final-r3/AC-P1-09.log` |
| `AC-P1-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_lint_only_runs_from_final_reviewing...` | `05-qa/evidence/final-r3/AC-P1-10.log` |
| `AC-P1-11` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_commit_bound_to_a_different_patch_i...` | `05-qa/evidence/final-r3/AC-P1-11.log` |
| `AC-P1-12` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_pr_opens_into_awaiting_ci_never_suc...` | `05-qa/evidence/final-r3/AC-P1-12.log` |
| `AC-P1-13` | PARTIAL | **PASS** | `scripted probe + pattern scan` | `05-qa/evidence/final-r3/AC-P1-13.log` |
| `AC-P1-14` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_awaiting_ci_does_not_hold_a_worker_...` | `05-qa/evidence/final-r3/AC-P1-14.log` |
| `AC-P1-15` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_two_consecutive_failures_poison_the...` | `05-qa/evidence/final-r3/AC-P1-15.log` |
| `AC-P1-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-16.log` |
| `AC-P1-17` | PARTIAL | **PASS** | `python -m pytest -q tests/test_views.py::test_loop_count_from_repeated_editing_rows tests/tes...` | `05-qa/evidence/final-r3/AC-P1-17.log` |
| `AC-P1-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P1-18.log` |
| `AC-P2-01` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/final-r3/AC-P2-01.log` |
| `AC-P2-02` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_ci_red_rolls_back_to_editing` | `05-qa/evidence/final-r3/AC-P2-02.log` |
| `AC-P2-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-03.log` |
| `AC-P2-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_intake.py::test_hash_mismatch_is_stale_input tests...` | `05-qa/evidence/final-r3/AC-P2-04.log` |
| `AC-P2-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_context.py::test_correctness_never_sees_lint_repor...` | `05-qa/evidence/final-r3/AC-P2-05.log` |
| `AC-P2-06` | PARTIAL | **PASS** | `python harness/exec_checks.py p2_06_independence_degraded` | `05-qa/evidence/final-r3/AC-P2-06.log` |
| `AC-P2-07` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-07.log` |
| `AC-P2-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates` | `05-qa/evidence/final-r3/AC-P2-08.log` |
| `AC-P2-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_protocol.py::test_third_review_request_escalates` | `05-qa/evidence/final-r3/AC-P2-09.log` |
| `AC-P2-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_security_overrun_escalates_and_doe...` | `05-qa/evidence/final-r3/AC-P2-10.log` |
| `AC-P2-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-11.log` |
| `AC-P2-12` | PARTIAL | **PASS** | `python -m pytest -q tests/test_orca_wiring.py::test_patch_executor_stops_at_green_ci_without_...` | `05-qa/evidence/final-r3/AC-P2-12.log` |
| `AC-P2-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-13.log` |
| `AC-P2-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-14.log` |
| `AC-P2-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-15.log` |
| `AC-P2-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P2-16.log` |
| `AC-P2-17` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_non_arbiter_cannot_reallocate` | `05-qa/evidence/final-r3/AC-P2-17.log` |
| `AC-P2-18` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_protocol.py::test_feedback_caps_reasons_and_charac...` | `05-qa/evidence/final-r3/AC-P2-18.log` |
| `AC-P3-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_context.py::test_whitelists_are_exactly_the_contra...` | `05-qa/evidence/final-r3/AC-P3-01.log` |
| `AC-P3-02` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-02.log` |
| `AC-P3-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-03.log` |
| `AC-P3-04` | PARTIAL | **PASS** | `python harness/exec_checks.py p3_04_prompt_version_aggregation` | `05-qa/evidence/final-r3/AC-P3-04.log` |
| `AC-P3-05` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-05.log` |
| `AC-P3-06` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-06.log` |
| `AC-P3-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_security_overrun_escalates_and_doe...` | `05-qa/evidence/final-r3/AC-P3-07.log` |
| `AC-P3-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-08.log` |
| `AC-P3-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates ...` | `05-qa/evidence/final-r3/AC-P3-09.log` |
| `AC-P3-10` | PARTIAL | **PASS** | `python harness/exec_checks.py p3_10_arbiter_inputs` | `05-qa/evidence/final-r3/AC-P3-10.log` |
| `AC-P3-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-11.log` |
| `AC-P3-12` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_conflict_matrix_contents` | `05-qa/evidence/final-r3/AC-P3-12.log` |
| `AC-P3-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-13.log` |
| `AC-P3-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-14.log` |
| `AC-P3-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-15.log` |
| `AC-P3-16` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_write_plan_persists_the_sampled_rows ...` | `05-qa/evidence/final-r3/AC-P3-16.log` |
| `AC-P3-17` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | `05-qa/evidence/final-r3/AC-P3-17.log` |
| `AC-P3-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P3-18.log` |
| `AC-P4-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_every_stratum_reaches_min_per_stratum` | `05-qa/evidence/final-r3/AC-P4-01.log` |
| `AC-P4-02` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_store.py::test_store_exposes_no_update_or_delete_path t...` | `05-qa/evidence/final-r3/AC-P4-02.log` |
| `AC-P4-03` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibra...` | `05-qa/evidence/final-r3/AC-P4-03.log` |
| `AC-P4-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_metrics.py::test_recompute_matches_stored_formula_version` | `05-qa/evidence/final-r3/AC-P4-04.log` |
| `AC-P4-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_metrics.py::test_hand_computed_agreement_and_weighted_f...` | `05-qa/evidence/final-r3/AC-P4-05.log` |
| `AC-P4-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_action_without_evidence_is_refused` | `05-qa/evidence/final-r3/AC-P4-06.log` |
| `AC-P4-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | `05-qa/evidence/final-r3/AC-P4-07.log` |
| `AC-P4-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_thirty_days_without_improvement_rolls_...` | `05-qa/evidence/final-r3/AC-P4-08.log` |
| `AC-P4-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_incidents_are_sampled_100_percent_and...` | `05-qa/evidence/final-r3/AC-P4-09.log` |
| `AC-P4-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_expired_sample_is_redrawn_as_a_new_ro...` | `05-qa/evidence/final-r3/AC-P4-10.log` |
| `AC-P4-11` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219 /jobs/acme%2Fpayments%23mr%216` | `05-qa/evidence/final-r3/AC-P4-11.log` |
| `AC-P4-12` | IMPLEMENTED | **PASS** | `GET /jobs` | `05-qa/evidence/final-r3/AC-P4-12.log` |
| `AC-P4-13` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%216?level=2` | `05-qa/evidence/final-r3/AC-P4-13.log` |
| `AC-P4-14` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%218` | `05-qa/evidence/final-r3/AC-P4-14.log` |
| `AC-P4-15` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2121?level=0` | `05-qa/evidence/final-r3/AC-P4-15.log` |
| `AC-P4-16` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219?level=1` | `05-qa/evidence/final-r3/AC-P4-16.log` |
| `AC-P4-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P4-17.log` |
| `AC-P4-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P4-18.log` |
| `AC-P4-19` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219?level=2 /jobs/acme%2Fpayments%23mr%219?level=3` | `05-qa/evidence/final-r3/AC-P4-19.log` |
| `AC-P4-20` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/final-r3/AC-P4-20.log` |
| `AC-P5-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibra...` | `05-qa/evidence/final-r3/AC-P5-01.log` |
| `AC-P5-02` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_reverse_query_returns_samples_and_deci...` | `05-qa/evidence/final-r3/AC-P5-02.log` |
| `AC-P5-03` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_chain_query_returns_decisions_and_cali...` | `05-qa/evidence/final-r3/AC-P5-03.log` |
| `AC-P5-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_query_plans_do_not_scan_ledger_tables` | `05-qa/evidence/final-r3/AC-P5-04.log` |
| `AC-P5-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_store.py::test_sample_requires_a_verdict_id tests/test_...` | `05-qa/evidence/final-r3/AC-P5-05.log` |
| `AC-P5-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_o...` | `05-qa/evidence/final-r3/AC-P5-06.log` |
| `AC-P5-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_missing_tenant_is_refused tests/test_l...` | `05-qa/evidence/final-r3/AC-P5-07.log` |
| `AC-P5-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-08.log` |
| `AC-P5-09` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-09.log` |
| `AC-P5-10` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-10.log` |
| `AC-P5-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-11.log` |
| `AC-P5-12` | PARTIAL | **PASS** | `GET /jobs` | `05-qa/evidence/final-r3/AC-P5-12.log` |
| `AC-P5-13` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120` | `05-qa/evidence/final-r3/AC-P5-13.log` |
| `AC-P5-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-14.log` |
| `AC-P5-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-15.log` |
| `AC-P5-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-16.log` |
| `AC-P5-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-17.log` |
| `AC-P5-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-18.log` |
| `AC-P5-19` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/final-r3/AC-P5-19.log` |
| `AC-P5-20` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P5-20.log` |
| `AC-P6-01` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_01_invariant_registry` | `05-qa/evidence/final-r3/AC-P6-01.log` |
| `AC-P6-02` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_02_class_vocabulary` | `05-qa/evidence/final-r3/AC-P6-02.log` |
| `AC-P6-03` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_03_severity_vocabulary` | `05-qa/evidence/final-r3/AC-P6-03.log` |
| `AC-P6-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_o...` | `05-qa/evidence/final-r3/AC-P6-04.log` |
| `AC-P6-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_missing_reference_and_hash_mismatch_refu...` | `05-qa/evidence/final-r3/AC-P6-05.log` |
| `AC-P6-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_legal_state_machine_path_and_assignment ...` | `05-qa/evidence/final-r3/AC-P6-06.log` |
| `AC-P6-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_report.py::test_sla_breach_is_flagged_on_later_run` | `05-qa/evidence/final-r3/AC-P6-07.log` |
| `AC-P6-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_false_positive_requires_two_confirmation...` | `05-qa/evidence/final-r3/AC-P6-08.log` |
| `AC-P6-09` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-09.log` |
| `AC-P6-10` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-10.log` |
| `AC-P6-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-11.log` |
| `AC-P6-12` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-12.log` |
| `AC-P6-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-13.log` |
| `AC-P6-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-14.log` |
| `AC-P6-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-15.log` |
| `AC-P6-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-16.log` |
| `AC-P6-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-17.log` |
| `AC-P6-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-18.log` |
| `AC-P6-19` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-19.log` |
| `AC-P6-20` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/final-r3/AC-P6-20.log` |

## 4. Totals

| Part | Rows | PASS | OPEN | FAIL | CONDITION |
|---|---:|---:|---:|---:|---:|
| P1 | 18 | 12 | 6 | 0 | 0 |
| P2 | 18 | 11 | 7 | 0 | 0 |
| P3 | 18 | 8 | 10 | 0 | 0 |
| P4 | 20 | 18 | 2 | 0 | 0 |
| P5 | 20 | 10 | 10 | 0 | 0 |
| P6 | 20 | 8 | 12 | 0 | 0 |
| **Total** | **114** | **67** | **47** | **0** | **0** |

Delivered-scope verdicts only: any `FAIL` or `CONDITION` here fails the run. `OPEN` is not a
failure and is not a pass.

## 5. Open scope (47 rows - `NOT_IMPLEMENTED` upstream, not graded)

- **P1** (6): `AC-P1-02`, `AC-P1-03`, `AC-P1-04`, `AC-P1-08`, `AC-P1-16`, `AC-P1-18`
- **P2** (7): `AC-P2-03`, `AC-P2-07`, `AC-P2-11`, `AC-P2-13`, `AC-P2-14`, `AC-P2-15`, `AC-P2-16`
- **P3** (10): `AC-P3-02`, `AC-P3-03`, `AC-P3-05`, `AC-P3-06`, `AC-P3-08`, `AC-P3-11`, `AC-P3-13`, `AC-P3-14`, `AC-P3-15`, `AC-P3-18`
- **P4** (2): `AC-P4-17`, `AC-P4-18`
- **P5** (10): `AC-P5-08`, `AC-P5-09`, `AC-P5-10`, `AC-P5-11`, `AC-P5-14`, `AC-P5-15`, `AC-P5-16`, `AC-P5-17`, `AC-P5-18`, `AC-P5-20`
- **P6** (12): `AC-P6-09`, `AC-P6-10`, `AC-P6-11`, `AC-P6-12`, `AC-P6-13`, `AC-P6-14`, `AC-P6-15`, `AC-P6-16`, `AC-P6-17`, `AC-P6-18`, `AC-P6-19`, `AC-P6-20`

These rows stay on the record. They are the corpus capabilities the delivery does not cover;
their absence is already tracked in `00-brief/gap-register.md` and is not a regression.

## 6. Gates not run

| Surface | Why this host cannot exercise it | Consequence for this sign-off |
|---|---|---|
| GitLab write path (MR creation, branch push) | No GitLab token exists on `workforce-win11`; the product is read-only by design at this phase | Never claimed as passed. Any AC that would need a real MR write is `NOT_IMPLEMENTED` upstream, so it is `OPEN`, not graded here. |
| Real GitLab webhook delivery | No public URL on this node (NAT) and no GitLab project wired to it | The webhook route was not driven by a real GitLab sender in these runs. Ingest correctness is covered by pytest and by the poller tests, not by a live delivery. |
| TLS / reverse proxy | The app serves HTTP only; there is no proxy or certificate on this node | The token-in-clear-text exposure (gap G-03) is not exercised; no TLS claim is made. |
| Postgres concurrency | The build is SQLite single-process (`BEGIN IMMEDIATE`); no Postgres instance here | Lease/job concurrency under `FOR UPDATE SKIP LOCKED` is unproven; gap G-06 stands. |
| Browser behaviour (JS, click, Escape, CSS geometry) | Assertions are on server-rendered HTML fetched over a real socket; no browser engine ran | No client-side interaction, focus, or responsive-geometry claim is made in any PASS. |
| Real model calls / prompts | No provider is configured (D9: one model id, no invocation path) | Anything needing a live prompt or temperature stays `OPEN` (`AC-P3-02`, `P3-05`, `P3-06`). |
| Calendar-time behaviour (7-day confirm, 30-day rollback, 4h SLA) | Unit tests inject clocks; no wall-clock week was observed | The ledger/SLA rows pass on the injected-clock tests the matrix names; a real elapsed-time run was not performed. |
| Load / 90-day performance | No 1,000-event corpus was built | `AC-P6-20` is `NOT_IMPLEMENTED` upstream and graded `OPEN`; the nearest 500-decision test is not a substitute. |


## 7. Findings that are not row verdicts

**CR gate on this sha - APPROVED, so this report no longer carries a CR blocker.**
`04-cr/2026-12-10-code-review-r5.md` (17:38) reviews `2128d51..4c68e5b` and returns
**APPROVED - 0 BLOCKER / 0 MAJOR / 2 NIT (recorded only)**, and names
`4c68e5bd1896e1c35601c8d1186227cf035fdb6a` as the sha it approves for QA sign-off. The round-4
blocker **B4-1 is closed**: the foreign-stale-lease branch no longer raises inside the per-job loop,
it collects `{"job_id", "holder", "reason"}` into `rejected` and continues, so the caller's own
leases are still revived and extended in the same request.

**QA measured the B4-1 close-out itself - it is not taken from the CR text.**
`harness/probe_b4_1_closed.py` is a four-scenario probe on the real ASGI app with an injected clock
(`evidence/final-r1/000-devnote-acs.log` .. `final-r3/...`). Every scenario held in every run:

| Scenario | Measured | Holds |
|---|---|---|
| S1 two teams, both CI leases stale, team-b heartbeats | `200`; `rejected=[{job_id: job-a, holder: team-a, reason: foreign_stale_lease}]`; `revived=[job-b]`; team-a's lease byte-identical before/after; team-b's lease `active` at one CI TTL; team-b's late result `200 state=done`; exactly one `ORCA/lease_foreign_heartbeat` row whose inputs are `{job_id, holder, reason}` | yes |
| S2 one request carrying all three arrays | `rejected=[job-a]`, `revived=[job-b1]`, `extended=[job-b2]`; job-a untouched | yes |
| S3 `POST /renew` by a non-holder on a stale lease | `409` "team team-b does not hold the lease for ...", lease byte-identical; the holder's renew on an *active* lease is still `200` | yes |
| S4 heartbeat with nothing stale | `200` with `rejected: []` present | yes |

**The matrix still has no row for any of it (CR M-N10, open five rounds).** A grep for
`lease|renew|heartbeat` over `01-spec/acceptance-matrix.md` returns one row, `AC-P1-08` (a rebase
*lock*, `NOT_IMPLEMENTED`). That is why the lease behaviour is graded separately in §8 against the
AC map CR r5 pointed at (`docs/dev-notes-TC-018I.md:57-63`) - it is evidence, not a matrix row,
and it is not counted in the 67 delivered rows.

**Two new CR nits are recorded and are not gates.** N5-1: each rejection writes its own committed
transaction inside the service lock, so a fleet-wide stale sweep costs ~15 ms of write per entry per
heartbeat poll (CR measured 40.7 / 133.1 / 646.3 ms at 0 / 10 / 40 foreign stale leases). N5-2: the
rejection write is unguarded, so a `sqlite3.OperationalError` there returns `500` after the
caller's leases were already revived/extended. Both are cost and failure-mode observations; neither
is a correctness defect and neither has an AC row, so neither becomes a QA row verdict. QA did not
turn N5-1's timing into a pass/fail - CR explicitly asked it not to.

**Matrix label discrepancy (`AC-P6-01`).** The row says "only I14/L7/L8 of the 12 run". Measured
again in every run of this sequence: the registry holds 16 entries - 7 executable, ids `I-A`..`I-G`,
and 9 `NOT_APPLICABLE` (`L9`, `L10`, `L11`, `I2`, `I3`, `I4`, `I5`, `I9`, `I17`) - so every *count*
in the row is right and the *id labels* `I14/L7/L8` do not exist in the code. The row is graded
`PASS` on the measured counts; the label is carried as an **open documentary defect**, not fixed
here (QA does not edit the matrix).

**Scope conflict on `AC-P2-06`.** The matrix marks it `PARTIAL`; `00-brief/decisions-owner-2026-12-10.md`
(OD-3) says it "stays OPEN until a second distinct model id is configured ... recorded as a debt,
not a pass". D13 binds QA to the matrix, so it is graded here as a verified `PARTIAL` - strict mode
refuses duplicates, degraded mode labels them, D9 configures one model id. If the Leader prefers
OD-3's reading, this row moves to `OPEN` and the delivered scope becomes 66. Carried as an **open
documentary defect**; not silently resolved.

**Stale header in `00-brief/gap-register.md`.** Its header still reads "as of 2026-12-10 · code
`15311da` on `main` · tests 125 passed". The build graded here is `4c68e5b` - 16 commits and 278
tests (403 vs 125) ahead. The register's per-item limits remain useful; its counts must not be
quoted as current.

**Carried CR items that QA does not grade.** M-N5 (single-process state), M-N7 (no tenant column),
M-N8 (decision `BEGIN IMMEDIATE`), M-N9 (`HANDOFF` normalises to `failed`) are open and unchanged;
**M-N11 (no TLS, no `Secure` cookie) is the one CR would not ship past a localhost pilot**, and it is
outside every AC row and outside this harness (gates §6).

**Grading limit, stated plainly.** For the 41 `pytest` rows the verdict is the exit code of the test
the matrix names, plus symbol presence; the harness does not re-derive every assertion inside those
tests. Ten `IMPLEMENTED` rows were read line by line (§9). `2128d51..4c68e5b` touches
`uniorchestra/orca/server.py`, `uniorchestra/agent.py`, `tests/test_tc018h_orca.py`, one dev note and
one script - no test file behind a matrix row was edited by it, so the reading still applies.


## 8. TC-018H/I acceptance-criteria map (out-of-band, not matrix rows)

`docs/dev-notes-TC-018I.md:57-63` is the only AC map for `2128d51..4c68e5b` (CR M-N10: the
matrix has no row). Each run re-executed the named node ids and the four-scenario probe itself:

| AC | Statement | Verdict | Evidence (this run) |
|---|---|---|---|
| `AC1` | a foreign stale lease never blocks the caller's own lease maintenance or its pull cycle | **PASS** | 3 named tests + 5 probe checks, all green in this execution - `05-qa/evidence/final-r3/000-devnote-acs.log` |
| `AC2` | the rejection is visible per job and in one decision row per entry | **PASS** | 1 named test + 3 probe checks, all green in this execution - `05-qa/evidence/final-r3/000-devnote-acs.log` |
| `AC3` | /renew by a non-holder remains 409 | **PASS** | 2 named tests + 2 probe checks, all green in this execution - `05-qa/evidence/final-r3/000-devnote-acs.log` |
| `AC4` | no token or job subject appears in lease_foreign_heartbeat inputs | **PASS** | 1 named test + 1 probe check, all green in this execution - `05-qa/evidence/final-r3/000-devnote-acs.log` |
| `AC5` | full suite green (399 + new) | **PASS** | full suite: 403 passed, 1 warning in 32.05s (exit 0) - `05-qa/evidence/final-r3/000-devnote-acs.log` |

Probe exit code in this run: `0` (0 = every scenario held).
These five verdicts are reported separately and are **not** part of the 67 delivered rows:
they grade a commit range the matrix does not cover, at CR r5's request. A FAIL or CONDITION
here would block a release even though no matrix row moved.

## 9. Assertion spot-check (10 IMPLEMENTED rows)

| Row | Test read | What the assertions actually pin |
|---|---|---|
| `AC-P1-05` | `test_fourth_coder_round_goes_to_handoff_never_a_fifth` | state `HANDOFF`, `coder_round == 3`, reason `max_coder_rounds`, 5th `patch_ready` raises `IllegalTransition` |
| `AC-P1-10` | `test_lint_requires_the_stable_patch_digest` | mutating `patch.diff` after the lint report makes `record("lint")` raise `StaleInput` |
| `AC-P1-12` | `test_pr_opens_into_awaiting_ci_never_succeeded` | `pr` -> `INTEGRATING_AWAITING_CI`, green CI still `AWAITING_CI`, only `human_merge` reaches `SUCCEEDED` |
| `AC-P2-08` | `test_two_approve_two_blocks_escalates` | `aggregate == "escalate"`, `requires_human`, 4 conflicting pairs |
| `AC-P2-10` / `AC-P3-07` | `test_security_overrun_escalates_and_does_not_downgrade` | over-cap charge returns `Escalate(security_budget)`, `consumed` unchanged, no model downgrade |
| `AC-P4-11` | `test_succeeded_defaults_to_level_0` | `default_level == 0`, `level == 0`, `size == 3`, `l0` rendered |
| `AC-P4-14` | `test_ci_wait_is_excluded_from_team_minutes` | 40m span with 30m CI wait -> `ci_wait_minutes == 30`, `team_minutes == 10` |
| `AC-P4-01` | `test_every_stratum_reaches_min_per_stratum` | each named stratum >= 5 samples |
| `AC-P5-04` | `test_query_plans_do_not_scan_ledger_tables` | all 15 queries in `QUERY_SQL` produce index-backed plans; a `SCAN ledger_` without `USING INDEX` fails |
| `AC-P6-04` | `test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert` | second run creates 0 alerts, repeats 1, one row with `occurrences == 2` |

## 10. Reproducing this run

```bash
cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa
../../../../work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \
    --run final-r3 --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r3
../../../../work/uniorchestra/.venv/Scripts/python.exe harness/devnote_ac_map.py \
    --repo C:/Users/Admin/work/uniorchestra --out evidence/final-r3
```

The runner records the build sha, runs the full suite, starts the app on a scratch database
(under `$TMPDIR`, never in the clone), executes all 114 checks, writes one log per row and
prints `PASS|FAIL|CONDITION|OPEN <AC id> <command> <evidence path>` for each.

To doubt one line of this report, re-run that row alone through the same code path:

```bash
python harness/run_one.py AC-P4-14 --repo C:/Users/Admin/work/uniorchestra
```

## 11. Run bookkeeping

| Run | Build sha | Suite observed | Delivered PASS | FAIL | CONDITION | OPEN | Verdict |
|---|---|---|---:|---:|---:|---:|---|
| r1 | `4c68e5b` | 403 passed, 1 warning in 36.59s | 67 | 0 | 0 | 47 | CLEAN |
| r2 | `4c68e5b` | 403 passed, 1 warning in 31.96s | 67 | 0 | 0 | 47 | CLEAN |
| r3 | `4c68e5b` | 403 passed, 1 warning in 32.05s | 67 | 0 | 0 | 47 | CLEAN |

Three consecutive clean runs on the same build, each executing every check itself.
The sequence is banked: no fail, flake, skipped gate or unexecuted check in any of the three.

### Harness iterations before this run

No matrix row was changed for this sequence. `rows.py` (114 checks), `runner.py`, `exec_checks.py`
and `run_one.py` are the same files that graded `b6e938e` and `2128d51`, so these verdicts are
directly comparable with the superseded runs. Nothing in TC-018H or TC-018I made a row's check
wrong: those commits touch `uniorchestra/orca/server.py`, `uniorchestra/agent.py`,
`tests/test_tc018h_orca.py` and docs, and a grep for `lease|renew|heartbeat` over `rows.py` returns
no row that asserts the retired `409` behaviour.

Three additions, none of them a row check:

- `harness/probe_b4_1_closed.py` - the B4-1 close-out measurement quoted in §7 and folded into §8.
  Its exit code does not enter the row verdict.
- `harness/devnote_ac_map.py` - grades the five ACs of `docs/dev-notes-TC-018I.md:57-63` (the map
  CR r5 points at, because the matrix has none) from the named tests plus that probe, once per run.
- this renderer - output names, the §7/§8 text for the final build, and the index narrative.

Disclosure on the new probe: its **first** execution (`evidence/b4-1-closed/probe_b4_1_closed.log`)
reported two scenarios failing, and both were mistakes in the probe, not in the product. (1) S2 put
both team-b jobs in the same sweep, so the "own active lease" it meant to test had already gone
stale; the fix was to enqueue that job after the sweep. (2) S3 asserted that the *holder's* `/renew`
on a **stale** lease returns `200`; it returns `409` by design (`renew` only extends an active lease,
revival is the heartbeat path), so the check was wrong, not the code. Both were corrected before the
per-run executions in `evidence/final-r1..r3/`; those three executions all exit 0. No harness row and
no product file was touched.

`r1` is the first execution of the 114-row harness against `4c68e5b` - this sequence had no
throwaway pre-flight run, so all three reports are three separate executions and nothing else.

