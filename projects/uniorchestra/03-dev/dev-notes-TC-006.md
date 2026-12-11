# TC-006 dev notes - `team_review` core (part A)

Status: part A complete on `main`. Pure library only: no model calls, no HTTP,
no storage and no new dependencies. Existing Phase-1, `team_patch` and `orca`
code is untouched.

Spec sources (read-only, not copied into this repo): `Final_2.md` sections
15-23 and `Final_3.md` sections 25-34. Task card: `TC-006-team-review.md`.

## What exists

Package `uniorchestra/team_review/`:

- **`contract.py`**
  - `HandoffBundle`: handoff/job ids, the context bundle, reason, and a derived
    `context_hash` = sha256 over the sorted bundle (AC10 binding input).
  - `Report`: the common report shape for the four reviewers with
    `reviewer`, `patch_hash`, `reviewer_model`, `prompt_version`, `verdict`,
    `severity`, `findings` and a derived `hash`.
  - `ReviewVerdict`: aggregate verdict, at most five blocking reasons, the five
    `model_pair` ids, `requires_human`, reports and a derived `hash`.
  - `SuggestedPatch`: advisory record with `is_adoptable() == False` (I17).
- **`intake.py`**
  - `validate(bundle, current, *, job_budget_cap=None)` returns either
    `HandoffContext` or `RejectReport`.
  - Reject reasons: `context_missing`, `stale_input`, `budget_exceeded`.
  - `current` may carry `*_hash` strings or artifact objects; artifacts use
    `identity()` when available and `digest()` otherwise.
- **`context.py`**
  - `WHITELISTS` is exactly the I16 table.
  - `project_for(reviewer, artifacts)` copies allowed values and replaces every
    other value with `[REDACTED]`; the security reviewer's `lint_report` is
    reduced to `{"sast": ...}`.
  - Cross-reviewer reports and coder-internal decision logs are always redacted.
- **`arbiter.py`**
  - `aggregate(...)` with `approve_threshold=3`, `block_on_any=True` and
    `block_high_severity=True`.
  - Returns `ConflictMatrix` with per-reviewer rows, conflicting pairs,
    blocking reasons, counts and `requires_human`.
  - `high` request_changes is severity-weighted to a block; an exact 2/2
    approve/block split escalates.
- **`budget.py`**
  - `ReviewBudget(job_cap_usd)` computes the 20% review pool, the exact
    0/30/30/20/10/10 split and the 5% reserve.
  - `charge()` enforces hard per-role caps; a security overrun returns
    `Escalate(reason="security_budget")` and never consumes over-cap budget or
    downgrades the model.
  - `reallocate()` is arbiter-only and returns
    `{from_agent, to_agent, amount, reason}`.
- **`protocol.py`**
  - `MAX_REVIEW_ROUNDS = 2`; `next_round(completed)` escalates a third request.
  - `feedback_for(verdict, patch_hash=None)` caps at five reasons and 200 chars
    each, binds the result to the reviewed patch and raises `StaleInput` when the
    current or report patch hash differs.
  - `adopt_suggested_patch()` always raises; `is_adoptable()` is always `False`.
- **`independence.py`**
  - `check_model_pair(models, mode="strict")`; strict refuses duplicate or
    missing ids, degraded records `{"independence": "degraded", "duplicate": [...]}`
    and never claims strict.

## Acceptance-criteria map

Part A is the pure core. Runtime-only acceptance criteria remain for the
execution card.

| AC | Status | Where it is covered |
| --- | --- | --- |
| AC1 four reviewers in parallel | not in part A | Requires the executor and timestamp capture. Data contract is ready. |
| AC2 `[REDACTED]`, correctness never sees `LintReport` | done | `context.py`; `test_team_review_context.py` (exact whitelists, sentinel placement, no cross-reviewer/history leaks, SAST-only security view). |
| AC3 malformed reviewer JSON -> `request_changes(parse_error)` | not in part A | Needs prompt/model execution. The report contract validates fields when a report object is built. |
| AC4 arbiter cases | done | `arbiter.py`; `test_team_review_arbiter.py` (block, all approve, 3 approve, 2/2 escalation, high-severity equivalence, threshold/flag configuration). |
| AC5 duplicate model ids refuse the run | done | `independence.py`; `test_team_review_independence.py`. |
| AC6 security overrun escalates, never downgrades | done | `budget.py`; `test_team_review_budget.py`. |
| AC7 third review request escalates | done | `protocol.next_round`; `test_team_review_protocol.py`. |
| AC8 suggested patch is advisory only | done | `contract.SuggestedPatch`, `protocol.adopt_suggested_patch`; protocol tests. |
| AC9 hash mismatch -> `stale_input` | done | `intake.py`; `test_team_review_intake.py`. |
| AC10 verdict/approval invalidated by hash change | partial | `HandoffBundle.context_hash` and `ReviewVerdict.hash` are content-bound. The approval-gate recomputation (verdict + commit + PR body) is part B / TC-007. |
| AC11 approved waits for a human merge | not in part A | Approval gate and merge lifecycle are outside this library. |

## Ambiguities resolved conservatively

1. **Reserve vs split.** The split sums to 100% while the reserve is 5%. This
   implementation keeps the literal 30/30/20/10/10 allocation of the review pool
   and tracks the 5% reserve separately; it is not charged to any role.
2. **`block_on_any` vs 2/2 escalation.** The spec says both "any block ->
   BLOCKED" and "2 approve / 2 block -> ESCALATED". The exact 2/2 split is treated
   as the conflict case and checked first; any other block is BLOCKED.
3. **`ReviewBudget(total_usd)`.** The positional value is the *job* cap; the
   review pool is derived as 20% of it. `allocations_for()` is available when a
   caller already knows the review pool.
4. **Security overrun accounting.** The over-cap charge is not consumed. The
   caller receives `Escalate(reason="security_budget")`; no alternate model is
   selected anywhere in this library.
5. **Feedback truncation.** `feedback_for` preserves order, keeps the first five
   reasons and truncates each rendered reason to 200 characters. `ReviewVerdict`
   itself also rejects more than five reasons.
6. **Current-artifact lookup.** Intake accepts either `patch_hash` or `patch` as
   the key. An artifact with no identity/digest, or a missing current artifact,
   is treated as `stale_input` because the binding cannot be verified.
7. **Redaction shape.** Withheld keys remain in the projection with the sentinel
   value, matching R1 ("replace invisible artifacts with `[REDACTED]`"). Their
   original value is never returned.
8. **`block_on_any=False`.** A raw non-high block no longer forces BLOCKED, but a
   high-severity request_changes still follows the separate
   `block_high_severity` switch.

## Deliberately missing (later cards / part B)

- Reviewer, arbiter and intake prompts (`prompt_version` is carried but no
  template is rendered).
- Model calls, token accounting, temperature/few-shot handling.
- Parallel execution and AC1 wall-time measurement.
- JSON parse-failure handling (`request_changes(parse_error)`).
- Reviewer timeout/retry, decision-log persistence and lease integration.
- Calibration loop, blind sampling (5%) and model-pair rotation (TC-008).
- 2.G conflict-matrix rendering and the decision view (TC-007).
- Approval gate binding, human merge wait, 4h/24h escalation (AC11).
- Durable storage, HTTP endpoints and cost reconciliation.

## Tests

`./.venv/Scripts/python.exe -m pytest -q` -> **253 passed**.

That is the 175 pre-existing tests plus **78 new** `tests/test_team_review_*.py`
tests (contract, intake, context isolation, arbiter, budget, protocol and
independence). No sleeps, no network, no new dependencies.
