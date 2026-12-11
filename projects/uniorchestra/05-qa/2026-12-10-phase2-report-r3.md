# UniOrchestra - QA Phase 2 report r3

`TC-024` · [QA] · 2026-12-10 · target `C:/Users/Admin/work/uniorchestra` @ `8479f17ef316e142701eac40bf59c83fef4adc12`, read-only
Companion: `05-qa/harness/` (the checks), `05-qa/evidence/phase2-r3/` (raw output per row)
Normative sources: `00-brief/TC-020-gitlab-write.md`, `TC-021-hello-world-job.md`, `TC-021F-live-defects.md`, `TC-022-report-export.md`, `TC-023F-cr6-blockers.md`, `TC-023G-b7-1-m6-6.md`, `00-brief/decisions-2026-12-10.md` (D13/D16), `04-cr/2026-12-10-code-review-r8.md`, `01-spec/acceptance-matrix.md`

## 1. Verdict

**CLEAN** - 67 PASS / 0 FAIL / 0 CONDITION among the 67 delivered matrix rows; **6/6 PASS** on the TC-024 Phase 2 surface rows; 47 OPEN (out of delivered scope).

- Build tested: `8479f17ef316e142701eac40bf59c83fef4adc12` (`2026-12-10T19:09:40+08:00 docs: TC-023G dev notes with two-account, URL rejection and POSIX CI evidence`)
- Branch `main`, `origin/main` = `8479f17ef316e142701eac40bf59c83fef4adc12`, tracked tree dirty: False (`False` means `git status --porcelain` was empty)
- Full suite observed: **460 passed, 1 skipped, 1 warning in 42.90s** (exit 0) on `tests/` at this sha
- The one local skip is `tests/test_report_and_export.py::test_out_symlink_to_db_is_refused` (POSIX-only, cannot execute on Windows). It is not a matrix row and no graded row depends on it; CI run `48532547585` on this exact sha executed it under the step `POSIX symlink refusal test executes (must not skip)` -> `1 passed` (D16 R2 path, log read with `gh run view --log`).
- Harness rows: **114** = 67 delivered (45 IMPLEMENTED + 22 PARTIAL) + 47 OPEN (47 NOT_IMPLEMENTED)
- Matrix totals re-derived from the matrix file: IMPLEMENTED 45, PARTIAL 22, NOT_IMPLEMENTED 47
- TC-024 surface rows: 6 = TC020-W1 PASS, TC021-W1 PASS, TC021-W2 PASS, TC022-W1 PASS, TC022-W2 PASS, TC023F-W1 PASS
- Run fingerprint: `evidence/phase2-r3/results.json` sha256 `0efe77a155e1edd6` (differs in every run; each report is rendered from its own evidence)

### The sha this run tested, and the delta from the CR-approved sha

CR round 8 approved `72d997a227c0e3dc87b488941706c1c32b09ec09`. This run tested `8479f17ef316e142701eac40bf59c83fef4adc12`, one commit later; the delta re-measured at render time is:

```
docs/dev-notes-TC-023G.md | 127 ++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 127 insertions(+)
A	docs/dev-notes-TC-023G.md
```

The delta is **documentation only** (`docs/dev-notes-TC-023G.md`): no product file, no test, no CI workflow changed, so the code tree graded here is the code tree CR approved; the only difference is one doc file. The sha tested is named above and the code sha is named as the CR approval - the difference is stated, not hidden.

Sign-off scope is Leader ruling D13: the 67 `IMPLEMENTED`/`PARTIAL` rows are graded; the 47 `NOT_IMPLEMENTED` rows are `OPEN` scope - listed, never `PASS`, never `FAIL`. The six TC-024 rows are out-of-band rows for cards the matrix does not cover (CR M-N10 open); they are counted separately and are not folded into the 67.

## 2. How each row was graded

Each matrix row has exactly one executable check (`harness/rows.py`), and each run re-executes every one of them itself - no run reads another run's output, JSON or logs.

