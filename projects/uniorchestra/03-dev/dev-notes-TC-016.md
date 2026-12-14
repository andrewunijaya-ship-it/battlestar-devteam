# TC-016 · Calibration ledger, sampling, metrics and correlation queries

Scope: Part IV §36–§42 (ledger records, sampling, lifecycle, metrics, monthly
report, actions, retention) and Part V §48–§52 (correlation keys, query modes,
indexes). Reconciliation (§59–§71 / TC-008 AC8–AC11) is a separate card.

The package is `uniorchestra/ledger/` and uses only the standard library. It
makes no model calls and no network calls.

## Schema (`uniorchestra/db.py`)

| Table | Purpose | Key columns |
|---|---|---|
| `ledger_sample` | one sampled verdict | `sample_id`, `tenant_id`, `verdict_id`, `decision_id`, `reviewer_role`, `agent_verdict`, `agent_severity`, `agent_score`, `prompt_version`, `model_id`, `sampled_at`, `stratum`, `sample_reason`, `supersedes`, `expired_count`, `status` |
| `ledger_blind_review` | human blind conclusion | `blind_review_id`, `tenant_id`, `sample_id`, `verdict_id`, `reviewer_role`, `human_id`, `human_role`, `human_verdict`, `human_severity`, `human_score`, `human_findings` (JSON ≤10), `human_reasoning` (≥20 chars), `reviewed_at`, `review_duration_min` |
| `ledger_comparison` | derived agreement row | `comparison_id`, `tenant_id`, `sample_id`, `verdict_id`, `reviewer_role`, `verdict`, `severity`, `agreement`, `verdict_match`, `severity_match`, `score_delta`, `delta_direction`, `finding_overlap` (JSON), `classification`, `compared_at` |
| `ledger_metric` | recomputable metric history | `formula_version`, `metric_name`, `stratum`, `window_start`, `window_end`, `numerator`, `denominator`, `value`, `payload`, `computed_at` |
| `ledger_decision_link` | decision → verdict ids only | `tenant_id`, `decision_id`, `verdict_id`, `correlation_id` |
| `ledger_action_sample` | action → ledger sample ids only | `tenant_id`, `action_id`, `decision_id`, `sample_id` |

Indexes are created with `CREATE INDEX IF NOT EXISTS`:

* `(tenant_id, reviewer_role, agent_verdict, agent_severity)` on samples and
  `(tenant_id, reviewer_role, human_verdict, human_severity)` on blind reviews
  — the `(reviewer_role, verdict, severity)` stratum index;
* `(tenant_id, verdict_id, sampled_at)` / `(tenant_id, verdict_id)` on all three
  record tables — `verdict_id` lookup;
* `(tenant_id, sample_id)` on blind reviews, comparisons and action links;
* `(tenant_id, compared_at)` and `(tenant_id, sampled_at)` for window scans;
* `(tenant_id, correlation_id, decision_id, verdict_id)` and
  `(tenant_id, verdict_id, decision_id)` for the two decision-link directions.

## Append-only rules

`LedgerStore` exposes only `append_*`, `get_*`, `list_*`, and link helpers.
There is no `update_*` or `delete_*` method (a test introspects the class).

* Correcting a sample appends a new row with `supersedes: <old sample_id>`.
* An expired sample is re-drawn as a new row with `supersedes` and
  `expired_count = old + 1`; the old row is untouched.
* A sample's derived lifecycle is `issued`, then `reviewed` when a blind review
  exists, or `expired` when a successor points at it.
* `comparison` requires both its sample and blind review (`L8`); an action
  requires all cited samples to exist (`L9`); a decision link is immutable
  (`L10`); every query demands `tenant_id` (`L11`).

## Sampling rules (`sampling.py`)

* `sample_verdict(verdict, rate=0.05, strata=…)` precedence:
  `incident_triggered` → `stratum_fill` → deterministic random draw.
* Incident-triggered verdicts are sampled 100% and never consume the random
  quota.
* `sample_population` groups by `(reviewer_role, verdict, severity)` and makes
  every present stratum reach `min_per_stratum` (default 5) before random
  picks. The fill is exempt from `max_per_day`, which caps random picks only.
* Randomness is `sha256(seed:verdict_id)`; the same population, seed and
  existing counts produce the same plan.
* Expiry is 7 days. Re-draws append a successor and increment `expired_count`;
  two consecutive expiries escalate to a maintainer.

## Metric formulas (`metrics.py`, `formula_version = "v1.0"`)

Let `tp`, `fp`, `fn`, `tn` be comparison classifications and `n` the total.

| Metric | Formula |
|---|---|
| agreement | `(tp + tn) / n` |
| false-negative rate | `fn / (fn + tp)` |
| false-positive rate | `fp / (fp + tn)` |
| score bias | `mean(abs(score_delta))` |
| severity agreement | `severity_match / n` |
| finding overlap | `mean(overlap / (overlap + agent_only + human_only))` |
| headline weighted agreement | `(tp + tn) / (n + 2 × fn)` |

