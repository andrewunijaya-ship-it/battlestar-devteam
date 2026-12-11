"""TC-019 QA harness - one executable check per acceptance-matrix row.

114 rows: 67 delivered (45 IMPLEMENTED + 22 PARTIAL) graded, 47 NOT_IMPLEMENTED
graded OPEN per Leader ruling D13.  Nothing here edits the product clone.

Row kinds
---------
pytest  run the matrix's named test node ids; exit code is the verdict.
gap     PARTIAL row: run the named tests (if any) AND verify the matrix's
        stated gap still holds (present patterns must exist, absent patterns
        must not).  An absent pattern that IS found is a matrix defect, reported
        not failed - the build does more than the matrix claims.
http    drive the real ASGI app over a socket (uvicorn, scratch db, real login)
        and assert status + rendered body.
exec    run one scripted probe in exec_checks.py (counts, vocabularies,
        refusals) - no manual "looks right".
open    NOT_IMPLEMENTED row: out of delivered scope, graded OPEN.
"""

from __future__ import annotations


def t(ac_id, status, *tests, symbols=None):
    return {"id": ac_id, "status": status, "kind": "pytest",
            "tests": list(tests), "symbols": symbols or []}


def g(ac_id, status, tests=(), present=(), absent=()):
    return {"id": ac_id, "status": status, "kind": "gap",
            "tests": list(tests), "present": list(present), "absent": list(absent)}


def h(ac_id, status, routes, present=(), absent=(), tests=()):
    return {"id": ac_id, "status": status, "kind": "http",
            "routes": routes, "present": list(present), "absent": list(absent),
            "tests": list(tests)}


def e(ac_id, status, check):
    return {"id": ac_id, "status": status, "kind": "exec", "check": check}


def o(ac_id):
    return {"id": ac_id, "status": "NOT_IMPLEMENTED", "kind": "open"}


def route(path, contains=(), not_contains=()):
    return {"path": path, "contains": list(contains), "not_contains": list(not_contains)}


TP = "tests/test_team_patch_engine.py::"
TR = "tests/test_team_review_"
LV = "tests/test_views.py::"
LQ = "tests/test_ledger_queries.py::"
LS = "tests/test_ledger_store.py::"
LA = "tests/test_ledger_actions.py::"
LM = "tests/test_ledger_metrics.py::"
LSA = "tests/test_ledger_sampling.py::"
RA = "tests/test_recon_alerts.py::"

# Seeded correlations the HTTP checks use (see seed.py).
MR9 = "acme/payments#mr!9"     # 3 coder rounds, SUCCEEDED, default L0
MR6 = "acme/payments#mr!6"     # FAILED, default L1, reason + retry
MR8 = "acme/payments#mr!8"     # 30m CI wait excluded, 10m team time
MR20 = "acme/payments#mr!20"   # budget_realloc row + ORCA control row
MR21 = "acme/payments#mr!21"   # budget_used / budget_cap badge

