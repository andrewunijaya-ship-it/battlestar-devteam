# TC-004 dev notes - `team_patch` core (states, artifacts, gates)

Status: part A complete, committed on `main`. Pure library only: no storage, no
network, no model calls, no new dependencies.

Spec source: `Final_1.md` sections 4-10 and appendix A (read-only, not copied
into this repo). Task card: `TC-004-team-patch.md`.

## What was implemented

### `uniorchestra/team_patch/artifacts.py`

The 11 appendix-A artifacts as dataclasses: `Intent`, `Plan`, `RebaseReport`,
`Patch`, `PreReviewReport`, `TestReport`, `DocsPatch`, `LintReport`,
`CommitRef`, `PR`, `CIStatus`.

- `to_canonical_json()` - sorted keys, no whitespace, UTF-8 preserved, with the
  derived `hash` entry of the appendix schema.
- `digest()` - sha256 over the canonical payload; `hash` is always derived and
  never stored, so it cannot drift from the content.
- I14 binding: `bind(upstream, artifact)`, `verify_binding(artifact, upstream)`,
  `require_binding(artifact, upstream)` raising `StaleInput`. Binding fields
  follow the section-5 table: `patch_hash` (PreReview/Test/Lint/Commit),
  `main_patch_hash` (DocsPatch), `head_sha` (PR/CIStatus).
- `Patch.identity()` is sha256 of the *current* diff, not the cached
  `diff_hash` field. Mutating a patch in place is therefore always detectable
  downstream - that is what makes the stale-input test meaningful.
- `ARTIFACT_CLASSES` maps artifact names to classes for future persistence.

### `uniorchestra/team_patch/states.py`

- `State`: the 10 working states, the `blocked_on_approval` side state named by
  the section-6 PR_OPENING row, and `SUCCEEDED` / `HANDOFF` / `FAILED`.
- `TRANSITIONS`: all 20 rows of the section-6 table as data
  `(from_state, to_state, trigger, guard_name)`, including the two `ANY` rows.
- `FAILURE_TRANSITIONS`: the rollback edges section 8 requires but section 6
  does not spell out (`DOCS_MISSING`, stale input while committing/opening a
  PR). No state is invented; both endpoints are in section 6.
- `match_transition`, `match_failure_transition`, `is_legal`. Terminal states
  accept no further event. `ANY` does not match from a terminal state.
- 24 guards in `GUARDS` implementing the numbered gates of section 4:
  capabilities, acceptance criteria, target files, diff cap, plan strategy,
  conflict subset, legal patch / no secret, pre-review verdict, scope vs
  `target_files` and `out_of_scope`, coder-round availability, tests passed,
  coverage delta, docs on public API, lint clean / critical SAST / lint after
  docs, stable patch hash, all consumer bindings, commit binding and
  Conventional Commits, PR template fields, approval for irreversible risk,
  green CI + human merge, no auto-merge, bot block, retry availability.

### `uniorchestra/team_patch/engine.py`

`TeamPatchEngine` is the event-driven job. It holds the state, artifacts by
name, counters (`coder_round`, `rebase_retry`, `ci_retry`, `planner_retry`,
plus `bot_retry` for the section-8 retry of 2), and the decision list.

Events: `plan_accepted`, `rebase_done`, `patch_ready`, `pre_review`, `tests`,
`docs`, `lint`, `commit`, `pr`, `ci`, `human_merge`, `human_reject`, plus
`handoff` / `fatal` helpers.

- Every edge is validated against `TRANSITIONS` before its guard runs;
  illegal edges raise `IllegalTransition`.
- Each transition appends one decision
  `{correlation_id, stage: "team_internal", reason_code, inputs}` using one of
  the 12 section-7 reason codes.
- Caps (section 9): coder 3 -> `HANDOFF`; rebase 1, CI timeout 1 -> `FAILED`;
  planner 1 -> `FAILED`; conflict files 5 -> `HANDOFF`; bot block 2 -> `FAILED`.
- `AWAITING_CI` never reaches `SUCCEEDED` without a `human_merge` event; the
  state table and an explicit check both enforce it.
- `snapshot()` exposes `busy` and `blocked_on_ci` separately, so the router can
  fill a worker slot while a job waits for CI. `BLOCKED_ON_APPROVAL` is also a
  waiting state (no worker slot).
- Two consecutive failure decisions plus a terminal failure mark the decision
  and the engine with `poison`.