The headline metric counts each false negative three times. Every computed
metric row stores `formula_version`, window, numerator, denominator and value;
`recompute_from_formula` re-runs the comparison set and asserts the stored
numbers still match.

`monthly_report(conn, window, tenant_id=…)` returns JSON-serialisable totals,
the stratum table, a dedicated false-negative section (sample, verdict, human
findings), trend versus the previous window (`improving | stable | degrading |
volatile`), alerts and recommended actions. No PDF is produced.

## Actions (`actions.py`)

`AdjustmentAction` covers threshold raise/lower, weight recalibration, model
pair rotation and prompt rollback (`freeze_prompt_version`), plus sampling and
maintainer escalation. Construction or storage with an empty
`triggered_by.ledger_sample_ids` raises `MissingEvidence`; unknown sample ids
are refused before any decision row is written.

Every action appends a `CALIBRATION/<action_type>` decision row under
`correlation_id = calibration:<action_id>` and writes id-only sample links.
Lifecycle changes are further append-only rows:

* threshold actions are `pending`, then `CALIBRATION/auto_executed` at day 7
  without confirmation (with a `CALIBRATION/alert` row);
* 30 days without a 5% improvement appends `CALIBRATION/action_reverted`;
* two rollbacks in a row append `CALIBRATION/auto_adjust_paused`, and
  `is_auto_adjust_paused` blocks further auto-execution.

## Queries (`queries.py`)

| Function | Shape |
|---|---|
| `decision_to_calibration(decision_id, tenant_id=…)` | decision → verdict → sample → blind review/comparison → actions |
| `action_to_samples(action_id, tenant_id=…)` | action → samples → blind reviews/comparisons → decisions |
| `correlation_chain(correlation_id, tenant_id=…)` | all decisions for the correlation plus samples, blind reviews, comparisons and actions |

Missing or empty `tenant_id` raises `MissingTenant`. SQL lives in
`QUERY_SQL`; tests run `EXPLAIN QUERY PLAN` on those exact statements and reject
a `SCAN ledger_*` line without an index. Current plans show `SEARCH` using
`idx_ledger_sample_verdict`, `idx_ledger_action_sample`,
`idx_ledger_decision_*`, and the SQLite autoindexes for `(tenant_id, sample_id)`.

## AC coverage

| AC | Status | Where |
|---|---|---|
| AC-P4-01 | covered | `sample_population` stratum fill (`test_every_stratum_reaches_min_per_stratum`) |
| AC-P4-02 | covered | append-only `LedgerStore`; correction via `supersedes` (`test_correction_appends_a_superseding_row`) |
| AC-P4-03 | covered | comparison/sample denormalise `verdict_id`, `prompt_version`, `model_id`; reverse query joins decisions |
| AC-P4-04 | covered | `formula_version` + numerator/denominator on every metric row; `recompute_from_formula` test |
| AC-P4-05 | covered | `monthly_report` false-negative section with weight 3.0 |
| AC-P4-06 | covered | `MissingEvidence` for empty/unknown `ledger_sample_ids` |
| AC-P4-07 | covered | `apply_due_actions` at day 7 (`test_unconfirmed_action_executes_at_day_seven`) |
| AC-P4-08 | covered | `rollback_action` at day 30 and `auto_adjust_paused` after two rollbacks |
| AC-P4-09 | covered | incident samples are 100% and `consumed_random_quota = False` |
| AC-P4-10 | partial | retention policy is not enforced in SQLite; schema/indexes support 90-day hot queries. Cold ≥3-year archive remains ops work. |
| AC-P5-01 | covered | `decision_to_calibration` returns sampled/blind/comparison/actions |
| AC-P5-02 | covered | `action_to_samples` returns affected samples and decisions |
| AC-P5-03 | covered | `correlation_chain` returns the full chain |
| AC-P5-04 | covered | `QUERY_SQL` + `EXPLAIN QUERY PLAN` test |
| AC-P5-05 | covered | L7 (non-empty verdict + optional decision link), L8, L9, L10, L11 enforced on write/query |
| AC-P5-06 | out of scope | reconciliation alerting belongs to TC-008 / the reconciliation card |
| AC-P5-07 | covered | every query raises `MissingTenant` without a tenant |

## Deliberately missing

* Monthly PDF rendering and console/digest delivery (§40.1 step 6/7).
* 2.G UI badges (`🔍`, red false-negative) and automatic expansion — the
  view/UI card consumes this data.
* Cold storage/archive enforcement for the ≥3-year retention window.
* Human reviewer staffing: without named reviewers the ledger can record
  samples but cannot produce evidence-based calibration.
* Reconciliation: 12 invariants, 6 classes, alert idempotence and automation
  pause/resume are the separate card.