ROWS = [
    # ---------------- Part I - team_patch (18) ----------------
    t("AC-P1-01", "IMPLEMENTED", TP + "test_mutated_patch_makes_test_report_stale_and_rolls_back"),
    o("AC-P1-02"), o("AC-P1-03"), o("AC-P1-04"),
    t("AC-P1-05", "IMPLEMENTED", TP + "test_fourth_coder_round_goes_to_handoff_never_a_fifth"),
    t("AC-P1-06", "IMPLEMENTED", TP + "test_reviewer_and_coder_models_must_differ"),
    g("AC-P1-07", "PARTIAL",
      present=[("uniorchestra/team_patch/engine.py", r"def _on_tests"),
               ("uniorchestra/team_patch/engine.py", r"def _on_ci")],
      absent=[("uniorchestra/team_patch/*.py", r"action_key"),
              ("uniorchestra/**/*.py", r"ci\.trigger")]),
    o("AC-P1-08"),
    t("AC-P1-09", "IMPLEMENTED", TP + "test_public_api_without_docs_blocks_back_to_editing"),
    t("AC-P1-10", "IMPLEMENTED", TP + "test_lint_only_runs_from_final_reviewing",
      TP + "test_lint_requires_the_stable_patch_digest"),
    t("AC-P1-11", "IMPLEMENTED", TP + "test_commit_bound_to_a_different_patch_is_refused"),
    t("AC-P1-12", "IMPLEMENTED", TP + "test_pr_opens_into_awaiting_ci_never_succeeded"),
    g("AC-P1-13", "PARTIAL",
      present=[("uniorchestra/team_patch/engine.py", r"approval_id"),
               ("uniorchestra/team_patch/engine.py", r"blocked_on_approval")],
      absent=[("uniorchestra/**/*.py", r"class\s+Approval\b"),
              ("uniorchestra/**/*.py", r"approved_body_hash")]),
    t("AC-P1-14", "IMPLEMENTED", TP + "test_awaiting_ci_does_not_hold_a_worker_slot",
      "tests/test_orca_queue.py::test_awaiting_ci_does_not_consume_a_worker_slot"),
    g("AC-P1-15", "PARTIAL",
      tests=[TP + "test_two_consecutive_failures_poison_the_job"],
      absent=[("uniorchestra/**/*.py", r"dead_letter|deadletter|class\s+\w*DLQ")]),
    o("AC-P1-16"),
    g("AC-P1-17", "PARTIAL",
      tests=[LV + "test_loop_count_from_repeated_editing_rows",
             "tests/test_why.py::test_full_chain_in_order"],
      absent=[("tests/*.py", r"firewall")]),
    o("AC-P1-18"),

    # ---------------- Part II - sequence + team_review (18) ----------------
    h("AC-P2-01", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%2120?level=3",
                    contains=["re:· state\\b", "re:· control\\b", "PLANNING", "CODING.EDITING"])],
      absent=[("uniorchestra/views/*.py", r"team_review"),
              ("uniorchestra/templates/*.html", r"team_review")]),
    g("AC-P2-02", "PARTIAL",
      tests=[TP + "test_ci_red_rolls_back_to_editing"],
      absent=[("uniorchestra/**/*.py", r"ci\.finished")]),
    o("AC-P2-03"),
    t("AC-P2-04", "IMPLEMENTED", TR + "intake.py::test_hash_mismatch_is_stale_input",
      TR + "intake.py::test_hash_mismatch_on_any_upstream_artifact_is_stale"),
    t("AC-P2-05", "IMPLEMENTED", TR + "context.py::test_correctness_never_sees_lint_report_but_sees_test_report"),
    e("AC-P2-06", "PARTIAL", "p2_06_independence_degraded"),
    o("AC-P2-07"),
    t("AC-P2-08", "IMPLEMENTED", TR + "arbiter.py::test_two_approve_two_blocks_escalates"),
    t("AC-P2-09", "IMPLEMENTED", TR + "protocol.py::test_third_review_request_escalates"),
    t("AC-P2-10", "IMPLEMENTED", TR + "budget.py::test_security_overrun_escalates_and_does_not_downgrade"),
    o("AC-P2-11"),
    g("AC-P2-12", "PARTIAL",
      tests=["tests/test_orca_wiring.py::test_patch_executor_stops_at_green_ci_without_a_human_merge"],
      absent=[("uniorchestra/orca/*.py", r"APPROVED")]),
    o("AC-P2-13"), o("AC-P2-14"), o("AC-P2-15"), o("AC-P2-16"),
    g("AC-P2-17", "PARTIAL",
      tests=[TR + "budget.py::test_non_arbiter_cannot_reallocate"]),
    t("AC-P2-18", "IMPLEMENTED", TR + "protocol.py::test_feedback_caps_reasons_and_characters"),

    # ---------------- Part III - prompts + 2.G (18) ----------------
    t("AC-P3-01", "IMPLEMENTED", TR + "context.py::test_whitelists_are_exactly_the_contract",
      TR + "context.py::test_only_whitelisted_values_survive"),
    o("AC-P3-02"), o("AC-P3-03"),
    e("AC-P3-04", "PARTIAL", "p3_04_prompt_version_aggregation"),
    o("AC-P3-05"), o("AC-P3-06"),
    t("AC-P3-07", "IMPLEMENTED", TR + "budget.py::test_security_overrun_escalates_and_does_not_downgrade"),
    o("AC-P3-08"),
    t("AC-P3-09", "IMPLEMENTED", TR + "arbiter.py::test_two_approve_two_blocks_escalates",
      TR + "arbiter.py::test_three_approve_one_medium_request_changes_approves"),
    e("AC-P3-10", "PARTIAL", "p3_10_arbiter_inputs"),
    o("AC-P3-11"),
    g("AC-P3-12", "PARTIAL",
      tests=[TR + "arbiter.py::test_conflict_matrix_contents"],
      present=[("uniorchestra/team_review/arbiter.py", r"class ConflictMatrix")],
      absent=[("uniorchestra/templates/*.html", r"conflict")]),
    o("AC-P3-13"), o("AC-P3-14"), o("AC-P3-15"),
    t("AC-P3-16", "IMPLEMENTED", LSA + "test_write_plan_persists_the_sampled_rows",
      LM + "test_monthly_report_has_strata_false_negatives_and_trend"),
    t("AC-P3-17", "IMPLEMENTED", LA + "test_unconfirmed_action_executes_at_day_seven",
      symbols=[("uniorchestra/ledger/metrics.py", r"def _recommended_actions"),
               ("uniorchestra/ledger/actions.py", r"def apply_due_actions")]),
    o("AC-P3-18"),

    # ---------------- Part IV - ledger + 2.G folding (20) ----------------
    t("AC-P4-01", "IMPLEMENTED", LSA + "test_every_stratum_reaches_min_per_stratum"),
    t("AC-P4-02", "IMPLEMENTED", LS + "test_store_exposes_no_update_or_delete_path",
      LS + "test_sample_dataclass_is_frozen", LS + "test_correction_appends_a_superseding_row"),
    t("AC-P4-03", "IMPLEMENTED", LQ + "test_forward_query_returns_the_full_calibration_state"),
    t("AC-P4-04", "IMPLEMENTED", LM + "test_recompute_matches_stored_formula_version"),
    t("AC-P4-05", "IMPLEMENTED", LM + "test_hand_computed_agreement_and_weighted_false_negative"),
    t("AC-P4-06", "IMPLEMENTED", LA + "test_action_without_evidence_is_refused"),
    t("AC-P4-07", "IMPLEMENTED", LA + "test_unconfirmed_action_executes_at_day_seven"),
    t("AC-P4-08", "IMPLEMENTED", LA + "test_thirty_days_without_improvement_rolls_back",
      LA + "test_two_rollbacks_in_a_row_pause_auto_adjust"),
    t("AC-P4-09", "IMPLEMENTED", LSA + "test_incidents_are_sampled_100_percent_and_do_not_consume_quota"),
    t("AC-P4-10", "IMPLEMENTED", LSA + "test_expired_sample_is_redrawn_as_a_new_row",
      LSA + "test_expire_requires_the_expiry_window"),
    h("AC-P4-11", "IMPLEMENTED",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%219", contains=["default opens at L0"]),
              route("/jobs/" + "acme%2Fpayments%23mr%216", contains=["default opens at L1"])]),
    h("AC-P4-12", "IMPLEMENTED",
      routes=[route("/jobs", contains=["\u21bb 3"])],
      present=[("uniorchestra/templates/job_view.html", r"\u21bb \{\{ s\.count \}\}")]),
    h("AC-P4-13", "IMPLEMENTED",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%216?level=2",
                    contains=["stage_failed", "human_rejected"])],
      present=[("uniorchestra/views/fold.py", r"reason: str"),
               ("uniorchestra/templates/job_view.html", r"s\.reason")]),
    h("AC-P4-14", "IMPLEMENTED",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%218",
                    contains=["10m", "30m CI wait, excluded from team time"])]),
    h("AC-P4-15", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%2121?level=0",
                    contains=["$12.00 / $20.00"])],
      present=[("uniorchestra/views/fold.py", r"def _budget_badge")],
      absent=[("uniorchestra/templates/*.html", r"overrun"),
              ("uniorchestra/views/fold.py", r"overrun|realloc_source")]),
    h("AC-P4-16", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%219?level=1", contains=["\u21bb 3"])],
      present=[("uniorchestra/views/fold.py", r"loop: bool"),
               ("uniorchestra/views/fold.py", r"\bfailed\b")],
      absent=[("uniorchestra/templates/*.html", r"\u8d85\u4e0a\u9650"),
              ("uniorchestra/views/fold.py", r"max_round")]),
    o("AC-P4-17"), o("AC-P4-18"),
    h("AC-P4-19", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%219?level=2",
                    contains=["re:title=\"[0-9a-f]{10}\""]),
              route("/jobs/" + "acme%2Fpayments%23mr%219?level=3", contains=["coder_round"])],
      absent=[("uniorchestra/templates/*.html", r"artifact")]),
    h("AC-P4-20", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%2120?level=3",
                    contains=["re:· state\\b", "re:· control\\b"])],
      tests=["tests/test_why.py::test_text_rendering_includes_control_rows"],
      present=[("uniorchestra/views/fold.py", r"def kind_of")],
      absent=[("uniorchestra/views/*.py", r"team_review")]),

    # ---------------- Part V - correlation + budget_realloc (20) ----------------
    t("AC-P5-01", "IMPLEMENTED", LQ + "test_forward_query_returns_the_full_calibration_state",
      symbols=[("uniorchestra/ledger/queries.py", r"def decision_to_calibration")]),
    t("AC-P5-02", "IMPLEMENTED", LQ + "test_reverse_query_returns_samples_and_decisions"),
    t("AC-P5-03", "IMPLEMENTED", LQ + "test_chain_query_returns_decisions_and_calibration"),
    t("AC-P5-04", "IMPLEMENTED", LQ + "test_query_plans_do_not_scan_ledger_tables"),
    t("AC-P5-05", "IMPLEMENTED", LS + "test_sample_requires_a_verdict_id",
      LS + "test_blind_review_requires_an_existing_sample",
      LS + "test_comparison_requires_a_blind_review",
      LQ + "test_missing_tenant_is_refused",
      symbols=[("uniorchestra/ledger/store.py", r"def link_decision"),
               ("uniorchestra/ledger/actions.py", r"def record_action")]),
    t("AC-P5-06", "IMPLEMENTED", RA + "test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert",
      symbols=[("uniorchestra/recon/report.py", r"def run_reconciliation")]),
    t("AC-P5-07", "IMPLEMENTED", LQ + "test_missing_tenant_is_refused",
      LS + "test_tenant_isolation_on_reads"),
    o("AC-P5-08"), o("AC-P5-09"), o("AC-P5-10"), o("AC-P5-11"),
    h("AC-P5-12", "PARTIAL",
      routes=[route("/jobs", contains=["realloc $0.03"])],
      present=[("uniorchestra/views/fold.py", r"realloc \$\{")],
      absent=[("uniorchestra/templates/*.html", r"\U0001f4b0")]),
    h("AC-P5-13", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%2120",
                    contains=["from the latest budget decision"])],
      absent=[("uniorchestra/templates/job_view.html", r"history|per-agent|transfer")]),
    o("AC-P5-14"), o("AC-P5-15"), o("AC-P5-16"), o("AC-P5-17"), o("AC-P5-18"),
    h("AC-P5-19", "PARTIAL",
      routes=[route("/jobs/" + "acme%2Fpayments%23mr%2120?level=3",
                    contains=['raw:"amount":', 'raw:"coder_round":'])],
      absent=[("uniorchestra/templates/*.html", r"budget_realloc")]),
    o("AC-P5-20"),

    # ---------------- Part VI - reconciliation (20) ----------------
    e("AC-P6-01", "PARTIAL", "p6_01_invariant_registry"),
    e("AC-P6-02", "PARTIAL", "p6_02_class_vocabulary"),
    e("AC-P6-03", "PARTIAL", "p6_03_severity_vocabulary"),
    t("AC-P6-04", "IMPLEMENTED", RA + "test_repeat_run_updates_occurrences_instead_of_opening_a_second_alert"),
    t("AC-P6-05", "IMPLEMENTED", RA + "test_missing_reference_and_hash_mismatch_refuse_auto_fix",
      RA + "test_orphaned_record_auto_fix_deletes_the_synthetic_row",
      RA + "test_duplicate_effect_auto_fix_deletes_the_duplicate"),
    t("AC-P6-06", "IMPLEMENTED", RA + "test_legal_state_machine_path_and_assignment",
      RA + "test_illegal_transition_jumps_raise"),
    t("AC-P6-07", "IMPLEMENTED", "tests/test_recon_report.py::test_sla_breach_is_flagged_on_later_run",
      symbols=[("uniorchestra/recon/alerts.py", r"def is_sla_breached")]),
    t("AC-P6-08", "IMPLEMENTED", RA + "test_false_positive_requires_two_confirmations_and_a_reason",
      RA + "test_false_positive_pattern_suppresses_later_runs"),
    o("AC-P6-09"), o("AC-P6-10"), o("AC-P6-11"), o("AC-P6-12"), o("AC-P6-13"),
    o("AC-P6-14"), o("AC-P6-15"), o("AC-P6-16"), o("AC-P6-17"), o("AC-P6-18"),
    o("AC-P6-19"), o("AC-P6-20"),
]