| Check kind | Rows | What it executes |
|---|---:|---|
| `pytest` | 41 | The test node ids the matrix names, as `python -m pytest -q tests/<file>::<test>`; exit code is the verdict. Where the matrix also names an implementation symbol, the harness greps for it. |
| `gap` (PARTIAL) | 8 | Named tests plus the matrix's stated gap: `present` patterns must exist, `absent` patterns must not. An absent pattern that is found is a **matrix defect**, not a build failure. |
| `http` | 12 | Real ASGI app, uvicorn on a scratch DB and a free loopback port, real form login, then `GET` of the delivered route; status must be 200 and the body must carry the asserted text. |
| `exec` | 6 | A scripted probe (`harness/exec_checks.py`) that measures counts, vocabularies or refusals and exits non-zero when the matrix statement does not hold. |
| `open` | 47 | No check. `NOT_IMPLEMENTED` rows are out of delivered scope under D13 and are graded `OPEN`. |
| `probe` (TC-024) | 6 | A scripted probe (`harness/phase2_checks.py`) against the real product modules and a recording `MockTransport`; it must exit 0 **and** print a `CONFIRMED:` line, otherwise the row is a FAIL. |

The harness ran under the product clone's own venv (`C:/Users/Admin/work/uniorchestra/.venv`), with the working directory set to that clone. The clone was read-only for QA: `git status --porcelain` was empty before and after this run, and no branch, commit or push was made.

**A `PASS` on a `PARTIAL` row means the matrix's `PARTIAL` claim is accurate** - the behaviour it says exists was demonstrated and the gap it says is missing is still missing. It is not a claim that the AC is fully satisfied.

### Matrix defects recorded in this run

None. Every `present` pattern the matrix claims was found and every `absent` pattern it claims is missing was still missing at this sha.

### Did any existing row's check become wrong because the code changed?