## AC mapping (TC-004 acceptance criteria, part A)

| AC | Where |
|----|-------|
| AC1 every section-6 row tested; 3 illegal edges rejected | `tests/test_team_patch_states.py` (parametrized rows, event-driven coverage of all 20 rows, illegal pairs, illegal event) |
| AC2 mutated `Patch` -> `StaleInput`, rollback to `CODING.EDITING` | `test_mutated_patch_makes_test_report_stale_and_rolls_back` |
| AC3 coder sees only `Plan` | not in this library: no prompt construction. Left out. |
| AC4 fourth coder round -> `HANDOFF`, never a fifth | `test_fourth_coder_round_goes_to_handoff_never_a_fifth` |
| AC5 reviewer model != coder model | `test_reviewer_and_coder_models_must_differ`; `model_pair` in the decision inputs |
| AC6 CI via bus with action key | out of scope here (no bus); left out. |
| AC7 rebase lock between jobs | out of scope here (router/leases, TC-005). |
| AC8 docs on public API, lint after docs, stable hash | `test_public_api_without_docs_blocks_back_to_editing`, `test_lint_only_runs_from_final_reviewing`, `test_lint_requires_the_stable_patch_digest` |
| AC9 commit binding refused; PR leaves `AWAITING_CI` | `test_commit_bound_to_a_different_patch_is_refused`, `test_pr_opens_into_awaiting_ci_never_succeeded` |
| AC10 `AWAITING_CI` does not hold a slot | `test_awaiting_ci_does_not_hold_a_worker_slot` |
| AC11 two consecutive failures -> poison | `test_two_consecutive_failures_poison_the_job` (DLQ persistence itself is out of scope) |
| AC12 audit replay rebuilds states | out of scope (no persistence); the explicit event log + artifact store make replay possible later. |
| AC13 budget isolation / `budget_realloc` | only the reason code and decision contract; real budgets are out of scope. |

## Deliberately left out

- Persistence, SQLite/DLQ, audit replay (AC12), router and leases (AC7),
  independent review team, 2.G rendering.
- Real CI invocation / bus traces (AC6) and model calls (AC3, AC5 model
  selection). The engine consumes artifacts; it does not produce them.
- Budget accounting and reallocation (AC13); the decision vocabulary is ready
  for it.
- Real `gh`/GitHub or GitLab operations.

## Ambiguities and conservative readings

1. **Section 7 has no reason code for `CODING.EDITING -> REVIEWING.PRE_REVIEWING`.**
   The task requires every transition to carry one of the 12 codes, so this
   edge emits `pre_review_done` with `inputs.phase = "entry"`. Adding a 13th
   code would violate the section-7 contract.
2. **Rebase conflicts outside `Plan.target_files`.** Section 4 says "back to
   PLANNING to extend the plan", but section 6 has no such edge and M3 forbids
   skipping. Implemented as `HANDOFF(team_review)` instead of inventing an edge.
3. **Docs-missing and stale-input rollbacks** are required by section 8 but are
   absent from the section-6 happy-path table. Added as `FAILURE_TRANSITIONS`
   (DOCUMENTING -> EDITING, COMMITTING/PR_OPENING -> FINAL_REVIEWING). No new
   state was invented.
4. **Stale-input rollback target** = the nearest valid state: `EDITING` for
   review/test/docs/lint, `FINAL_REVIEWING` for commit. Section 8 only says
   "most recent valid state".
5. **`ci_timeout`** is stored as 900 seconds (`15 * 60`) because all other
   limits are numbers; the config skeleton writes `15m`.
6. **Plan and RebaseReport have no binding field** in appendix A, although the
   section-5 table names `plan_hash` / `rebase_report_hash`. They stay producer
   artifacts; their digests are recorded in `planning_done` / `rebasing_done`
   decisions instead of a `bind()` field.
7. **`Patch` identity vs digest.** `digest()` is the canonical content hash for
   all artifacts; `Patch.identity()` is the sha256 of the current diff, per "a
   Patch is identified by its diff hash". All downstream bindings use
   `identity()`.
8. **`blocked_on_approval`** appears in section 6 as the target of the
   irreversible-risk row. It is treated as a waiting state and reported by
   `snapshot()`, not as a new working state.

## Verification

```
./.venv/Scripts/python.exe -m pytest -q
125 passed, 2 warnings
```

- existing suite: 30 tests, unchanged and green.
- new: 95 tests - 28 artifact, 29 state/table, 38 engine.