No matrix row was relaxed, renamed or re-graded in TC-024. The new Phase 2 code (write adapter, hello-world job, report/export) has no matrix row at all - that is CR M-N10, still open - so it is graded in §4 by six new checks rather than by editing an old row. One check needed its *expectation* corrected while it was being written: the JSONL export carries `inputs` as the stored JSON **text in one column** (the TC-022 card's wording), so fidelity is byte equality of that text, not a nested object. The probe now asserts text equality plus a re-parse; this is recorded because it changes what `faithful` means, not because a verdict was loosened.

## 3. Per-AC table (matrix rows)

| AC id | Matrix | Verdict | Evidence (command) | Evidence (path) |
|---|---|---|---|---|
| `AC-P1-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_mutated_patch_makes_test_report_sta...` | `05-qa/evidence/phase2-r3/AC-P1-01.log` |
| `AC-P1-02` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-02.log` |
| `AC-P1-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-03.log` |
| `AC-P1-04` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-04.log` |
| `AC-P1-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_fourth_coder_round_goes_to_handoff_...` | `05-qa/evidence/phase2-r3/AC-P1-05.log` |
| `AC-P1-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_reviewer_and_coder_models_must_differ` | `05-qa/evidence/phase2-r3/AC-P1-06.log` |
| `AC-P1-07` | PARTIAL | **PASS** | `scripted probe + pattern scan` | `05-qa/evidence/phase2-r3/AC-P1-07.log` |
| `AC-P1-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-08.log` |
| `AC-P1-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_public_api_without_docs_blocks_back...` | `05-qa/evidence/phase2-r3/AC-P1-09.log` |
| `AC-P1-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_lint_only_runs_from_final_reviewing...` | `05-qa/evidence/phase2-r3/AC-P1-10.log` |
| `AC-P1-11` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_commit_bound_to_a_different_patch_i...` | `05-qa/evidence/phase2-r3/AC-P1-11.log` |
| `AC-P1-12` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_pr_opens_into_awaiting_ci_never_suc...` | `05-qa/evidence/phase2-r3/AC-P1-12.log` |
| `AC-P1-13` | PARTIAL | **PASS** | `scripted probe + pattern scan` | `05-qa/evidence/phase2-r3/AC-P1-13.log` |
| `AC-P1-14` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_awaiting_ci_does_not_hold_a_worker_...` | `05-qa/evidence/phase2-r3/AC-P1-14.log` |
| `AC-P1-15` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_two_consecutive_failures_poison_the...` | `05-qa/evidence/phase2-r3/AC-P1-15.log` |
| `AC-P1-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-16.log` |
| `AC-P1-17` | PARTIAL | **PASS** | `python -m pytest -q tests/test_views.py::test_loop_count_from_repeated_editing_rows tests/tes...` | `05-qa/evidence/phase2-r3/AC-P1-17.log` |
| `AC-P1-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P1-18.log` |
| `AC-P2-01` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/phase2-r3/AC-P2-01.log` |
| `AC-P2-02` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_patch_engine.py::test_ci_red_rolls_back_to_editing` | `05-qa/evidence/phase2-r3/AC-P2-02.log` |
| `AC-P2-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-03.log` |
| `AC-P2-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_intake.py::test_hash_mismatch_is_stale_input tests...` | `05-qa/evidence/phase2-r3/AC-P2-04.log` |
| `AC-P2-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_context.py::test_correctness_never_sees_lint_repor...` | `05-qa/evidence/phase2-r3/AC-P2-05.log` |
| `AC-P2-06` | PARTIAL | **PASS** | `python harness/exec_checks.py p2_06_independence_degraded` | `05-qa/evidence/phase2-r3/AC-P2-06.log` |
| `AC-P2-07` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-07.log` |
| `AC-P2-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates` | `05-qa/evidence/phase2-r3/AC-P2-08.log` |
| `AC-P2-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_protocol.py::test_third_review_request_escalates` | `05-qa/evidence/phase2-r3/AC-P2-09.log` |
| `AC-P2-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_security_overrun_escalates_and_doe...` | `05-qa/evidence/phase2-r3/AC-P2-10.log` |
| `AC-P2-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-11.log` |
| `AC-P2-12` | PARTIAL | **PASS** | `python -m pytest -q tests/test_orca_wiring.py::test_patch_executor_stops_at_green_ci_without_...` | `05-qa/evidence/phase2-r3/AC-P2-12.log` |
| `AC-P2-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-13.log` |
| `AC-P2-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-14.log` |
| `AC-P2-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-15.log` |
| `AC-P2-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P2-16.log` |
| `AC-P2-17` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_non_arbiter_cannot_reallocate` | `05-qa/evidence/phase2-r3/AC-P2-17.log` |
| `AC-P2-18` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_protocol.py::test_feedback_caps_reasons_and_charac...` | `05-qa/evidence/phase2-r3/AC-P2-18.log` |
| `AC-P3-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_context.py::test_whitelists_are_exactly_the_contra...` | `05-qa/evidence/phase2-r3/AC-P3-01.log` |
| `AC-P3-02` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-02.log` |
| `AC-P3-03` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-03.log` |
| `AC-P3-04` | PARTIAL | **PASS** | `python harness/exec_checks.py p3_04_prompt_version_aggregation` | `05-qa/evidence/phase2-r3/AC-P3-04.log` |
| `AC-P3-05` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-05.log` |
| `AC-P3-06` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-06.log` |
| `AC-P3-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_budget.py::test_security_overrun_escalates_and_doe...` | `05-qa/evidence/phase2-r3/AC-P3-07.log` |
| `AC-P3-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-08.log` |
| `AC-P3-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_two_approve_two_blocks_escalates ...` | `05-qa/evidence/phase2-r3/AC-P3-09.log` |
| `AC-P3-10` | PARTIAL | **PASS** | `python harness/exec_checks.py p3_10_arbiter_inputs` | `05-qa/evidence/phase2-r3/AC-P3-10.log` |
| `AC-P3-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-11.log` |
| `AC-P3-12` | PARTIAL | **PASS** | `python -m pytest -q tests/test_team_review_arbiter.py::test_conflict_matrix_contents` | `05-qa/evidence/phase2-r3/AC-P3-12.log` |
| `AC-P3-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-13.log` |
| `AC-P3-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-14.log` |
| `AC-P3-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-15.log` |
| `AC-P3-16` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_write_plan_persists_the_sampled_rows ...` | `05-qa/evidence/phase2-r3/AC-P3-16.log` |
| `AC-P3-17` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | `05-qa/evidence/phase2-r3/AC-P3-17.log` |
| `AC-P3-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P3-18.log` |
| `AC-P4-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_every_stratum_reaches_min_per_stratum` | `05-qa/evidence/phase2-r3/AC-P4-01.log` |
| `AC-P4-02` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_store.py::test_store_exposes_no_update_or_delete_path t...` | `05-qa/evidence/phase2-r3/AC-P4-02.log` |
| `AC-P4-03` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibra...` | `05-qa/evidence/phase2-r3/AC-P4-03.log` |
| `AC-P4-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_metrics.py::test_recompute_matches_stored_formula_version` | `05-qa/evidence/phase2-r3/AC-P4-04.log` |
| `AC-P4-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_metrics.py::test_hand_computed_agreement_and_weighted_f...` | `05-qa/evidence/phase2-r3/AC-P4-05.log` |
| `AC-P4-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_action_without_evidence_is_refused` | `05-qa/evidence/phase2-r3/AC-P4-06.log` |
| `AC-P4-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_unconfirmed_action_executes_at_day_seven` | `05-qa/evidence/phase2-r3/AC-P4-07.log` |
| `AC-P4-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_actions.py::test_thirty_days_without_improvement_rolls_...` | `05-qa/evidence/phase2-r3/AC-P4-08.log` |
| `AC-P4-09` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_incidents_are_sampled_100_percent_and...` | `05-qa/evidence/phase2-r3/AC-P4-09.log` |
| `AC-P4-10` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_sampling.py::test_expired_sample_is_redrawn_as_a_new_ro...` | `05-qa/evidence/phase2-r3/AC-P4-10.log` |
| `AC-P4-11` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219 /jobs/acme%2Fpayments%23mr%216` | `05-qa/evidence/phase2-r3/AC-P4-11.log` |
| `AC-P4-12` | IMPLEMENTED | **PASS** | `GET /jobs` | `05-qa/evidence/phase2-r3/AC-P4-12.log` |
| `AC-P4-13` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%216?level=2` | `05-qa/evidence/phase2-r3/AC-P4-13.log` |
| `AC-P4-14` | IMPLEMENTED | **PASS** | `GET /jobs/acme%2Fpayments%23mr%218` | `05-qa/evidence/phase2-r3/AC-P4-14.log` |
| `AC-P4-15` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2121?level=0` | `05-qa/evidence/phase2-r3/AC-P4-15.log` |
| `AC-P4-16` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219?level=1` | `05-qa/evidence/phase2-r3/AC-P4-16.log` |
| `AC-P4-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P4-17.log` |
| `AC-P4-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P4-18.log` |
| `AC-P4-19` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%219?level=2 /jobs/acme%2Fpayments%23mr%219?level=3` | `05-qa/evidence/phase2-r3/AC-P4-19.log` |
| `AC-P4-20` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/phase2-r3/AC-P4-20.log` |
| `AC-P5-01` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_forward_query_returns_the_full_calibra...` | `05-qa/evidence/phase2-r3/AC-P5-01.log` |
| `AC-P5-02` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_reverse_query_returns_samples_and_deci...` | `05-qa/evidence/phase2-r3/AC-P5-02.log` |
| `AC-P5-03` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_chain_query_returns_decisions_and_cali...` | `05-qa/evidence/phase2-r3/AC-P5-03.log` |
| `AC-P5-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_query_plans_do_not_scan_ledger_tables` | `05-qa/evidence/phase2-r3/AC-P5-04.log` |
| `AC-P5-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_store.py::test_sample_requires_a_verdict_id tests/test_...` | `05-qa/evidence/phase2-r3/AC-P5-05.log` |
| `AC-P5-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_o...` | `05-qa/evidence/phase2-r3/AC-P5-06.log` |
| `AC-P5-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_ledger_queries.py::test_missing_tenant_is_refused tests/test_l...` | `05-qa/evidence/phase2-r3/AC-P5-07.log` |
| `AC-P5-08` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-08.log` |
| `AC-P5-09` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-09.log` |
| `AC-P5-10` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-10.log` |
| `AC-P5-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-11.log` |
| `AC-P5-12` | PARTIAL | **PASS** | `GET /jobs` | `05-qa/evidence/phase2-r3/AC-P5-12.log` |
| `AC-P5-13` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120` | `05-qa/evidence/phase2-r3/AC-P5-13.log` |
| `AC-P5-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-14.log` |
| `AC-P5-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-15.log` |
| `AC-P5-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-16.log` |
| `AC-P5-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-17.log` |
| `AC-P5-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-18.log` |
| `AC-P5-19` | PARTIAL | **PASS** | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | `05-qa/evidence/phase2-r3/AC-P5-19.log` |
| `AC-P5-20` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P5-20.log` |
| `AC-P6-01` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_01_invariant_registry` | `05-qa/evidence/phase2-r3/AC-P6-01.log` |
| `AC-P6-02` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_02_class_vocabulary` | `05-qa/evidence/phase2-r3/AC-P6-02.log` |
| `AC-P6-03` | PARTIAL | **PASS** | `python harness/exec_checks.py p6_03_severity_vocabulary` | `05-qa/evidence/phase2-r3/AC-P6-03.log` |
| `AC-P6-04` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_repeat_run_updates_occurrences_instead_o...` | `05-qa/evidence/phase2-r3/AC-P6-04.log` |
| `AC-P6-05` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_missing_reference_and_hash_mismatch_refu...` | `05-qa/evidence/phase2-r3/AC-P6-05.log` |
| `AC-P6-06` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_legal_state_machine_path_and_assignment ...` | `05-qa/evidence/phase2-r3/AC-P6-06.log` |
| `AC-P6-07` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_report.py::test_sla_breach_is_flagged_on_later_run` | `05-qa/evidence/phase2-r3/AC-P6-07.log` |
| `AC-P6-08` | IMPLEMENTED | **PASS** | `python -m pytest -q tests/test_recon_alerts.py::test_false_positive_requires_two_confirmation...` | `05-qa/evidence/phase2-r3/AC-P6-08.log` |
| `AC-P6-09` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-09.log` |
| `AC-P6-10` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-10.log` |
| `AC-P6-11` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-11.log` |
| `AC-P6-12` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-12.log` |
| `AC-P6-13` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-13.log` |
| `AC-P6-14` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-14.log` |
| `AC-P6-15` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-15.log` |
| `AC-P6-16` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-16.log` |
| `AC-P6-17` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-17.log` |
| `AC-P6-18` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-18.log` |
| `AC-P6-19` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-19.log` |
| `AC-P6-20` | NOT_IMPLEMENTED | **OPEN** | `n/a - out of delivered scope (D13)` | `05-qa/evidence/phase2-r3/AC-P6-20.log` |

## 4. TC-024 Phase 2 surface rows

These six rows cover the behaviour of TC-020 / TC-021 / TC-022 / TC-023F, which the matrix does not enumerate. Each row was executed by this run; the full probe output and the command line are in the evidence file.

| Row | Card | Criterion | Verdict | Evidence |
|---|---|---|---|---|
| `TC020-W1` | TC-020 | write refusal without opt-in makes zero HTTP calls | **PASS** | `05-qa/evidence/phase2-r3/TC020-W1.log` |
| `TC021-W1` | TC-021 | branch / file / MR idempotence on re-run | **PASS** | `05-qa/evidence/phase2-r3/TC021-W1.log` |
| `TC021-W2` | TC-021 | one marker line per job id in the produced diff | **PASS** | `05-qa/evidence/phase2-r3/TC021-W2.log` |
| `TC022-W1` | TC-022 | monthly report on an empty window writes no file | **PASS** | `05-qa/evidence/phase2-r3/TC022-W1.log` |
| `TC022-W2` | TC-022 | export decisions is faithful: count, seq order, hashes | **PASS** | `05-qa/evidence/phase2-r3/TC022-W2.log` |
| `TC023F-W1` | TC-023F | CSV neutralises a formula-leading value | **PASS** | `05-qa/evidence/phase2-r3/TC023F-W1.log` |

**`TC020-W1`** - The hello-world executor on an un-opted project returns failed with reason=not_opted_in, the mock transport counter shows 0 requests, and no decision row is written; the same job succeeds once opted in.

**`TC021-W1`** - A second run of the same job id reports branch_reused, file_unchanged (reason=marker_present) and mr_reused, and issues no file write and no second MR create.

**`TC021-W2`** - Two runs of one job id leave exactly one marker line; a second job id adds exactly its own line; the diff against the base is the single marker line.

**`TC022-W1`** - `report monthly` on a window with no samples exits 0, prints 'no samples in window' and creates no file; a window with samples writes JSON and the five-line summary.

**`TC022-W2`** - JSONL export row count equals the decisions table, seq is ascending and equal to the table order, prev_hash/hash/inputs are byte-identical, and verify_chain still passes afterwards.

**`TC023F-W1`** - No CSV cell begins with = + - @; formula-leading flat cells are single-quote prefixed; the inputs column stays a JSON object with the value intact; the JSONL path is untouched.

## 5. Totals

| Scope | PASS | FAIL | CONDITION | OPEN | Total |
|---|---:|---:|---:|---:|---:|
| Delivered matrix rows | 67 | 0 | 0 | 0 | 67 |
| TC-024 Phase 2 surface rows | 6 | 0 | 0 | 0 | 6 |
| Open scope (D13) | 0 | 0 | 0 | 47 | 47 |
| **All rows** | **73** | **0** | **0** | **47** | **120** |

Raw status counts over the 114 matrix rows: OPEN=47, PASS=67.

## 6. Open scope - 47 rows, `NOT_IMPLEMENTED` upstream

`AC-P1-02`, `AC-P1-03`, `AC-P1-04`, `AC-P1-08`, `AC-P1-16`, `AC-P1-18`, `AC-P2-03`, `AC-P2-07`, `AC-P2-11`, `AC-P2-13`, `AC-P2-14`, `AC-P2-15`, `AC-P2-16`, `AC-P3-02`, `AC-P3-03`, `AC-P3-05`, `AC-P3-06`, `AC-P3-08`, `AC-P3-11`, `AC-P3-13`, `AC-P3-14`, `AC-P3-15`, `AC-P3-18`, `AC-P4-17`, `AC-P4-18`, `AC-P5-08`, `AC-P5-09`, `AC-P5-10`, `AC-P5-11`, `AC-P5-14`, `AC-P5-15`, `AC-P5-16`, `AC-P5-17`, `AC-P5-18`, `AC-P5-20`, `AC-P6-09`, `AC-P6-10`, `AC-P6-11`, `AC-P6-12`, `AC-P6-13`, `AC-P6-14`, `AC-P6-15`, `AC-P6-16`, `AC-P6-17`, `AC-P6-18`, `AC-P6-19`, `AC-P6-20`

These are listed, not graded. `AC-P2-06` is the one documentary exception: the matrix says `PARTIAL` while owner decision OD-3 says it stays OPEN; it is graded `PARTIAL` and carried as DD-1 (§8).

## 7. Gates not run

| Surface | Why this host cannot exercise it | Consequence for this sign-off |
|---|---|---|
| Real GitLab write path | No write-scoped token on `workforce-win11`; QA is read-only | Every write in §4 went through a recording `MockTransport`. The guards, idempotence and diff content are proven; a real GitLab's own duplicate semantics are not. |
| Real GitLab webhook delivery | No public URL on this node | Ingest correctness rests on the pytest rows; no live delivery claim. |
| TLS / reverse proxy | The app serves HTTP only | No TLS claim; CR M-N11 stands. |
| Postgres concurrency | SQLite single-process build | No cross-process concurrency claim. |
| Browser JS / geometry | Assertions are on server-rendered HTML over a real socket | No client-side interaction claim in any PASS. |
| Real model calls | No provider configured (D9) | Anything needing a live prompt stays OPEN. |
| Wall-clock calendar behaviour | Unit tests inject clocks | A real elapsed week/month was not observed. |
| Load / 90-day performance | No 1,000-event corpus | `AC-P6-20` remains OPEN. |

## 8. Findings that are not row verdicts

### Carried documentary defects

| Id | Item | State |
|---|---|---|
| DD-1 | `AC-P2-06`: matrix `PARTIAL` vs owner OD-3 "stays OPEN" | **OPEN** - needs a Leader ruling; graded `PARTIAL` meanwhile |
| DD-2 | `AC-P6-01`: evidence cites `I14/L7/L8`, absent from the registry | **OPEN** - matrix text is wrong; measurement recorded in every run |
| DD-3 | `gap-register.md` header `15311da / 125 passed` | **OPEN** - stale against this sha |

### Carried CR items at this sha

- **N8-1** `_send` prefix test is string-based: `/api/v4/../..` and `/api/v4x/...` pass it. Both stay on the configured host with the token, and no caller builds such a path. Not a gate; recorded as CR recorded it.
- **N8-2** the CI step named 'POSIX symlink refusal test executes (must not skip)' would also pass on a skip, because pytest exits 0 on skip. The run CR cited shows `1 passed`; QA did not re-run the workflow and does not gate on it.
- **N8-3** host key compared as an exact string (case/scheme sensitive). Fail-closed 404 on a relink with different casing; cosmetic here.
- **N7-2** `ensure_branch`'s `ref` still skips `_branch()` and defaults to `"main"`. Open, not in any card.
- **M-N5 / M-N7 / M-N8 / M-N9 / M-N11** open, untouched by this range (orca state load, `db.py`, orca heartbeat transaction, queue, no TLS).

### New observations from TC-024 (not gates)

- **`export decisions --format jsonl` double-encodes `inputs`**: the column is the stored JSON text, so a consumer receives `{"inputs": "{\"k\":\"v\"}"}` (a string, not an object). That matches the TC-022 card's "inputs JSON as a single column" and the product's own test; the CSV path is single-level (`json.loads(cell)` returns the object). Recorded as a consumer-facing asymmetry, not a FAIL - no card requires nested JSONL.
- **CSV formula neutralisation is cell-level**: a formula-leading value *inside* the `inputs` JSON is not prefixed with a quote, because the cell begins `{` and cannot open as a formula. The probe asserts no exported cell begins with `= + - @` and that the flat formula-leading cells (`correlation_id`, `stage`, `reason_code`) are prefixed. If `inputs` were ever emitted as a bare value this row would fail; today it is safe by construction.
- **The six TC-024 rows are out-of-band.** The matrix still has no row for the write adapter, the job, the report/export or the B7-1 host scoping (CR M-N10, open). They are not part of the 67 delivered rows and do not change that count.
- **No pull request exists for this delivery.** `gh pr list --repo andrewunijaya-ship-it/uniorchestra --state all` returns nothing at report time. The code is on `main` of the fork; fork-and-PR is [Git]'s and [Leader]'s to close, and QA does not sign it as delivered.

## 9. Assertion spot-check

Ten rows re-read from this run's evidence, to show the verdict is not a rubber stamp:

| Row | Command in the evidence file | Measured |
|---|---|---|
| `AC-P1-07` | `scripted probe + pattern scan` | PASS - `05-qa/evidence/phase2-r3/AC-P1-07.log` |
| `AC-P1-13` | `scripted probe + pattern scan` | PASS - `05-qa/evidence/phase2-r3/AC-P1-13.log` |
| `AC-P1-15` | `python -m pytest -q tests/test_team_patch_engine.py::test_two_consecut` | PASS - `05-qa/evidence/phase2-r3/AC-P1-15.log` |
| `AC-P1-17` | `python -m pytest -q tests/test_views.py::test_loop_count_from_repeated` | PASS - `05-qa/evidence/phase2-r3/AC-P1-17.log` |
| `AC-P2-01` | `GET /jobs/acme%2Fpayments%23mr%2120?level=3` | PASS - `05-qa/evidence/phase2-r3/AC-P2-01.log` |
| `AC-P2-02` | `python -m pytest -q tests/test_team_patch_engine.py::test_ci_red_rolls` | PASS - `05-qa/evidence/phase2-r3/AC-P2-02.log` |
| `AC-P1-01` | `python -m pytest -q tests/test_team_patch_engine.py::test_mutated_patc` | PASS - `05-qa/evidence/phase2-r3/AC-P1-01.log` |
| `AC-P1-05` | `python -m pytest -q tests/test_team_patch_engine.py::test_fourth_coder` | PASS - `05-qa/evidence/phase2-r3/AC-P1-05.log` |
| `TC020-W1` | `python harness/phase2_checks.py tc020_refusal_zero_calls` | PASS - `05-qa/evidence/phase2-r3/TC020-W1.log` |
| `TC021-W1` | `python harness/phase2_checks.py tc021_rerun_idempotent` | PASS - `05-qa/evidence/phase2-r3/TC021-W1.log` |

## 10. Reproducing this run

```bash
cd C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe harness/runner.py \
    --run phase2-r3 --repo C:/Users/Admin/work/uniorchestra --out evidence/phase2-r3
```

One Phase 2 row alone, or one matrix row alone:

```bash
cd C:/Users/Admin/work/uniorchestra
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa/harness/phase2_checks.py tc021_rerun_idempotent
C:/Users/Admin/work/uniorchestra/.venv/Scripts/python.exe C:/Users/Admin/battlestar-devteam/projects/uniorchestra/05-qa/harness/run_one.py AC-P4-14 --repo C:/Users/Admin/work/uniorchestra
```

## 11. Run bookkeeping

- Started and finished in one invocation; the full suite ran first, then 114 matrix rows, then 6 Phase 2 rows - all against `8479f17`.
- Verdict basis: delivered FAIL=0, delivered CONDITION=0, Phase 2 FAIL=0, Phase 2 CONDITION=0.
- Raw output: `05-qa/evidence/phase2-r3/` - `000-build-and-suite.log`, one `.log` per row, `results.json`.

