# UniOrchestra — `ship-it` → `team_patch` / `team_review`: consolidated report

> **What this file is.** The single English rendering of the six-part report series (`Final_1..Final_6`, 2026-12-10). It is one document: one table of contents, continuous chapter numbering (§1–§71) and continuous acceptance criteria (AC-1–AC-114). Parts II–VI were written as successive supplements to Part I; the part boundaries are kept because each part is a self-contained contract layer, not because the parts are separate documents.

> **Reading order.** §1–§12 give the mapping and the artifact/state-machine core; §13–§24 add the end-to-end sequence and the independent `team_review` team; §25–§35 add reviewer prompt contracts and the 2.G presentation for reviews; §36–§47 add the calibration ledger and the 2.G folding of the 9 sub-states; §48–§58 add calibration↔decision queries and `budget_realloc` presentation; §59–§71 add reconciliation alerts and cross-correlation views.

> **Terms.** *artifact*, *gate*, *sub-state*, *lease*, *handoff*, *approval gate*, *mutation ledger*, *calibration ledger*, *blind review*, *reconciliation*, *team slot* — the fixed English renderings of the corpus terminology. Identifiers (`team_patch`, `CODING.REBASING`, `context_hash`, field names, enum values) are not translated.

> **The layer below.** `L1`-`L6`, `A-1`-`A-4.8`, `§2.A`-`§2.G` and invariants `I1`-`I18` are defined in `Architecture_layers.en.md`, which also marks which of its sections are sourced from the upstream design and which are reconstructed. This report assumes that layer and does not restate it.

| Part | Chapters | Appendices | Acceptance criteria |
|---|---|---|---|
| I — ship-it → `team_patch` | §1–§12 | A–C | AC-1 – AC-18 |
| II — sequence + `team_review` | §13–§24 | D–E | AC-19 – AC-36 |
| III — reviewer prompts + 2.G review view | §25–§35 | F–G | AC-37 – AC-54 |
| IV — calibration ledger + 2.G patch folding | §36–§47 | H–J | AC-55 – AC-74 |
| V — correlation queries + `budget_realloc` | §48–§58 | K–L | AC-75 – AC-94 |
| VI — `reconciliation_alert` + cross-correlation | §59–§71 | M–N | AC-95 – AC-114 |

---

## Contents
- [1. Executive summary](#1-executive-summary)
- [2. Reference context](#2-reference-context)
- [3. Mapping principles](#3-mapping-principles)
- [4. Step-by-step mapping (9 steps)](#4-step-by-step-mapping-9-steps)
- [5. Artifact contract summary](#5-artifact-contract-summary)
- [6. State machine transition table](#6-state-machine-transition-table)
- [7. New decision log stages](#7-new-decision-log-stages)
- [8. Failure and fallback semantics](#8-failure-and-fallback-semantics)
- [9. Configuration skeleton](#9-configuration-skeleton)
- [10. Acceptance criteria](#10-acceptance-criteria)
- [11. Integration with the overall architecture](#11-integration-with-the-overall-architecture)
- [12. Implementation path](#12-implementation-path)
- [13. End-to-end sequence](#13-end-to-end-sequence)
- [14. The CI feedback loop](#14-the-ci-feedback-loop)
- [15. `team_review` positioning and boundaries](#15-team_review-positioning-and-boundaries)
- [16. `team_review` roles and responsibilities](#16-team_review-roles-and-responsibilities)
- [17. `team_review` state machine](#17-team_review-state-machine)
- [18. `team_review` artifact contracts](#18-team_review-artifact-contracts)
- [19. `team_review` budget and independence](#19-team_review-budget-and-independence)
- [20. `team_patch` ↔ `team_review` feedback protocol](#20-team_patch-team_review-feedback-protocol)
- [21. Approval gate and merge](#21-approval-gate-and-merge)
- [22. Failure and escalation semantics](#22-failure-and-escalation-semantics)
- [23. Configuration skeleton](#23-configuration-skeleton)
- [24. Acceptance criteria](#24-acceptance-criteria)
- [25. Design principles for the prompt contract](#25-design-principles-for-the-prompt-contract)
- [26. Common prompt skeleton](#26-common-prompt-skeleton)
- [27. correctness_reviewer prompt and scoring](#27-correctness_reviewer-prompt-and-scoring)
- [28. security_reviewer prompt and scoring](#28-security_reviewer-prompt-and-scoring)
- [29. architecture_reviewer prompt and scoring](#29-architecture_reviewer-prompt-and-scoring)
- [30. policy_reviewer prompt and scoring](#30-policy_reviewer-prompt-and-scoring)
- [31. arbiter prompt and aggregation](#31-arbiter-prompt-and-aggregation)
- [32. Scoring calibration and blind review](#32-scoring-calibration-and-blind-review)
- [33. 2.G decision view: presenting `team_review`](#33-2g-decision-view-presenting-team_review)
- [34. Conflict visualisation and human ruling](#34-conflict-visualisation-and-human-ruling)
- [35. Acceptance criteria](#35-acceptance-criteria)
- [36. Calibration ledger design principles](#36-calibration-ledger-design-principles)
- [37. Ledger schema](#37-ledger-schema)
- [38. Blind review sample lifecycle](#38-blind-review-sample-lifecycle)
- [39. Consistency metric computation](#39-consistency-metric-computation)
- [40. Monthly report generation](#40-monthly-report-generation)
- [41. Automatic adjustment actions](#41-automatic-adjustment-actions)
- [42. Ledger storage and retention](#42-ledger-storage-and-retention)
- [43. 2.G view: folding levels for `team_patch`](#43-2g-view-folding-levels-for-team_patch)
- [44. Level 0–3 presentation detail](#44-level-03-presentation-detail)
- [45. Presenting loops and fallbacks](#45-presenting-loops-and-fallbacks)
- [46. Fold alignment between `team_patch` and `team_review`](#46-fold-alignment-between-team_patch-and-team_review)
- [47. Acceptance criteria](#47-acceptance-criteria)
- [48. Why correlation queries are needed](#48-why-correlation-queries-are-needed)
- [49. Correlation keys and join paths](#49-correlation-keys-and-join-paths)
- [50. Bidirectional query patterns](#50-bidirectional-query-patterns)
- [51. Index and storage design](#51-index-and-storage-design)
- [52. Typical query use cases](#52-typical-query-use-cases)
- [53. Correlation presentation in the 2.G view](#53-correlation-presentation-in-the-2g-view)
- [54. When budget_realloc happens](#54-when-budget_realloc-happens)
- [55. budget_realloc decision schema](#55-budget_realloc-decision-schema)
- [56. Collapsed presentation of budget_realloc in 2.G](#56-collapsed-presentation-of-budget_realloc-in-2g)
- [57. Level 0–3 of the budget view](#57-level-03-of-the-budget-view)
- [58. Acceptance criteria](#58-acceptance-criteria)
- [59. Reconciliation scope and invariants](#59-reconciliation-scope-and-invariants)
- [60. Inconsistency type classification](#60-inconsistency-type-classification)
- [61. reconciliation_alert schema](#61-reconciliation_alert-schema)
- [62. Reconciliation flow](#62-reconciliation-flow)
- [63. Alert grading and routing](#63-alert-grading-and-routing)
- [64. Automatic repair vs manual repair](#64-automatic-repair-vs-manual-repair)
- [65. Handling state machine](#65-handling-state-machine)
- [66. Reconciliation report and trends](#66-reconciliation-report-and-trends)
- [67. Why a cross-correlation view is needed](#67-why-a-cross-correlation-view-is-needed)
- [68. Three view modes](#68-three-view-modes)
- [69. Cross-correlation data structures](#69-cross-correlation-data-structures)
- [70. Interaction design](#70-interaction-design)
- [71. Acceptance criteria](#71-acceptance-criteria)

**Appendices A–N**

- [Appendix A: Artifact schemas](#appendix-a-artifact-schemas)
- [Appendix B: Event catalog](#appendix-b-event-catalog)
- [Appendix C: Glossary](#appendix-c-glossary)
- [Appendix D: `team_review` artifact schemas](#appendix-d-team_review-artifact-schemas)
- [Appendix E: Full sequence (Mermaid)](#appendix-e-full-sequence-mermaid)
- [Appendix F: Full prompt templates](#appendix-f-full-prompt-templates)
- [Appendix G: Decision-view JSON structures](#appendix-g-decision-view-json-structures)
- [Appendix H: `calibration_ledger` schema in full](#appendix-h-calibration_ledger-schema-in-full)
- [Appendix I: Monthly report JSON structure](#appendix-i-monthly-report-json-structure)
- [Appendix J: `team_patch` decision-view JSON structures](#appendix-j-team_patch-decision-view-json-structures)
- [Appendix K: correlation query API schema](#appendix-k-correlation-query-api-schema)
- [Appendix L: budget view JSON structure](#appendix-l-budget-view-json-structure)
- [Appendix M: `reconciliation_alert` schema in full](#appendix-m-reconciliation_alert-schema-in-full)
- [Appendix N: Cross-correlation view JSON structures](#appendix-n-cross-correlation-view-json-structures)

---

---

## Part I — Mapping the `battlestar-devteam` ship-it pipeline onto `team_patch`

*§1–§12, Appendices A–C*

> **Scope.** Map the 9-step ship-it pipeline of the `battlestar-devteam` repository (Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots) step by step onto the `team_patch` internal state machine and agent contracts defined earlier. The goal: **do not tear down the repository's existing process; make it explicit, routable, gateable, and auditable**.
>
> **Assumptions.** Concrete repository implementation details defer to the public docs/README; this document's description of the "internal behavior" of each ship-it step is based on the standard semantics of that process (intent confirmation, rebase onto main, review `<sha>..HEAD`, tiered tests, docs update, lint, commit, PR creation, CI/bots feedback). If actual repository behavior differs, the mapping tables can be adjusted locally, but the **contract shape** does not change.

---

### 1. Executive summary

| Item | Conclusion |
|---|---|
| **Mapping result** | All 9 ship-it steps map onto the 5 phases of `team_patch` (PLANNING / CODING / TESTING / REVIEWING / INTEGRATING), of which 3 steps (Rebase, Docs, Commit) are **embedded sub-steps** that introduce no new phase |
| **New states** | `REBASING`, `DOCUMENTING` as sub-states of CODING; `PRE_REVIEWING` as a sub-state of REVIEWING; `COMMITTING`, `AWAITING_CI` as sub-states of INTEGRATING |
| **New artifacts** | `Intent`, `RebaseReport`, `PreReviewReport`, `DocsPatch`, `LintReport`, `CommitRef`, `CIStatus` |
| **Key invariants** | Artifact hash binding (I14), dual-model review, human-always-merges, context_hash approval, no drop on spill (I11) |
| **Change volume** | 0 lines of L3/L4 changes; L5 gains the `route_team` decision; team_patch internally grows from 5 agents to 5 agents + 3 sub-states; the battlestar-devteam repository itself only needs `docs/report.md` and configuration |
| **Risks** | Migrating Autopilot into background-tier requires a canary rollout; dual-model review adds ~15% cost; the `ship:rebase` lock may reduce concurrency |
| **Cost strategy (emphasised)** | **Draft on the local LLM, QA on an API LLM.** The token-heavy, error-tolerant work (first draft, revisions, mechanical edits) runs on `local-7b` at zero API spend; the token-light, error-critical work (test triage, correctness/security review, and the "what to fix" instruction that steers the next draft) runs on `paid-mini`/`paid-pro`. Policy in §9.1 — it is what makes dual-model review cheaper in practice instead of a 15% surcharge |

---

### 2. Reference context

#### 2.1 The ship-it pipeline (battlestar-devteam)

```
Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots
```

| # | Step | Semantics | Current executor |
|---|---|---|---|
| 1 | Intent | Establish "what to change, why, acceptance criteria" | Human + PM/BA agent |
| 2 | Rebase | Sync to `main`, resolve conflicts | Human / DevOps agent |
| 3 | Review | Code review (correctness + taste) | Tech Lead agent + human |
| 4 | Test | Run tests by tier (prod mandatory, wip skippable) | QA agent + CI |
| 5 | Docs | Update docs, CHANGELOG, README | Docs agent / human |
| 6 | Lint | Static checks, formatting | Lint tools + CI |
| 7 | Commit | Generate commit message, commit | Human / AI (per repo policy) |
| 8 | PR | Create PR, fill template, link issues | DevOps agent |
| 9 | CI/Bots | CI runs tests, bots review, wait for human merge | CI + human |

#### 2.2 team_patch (defined earlier)

```
RECEIVED → PLANNING → CODING → TESTING → REVIEWING → INTEGRATING → SUCCEEDED
                                   ↑          │            │
                                   └──────────┘            └→ HANDOFF
```

Five agents: `planner`, `coder`, `tester`, `reviewer`, `integrator`; artifacts are immutable and bound with `plan_hash`/`patch_hash`; budget is hard-isolated; only the three `TeamExecutor` methods are exposed externally.

---

### 3. Mapping principles

| # | Principle | Meaning |
|---|---|---|
| M1 | **Phase convergence, sub-state expansion** | The 9 ship-it steps do not map one-to-one onto team_patch phases; 3 steps are embedded as sub-states to avoid a state-machine explosion |
| M2 | **Every step emits an artifact** | Every ship-it step must produce a hashable, bindable artifact, otherwise it is not auditable |
| M3 | **Gates do not skip levels** | Any step failure may only fall back to the **immediately upstream sub-state**; no cross-phase jumps |
| M4 | **Human boundary unchanged** | "human always merges" is preserved; the endpoint of INTEGRATING is PR created + CI green, not merged |
| M5 | **CI goes through the bus** | Any CI call is an L4 action (`ci.trigger`), never a direct API call, guaranteeing trace + idempotency key |
| M6 | **Sub-states aggregate logs** | Sub-state transitions write `team_internal` decisions, aggregated into 2.G, to avoid a log explosion |

---

### 4. Step-by-step mapping (9 steps)

#### Step 1: Intent → `PLANNING`

| Dimension | Mapping |
|---|---|
| **team_patch phase** | `PLANNING` |
| **Responsible agent** | `planner` (PM/BA agent or Tech Lead agent) |
| **Input** | `PatchJob` (including the issue text, repo context, `required_capabilities`) |
| **Output artifacts** | `Intent` + `Plan` |
| **Sub-state** | none (PLANNING is itself the entry) |
| **Gates** | ① `Intent.acceptance_criteria` non-empty; ② `Plan.target_files` non-empty and present in the repo; ③ estimated diff ≤ `template.diff_size_cap`; ④ `Plan.strategy ∈ {minimal, refactor, test_first}` |
| **Failure action** | `PlanRejected(reason)` → `JobResult(failed)`, no retry (the planner retry limit of 1 applies only to token trimming) |
| **Decision log** | `team_internal: PLANNING→CODING` `{intent_hash, plan_hash, target_files, est_diff}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Intent` confirmation; the human review matrix output by battlestar-devteam's PM/BA agent takes effect here |

**`Intent` artifact (new):**

```
Intent {
  intent_id: ULID
  issue_ref: object_ref
  problem_statement: string        // why the change
  acceptance_criteria: [string]    // acceptance criteria
  out_of_scope: [string]           // explicitly not doing
  constraints: {perf, security, compat}
  version: int
  hash: sha256
}
```

**Key constraint:** `Intent.acceptance_criteria` is the **sole basis** for `tester` to generate tests; `out_of_scope` is the basis for `reviewer` to reject scope creep.

---

#### Step 2: Rebase → `CODING.REBASING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `REBASING` of `CODING` |
| **Responsible agent** | `coder` (DevOps sub-skill) + `planner` (conflict strategy confirmation) |
| **Input** | `Plan` + current branch + `main` HEAD |
| **Output artifact** | `RebaseReport` |
| **Sub-state transition** | `PLANNING → CODING.REBASING → CODING.EDITING` |
| **Gates** | ① conflicting files ⊆ `Plan.target_files` (otherwise return to PLANNING to extend the plan); ② post-rebase `base_ref` = latest commit on `main`; ③ no unresolved conflict markers |
| **Failure action** | conflicts exceed `max_conflict_files` (default 5) → `HandoffRequest(team_review)` or failure; rebase failure → return to `REBASING` and retry once |
| **Resource locks** | `ship:rebase` (mutual exclusion) + `repo:…:branch:main` (read-only check) |
| **Decision log** | `team_internal: REBASING→EDITING` `{base_sha, conflicts_resolved[], rebase_report_hash}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Rebase`; battlestar-devteam's `ship:rebase` lock takes effect here |

**`RebaseReport` artifact (new):**

```
RebaseReport {
  rebase_id: ULID
  from_sha: string
  to_sha: string
  conflicts: [{file, resolution: ours|theirs|manual, strategy}]
  conflict_count: int
  resolved_by: agent_role
  hash: sha256
}
```

**Why a sub-state rather than a standalone phase:** rebase is a **preparatory action** of the coder and produces no deliverable artifact; making it a standalone phase would add a meaningless node to the state machine. A sub-state preserves observability without increasing the phase count.

---

#### Step 3: Review (pre-review) → `REVIEWING.PRE_REVIEWING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `PRE_REVIEWING` of `REVIEWING` |
| **Responsible agent** | `reviewer` (Tech Lead agent, **a different model from coder**) |
| **Input** | `Plan` + `Patch` (draft) + `Intent.acceptance_criteria` |
| **Output artifact** | `PreReviewReport` |
| **Sub-state transition** | `CODING.EDITING → REVIEWING.PRE_REVIEWING → TESTING` (or back to `CODING.EDITING`) |
| **Gates** | ① `patch_hash` matches; ② `PreReviewReport.verdict ≠ block`; ③ scope check: modified files ⊆ `Plan.target_files`; ④ `Intent.out_of_scope` untouched |
| **Failure action** | `request_changes` → return to `CODING.EDITING` with `violations[]`; `block` → `JobResult(failed)`; `coder_round++`, exceeding `max_coder_rounds=3` → `HANDOFF(team_review)` |
| **Dual model** | `reviewer.model_id ≠ coder.model_id`; record `model_pair` |
| **Decision log** | `team_internal: PRE_REVIEWING→TESTING` `{patch_hash, verdict, violations[], model_pair}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Review`; battlestar-devteam's "correctness + taste" review lands here |

**`PreReviewReport` artifact (new):**

```
PreReviewReport {
  patch_hash: sha256
  reviewer_model: string
  coder_model: string
  checks: [{name, status, detail}]
  scope_check: {passed: bool, out_of_scope_touched: [string]}
  violations: [{rule, severity, file, line}]
  verdict: approve | request_changes | block
  hash: sha256
}
```

**Why pre-review comes before testing:** testing is expensive (CI time + tokens), pre-review is cheap (one LLM call). Pre-review filters obvious problems first, then tests run, which follows ship-it's "Review → Test" order and also matches cost optimization.

---

#### Step 4: Test → `TESTING`

| Dimension | Mapping |
|---|---|
| **team_patch phase** | `TESTING` |
| **Responsible agent** | `tester` (QA agent) |
| **Input** | `Patch` + `PreReviewReport` + `Intent.acceptance_criteria` |
| **Output artifact** | `TestReport` |
| **Sub-state** | none (TESTING is itself the phase) |
| **Gates** | ① `TestReport.patch_hash` matches; ② `passed = true`; ③ `coverage_delta ≥ -0.02`; ④ no `real_failure` (flaky is marked separately); ⑤ CI completes within `ci_timeout=15m` |
| **Failure action** | `real_failure` → return to `CODING.EDITING` with `failures[]`; `timeout` → retry CI once; `coverage_drop` → return to `CODING.EDITING`; flaky → mark and continue |
| **CI call** | Goes through the bus `ci.trigger`, produces an action_key, recorded in trace |
| **Decision log** | `team_internal: TESTING→REVIEWING` `{patch_hash, passed, failures[], ci_run_id, coverage_delta}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Test`; battlestar-devteam's prod/wip tiers are decided here by `template.test_tier` |

**`TestReport` artifact:** see Appendix A.

**Tier mapping:**

| battlestar-devteam tier | `template.test_tier` | tester behavior |
|---|---|---|
| prod | `full` | must run the full suite; `ci_timeout` 15m |
| wip | `fast` | run only affected modules; `ci_timeout` 5m, mark flaky and continue on timeout |

---

#### Step 5: Docs → `CODING.DOCUMENTING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `DOCUMENTING` of `CODING` (may run in parallel or serially with `EDITING`) |
| **Responsible agent** | `coder` (docs sub-skill) or a standalone `docs_agent` (if registered) |
| **Input** | `Patch` + `Plan` + repo doc conventions |
| **Output artifact** | `DocsPatch` (may be merged into `Patch`, or standalone) |
| **Sub-state transition** | `TESTING → CODING.DOCUMENTING → REVIEWING.FINAL_REVIEWING` (see note) |
| **Gates** | ① if `Patch` touches a public API/CLI → docs must be updated; ② `DocsPatch.diff_hash` bound to the main `patch_hash`; ③ no spelling/link check errors |
| **Failure action** | docs missing while a public API changed → `block` (return to `CODING.EDITING`); link errors → auto-fix then retry once |
| **Decision log** | `team_internal: TESTING→DOCUMENTING→FINAL_REVIEWING` `{docs_required, docs_patch_hash, links_checked}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Docs`; battlestar-devteam's CHANGELOG/README updates are enforced here |

**Why Docs comes after Test:** testing may change the API surface (for example, a fix changes a signature), so docs must be updated after tests stabilize; otherwise docs are written against the old signature. This is consistent with ship-it's "Test → Docs" order.

**`DocsPatch` artifact (new):**

```
DocsPatch {
  docs_patch_id: ULID
  main_patch_hash: sha256       // binds the main patch
  files: [{path, change_type}]
  links_checked: int
  public_api_touched: bool
  hash: sha256
}
```

---

#### Step 6: Lint → `REVIEWING.FINAL_REVIEWING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `FINAL_REVIEWING` of `REVIEWING` (separate from pre-review) |
| **Responsible agent** | `reviewer` (toolchain + LLM second pass) |
| **Input** | `Patch` + `TestReport` + `DocsPatch` |
| **Output artifact** | `LintReport` |
| **Sub-state transition** | `DOCUMENTING → FINAL_REVIEWING → INTEGRATING.COMMITTING` |
| **Gates** | ① lint all green; ② format check passes; ③ security scan (SAST) has no `critical`; ④ `LintReport.patch_hash` matches |
| **Failure action** | format errors → auto-fix (`coder` performs the `format` action) then re-run; SAST `critical` → `block`, `JobResult(failed, security_block)` |
| **Decision log** | `team_internal: FINAL_REVIEWING→COMMITTING` `{lint_status, sast_findings[], auto_fixes_applied}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Lint`; battlestar-devteam's lint tools are mounted here |

**`LintReport` artifact (new):**

```
LintReport {
  patch_hash: sha256
  linters: [{name, version, status, errors: int}]
  formatter: {name, applied: bool}
  sast: {findings: [{type, severity, file, line}]}
  passed: bool
  hash: sha256
}
```

**Why Lint belongs in final review rather than pre-review:** lint depends on the final diff (including docs), and format auto-fixes change the diff; placing it before pre-review would make `patch_hash` churn repeatedly. In final review the hash is stable and review is done in one pass.

---

#### Step 7: Commit → `INTEGRATING.COMMITTING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `COMMITTING` of `INTEGRATING` |
| **Responsible agent** | `integrator` (DevOps agent) |
| **Input** | all artifacts (`Plan`, `Patch`, `TestReport`, `DocsPatch`, `LintReport`) |
| **Output artifact** | `CommitRef` |
| **Sub-state transition** | `FINAL_REVIEWING → COMMITTING → PR_OPENING` |
| **Gates** | ① all upstream artifact `hash` bindings consistent; ② commit message conforms to repo convention (Conventional Commits); ③ no `Co-authored-by` conflict; ④ signature (if the repo requires GPG) |
| **Failure action** | signing failure → retry once; non-conforming message → auto-generate then retry; artifact hash mismatch → `stale_input`, return to `FINAL_REVIEWING` |
| **Decision log** | `team_internal: COMMITTING→PR_OPENING` `{commit_sha, message_hash, signed}` |
| **Alignment with ship-it** | Corresponds to ship-it's `Commit`; battlestar-devteam's "AI-generated commit message" policy takes effect here |

**`CommitRef` artifact (new):**

```
CommitRef {
  commit_sha: string
  parent_sha: string
  message: string
  message_hash: sha256
  signed: bool
  authored_by: agent_role
  co_authors: [string]
  patch_hash: sha256           // binding
  hash: sha256
}
```

**Key constraint:** `CommitRef.patch_hash` must equal the current `Patch.diff_hash`; otherwise the diff was tampered with after commit, and `integrator` must reject and fall back.

---

#### Step 8: PR → `INTEGRATING.PR_OPENING` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `PR_OPENING` of `INTEGRATING` |
| **Responsible agent** | `integrator` |
| **Input** | `CommitRef` + `Intent` + `Plan` |
| **Output artifact** | `PR` |
| **Sub-state transition** | `COMMITTING → PR_OPENING → AWAITING_CI` |
| **Gates** | ① PR template fields complete (description, test plan, linked issue); ② `Intent.acceptance_criteria` mapped to the PR checklist; ③ no auto-merge (human always merges); ④ risk = `irreversible` → trigger 2.F approval |
| **Failure action** | template missing → auto-fill then retry; PR creation API failure → retry 3 times (exponential backoff); approval not granted → `blocked_on_approval` (does not hold a worker) |
| **Decision log** | `team_internal: PR_OPENING→AWAITING_CI` `{pr_number, pr_url, approval_id?}` |
| **Alignment with ship-it** | Corresponds to ship-it's `PR`; battlestar-devteam's "human always merges" is enforced here |

**`PR` artifact (new):**

```
PR {
  pr_number: int
  pr_url: string
  head_sha: string
  base_branch: string
  title: string
  body_hash: sha256
  linked_issues: [object_ref]
  checklist: [{item, checked}]
  approval_id: ULID|null      // if approval is triggered
  hash: sha256
}
```

**Approval binding:** if `PR` triggers 2.F approval, `approval.context_hash` = `PR.body_hash + CommitRef.patch_hash`; if the diff changes after approval, the approval is invalidated.

---

#### Step 9: CI/Bots → `INTEGRATING.AWAITING_CI` (sub-state)

| Dimension | Mapping |
|---|---|
| **team_patch phase** | sub-state `AWAITING_CI` of `INTEGRATING` |
| **Responsible agent** | `integrator` + external bots (reviewer bot, security bot) |
| **Input** | `PR` + `CommitRef` |
| **Output artifacts** | `CIStatus` + final `JobResult` |
| **Sub-state transition** | `PR_OPENING → AWAITING_CI → SUCCEEDED` (or `HANDOFF`/`FAILED`) |
| **Gates** | ① CI all green; ② bots have no `block`-level comments; ③ no merge conflict (`base_branch` has not advanced); ④ human merge (**not automatic**) |
| **Failure action** | CI red → return to `CODING.EDITING` (with `CIStatus.failures[]`); bot `block` → return to `FINAL_REVIEWING`; merge conflict → return to `REBASING`; human rejection → `JobResult(failed, human_rejected)` |
| **Decision log** | `team_internal: AWAITING_CI→SUCCEEDED` `{ci_status, bot_findings[], human_merge_sha}` |
| **Alignment with ship-it** | Corresponds to ship-it's `CI/Bots`; battlestar-devteam's autopilot runs here as a parallel background-tier task |

**`CIStatus` artifact (new):**

```
CIStatus {
  pr_number: int
  head_sha: string
  checks: [{name, status, duration, url}]
  bot_reviews: [{bot, verdict, findings[]}]
  all_green: bool
  hash: sha256
}
```

**Key constraint:** `AWAITING_CI` is the **only sub-state allowed to wait for a long time**; it does not occupy a worker slot (`blocked_on_ci` is counted separately), consistent with the `blocked` semantics of A-1.

---

### 5. Artifact contract summary

| Artifact | Produced at step | Binding | Downstream consumers |
|---|---|---|---|
| `Intent` | 1 | `intent_hash` | `planner`, `tester`, `reviewer`, `integrator` |
| `Plan` | 1 | `plan_hash` | `coder`, `reviewer` |
| `RebaseReport` | 2 | `rebase_report_hash` | `coder`, `integrator` |
| `Patch` | 2/3 | `patch_hash` | `tester`, `reviewer`, `integrator` |
| `PreReviewReport` | 3 | `patch_hash` | `tester`, `integrator` |
| `TestReport` | 4 | `patch_hash` | `reviewer`, `integrator` |
| `DocsPatch` | 5 | `main_patch_hash` | `reviewer`, `integrator` |
| `LintReport` | 6 | `patch_hash` | `integrator` |
| `CommitRef` | 7 | `patch_hash` | `integrator` |
| `PR` | 8 | `commit_sha` | `integrator`, human |
| `CIStatus` | 9 | `head_sha` | `integrator`, human |

**I14 invariant:** when any artifact is consumed downstream, its binding hash must match the current upstream artifact; otherwise return `stale_input` and fall back to the most recent valid state.

---

### 6. State machine transition table

| From | To | Trigger | Artifact | Gate |
|---|---|---|---|---|
| `RECEIVED` | `PLANNING` | job admission | — | `required_capabilities` match |
| `PLANNING` | `CODING.REBASING` | `Plan` valid | `Intent`, `Plan` | 4 gates (see 4.1) |
| `CODING.REBASING` | `CODING.EDITING` | rebase succeeded | `RebaseReport` | conflicts ⊆ target_files |
| `CODING.EDITING` | `REVIEWING.PRE_REVIEWING` | patch generated | `Patch` | diff valid, no secret |
| `REVIEWING.PRE_REVIEWING` | `TESTING` | pre-review passed | `PreReviewReport` | verdict ≠ block |
| `REVIEWING.PRE_REVIEWING` | `CODING.EDITING` | pre-review rejected | `PreReviewReport.violations` | `coder_round++` |
| `TESTING` | `CODING.EDITING` | tests failed | `TestReport.failures` | `coder_round++` |
| `TESTING` | `CODING.DOCUMENTING` | tests passed | `TestReport` | passed=true |
| `CODING.DOCUMENTING` | `REVIEWING.FINAL_REVIEWING` | docs done | `DocsPatch` | public API covered |
| `REVIEWING.FINAL_REVIEWING` | `INTEGRATING.COMMITTING` | lint passed | `LintReport` | no critical |
| `REVIEWING.FINAL_REVIEWING` | `CODING.EDITING` | lint failed | `LintReport` | retry after auto-fix |
| `INTEGRATING.COMMITTING` | `INTEGRATING.PR_OPENING` | commit succeeded | `CommitRef` | hash binding consistent |
| `INTEGRATING.PR_OPENING` | `INTEGRATING.AWAITING_CI` | PR created | `PR` | template complete |
| `INTEGRATING.PR_OPENING` | `blocked_on_approval` | risk=irreversible | `PR` | 2.F approval |
| `INTEGRATING.AWAITING_CI` | `SUCCEEDED` | CI green + human merge | `CIStatus` | all green |
| `INTEGRATING.AWAITING_CI` | `CODING.EDITING` | CI red | `CIStatus.failures` | `coder_round++` |
| `INTEGRATING.AWAITING_CI` | `REVIEWING.FINAL_REVIEWING` | bot block | `CIStatus.bot_reviews` | — |
| `INTEGRATING.AWAITING_CI` | `CODING.REBASING` | merge conflict | `CIStatus` | — |
| any | `HANDOFF` | rounds/budget exceeded or internal block | — | `max_handoffs` |
| any | `FAILED` | unrecoverable | — | write DLQ |

**Fallback limits:** `coder_round` at most 3; exceeding it → `HANDOFF(team_review)` or `FAILED`. `rebase_retry` at most 1. `ci_retry` at most 1.

---

### 7. New decision log stages

| stage | reason_code | inputs |
|---|---|---|
| `team_internal` | `planning_done` | `{intent_hash, plan_hash, target_files, est_diff}` |
| `team_internal` | `rebasing_done` | `{base_sha, conflicts_resolved, rebase_report_hash}` |
| `team_internal` | `pre_review_done` | `{patch_hash, verdict, model_pair}` |
| `team_internal` | `testing_done` | `{patch_hash, passed, failures, ci_run_id, coverage_delta}` |
| `team_internal` | `docs_done` | `{docs_required, docs_patch_hash, links_checked}` |
| `team_internal` | `lint_done` | `{lint_status, sast_findings, auto_fixes}` |
| `team_internal` | `commit_done` | `{commit_sha, message_hash, signed}` |
| `team_internal` | `pr_opened` | `{pr_number, pr_url, approval_id}` |
| `team_internal` | `ci_done` | `{ci_status, bot_findings, human_merge_sha}` |
| `team_internal` | `stage_failed` | `{stage, reason, retry_count}` |
| `team_internal` | `handoff_triggered` | `{from, to, reason, context_hash}` |
| `team_internal` | `budget_realloc` | `{from_agent, to_agent, amount, reason}` |

**Aggregation rule:** every `team_internal` record carries `job_id` + `correlation_id`; the 2.G view collapses by default to "stage + result" and expands to show artifact hashes.

---

### 8. Failure and fallback semantics

| Failure type | Fall back to | Retry limit | Terminal state |
|---|---|---|---|
| `PlanRejected` | — | 0 | `FAILED` |
| `RebaseConflict > 5` | — | 0 | `HANDOFF(team_review)` |
| `RebaseFailed` | `CODING.REBASING` | 1 | `FAILED` |
| `PreReview block` | — | 0 | `FAILED` |
| `PreReview request_changes` | `CODING.EDITING` | 3 | `HANDOFF` |
| `TestReport.real_failure` | `CODING.EDITING` | 3 | `HANDOFF` |
| `TestReport.timeout` | `TESTING` | 1 | `FAILED` |
| `DocsMissing` (public API) | `CODING.EDITING` | 2 | `FAILED` |
| `LintCritical` | — | 0 | `FAILED` |
| `CommitSignFailed` | `COMMITTING` | 1 | `FAILED` |
| `PRTemplateMissing` | `PR_OPENING` | 1 | `FAILED` |
| `CI red` | `CODING.EDITING` | 3 | `HANDOFF` |
| `Bot block` | `FINAL_REVIEWING` | 2 | `FAILED` |
| `MergeConflict` | `CODING.REBASING` | 1 | `FAILED` |
| `HumanRejected` | — | 0 | `FAILED` |
| `BudgetExceeded` | — | 0 | `FAILED` |
| `StaleInput` | most recent valid state | 1 | `FAILED` |

**Poison job:** the same `job_id` with 2 consecutive `FAILED` → enters the team DLQ + global DLQ, marked `poison`, team restarts.

---

### 9. Configuration skeleton

```yaml
team_patch:
  agents:
    planner:   {model: local-7b,  budget_pct: 0.15, max_tokens: 4000}
    coder:     {model: local-7b,  budget_pct: 0.40, max_tokens: 8000}
    tester:    {model: none,      budget_pct: 0.20}
    reviewer:  {model: paid-mini, budget_pct: 0.20, independent: true}
    integrator:{model: local-7b,  budget_pct: 0.05}

  limits:
    max_coder_rounds:     3
    max_rebase_retries:   1
    max_ci_retries:       1
    max_conflict_files:   5
    max_planner_retries:  1
    ci_timeout:           15m
    diff_size_cap:        400
    coverage_drop_threshold: 0.02

  internal_gates:
    scope_creep:        reject
    secret_leak:        block
    protected_path:     block
    dual_model_review:  true
    docs_required_on_public_api: true
    human_always_merges: true

  budget:
    reserve_pct:   0.10
    realloc_by:    integrator

  ship_it:
    rebase_lock:        ship:rebase
    test_tier:
      prod: full
      wip:  fast
    commit:
      conventional:     true
      sign:             true
    pr:
      template_fields:  [description, test_plan, linked_issue]
      auto_merge:       false
```

#### 9.1 Cost-tiered model routing: draft locally, verify on the API

The expensive model is spent on judgement, not on typing. **Generation is token-heavy and error-tolerant; verification is token-light and error-critical.** Route each stage to the tier that matches that asymmetry — a local LLM produces the first draft, an API LLM runs QA, tests and the improvement instruction.

| Stage | Agent | Tier | Token profile | Why this tier |
|---|---|---|---|---|
| Intent / plan | `planner` | `local-7b` | small, once | Short output; a bad plan is caught in pre-review before any code exists |
| First draft and revisions | `coder` | `local-7b` | **largest volume** (files in, diff out, ×3 rounds) | A bad draft costs one `coder_round`, not a merge |
| Test execution | `tester` | none (CI) | — | Compute, not tokens |
| Pre-review of the draft | `reviewer` | `paid-mini` | small (Plan + diff) | Cheapest possible gate on draft quality |
| QA triage of failures | `tester` + `reviewer` | `paid-mini` | small, per failure set | Deciding which failure is real, flaky or environmental is exactly where a weak model burns rounds |
| Final review and lint reading | `reviewer` | `paid-mini`; `paid-pro` for security | small | Last gate before a human merge |
| Commit / PR | `integrator` | `local-7b` | tiny | Mechanical, contract-checked by hashes |

**Rules:**

- **The draft tier never approves its own work.** `reviewer.model_id ≠ coder.model_id` (I18, §19.2) is a quality requirement that this policy also turns into a cost argument: the cheap model does the volume, the paid model does the gate.
- **Iterate on the cheap tier, direct on the expensive tier.** The paid reviewer emits `blocking_reasons` (≤ 5 items, ≤ 200 characters, §20.2) — that is what the local coder consumes on its next round, so every paid token buys one cheap round instead of being spent generating.
- **Escalate generation only on evidence**, never by default: `coder_round` reaching `max_coder_rounds − 1` without convergence, a `security` label on the `Intent`, or a patch on a protected path → move `coder` to `paid-mini` for the final round rather than looping a local model that is not converging.
- **Cap draft size, not draft effort.** `diff_size_cap: 400` keeps a local draft reviewable; an oversized job is split by the `planner` instead of being generated in one shot.
- **Never tier down a security gate.** `security_reviewer` stays `paid-pro` with `no_downgrade: true` (§19.1).

```yaml
  cost_policy:
    draft_tier:      local        # coder, planner, integrator, docs
    verify_tier:     paid-mini    # pre-review, QA triage, correctness/architecture
    security_tier:   paid-pro     # never downgraded
    escalate_draft_when:
      - coder_round >= max_coder_rounds - 1
      - intent.labels contains "security"
      - patch touches protected_path
    max_draft_rounds:    3
    verify_feedback_cap: {items: 5, chars: 200}
```

**Worked example** (illustrative unit prices, not a quote): a job with a 400-line diff, three draft rounds and one review pass — the local draft consumes roughly 3 × (8k in / 2k out) at zero API cost, while the QA pass costs about 1 × (3k in / 600 out) on `paid-mini` plus one security pass on `paid-pro`. The paid spend lands on the ~4k tokens of judgement, not on the ~30k tokens of generation. Substitute your own prices; the ratio, not the total, is the point.

**Three non-negotiables:**

1. **A local draft is never merged — and never reaches the approval gate — without an API-tier `ReviewVerdict` bound to its `patch_hash`.**
2. **`TestReport` decides, not review prose.** Cheap QC of expensive work is allowed; expensive QC of cheap work is what this policy forbids.
3. **Cost savings never justify skipping a gate.** If the budget runs out the job takes `FAILED` or `HANDOFF`; it does not downgrade `security_reviewer` (§19.1).

---

### 10. Acceptance criteria

| # | Check | Pass condition |
|---|---|---|
| AC-1 | Artifact binding | after modifying `Patch`, `TestReport` is rejected (`stale_input`) |
| AC-2 | Information isolation | `coder` cannot see the issue text, only `Plan` |
| AC-3 | Idempotency | the same round of `coder` retry produces no new diff |
| AC-4 | Budget isolation | `coder` exceeding its quota does not borrow `planner`'s budget |
| AC-5 | Fallback limit | the 4th `coder` round triggers `HANDOFF` or `FAILED` |
| AC-6 | Dual-model review | `reviewer.model_id ≠ coder.model_id` |
| AC-7 | CI through the bus | `tester` calling CI produces a `ci.trigger` trace + action_key |
| AC-8 | Rebase lock | two jobs cannot rebase the same branch at the same time |
| AC-9 | Docs enforcement | public API change without docs update → `block` |
| AC-10 | Lint ordering | lint runs after docs, `patch_hash` is stable |
| AC-11 | Commit binding | `CommitRef.patch_hash ≠ Patch.diff_hash` → reject |
| AC-12 | No auto-merge | after `PR` creation the state is `AWAITING_CI`, not `SUCCEEDED` |
| AC-13 | Approval binding | `PR.body_hash` changes → approval invalidated |
| AC-14 | CI blocking holds no slot | during `AWAITING_CI` a worker can take other jobs |
| AC-15 | Poison job isolation | 2 consecutive failures enter the DLQ without affecting other jobs |
| AC-16 | Replay safety | `audit` replay does not re-run agents, it only rebuilds internal state |
| AC-17 | Decision chain complete | `correlation_id` exposes all 9 sub-states from firewall to merge |
| AC-18 | Autopilot observable | autopilot jobs go through the same bus and emit `team_internal` decisions |

---

### 11. Integration with the overall architecture

| Mechanism | How it shows up in the ship-it mapping |
|---|---|
| **P3 boundary** | synchronous RPC between agents inside the team; externally only the bus (`ci.trigger`, `handoff.requested`, `mutation.proposed`) |
| **2.A replay** | `audit` replay rebuilds the 9 sub-states without re-running agents; `re-execute` produces a new `lease_id` |
| **2.B mutation ledger** | `CommitRef` and `PR` enter the ledger; `push` is compensatable (`git revert`), `merge` is irreversible |
| **2.C scoring** | `job.team_budget_cap` comes from `risk_score.cost_ratio`; `priority_score` decides which team slot it enters |
| **2.D resource locks** | `ship:rebase` mutual exclusion; `repo:…:branch:main` protects main; `repo:…:pr:{n}` protects the PR |
| **2.E cost** | aggregated by `(template_id, agent_role)`; `reviewer` using `paid-mini` is the cost hotspot |
| **2.F approval** | `PR` triggers approval; `context_hash = PR.body_hash + CommitRef.patch_hash`; human always merges |
| **2.G decisions** | 9 sub-states + 12 `reason_code` values; chained by `correlation_id` |
| **A-4.3 contract** | implement only `canHandle/capacity/health/execute/cancel`; the 9 internal sub-states stay encapsulated |
| **A-4.4 lease** | lease is refreshed on sub-state transitions; `AWAITING_CI` uses a long lease (TTL 30m) + heartbeat |
| **A-4.5 handoff** | `HANDOFF(team_review)` triggers when `coder_round` or `rebase conflict` limits are exceeded |
| **I14 artifact binding** | all 11 artifacts carry a `hash`; verified before downstream consumption |

---

### 12. Implementation path

#### Phase 1 — read-only observability (2 weeks)

- Add `docs/report.md` (this file) to `battlestar-devteam`.
- Wrap the existing 9 ship-it steps as `team_internal` decision records, **without changing behavior**.
- Register the three teams `team_code`, `team_review`, `team_autopilot` + the corresponding `worker_class`.
- Verification: given a PR, one can answer "which sub-states it passed through, who made the decision in each sub-state, and why it is stuck".

#### Phase 2 — routing takeover (2–4 weeks)

- New jobs use capability routing; old jobs keep the original path; A/B comparison.
- Enable the `ship:rebase` lock and the `repo:…:pr:{n}` lock.
- Enable `context_hash` approval binding (first for `high`/`critical`).

#### Phase 3 — internal contract explicitization (4–6 weeks)

- Map ship-it's Review/Test/Lint onto `PreReviewReport`/`TestReport`/`LintReport`, with hashed artifacts.
- Enable dual-model review (`coder=local-7b`, `reviewer=paid-mini`).
- Migrate Autopilot into `team_autopilot` background-tier, through the same bus.

#### Phase 4 — spill and scale-out (ongoing)

- Enable spillback, circuit breaker, fair share.
- Tune `route_score` weights and team slot caps based on the decision log.
- Calibrate 2.E cost estimates by `(template_id, agent_role)`.

---

### Appendix A: Artifact schemas

#### A.1 `Intent`

```json
{
  "intent_id": "ULID",
  "issue_ref": "repo:battlestar-devteam#123",
  "problem_statement": "string",
  "acceptance_criteria": ["string"],
  "out_of_scope": ["string"],
  "constraints": {"perf": "string", "security": "string", "compat": "string"},
  "version": 1,
  "hash": "sha256"
}
```

#### A.2 `Plan`

```json
{
  "plan_id": "ULID",
  "intent_id": "ULID",
  "target_files": [{"path": "string", "reason": "string", "expected_change": "string"}],
  "strategy": "minimal | refactor | test_first",
  "risk_notes": ["string"],
  "context_blocks": [{"source": "string", "content_hash": "sha256", "tokens": 0}],
  "version": 1,
  "hash": "sha256"
}
```

#### A.3 `RebaseReport`

```json
{
  "rebase_id": "ULID",
  "from_sha": "string",
  "to_sha": "string",
  "conflicts": [{"file": "string", "resolution": "ours|theirs|manual", "strategy": "string"}],
  "conflict_count": 0,
  "resolved_by": "string",
  "hash": "sha256"
}
```

#### A.4 `Patch`

```json
{
  "patch_id": "ULID",
  "plan_id": "ULID",
  "base_ref": "string",
  "head_ref": "string",
  "diff": "unified_diff",
  "diff_hash": "sha256",
  "files_touched": ["string"],
  "lines_added": 0,
  "lines_removed": 0,
  "coder_round": 0,
  "version": 1
}
```

#### A.5 `PreReviewReport`

```json
{
  "patch_hash": "sha256",
  "reviewer_model": "string",
  "coder_model": "string",
  "checks": [{"name": "string", "status": "string", "detail": "string"}],
  "scope_check": {"passed": true, "out_of_scope_touched": ["string"]},
  "violations": [{"rule": "string", "severity": "string", "file": "string", "line": 0}],
  "verdict": "approve | request_changes | block",
  "hash": "sha256"
}
```

#### A.6 `TestReport`

```json
{
  "patch_id": "ULID",
  "patch_hash": "sha256",
  "tests_run": [{"name": "string", "status": "string", "duration": 0}],
  "coverage_delta": 0.0,
  "failures": [{"test": "string", "error": "string", "stack_hash": "sha256"}],
  "flaky": ["string"],
  "ci_run_id": "string",
  "passed": true,
  "hash": "sha256"
}
```

#### A.7 `DocsPatch`

```json
{
  "docs_patch_id": "ULID",
  "main_patch_hash": "sha256",
  "files": [{"path": "string", "change_type": "string"}],
  "links_checked": 0,
  "public_api_touched": true,
  "hash": "sha256"
}
```

#### A.8 `LintReport`

```json
{
  "patch_hash": "sha256",
  "linters": [{"name": "string", "version": "string", "status": "string", "errors": 0}],
  "formatter": {"name": "string", "applied": true},
  "sast": {"findings": [{"type": "string", "severity": "string", "file": "string", "line": 0}]},
  "passed": true,
  "hash": "sha256"
}
```

#### A.9 `CommitRef`

```json
{
  "commit_sha": "string",
  "parent_sha": "string",
  "message": "string",
  "message_hash": "sha256",
  "signed": true,
  "authored_by": "string",
  "co_authors": ["string"],
  "patch_hash": "sha256",
  "hash": "sha256"
}
```

#### A.10 `PR`

```json
{
  "pr_number": 0,
  "pr_url": "string",
  "head_sha": "string",
  "base_branch": "main",
  "title": "string",
  "body_hash": "sha256",
  "linked_issues": ["string"],
  "checklist": [{"item": "string", "checked": true}],
  "approval_id": "ULID|null",
  "hash": "sha256"
}
```

#### A.11 `CIStatus`

```json
{
  "pr_number": 0,
  "head_sha": "string",
  "checks": [{"name": "string", "status": "string", "duration": 0, "url": "string"}],
  "bot_reviews": [{"bot": "string", "verdict": "string", "findings": ["string"]}],
  "all_green": true,
  "hash": "sha256"
}
```

---

### Appendix B: Event catalog

| Event | Emitted when | Consumer |
|---|---|---|
| `team.rebase.requested` | `REBASING` starts | `coder` |
| `ci.trigger` | `TESTING` / `AWAITING_CI` | L4 CI trigger |
| `mutation.proposed` | `PR_OPENING` creates the PR | 2.B mutation ledger |
| `approval.requested` | `PR_OPENING` risk=irreversible | 2.F approval gate |
| `handoff.requested` | `coder_round` exceeded / `rebase conflict` exceeded | A-4.5 handoff protocol |
| `team.health.changed` | circuit breaker state change | A-4.8 |
| `team_internal.*` | every sub-state transition | 2.G decision log (aggregated) |

---

### Appendix C: Glossary

| Term | Meaning |
|---|---|
| **ship-it** | the 9-step release pipeline of battlestar-devteam |
| **team_patch** | the agentic coding team defined earlier (5 agents + internal state machine) |
| **sub-state** | a state internal to a team_patch phase (e.g. `CODING.REBASING`) |
| **artifact binding** | a downstream artifact carries the upstream hash to prevent stale input (I14) |
| **human always merges** | battlestar-devteam governance rule: the final merge is performed by a human |
| **dual-model review** | coder and reviewer use different models to reduce same-origin bias |
| **context hash** | `context_hash` binds the diff/cost/impact at approval time (2.F) |
| **spillback** | when team slots are full the job returns to the global queue, never silently dropped (I11) |
| **lease** | the TTL-bound execution right a worker obtains when pulling a job (A-4.4) |
| **poison job** | a job whose repeated failures destabilize the team, isolated into the DLQ |

---

**End of Part I.**

> **How to use this part:** save the file as `battlestar-devteam/docs/report.md` and use it as the team-internal reference during the read-only observability of phase 1; from phase 2 onward use it as the schema basis for the decision log. The independent review team and the `ship-it → team_patch` sequence diagram (with approval gates and the CI feedback loop) follow in Part II.

---

## Part II — End-to-end sequence and the `team_review` contract

*§13–§24, Appendices D–E*

> Part II continues Part I. This part adds two things: (1) the **end-to-end sequence** (webhook → firewall → route → the nine `team_patch` sub-states → handoff → `team_review` → approval → merge), including the CI feedback loop; and (2) the **complete contract of the independent `team_review` team**.

---

### 13. End-to-end sequence

#### 13.1 Overview (ASCII)

```
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────────┐   ┌────────────┐   ┌──────────┐
│ Webhook  │──►│ A-2      │──►│ Global   │──►│ A-4.2 route  │──►│ team_patch │──►│ approval │
│ (L2)     │   │ Firewall │   │ queue(A-1)│  │ (capability) │   │ (9 states) │   │ gate 2.F │
└──────────┘   └──────────┘   └──────────┘   └──────┬───────┘   └─────┬──────┘   └────┬─────┘
                                                    │                 │                │
                                                    │                 ▼                │
                                                    │          ┌──────────────┐        │
                                                    │          │ team_review  │        │
                                                    │          │ (independent)│        │
                                                    │          └──────┬───────┘        │
                                                    │                 │                │
                                                    │                 ▼                │
                                                    │          ┌──────────────┐        │
                                                    └─────────►│ human merge  │◄───────┘
                                                               │ (maintainer) │
                                                               └──────────────┘
```

#### 13.2 Phase A: inbound and admission

```
Webhook (L2) ──► TypedEvent ──► L3 bus
                                   │
                                   ▼
                            A-2 Firewall
                            ├─ dedup_key = (source, object_ref, event_type, payload_hash, window_id)
                            ├─ HIT  → decision: firewall.reject(duplicate)
                            └─ MISS → persist key → A-1 global queue
                                   │
                                   ▼
                            A-1 global queue (tier = critical | standard | background)
                                   │
                                   ▼
                            A-3 priority_score = 0.45×sla + 0.35×dep + 0.20×wait
                                   │
                                   ▼
                            A-4.2 route_team
                            ├─ candidates = teams.filter(capabilities ⊇ required ∧ placement ∧ healthy ∧ depth<cap)
                            ├─ route_score = 0.40×least_loaded + 0.25×slo_slack + 0.20×cost + 0.10×affinity + 0.05×fair_share
                            └─ decision: route_team.routed {candidates, scores, chosen}
                                   │
                                   ▼
                            team_patch team slot (team_patch:standard)
```

**Key decision points:**

| Decision | reason_code | Observable fields |
| --- | --- | --- |
| Deduplicated reject | `firewall.duplicate` | `dedup_key, original_job_id` |
| Rate-limited reject | `firewall.rate_cap_exceeded` | `source_id, bucket_level` |
| Queue full | `firewall.queue_full` | `queue_depth, cap` |
| Capability gap | `route_team.no_capable_team` | `candidates: []` |
| Routed | `route_team.routed` | `chosen, route_score, fair_share` |

#### 13.3 Phase B: the nine `team_patch` sub-states

```
RECEIVED
   │
   ▼ decision: team_internal.planning_done
PLANNING ──► Intent + Plan
   │
   ▼ decision: team_internal.rebasing_done
CODING.REBASING ──► RebaseReport
   │
   ▼
CODING.EDITING ──► Patch
   │
   ▼ decision: team_internal.pre_review_done
REVIEWING.PRE_REVIEWING ──► PreReviewReport
   │ (request_changes)
   ├──────────────────────► CODING.EDITING (coder_round++)
   │ (approve)
   ▼ decision: team_internal.testing_done
TESTING ──► TestReport ──(ci.trigger over the bus)
   │ (real_failure)
   ├──────────────────────► CODING.EDITING (coder_round++)
   │ (passed)
   ▼ decision: team_internal.docs_done
CODING.DOCUMENTING ──► DocsPatch
   │
   ▼ decision: team_internal.lint_done
REVIEWING.FINAL_REVIEWING ──► LintReport
   │ (lint_fail)
   ├──────────────────────► CODING.EDITING (auto-fix)
   │ (passed)
   ▼ decision: team_internal.commit_done
INTEGRATING.COMMITTING ──► CommitRef
   │
   ▼ decision: team_internal.pr_opened
INTEGRATING.PR_OPENING ──► PR
   │ (risk = irreversible)
   ├──────────────────────► blocked_on_approval (2.F)
   │ (low/medium)
   ▼ decision: team_internal.ci_done
INTEGRATING.AWAITING_CI ──► CIStatus
   │ (ci_red)
   ├──────────────────────► CODING.EDITING (coder_round++)
   │ (bot_block)
   ├──────────────────────► REVIEWING.FINAL_REVIEWING
   │ (merge_conflict)
   ├──────────────────────► CODING.REBASING
   │ (all_green + human merge)
   ▼
SUCCEEDED
```

#### 13.4 Phase C: handoff to `team_review`

Trigger conditions (any one):

| Trigger | reason_code |
| --- | --- |
| `coder_round > 3` | `handoff.coder_rounds_exceeded` |
| `rebase conflict > 5` | `handoff.conflict_overflow` |
| `PreReview.block` | `handoff.pre_review_block` |
| `risk_level = high/critical` | `handoff.risk_escalation` |
| `PR` touches a protected path | `handoff.protected_path` |
| `Intent` carries the `security` label | `handoff.security_review_required` |

```
team_patch.integrator ──► handoff.requested {
  job_id, from_team: team_patch, to_team: team_review,
  context_bundle: {
    intent_hash, plan_hash, patch_hash,
    pre_review_report, test_report, docs_patch, lint_report,
    commit_ref, pr, ci_status,
    budget_consumed, coder_round
  },
  reason: enum
}
   │
   ▼
A-4.5 handoff protocol
├─ max_handoffs check (default 3)
├─ context_hash validation (diff_hash match)
├─ budget_consumed accumulation
└─ decision: handoff.accepted
   │
   ▼
team_review team slot (team_review:standard | team_review:critical)
```

---

### 14. The CI feedback loop

CI is not a one-way "run and forget" step; it is **two-way feedback**: `team_patch` triggers CI and the CI result feeds back into the `team_patch` state machine, while `team_review` also reads CI results.

#### 14.1 Loop diagram

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  team_patch.TESTING                                          │
│       │                                                     │
│       ▼ ci.trigger (L4 action, over the bus)                 │
│  L3 bus ──► L4 CI trigger ──► external CI                    │
│       ▲                          │                          │
│       │                          ▼                          │
│       │                    ci.finished (system event)        │
│       │                          │                          │
│       └──────────────────────────┘                          │
│       │                                                     │
│       ▼                                                     │
│  team_patch.tester parses → TestReport                       │
│       │                                                     │
│       ├─ passed → CODING.DOCUMENTING                         │
│       ├─ real_failure → CODING.EDITING (coder_round++)       │
│       └─ timeout → retry once → FAILED                       │
│                                                             │
│  team_patch.AWAITING_CI                                      │
│       │                                                     │
│       ▼ ci.status.poll (long lease TTL 30m + heartbeat)      │
│  CIStatus                                                    │
│       │                                                     │
│       ├─ all_green → wait for the human merge                │
│       ├─ ci_red → CODING.EDITING                             │
│       ├─ bot_block → FINAL_REVIEWING                         │
│       └─ merge_conflict → CODING.REBASING                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### 14.2 CI event contract

```
ci.finished {
  event_id, ci_run_id,
  job_id, patch_hash,           // binding
  status: success | failure | cancelled | timeout,
  checks: [{name, status, duration}],
  failures: [{test, error, stack_hash}],
  coverage_delta: float,
  flaky: [test_name]
}
```

**Idempotency:** `ci.finished` may be delivered more than once (CI retries); `tester` deduplicates on `(ci_run_id, patch_hash)` as the action_key.

#### 14.3 Feedback-loop caps

| Loop | Cap | Action on breach |
| --- | --- | --- |
| `TESTING → CODING.EDITING → TESTING` | `max_coder_rounds = 3` | `HANDOFF(team_review)` |
| `AWAITING_CI → CODING.EDITING → …` | same | same |
| `AWAITING_CI → FINAL_REVIEWING → …` | `max_bot_rounds = 2` | `FAILED` |
| `AWAITING_CI → REBASING → …` | `max_rebase_retries = 1` | `FAILED` |

**Why CI feedback is not a handoff:** a CI failure is a **fixable problem inside the same team** (change the code), not "give it to another team". Only round-cap breaches or risk escalation trigger a handoff.

---

### 15. `team_review` positioning and boundaries

#### 15.1 Positioning

| Dimension | Description |
| --- | --- |
| **What it is** | An independent, multi-perspective code review team |
| **What it is not** | Not a "longer review step" of `team_patch`, not an approval gate, not the merge executor |
| **Core value** | **Independence**: different models, different context, different perspectives, reducing same-source bias |
| **Input** | The `context_bundle` of a `handoff.requested` |
| **Output** | `ReviewVerdict` (approve / request_changes / block / escalate) |
| **Terminal point** | Pass → back to `team_patch` or straight to the approval gate; reject → feedback to `team_patch`; block → human intervention |

#### 15.2 Boundary with `team_patch`

| Dimension | `team_patch` | `team_review` |
| --- | --- | --- |
| Responsibility | Generate, revise, test, commit | Independent review, risk assessment, policy validation |
| Model | coder = `local-7b` | Every reviewer ≠ the coder model |
| Context | Reads `Plan` + file contents | Reads `Intent` + `Patch` + all upstream artifacts (including `TestReport`) |
| Budget | Generation cost | Review cost (usually lower, but independent models cost more) |
| May modify code | Yes | **No** (read-only, plus suggestions) |
| May hand off back | Receives review feedback | Initiates handoff back to `team_patch` |

**Key constraint (I15):** `team_review` **must not modify artifacts**; it may only produce a `ReviewVerdict` and, optionally, a suggested patch (`SuggestedPatch`, never a formal `Patch`).

#### 15.3 Boundary with the approval gate (2.F)

| Dimension | `team_review` | Approval gate (2.F) |
| --- | --- | --- |
| Decision-maker | Agent | Human (or a bot for low risk) |
| Basis | Technical correctness, security, policy | Risk level, reversibility, budget |
| Output | `ReviewVerdict` | `approval.granted/denied` |
| Timing | Before or after `PR` creation | After `PR` creation, before merge |

**Order:** `team_review` comes **before** the approval gate. Only a `team_review` `approve` enters the approval gate; `block` terminates immediately and never reaches it.

---

### 16. `team_review` roles and responsibilities

| Agent | Responsibility | Model | Budget share | Independence requirement |
| --- | --- | --- | --- | --- |
| `intake` | Validate the handoff, rebuild context, check artifact hashes | none (rules) | 0% | — |
| `correctness_reviewer` | Logic, boundaries, error handling, test coverage | `paid-mini` | 30% | ≠ coder |
| `security_reviewer` | SAST, secrets, supply chain, permissions, injection | `paid-pro` or a dedicated security model | 30% | ≠ coder, ≠ correctness |
| `architecture_reviewer` | Design, coupling, patterns, maintainability | `paid-mini` | 20% | ≠ coder |
| `policy_reviewer` | Label policy, ADR triggering, protected paths, approval rules | none (rules + small model) | 10% | — |
| `arbiter` | Aggregate the four verdicts, decide the final conclusion | `local-7b` | 10% | ≠ all reviewers |

**Total budget:** `team_review.budget_pct` relative to the job's total budget, 20% by default.

**Four lanes in parallel:** `correctness`, `security`, `architecture`, `policy` can run concurrently; `arbiter` aggregates once all have finished. This differs from ship-it's sequential review — **the value of an independent review team is parallel multi-perspective coverage**.

**Information isolation (I16):** each reviewer sees only the artifacts it needs:

| Reviewer | Visible artifacts | Not visible |
| --- | --- | --- |
| `correctness` | `Intent`, `Plan`, `Patch`, `TestReport` | `LintReport`, `PR` |
| `security` | `Intent`, `Patch`, `LintReport.sast`, dependency changes | `TestReport` details |
| `architecture` | `Intent`, `Plan`, `Patch`, `DocsPatch` | `TestReport`, `LintReport` |
| `policy` | `Intent`, `PR.checklist`, `Plan.target_files`, repo config | `Patch` contents |

This way each reviewer's conclusion **is not contaminated by the others**, and aggregation therefore carries independent information.

---

### 17. `team_review` state machine

```
                    ┌─────────────┐
                    │  INTAKE     │  validate handoff, hashes, budget
                    └──────┬──────┘
                           │ validation fails → HANDOFF_REJECTED
                           ▼
                    ┌─────────────┐
                    │  REVIEWING  │  four lanes in parallel
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        correctness   security   architecture   policy
              │            │            │            │
              └────────────┼────────────┘            │
                           ▼                         │
                    ┌─────────────┐                  │
                    │ ARBITRATING │◄─────────────────┘
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
   ┌─────────┐      ┌──────────────┐    ┌──────────┐
   │ APPROVED│      │REQUEST_CHANGES│    │ BLOCKED  │
   └────┬────┘      └──────┬───────┘    └────┬─────┘
        │                  │                 │
        ▼                  ▼                 ▼
   → approval gate    → team_patch      → human intervention
   (2.F)              (coder revises)     (escalated)
```

#### 17.1 Sub-state transition table

| From | To | Trigger | Artifact |
| --- | --- | --- | --- |
| `INTAKE` | `REVIEWING` | Validation passed | `HandoffContext` |
| `INTAKE` | `HANDOFF_REJECTED` | Hash mismatch / budget exceeded / missing context | `RejectReport` |
| `REVIEWING` | `ARBITRATING` | All four lanes finished | `CorrectnessReport`, `SecurityReport`, `ArchitectureReport`, `PolicyReport` |
| `ARBITRATING` | `APPROVED` | No lane `block`, and ≥3 lanes `approve` | `ReviewVerdict(approve)` |
| `ARBITRATING` | `REQUEST_CHANGES` | Any lane `request_changes`, no `block` | `ReviewVerdict(request_changes)` |
| `ARBITRATING` | `BLOCKED` | Any lane `block` | `ReviewVerdict(block)` |
| `ARBITRATING` | `ESCALATED` | Conflicting conclusions (2 approve / 2 block) | `ReviewVerdict(escalate)` |

#### 17.2 Arbitration rules (`arbiter`)

```
arbiter.aggregate(verdicts[4]):
  if any(v == block): return BLOCKED
  if all(v == approve): return APPROVED
  if count(approve) >= 3 and none(request_changes with severity=high):
      return APPROVED
  if count(approve) == 2 and count(block) == 2:
      return ESCALATED   // conflict, human ruling
  return REQUEST_CHANGES
```

**Severity weighting:** `request_changes` carries `severity ∈ {low, medium, high}`; a `high` `request_changes` is treated like `block`.

**Configurable:** tenants may adjust `approve_threshold` (default 3/4) and `block_on_any` (default true).

---

### 18. `team_review` artifact contracts

#### 18.1 The four review reports

```
CorrectnessReport {
  report_id: ULID
  patch_hash: sha256
  reviewer_model: string
  logic_issues: [{file, line, issue, severity}]
  edge_cases_missed: [string]
  test_coverage_gaps: [string]
  verdict: approve | request_changes | block
  severity: low | medium | high
  hash: sha256
}

SecurityReport {
  report_id: ULID
  patch_hash: sha256
  reviewer_model: string
  sast_findings: [{type, severity, file, line}]
  secret_leaks: [{type, file, line}]
  supply_chain: [{dependency, issue, severity}]
  permission_changes: [{file, before, after}]
  verdict: approve | request_changes | block
  severity: low | medium | high
  hash: sha256
}

ArchitectureReport {
  report_id: ULID
  patch_hash: sha256
  reviewer_model: string
  design_issues: [{pattern, issue, suggestion}]
  coupling_concerns: [string]
  adr_required: bool          // whether an ADR is triggered
  verdict: approve | request_changes | block
  severity: low | medium | high
  hash: sha256
}

PolicyReport {
  report_id: ULID
  patch_hash: sha256
  policy_version: string
  label_check: {passed: bool, missing: [string]}
  protected_path_check: {passed: bool, touched: [string]}
  approval_required: bool
  adr_required: bool
  verdict: approve | request_changes | block
  severity: low | medium | high
  hash: sha256
}
```

#### 18.2 Aggregated conclusion

```
ReviewVerdict {
  verdict_id: ULID
  job_id: ULID
  patch_hash: sha256
  handoff_id: ULID
  reports: {
    correctness: CorrectnessReport,
    security: SecurityReport,
    architecture: ArchitectureReport,
    policy: PolicyReport
  }
  aggregate: approve | request_changes | block | escalate
  blocking_reasons: [{reviewer, rule, severity}]
  suggested_patch: SuggestedPatch | null   // optional, for reference only
  requires_human: bool
  model_pair: {coder, correctness, security, architecture, arbiter}
  hash: sha256
}

SuggestedPatch {           // never a formal Patch
  base_patch_hash: sha256
  diff: unified_diff
  rationale: string
  author: reviewer_role
}
```

**I17:** `SuggestedPatch` may only be an attachment to `REQUEST_CHANGES`; `team_patch` **must not** adopt it directly as a `Patch`. The coder must regenerate, so that responsibility for `Patch` generation stays with the coder.

---

### 19. `team_review` budget and independence

#### 19.1 Budget allocation

```
ReviewBudget {
  total_usd: job.team_budget_cap × 0.20   // 20% by default
  allocated: {
    intake: 0.0,
    correctness: 0.30,
    security: 0.30,
    architecture: 0.20,
    policy: 0.10,
    arbiter: 0.10
  }
  consumed: {...}
  reserve_pct: 0.05
}
```

| Rule | Description |
| --- | --- |
| Hard cap | Any reviewer exceeding its allocation → downgrade the model or return `request_changes(insufficient_review)` |
| Security first | `security_reviewer` over budget is **never downgraded**; it becomes `ESCALATED` to a human |
| Cross-reviewer borrowing | Only the `arbiter` may request it; writes a `budget_realloc` decision |
| Tier separation | Generation may run on the local tier; the reviewers that gate it never do. The saving comes from token volume, not from removing the quality gate (§9.1) |

#### 19.2 Independence guarantees

| Guarantee | Mechanism |
| --- | --- |
| **Model independence** | `security_reviewer` uses `paid-pro`, `correctness` uses `paid-mini`, `arbiter` uses `local-7b` — all ≠ the coder's `local-7b` |
| **Context independence** | Each reviewer sees only the artifacts it needs (see the isolation table in §16) |
| **Execution independence** | Four lanes in parallel, blind to each other's interim conclusions |
| **History independence** | `security_reviewer` does not read `team_patch`'s internal decision log; it reads artifacts only |
| **Model rotation** | Rotate the reviewer model pair weekly (`model_pair_rotation`) to prevent frozen model bias |
| **Double-blind sampling** | 5% of `APPROVED` verdicts are blind-reviewed by a human and compared with the agent's conclusion, for calibration |

**I18:** `ReviewVerdict.model_pair` must record all five model IDs; if any two are identical, execution is refused.

---

### 20. `team_patch` ↔ `team_review` feedback protocol

#### 20.1 Feedback flow

```
team_review.REQUEST_CHANGES
   │
   ▼ ReviewVerdict {
       aggregate: request_changes,
       blocking_reasons: [{reviewer: correctness, rule: "null check missing", severity: high}],
       suggested_patch: {diff, rationale}
     }
   │
   ▼ handoff.requested {
       from: team_review, to: team_patch,
       context_bundle: {verdict_id, patch_hash, blocking_reasons, suggested_patch},
       reason: review_request_changes
     }
   │
   ▼ A-4.5 validation (max_handoffs, context_hash)
   │
   ▼ team_patch team slot
   │
   ▼ CODING.EDITING (coder_round++, feedback = summary of blocking_reasons)
```

#### 20.2 Feedback constraints

| Constraint | Description |
| --- | --- |
| **Round cap** | `max_review_rounds = 2` (review → revise → review → revise → the third review escalates directly) |
| **Feedback summary** | `team_review` passes only `blocking_reasons` (≤ 5) and `suggested_patch.rationale` (≤ 200 characters), not the full reports, to control tokens |
| **Hash binding** | Feedback is bound to `patch_hash`; once the coder revises, `patch_hash` changes and the old feedback is stale |
| **Not skippable** | `team_patch` cannot "ignore" `block`-level feedback and submit anyway; it must produce a new `Patch` and re-enter `PRE_REVIEWING` |
| **Escalation path** | A third review that still returns `request_changes` → `ESCALATED` to a human |

#### 20.3 Feedback loop diagram

```
team_patch                    team_review
    │                              │
    ├── handoff.requested ────────►│
    │                              ├── REVIEWING
    │                              ├── ARBITRATING
    │◄──── handoff (request_changes)│
    ├── CODING.EDITING             │
    ├── PRE_REVIEWING              │
    ├── TESTING                    │
    ├── ...                        │
    ├── handoff.requested ────────►│  (round 2)
    │                              ├── REVIEWING
    │◄──── handoff (approved) ─────│
    │                              │
    ▼                              │
approval gate (2.F)                │
```

---

### 21. Approval gate and merge

#### 21.1 Order

```
team_review.APPROVED
   │
   ▼
2.F approval gate
├─ risk_level = low    → auto-grant (record policy_version)
├─ risk_level = medium → 1 approver (repo-owner / tech-lead)
├─ risk_level = high   → 1-2 approvers (tech-lead + security)
└─ risk_level = critical → 2 approvers + post-hoc break-glass review
   │
   ▼ approval.granted (context_hash = ReviewVerdict.hash + CommitRef.patch_hash)
   │
   ▼ human merge (human always merges)
   │
   ▼ mutation.committed (enters the 2.B mutation ledger)
   │
   ▼ job SUCCEEDED
```

#### 21.2 Approval binding

```
approval.context_hash = sha256(
    ReviewVerdict.hash
  + CommitRef.patch_hash
  + PR.body_hash
)
```

**Invalidation:** if any hash changes after approval, the approval is void and must be requested again.

#### 21.3 Responsibilities of the human merge

| Responsibility | Description |
| --- | --- |
| Final merge decision | Agents never auto-merge (`human_always_merges: true`) |
| Full chain visible | The 2.G view shows firewall → route → `team_patch` → `team_review` → approval |
| May reject | `JobResult(failed, human_rejected)`, writes a decision |
| May request changes | Triggers `handoff.requested` back to `team_patch` |
| May break-glass | P0 scenarios, reviewed after the fact |

---

### 22. Failure and escalation semantics

#### 22.1 `team_review` failure types

| Failure | Fallback / escalation | Retries |
| --- | --- | --- |
| `INTAKE` hash mismatch | `HANDOFF_REJECTED` → `team_patch` regenerates | 0 |
| `INTAKE` budget exceeded | `HANDOFF_REJECTED` → human | 0 |
| Reviewer timeout (10m default) | Retry once → `request_changes(insufficient_review)` | 1 |
| Reviewer budget exhausted | Downgrade the model → if still exhausted, `request_changes(insufficient_review)` | 1 |
| `security_reviewer` budget exhausted | **No downgrade**: `ESCALATED` to a human | 0 |
| Conflicting conclusions (2/2) | `ESCALATED` to a human | 0 |
| `arbiter` crash | Lease expires → the job returns to the `team_review` team slot | per A-4.4 |
| Two consecutive `ESCALATED` | Enters the DLQ, marked `poison` | 0 |

#### 22.2 Escalation path

```
agent review → ESCALATED → human reviewer → (agree / reject / request changes)
                              │
                              ├─ agree → approval gate
                              ├─ reject → FAILED
                              └─ request changes → handoff back to team_patch
```

**SLA:** after `ESCALATED` a human must respond within 4h; on timeout → escalate to on-call; after 24h with no response → automatic `FAILED` (`human_timeout`).

#### 22.3 Poison jobs

| Condition | Action |
| --- | --- |
| The same `job_id` `ESCALATED` twice in a row | Enters the team DLQ + global DLQ, marked `poison` |
| The same `patch_hash` `block` three times in a row | Enters the DLQ; the `coder` model is flagged suspect and a model review is triggered |
| `team_review` `INTAKE` fails three times in a row | The team circuit breaker goes `open`; routing excludes it |

---

### 23. Configuration skeleton

```yaml
team_review:
  agents:
    intake:              {model: none,      budget_pct: 0.00}
    correctness_reviewer:{model: paid-mini, budget_pct: 0.30}
    security_reviewer:   {model: paid-pro,  budget_pct: 0.30, no_downgrade: true}
    architecture_reviewer:{model: paid-mini,budget_pct: 0.20}
    policy_reviewer:     {model: none,      budget_pct: 0.10}
    arbiter:             {model: local-7b,  budget_pct: 0.10}

  limits:
    reviewer_timeout:      10m
    max_review_rounds:     2
    max_handoffs:          3
    escalate_timeout:      4h
    human_timeout:         24h
    max_blocking_reasons:  5
    max_feedback_chars:    200

  arbitration:
    approve_threshold:     3     # ≥3 approve out of 4 lanes
    block_on_any:          true
    high_severity_as_block: true
    conflict_resolution:   escalate

  independence:
    require_model_diversity: true
    model_pair_rotation:     weekly
    blind_human_sample:      0.05

  budget:
    total_pct_of_job:      0.20
    reserve_pct:           0.05
    security_no_downgrade: true

  escalation:
    on_conflict:           human
    on_security_budget:    human
    on_review_rounds:      human
    on_timeout:            oncall
```

---

### 24. Acceptance criteria

| # | Check | Pass condition |
| --- | --- | --- |
| AC-19 | Sequence complete | Given a `correlation_id`, 9 sub-states + `team_review` + approval are visible from webhook to merge |
| AC-20 | CI feedback closed | `ci.finished` feeds back into `TESTING` / `AWAITING_CI` with correct state transitions |
| AC-21 | CI idempotent | A repeated `ci.finished` produces no duplicate `TestReport` |
| AC-22 | Hash binding | Changing `Patch` makes `team_review` `INTAKE` reject (`stale_input`) |
| AC-23 | Info isolation | `correctness_reviewer` cannot see `LintReport` |
| AC-24 | Model diversity | Any two models in `ReviewVerdict.model_pair` differ |
| AC-25 | Parallel review | Four lanes run in parallel; total ≤ slowest lane + arbiter |
| AC-26 | Arbitration rule | 2 approve / 2 block → `ESCALATED` |
| AC-27 | Feedback cap | A third review still returning `request_changes` → `ESCALATED` |
| AC-28 | No security downgrade | `security_reviewer` over budget → `ESCALATED`, not downgraded |
| AC-29 | Approval binding | A change in `ReviewVerdict.hash` voids the approval |
| AC-30 | Human merge | After `APPROVED` the state is "awaiting human merge", not `SUCCEEDED` |
| AC-31 | Escalation SLA | No response 4h after `ESCALATED` → escalate to on-call |
| AC-32 | Poison job | Two consecutive `ESCALATED` → DLQ |
| AC-33 | Replay safe | `audit` replay does not re-run reviewers; it only rebuilds the `ReviewVerdict` |
| AC-34 | Complete decision chain | The 2.G view shows the four `team_review` reports + the arbiter conclusion |
| AC-35 | Budget isolation | `correctness` over budget does not borrow from `security`'s budget |
| AC-36 | Feedback summary | The `feedback` `team_patch` receives is ≤ 5 items + 200 characters |

---

### Appendix D: `team_review` artifact schemas

#### D.1 `HandoffContext`

```json
{
  "handoff_id": "ULID",
  "job_id": "ULID",
  "from_team": "team_patch",
  "to_team": "team_review",
  "context_bundle": {
    "intent_hash": "sha256",
    "plan_hash": "sha256",
    "patch_hash": "sha256",
    "pre_review_report_hash": "sha256",
    "test_report_hash": "sha256",
    "docs_patch_hash": "sha256",
    "lint_report_hash": "sha256",
    "commit_ref_hash": "sha256",
    "pr_hash": "sha256",
    "ci_status_hash": "sha256",
    "budget_consumed": 0.0,
    "coder_round": 0
  },
  "reason": "string",
  "context_hash": "sha256"
}
```

#### D.2 `CorrectnessReport`

```json
{
  "report_id": "ULID",
  "patch_hash": "sha256",
  "reviewer_model": "paid-mini",
  "logic_issues": [{"file": "string", "line": 0, "issue": "string", "severity": "string"}],
  "edge_cases_missed": ["string"],
  "test_coverage_gaps": ["string"],
  "verdict": "approve | request_changes | block",
  "severity": "low | medium | high",
  "hash": "sha256"
}
```

#### D.3 `SecurityReport`

```json
{
  "report_id": "ULID",
  "patch_hash": "sha256",
  "reviewer_model": "paid-pro",
  "sast_findings": [{"type": "string", "severity": "string", "file": "string", "line": 0}],
  "secret_leaks": [{"type": "string", "file": "string", "line": 0}],
  "supply_chain": [{"dependency": "string", "issue": "string", "severity": "string"}],
  "permission_changes": [{"file": "string", "before": "string", "after": "string"}],
  "verdict": "approve | request_changes | block",
  "severity": "low | medium | high",
  "hash": "sha256"
}
```

#### D.4 `ArchitectureReport`

```json
{
  "report_id": "ULID",
  "patch_hash": "sha256",
  "reviewer_model": "paid-mini",
  "design_issues": [{"pattern": "string", "issue": "string", "suggestion": "string"}],
  "coupling_concerns": ["string"],
  "adr_required": true,
  "verdict": "approve | request_changes | block",
  "severity": "low | medium | high",
  "hash": "sha256"
}
```

#### D.5 `PolicyReport`

```json
{
  "report_id": "ULID",
  "patch_hash": "sha256",
  "policy_version": "string",
  "label_check": {"passed": true, "missing": ["string"]},
  "protected_path_check": {"passed": true, "touched": ["string"]},
  "approval_required": true,
  "adr_required": true,
  "verdict": "approve | request_changes | block",
  "severity": "low | medium | high",
  "hash": "sha256"
}
```

#### D.6 `ReviewVerdict`

```json
{
  "verdict_id": "ULID",
  "job_id": "ULID",
  "patch_hash": "sha256",
  "handoff_id": "ULID",
  "reports": {
    "correctness": "CorrectnessReport",
    "security": "SecurityReport",
    "architecture": "ArchitectureReport",
    "policy": "PolicyReport"
  },
  "aggregate": "approve | request_changes | block | escalate",
  "blocking_reasons": [{"reviewer": "string", "rule": "string", "severity": "string"}],
  "suggested_patch": {
    "base_patch_hash": "sha256",
    "diff": "unified_diff",
    "rationale": "string",
    "author": "string"
  },
  "requires_human": false,
  "model_pair": {
    "coder": "local-7b",
    "correctness": "paid-mini",
    "security": "paid-pro",
    "architecture": "paid-mini",
    "arbiter": "local-7b"
  },
  "hash": "sha256"
}
```

#### D.7 `RejectReport`

```json
{
  "report_id": "ULID",
  "handoff_id": "ULID",
  "reason": "hash_mismatch | budget_exceeded | missing_context",
  "detail": "string",
  "hash": "sha256"
}
```

---

### Appendix E: Full sequence (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant WH as Webhook (L2)
    participant FW as A-2 Firewall
    participant GQ as A-1 global queue
    participant RT as A-4.2 routing
    participant TP as team_patch
    participant CI as CI (L4)
    participant TR as team_review
    participant AP as approval gate (2.F)
    participant HM as human merge

    WH->>FW: TypedEvent (issue.opened)
    FW->>FW: dedup_key = (source, object, type, payload_hash, window)
    alt duplicate
        FW-->>WH: reject (duplicate)
    else rate cap
        FW-->>WH: reject (rate_cap)
    else admit
        FW->>GQ: enqueue (tier=standard)
    end
    GQ->>GQ: priority_score = 0.45×sla + 0.35×dep + 0.20×wait
    GQ->>RT: route(job)
    RT->>RT: candidates = filter(capabilities ⊇ required ∧ healthy ∧ depth<cap)
    RT->>RT: route_score = 0.40×load + 0.25×slo + 0.20×cost + 0.10×affinity + 0.05×fair
    RT->>TP: enqueue (team_patch:standard)

    Note over TP: PLANNING
    TP->>TP: planner → Intent + Plan
    Note over TP: CODING.REBASING
    TP->>TP: coder → RebaseReport
    Note over TP: CODING.EDITING
    TP->>TP: coder → Patch
    Note over TP: REVIEWING.PRE_REVIEWING
    TP->>TP: reviewer → PreReviewReport
    alt request_changes
        TP->>TP: back to CODING.EDITING (coder_round++)
    end
    Note over TP: TESTING
    TP->>CI: ci.trigger
    CI-->>TP: ci.finished
    TP->>TP: tester → TestReport
    alt real_failure
        TP->>TP: back to CODING.EDITING
    end
    Note over TP: CODING.DOCUMENTING
    TP->>TP: docs → DocsPatch
    Note over TP: REVIEWING.FINAL_REVIEWING
    TP->>TP: reviewer → LintReport
    Note over TP: INTEGRATING.COMMITTING
    TP->>TP: integrator → CommitRef
    Note over TP: INTEGRATING.PR_OPENING
    TP->>TP: integrator → PR

    alt risk = high/critical or coder_round > 3
        TP->>TR: handoff.requested
        Note over TR: INTAKE
        TR->>TR: validate hashes + budget
        Note over TR: REVIEWING (four lanes in parallel)
        par correctness
            TR->>TR: correctness_reviewer → CorrectnessReport
        and security
            TR->>TR: security_reviewer → SecurityReport
        and architecture
            TR->>TR: architecture_reviewer → ArchitectureReport
        and policy
            TR->>TR: policy_reviewer → PolicyReport
        end
        Note over TR: ARBITRATING
        TR->>TR: arbiter → ReviewVerdict
        alt request_changes
            TR->>TP: handoff (feedback)
            TP->>TP: CODING.EDITING (coder_round++)
        else block
            TR->>HM: escalated
        else approve
            TR->>AP: ReviewVerdict(approve)
        end
    end

    Note over TP: INTEGRATING.AWAITING_CI
    TP->>CI: ci.status.poll
    CI-->>TP: CIStatus
    alt ci_red
        TP->>TP: back to CODING.EDITING
    else bot_block
        TP->>TP: back to FINAL_REVIEWING
    else merge_conflict
        TP->>TP: back to CODING.REBASING
    end

    AP->>AP: risk_level → approvers
    AP-->>HM: approval.granted (context_hash)
    HM->>HM: human merge
    HM-->>TP: mutation.committed
    TP-->>TP: SUCCEEDED
```

---

**End of Part II.**

> **Suggested delivery order:**
>
> 1. Use **the sequence diagram in §13** as the "expected chain" for phase-1 read-only observability, and diff it against the existing ship-it to find the gaps.
> 2. **Ship `team_review` first in a minimal form: a single reviewer + rules** (correctness + policy), to validate the handoff protocol and the feedback loop; then add security / architecture.
> 3. **Enable `security_reviewer`'s `no_downgrade` and `blind_human_sample` from day one** — they are the core value of an independent review team, and adding them later is expensive.
> 4. Put **the Mermaid diagram from Appendix E** straight into `docs/report.md` as the first diagram for team onboarding.

---

## Part III — Reviewer prompt contracts and the 2.G view of `team_review`

*§25–§35, Appendices F–G*

> Part III continues Parts I–II. This part adds two blocks: (1) **the prompt contract and scoring standard for the four-way reviewer** — making review reproducible, calibratable, and auditable; (2) **the presentation of team_review in the 2.G decision view** — making the four-way reports collapsible, conflicts locatable, and human adjudication fast.

---

### 25. Design principles for the prompt contract

| # | Principle | Meaning |
|---|---|---|
| R1 | **Input allowlist** | Each reviewer's prompt injects only its own visible artifacts (section 16 information isolation table); invisible artifacts are replaced by the placeholder `[REDACTED]` to prevent prompt leakage |
| R2 | **Structured output** | Output must be JSON, with fields mapping one-to-one to the artifact schema (Appendix D); parse failure → `request_changes(parse_error)`, no retry |
| R3 | **Explainable scoring** | Every verdict must carry a `scoring` object listing each dimension's score and deduction reasons; "black-box approve" is forbidden |
| R4 | **Versioned** | Every prompt carries `prompt_version`; `ReviewVerdict` records `prompt_version`, used for calibration and rollback |
| R5 | **Fixed temperature** | Reviewer temperature fixed at `0.1` (security reviewer `0.0`); sampling-induced conclusion drift is forbidden |
| R6 | **No cross-reviewer visibility** | No other reviewer's conclusion appears in a prompt; the arbiter is the only aggregation point |
| R7 | **Embedded examples** | Every prompt carries 2–3 few-shot examples, covering the three states approve / request_changes / block |
| R8 | **Determinism first** | What rules can decide (protected path, label, secret patterns) goes through rules first; the LLM only performs semantic judgment |

**Why R3 is needed:** If only `approve` is output, humans cannot judge whether the agent "understood". The `scoring` object lets a person scan "which dimensions lost points" in one glance, 10 times faster than reading the full text.

---

### 26. Common prompt skeleton

All reviewers share the following structure; the differences are only in `role_section`, `task_section`, `scoring_rubric`:

```
[SYSTEM]
You are {role_name}, an independent code reviewer on {team_review}.
You review ONE patch at a time. You do NOT modify code.
You output ONLY valid JSON matching the schema below.
Temperature is 0.1; be deterministic. If uncertain, choose request_changes, not approve.
Prompt version: {prompt_version}.

[CONTEXT]
intent: {Intent}
plan: {Plan}                     // or [REDACTED]
patch: {Patch}
{visible_artifacts}              // injected per reviewer allowlist

[ROLE_SECTION]
{reviewer-specific responsibility description}

[TASK_SECTION]
{reviewer-specific checklist}

[SCORING_RUBRIC]
{reviewer-specific scoring rubric}

[OUTPUT_SCHEMA]
{JSON schema, see Appendix D}

[FEW_SHOT_EXAMPLES]
Example 1 (approve): ...
Example 2 (request_changes): ...
Example 3 (block): ...

[CONSTRAINTS]
- Do not reference artifacts not in [CONTEXT].
- Do not speculate about intent beyond {Intent}.
- Every finding must cite file + line.
- blocking_reasons ≤ 5; if more, keep top 5 by severity.
- Output JSON only. No prose.
```

**Injection length control:** `patch.diff` is injected per file in segments; when a single file exceeds 500 lines, only the changed hunks ±20 lines of context are injected; total token budget `reviewer.max_tokens = 16000`.

---

### 27. correctness_reviewer prompt and scoring

#### 27.1 Visible artifacts

`Intent`, `Plan`, `Patch`, `TestReport`. **Not visible:** `LintReport`, `PR`, `DocsPatch`.

#### 27.2 Responsibility

Judge whether the patch is **logically correct, covers the acceptance criteria, handles boundaries, and is adequately tested**.

#### 27.3 Checklist (task_section summary)

| # | Check item | Judgment |
|---|---|---|
| C1 | Whether every entry of `Intent.acceptance_criteria` is covered by code or tests | criterion-by-criterion mapping |
| C2 | Whether null/boundary/exception paths are handled | inspect diff |
| C3 | Whether errors are swallowed (`catch {}` empty block, ignored return value) | inspect diff |
| C4 | Whether concurrency/reentrancy/idempotency is broken | inspect diff |
| C5 | Whether `TestReport`'s `coverage_delta` matches the change | inspect `TestReport` |
| C6 | Whether `TestReport.failures` are genuinely unrelated to this change (flaky judgment) | inspect `failures` |
| C7 | Whether anything in `Intent.out_of_scope` is touched | inspect diff + `Intent` |
| C8 | Whether there is a "test passes but assertion is wrong" pattern (e.g. `assert true`) | inspect diff |

#### 27.4 Scoring standard

```
correctness_score = 1.0
  − 0.30 × (uncovered acceptance_criteria count / total count)
  − 0.20 × (unhandled boundary paths / identified boundary paths)
  − 0.20 × (swallowed error sites / total identified error sites)
  − 0.15 × (coverage_delta < 0 ? 1 : 0)
  − 0.15 × (touched out_of_scope ? 1 : 0)
```

| `correctness_score` | verdict | severity |
|---|---|---|
| ≥ 0.85 | `approve` | low |
| 0.60–0.85 | `request_changes` | medium |
| < 0.60 | `request_changes` | high |
| any item is a "security-relevant logic error" | `block` | high |

**Security-relevant logic errors** (trigger block): authentication/authorization branches, crypto calls, input validation, resource release.

#### 27.5 Output example (JSON)

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "reviewer_model": "paid-mini",
  "logic_issues": [
    {"file": "src/parser.rs", "line": 42, "issue": "unhandled empty input, unwrap() will panic", "severity": "high"},
    {"file": "src/parser.rs", "line": 88, "issue": "error swallowed by `let _ =`", "severity": "medium"}
  ],
  "edge_cases_missed": ["input length = 0", "input contains non-UTF8"],
  "test_coverage_gaps": ["no test for the empty-input path"],
  "scoring": {
    "correctness_score": 0.55,
    "components": {
      "acceptance_coverage": 0.80,
      "edge_case_handling": 0.50,
      "error_handling": 0.40,
      "coverage_delta_ok": 1.0,
      "scope_ok": 1.0
    }
  },
  "verdict": "request_changes",
  "severity": "high",
  "hash": "sha256"
}
```

---

### 28. security_reviewer prompt and scoring

#### 28.1 Visible artifacts

`Intent`, `Patch`, `LintReport.sast`, dependency changes (`Cargo.toml` / `package.json` diff). **Not visible:** `TestReport` details, `PR`, `DocsPatch`.

#### 28.2 Responsibility

Identify **security vulnerabilities, secret leaks, supply-chain risks, permission expansion, injection surfaces**.

#### 28.3 Checklist

| # | Check item | Judgment |
|---|---|---|
| S1 | Hardcoded secret/token/password (regex + entropy > 4.5) | rule + LLM confirmation |
| S2 | Command injection (`exec`/`spawn` concatenating user input) | inspect diff |
| S3 | SQL/NoSQL injection (string-concatenated query) | inspect diff |
| S4 | Path traversal (`..`, absolute path concatenation) | inspect diff |
| S5 | Insecure deserialization (`pickle`, `eval`, `unsafe`) | inspect diff |
| S6 | Privilege escalation (`chmod 777`, `sudo`, root container) | inspect diff |
| S7 | Supply chain (new dependency unpinned, known CVE) | inspect dependency diff + CVE DB |
| S8 | SSRF (server requests a user-controlled URL) | inspect diff |
| S9 | Logs leaking sensitive information (token, PII written to logs) | inspect diff |
| S10 | Crypto misuse (ECB, fixed IV, weak randomness) | inspect diff |
| S11 | Whether `critical` findings in the SAST report are fixed or waived | inspect `LintReport.sast` |

#### 28.4 Scoring standard

```
security_score = 1.0
  − 0.50 × (critical finding count > 0 ? 1 : 0)      // any critical is directly < 0.5
  − 0.25 × (high finding count / max(high identified count, 1))
  − 0.10 × (medium finding count / max(medium identified count, 1))
  − 0.10 × (supply-chain risk level / 3)
  − 0.05 × (SAST critical unfixed ? 1 : 0)
```

| `security_score` | verdict | severity |
|---|---|---|
| 1.0 and no findings at all | `approve` | low |
| 0.80–1.0 and has medium | `request_changes` | medium |
| 0.50–0.80 | `request_changes` | high |
| < 0.50 or any critical | `block` | high |

**Special rules for the security reviewer:**

| Rule | Description |
|---|---|
| `temperature = 0.0` | Fully deterministic |
| `no_downgrade: true` | On budget exhaustion, **no model downgrade**; go straight to `ESCALATED` |
| Dual-model cross-check | Critical paths (auth/crypto) are each run once by `paid-pro` + a dedicated security model; disagreeing conclusions → `ESCALATED` |
| Rules first | S1/S6/S11 go through rules first; a rule hit goes straight to `block`, the LLM only confirms and supplements |
| Not waivable | `block`-level findings may not be overridden by the arbiter; only human break-glass |

#### 28.5 Output example

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "reviewer_model": "paid-pro",
  "sast_findings": [
    {"type": "command_injection", "severity": "critical", "file": "src/exec.rs", "line": 17}
  ],
  "secret_leaks": [],
  "supply_chain": [
    {"dependency": "serde 1.0.150", "issue": "CVE-2024-XXXX", "severity": "high"}
  ],
  "permission_changes": [],
  "scoring": {
    "security_score": 0.25,
    "components": {
      "critical_findings": 0,
      "high_findings": 0.75,
      "medium_findings": 1.0,
      "supply_chain": 0.33,
      "sast_critical_unfixed": 0
    }
  },
  "verdict": "block",
  "severity": "high",
  "hash": "sha256"
}
```

---

### 29. architecture_reviewer prompt and scoring

#### 29.1 Visible artifacts

`Intent`, `Plan`, `Patch`, `DocsPatch`. **Not visible:** `TestReport`, `LintReport`.

#### 29.2 Responsibility

Judge **design soundness, coupling, pattern consistency, maintainability, ADR triggering**.

#### 29.3 Checklist

| # | Check item | Judgment |
|---|---|---|
| A1 | Whether a circular dependency is introduced | inspect import diff |
| A2 | Whether layering is broken (e.g. UI layer calls DB directly) | inspect diff |
| A3 | Whether the wheel is reinvented (existing utility/library unused) | inspect diff + `Plan` |
| A4 | Whether public API changes update `DocsPatch` | inspect `DocsPatch` |
| A5 | Whether an ADR is triggered (execution model/security model/replay idempotency/storage) | inspect diff + repo ADR rules |
| A6 | Whether naming/structure is consistent with existing code | inspect diff + context |
| A7 | Whether a "temporary hack" is present without a `TODO` marker | inspect diff |
| A8 | Whether config/constants are externalized (no hardcoded magic values) | inspect diff |

#### 29.4 Scoring standard

```
architecture_score = 1.0
  − 0.30 × (new circular dependency ? 1 : 0)
  − 0.20 × (layering broken ? 1 : 0)
  − 0.15 × (public API changed without DocsPatch update ? 1 : 0)
  − 0.15 × (ADR should trigger but did not ? 1 : 0)
  − 0.10 × (reinvented wheel ? 1 : 0)
  − 0.10 × (magic value count / max(identified count, 1))
```

| `architecture_score` | verdict | severity |
|---|---|---|
| ≥ 0.90 | `approve` | low |
| 0.70–0.90 | `request_changes` | medium |
| < 0.70 | `request_changes` | high |
| ADR should trigger but did not + affects execution model | `block` | high |

#### 29.5 Output example

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "reviewer_model": "paid-mini",
  "design_issues": [
    {"pattern": "layering", "issue": "handler calls db directly, skipping the service layer", "suggestion": "go through the service layer"}
  ],
  "coupling_concerns": ["new direct handler → db dependency"],
  "adr_required": true,
  "scoring": {
    "architecture_score": 0.65,
    "components": {
      "no_cycle": 1.0,
      "layering": 0.0,
      "docs_updated": 1.0,
      "adr_triggered": 0.0,
      "no_reinvention": 1.0,
      "no_magic": 1.0
    }
  },
  "verdict": "request_changes",
  "severity": "high",
  "hash": "sha256"
}
```

---

### 30. policy_reviewer prompt and scoring

#### 30.1 Visible artifacts

`Intent`, `Plan.target_files`, `PR.checklist`, repo config (`.ship/`, `CODEOWNERS`, `ADR/`). **Not visible:** `Patch` content.

**Why policy does not look at the diff:** policy judges "whether this change triggers a governance rule"; the basis is **file paths, labels, checklist, target files**, not code content. Looking at the diff would instead push the policy reviewer out of scope into correctness judgment.

#### 30.2 Responsibility

Judge **label compliance, protected path, approval rules, ADR triggering, release gating**.

#### 30.3 Checklist (mostly rule-based)

| # | Check item | Judgment method |
|---|---|---|
| P1 | Whether the linked issue has the necessary label (`bug`/`feature`/`security`) | rule |
| P2 | Whether a protected path is touched (`.github/`, `CODEOWNERS`, `ship/`) | rule |
| P3 | Whether an ADR is triggered (path matches `ADR_TRIGGER_PATHS`) | rule |
| P4 | Whether approval is triggered (`risk_level` mapping) | rule + 2.F |
| P5 | Whether `PR.checklist` is complete | rule |
| P6 | Whether the commit message conforms to Conventional Commits | rule |
| P7 | Whether release gating is involved (`release/*` branch, version file) | rule |
| P8 | Whether there is a `needs-human` label without approval | rule |

**The LLM participates only in the semantic judgment of P1 and P5** (whether the label is appropriate, whether the checklist description is perfunctory); everything else is pure rules.

#### 30.4 Scoring standard

```
policy_score = 1.0
  − 0.40 × (protected_path_touched ? 1 : 0)
  − 0.30 × (adr_required_not_triggered ? 1 : 0)
  − 0.15 × (label_missing ? 1 : 0)
  − 0.10 × (checklist_incomplete ? 1 : 0)
  − 0.05 × (commit_message_nonconforming ? 1 : 0)
```

| `policy_score` | verdict | severity |
|---|---|---|
| 1.0 | `approve` | low |
| 0.70–1.0 | `request_changes` | medium |
| < 0.70 | `block` | high |

#### 30.5 Output example

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "policy_version": "2024-12-01",
  "label_check": {"passed": false, "missing": ["security"]},
  "protected_path_check": {"passed": true, "touched": []},
  "approval_required": true,
  "adr_required": false,
  "scoring": {
    "policy_score": 0.85,
    "components": {
      "protected_path_ok": 1.0,
      "adr_ok": 1.0,
      "label_ok": 0.0,
      "checklist_ok": 1.0,
      "commit_ok": 1.0
    }
  },
  "verdict": "request_changes",
  "severity": "medium",
  "hash": "sha256"
}
```

---

### 31. arbiter prompt and aggregation

#### 31.1 Visible artifacts

**Summaries of** the four-way reports (not the full text): each way's `verdict`, `severity`, `scoring` total, and the top 3 `blocking_reasons`. **Not visible:** the raw diff, other reviewers' full reports.

#### 31.2 Responsibility

**Aggregate, do not re-review.** The arbiter's basis is the four-way conclusions, not the code itself. Its value is **conflict adjudication and priority ordering**.

#### 31.3 Aggregation rules (rules first, LLM fallback)

```
arbiter.aggregate(reports):
  # rule layer (no LLM call)
  if any(r.verdict == block): return BLOCKED
  if all(r.verdict == approve): return APPROVED
  if count(approve) >= 3 and no(request_changes with severity=high):
      return APPROVED
  if count(approve) == 2 and count(block) == 2:
      return ESCALATED   // conflict
  # LLM layer (only when rules cannot decide)
  return llm_arbitrate(reports)   // output request_changes or ESCALATED
```

**The LLM layer is called only in the following cases:**

- 3-way `request_changes` + 1-way `approve`, with inconsistent severity;
- 2-way `request_changes` + 2-way `approve` (non-block).

**Prompt constraints for the LLM arbiter:**

| Constraint | Description |
|---|---|
| Input is summaries only | The full diff is not given, preventing the arbiter from re-reviewing beyond its mandate |
| Output has only 3 values | `request_changes` / `escalate` / `approve` (the latter only when no way blocks and ≥3 approve) |
| Must cite | When choosing `request_changes`, must cite the specific reviewer's `blocking_reasons` |
| No new findings allowed | The arbiter cannot raise a problem none of the four ways raised |

#### 31.4 Output example

```json
{
  "verdict_id": "01HX...",
  "job_id": "01HY...",
  "patch_hash": "a3f9...",
  "handoff_id": "01HZ...",
  "aggregate": "request_changes",
  "blocking_reasons": [
    {"reviewer": "correctness", "rule": "null check missing", "severity": "high"},
    {"reviewer": "architecture", "rule": "layering broken", "severity": "high"}
  ],
  "suggested_patch": null,
  "requires_human": false,
  "model_pair": {
    "coder": "local-7b",
    "correctness": "paid-mini",
    "security": "paid-pro",
    "architecture": "paid-mini",
    "arbiter": "local-7b"
  },
  "arbiter_reasoning": "correctness and architecture are both high-severity request_changes, security and policy approve; under the 3/4 rule the approve threshold is not met, so return request_changes.",
  "hash": "sha256"
}
```

---

### 32. Scoring calibration and blind review

#### 32.1 Calibration loop

```
agent ReviewVerdict ──► human blind-review sample (5%) ──► discrepancy log
                                                                          │
                                                                          ▼
                                                             monthly calibration report
                                                                          │
                        ┌─────────────────────────────────────────┬───────┼─────────────────────────────────┐
                        ▼                                         ▼                                         ▼
                  prompt tuning                         scoring weight tuning                      model_pair rotation
```

#### 32.2 Calibration metrics

| Metric | Definition | Target |
|---|---|---|
| **Agreement rate** | Proportion where human blind review agrees with the agent conclusion | ≥ 85% |
| **False negative rate** | Proportion where the agent says `approve` but the human says `block/request_changes` | ≤ 5% |
| **False positive rate** | Proportion where the agent says `block/request_changes` but the human says `approve` | ≤ 15% |
| **Scoring bias** | Average difference between the agent `scoring` total and the human score | ≤ 0.10 |
| **Four-way independence** | Proportion where all four conclusions are identical | ≤ 60% (too high means information isolation has failed) |

**False negatives are the highest priority:** Missing a problem is more dangerous than a false alarm. False negative rate above 5% → that reviewer's `approve` threshold is raised (e.g. 0.85 → 0.90).

#### 32.3 Blind review process

```
1. Randomly sample 5% from APPROVED verdicts (stratified by reviewer)
2. The human reviewer does not see the agent conclusion and reviews independently
3. Record the human verdict + scoring
4. Compare and write into calibration_ledger
5. Monthly aggregation, triggering adjustments
```

**Blind review sample size:** at least 20 per reviewer per month; below 20, expand the sampling rate.

#### 32.4 Configuration skeleton

```yaml
calibration:
  blind_sample_rate: 0.05
  min_samples_per_month: 20
  metrics:
    agreement_target: 0.85
    false_negative_max: 0.05
    false_positive_max: 0.15
    scoring_bias_max: 0.10
    independence_max_same: 0.60
  actions:
    false_negative_exceeded: raise_approve_threshold
    false_positive_exceeded: lower_approve_threshold
    bias_exceeded: recalibrate_weights
    independence_low: rotate_model_pair
  model_pair_rotation: weekly
```

---


```yaml
calibration:
  blind_sample_rate: 0.05
  min_samples_per_month: 20
  metrics:
    agreement_target: 0.85
    false_negative_max: 0.05
    false_positive_max: 0.15
    scoring_bias_max: 0.10
    independence_max_same: 0.60
  actions:
    false_negative_exceeded: raise_approve_threshold
    false_positive_exceeded: lower_approve_threshold
    bias_exceeded: recalibrate_weights
    independence_low: rotate_model_pair
  model_pair_rotation: weekly
```

---

### 33. 2.G decision view: presenting `team_review`

#### 33.1 Design goals

| # | Goal | Counter-example |
|---|---|---|
| V1 | **Verdict readable at a glance** | Don't make the reader finish four reports before learning approve or block |
| V2 | **Conflicts locatable** | On 2 approve / 2 block, highlight the conflicting dimension; never hide it |
| V3 | **Score deductions explained** | Opening any verdict shows the `scoring` dimensions |
| V4 | **Artifacts traceable** | Every report links to `patch_hash`, `prompt_version`, `model_id` |
| V5 | **Main chain not drowned** | `team_review` collapses to one line by default; expand for the four lanes |
| V6 | **Human action reachable** | When `ESCALATED`, the ruling buttons are one click away |

#### 33.2 Fold levels

```
Level 0: one line in the main chain
  team_review  APPROVED  (4/4 approve, 12s)  ▸

Level 1: four-lane summary (after expanding)
  team_review  APPROVED
  ├─ correctness   approve   score 0.92   ▸
  ├─ security      approve   score 1.00   ▸
  ├─ architecture  approve   score 0.95   ▸
  └─ policy        approve   score 1.00   ▸

Level 2: single-lane detail (expand again)
  correctness   approve   score 0.92
  ├─ checks: 8/8 passed
  ├─ scoring: {acceptance: 1.0, edge: 1.0, error: 0.8, coverage: 1.0, scope: 1.0}
  ├─ findings: 1 medium (src/parser.rs:88 error swallowed)
  ├─ model: paid-mini  prompt: v2.3
  └─ report: [view full JSON]

Level 3: raw artifact (click "view full JSON")
  → CorrectnessReport in full + patch_hash + hash
```

**Level 0 is the default.** `APPROVED` stays folded; `REQUEST_CHANGES` / `BLOCKED` / `ESCALATED` expand to Level 1 by default.

#### 33.3 Presentation in the main chain

```
01:20:03  firewall       admit           key=03514b
01:20:04  route_team     routed          chosen=team_patch score=0.81
01:20:05  team_patch     PLANNING→…      9 sub-states (folded)
01:22:10  team_patch     handoff         → team_review (coder_rounds_exceeded)
01:22:11  team_review    INTAKE          ctx_hash=a3f9 ✓
01:22:23  team_review    REVIEWING       4 lanes in parallel, done
01:22:24  team_review    APPROVED        (4/4, 13s)  ▸
01:22:25  approval       requested       risk=high approvers=2
01:22:40  approval       granted         by=alice,bob context_hash=b7c2
01:23:15  merge          committed       by=alice sha=def456
```

**Information density:**

| Field | Why it is shown |
|---|---|
| `ctx_hash ✓` | Confirms at a glance that artifact binding was not tampered with |
| `4 lanes in parallel, done` | Confirms no reviewer timed out or was skipped |
| `(4/4, 13s)` | Verdict + vote count + duration in one line |
| `▸` | Expandable marker |

#### 33.4 Presentation of REQUEST_CHANGES

```
01:22:24  team_review    REQUEST_CHANGES  (2/4, 13s)  ▾
          ├─ correctness   request_changes  high    ▾
          │    └─ src/parser.rs:42 empty input unhandled, unwrap() panics
          │    └─ missing test: empty-input path
          ├─ architecture  request_changes  high    ▾
          │    └─ handler calls db directly, skipping the service layer
          ├─ security      approve           —
          └─ policy        approve           —
```

**Expands to Level 1 by default, with the `request_changes` rows highlighted.** `blocking_reasons` are inlined; no extra click.

#### 33.5 Presentation of BLOCKED

```
01:22:24  team_review    BLOCKED  (1 block, 3 approve, 13s)  ▾
          ├─ security      block     critical  ▾
          │    └─ src/exec.rs:17 command_injection (SAST critical)
          │    └─ rule hit: S2 command injection
          ├─ correctness   approve   —
          ├─ architecture  approve   —
          └─ policy        approve   —
```

**On BLOCKED the security row is highlighted in red and the rule hit is marked.** A human may still click "break-glass" to bypass, but must give a reason.

#### 33.6 Presentation of ESCALATED

```
01:22:24  team_review    ESCALATED  (2 approve / 2 block, 13s)  ▾
          ├─ correctness   approve           —
          ├─ architecture  approve           —
          ├─ security      block     high    ▾
          │    └─ src/auth.rs:55 permission check in wrong order (bypass possible)
          └─ policy        block     high    ▾
               └─ touches protected path: .github/CODEOWNERS
          ┌─────────────────────────────────────────────┐
          │ Conflict: security and policy both block,   │
          │ while correctness and architecture both     │
          │ approve. A human must rule.                 │
          │ [agree block] [break-glass] [request changes]│
          └─────────────────────────────────────────────┘
```

**ESCALATED is the only state that both expands to Level 1 by default and shows action buttons.** The conflict reason comes from the arbiter's `arbiter_reasoning`; nothing is re-reviewed.

#### 33.7 Presentation of the approval gate (hands off to 2.F)

```
01:22:25  approval       requested  risk=high  approvers=2  ▾
          ├─ awaiting: alice (tech-lead), bob (security)
          ├─ context_hash: b7c2 (binds ReviewVerdict + CommitRef + PR)
          ├─ timeout: escalate after 4h, reject after 24h
          └─ [view ReviewVerdict]
```

**The approval gate is displayed separately from `team_review`**, but its `context_hash` links to `ReviewVerdict.hash`. Clicking "view ReviewVerdict" jumps straight to the 33.4 / 33.6 view.

---

### 34. Conflict visualisation and human ruling

#### 34.1 Conflict matrix

When the four lanes disagree, show a 4×4 matrix:

```
              corr   sec    arch   policy
correctness    —     ✓      ✓      ✓
security       ✓     —      ✓      ✗
architecture   ✓     ✓      —      ✓
policy         ✓     ✗      ✓      —
```

- `✓` = the two lanes agree (both approve or both block)
- `✗` = the two lanes conflict (one approve, one block)
- `—` = diagonal

**Purpose:** a human sees at a glance which two lanes the conflict is concentrated between. In the example above `security ↔ policy` conflict, i.e. "the security judgement sees risk, but the policy judgement sees a protected-path touch" — plausibly related, so a human can focus there.

#### 34.2 Human ruling options

| Option | Condition | Action |
|---|---|---|
| **Agree with block** | Any lane blocks | `JobResult(failed, human_block)` |
| **break-glass** | Any lane blocks | Record `mode: break_glass`, require a reason, re-check after 24h |
| **Request changes** | Any lane requests changes | `handoff` back to `team_patch` with the conflict summary |
| **Override approve** | ESCALATED only | Record `mode: human_override`, audit-highlighted, no auto-merge |
| **Re-review** | Any lane's verdict is doubtful | Trigger a new `handoff` to `team_review`, `review_round++` |

**Constraints on override approve:**

- Available only in `ESCALATED` (`BLOCKED` cannot be overridden, only break-glass);
- A reason is mandatory (≥ 50 characters);
- No auto-merge: the approval gate and the human merge still apply;
- Writes `decision: human_override`, audit-highlighted for 30 days.

#### 34.3 Ruling decision record

```
decision: team_review_resolution
inputs: {
  verdict_id,
  conflict_matrix,
  chosen_action: block | break_glass | request_changes | override_approve | re_review,
  human_id,
  reason,
  review_round
}
```

---

### 35. Acceptance criteria

| # | Check | Pass condition |
|---|---|---|
| AC-37 | Input allowlist | No reviewer prompt contains an artifact it may not see; `[REDACTED]` placeholders are visible |
| AC-38 | Structured output | Any reviewer output parses against the Appendix D schema; parse failure → `request_changes(parse_error)` |
| AC-39 | Explainable scoring | Any verdict, expanded, shows every `scoring.components` dimension |
| AC-40 | Prompt versioning | `ReviewVerdict` records the four `prompt_version`s plus the arbiter's `prompt_version` |
| AC-41 | Fixed temperature | Reviewer `temperature ≤ 0.1`, security `= 0.0` |
| AC-42 | Rules first | When a protected path / label / secret pattern hits, the rule decides before the LLM |
| AC-43 | No security downgrade | `security_reviewer` over budget → `ESCALATED`, never downgraded |
| AC-44 | Four lanes in parallel | Total duration ≤ max(four lanes) + arbiter; never serialised |
| AC-45 | Arbitration rule | 2 approve / 2 block → `ESCALATED`; ≥3 approve with no high → `APPROVED` |
| AC-46 | Arbiter stays in scope | Arbiter prompt contains no full diff; it introduces no new findings |
| AC-47 | Fold levels | `APPROVED` defaults to Level 0; `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` default to Level 1 |
| AC-48 | Conflict matrix | Matrix visible on `ESCALATED`, conflicting pairs highlighted |
| AC-49 | Ruling reachable | On `ESCALATED`, the human action buttons are one click away |
| AC-50 | Override constraints | `override_approve` only in ESCALATED, reason ≥ 50 characters |
| AC-51 | context_hash link | The approval gate's `context_hash` jumps to the `ReviewVerdict` |
| AC-52 | Calibration loop | Blind-review samples are written to `calibration_ledger`; the monthly report is generated |
| AC-53 | False-negative alarm | When the false-negative rate > 5%, that reviewer's `approve` threshold is raised automatically |
| AC-54 | Complete decision chain | The 2.G view shows the whole chain from `handoff.requested` to `human_override` |

---

### Appendix F: Full prompt templates

#### F.1 `correctness_reviewer` (full)

```
[SYSTEM]
You are correctness_reviewer on team_review. You review ONE patch.
You do NOT modify code. Output ONLY valid JSON.
Temperature 0.1. If uncertain, choose request_changes.
Prompt version: corr-v2.3.

[CONTEXT]
intent: {{Intent}}
plan: {{Plan}}
patch: {{Patch}}
test_report: {{TestReport}}

[ROLE_SECTION]
Your job: decide whether this patch is logically correct and adequately tested
against the stated intent. You are NOT reviewing style, security, or architecture.

[TASK_SECTION]
Check each item:
C1. Every acceptance_criterion is covered by code or tests. Map each criterion to evidence.
C2. Null/empty/boundary/exception paths are handled.
C3. No swallowed errors (empty catch, ignored return values).
C4. Concurrency/reentrancy/idempotency not broken.
C5. TestReport.coverage_delta is consistent with the change size.
C6. TestReport.failures are genuinely unrelated (flaky), not hidden regressions.
C7. Patch does not touch Intent.out_of_scope.
C8. No "test passes but assertion is wrong" patterns.

[SCORING_RUBRIC]
correctness_score = 1.0
  - 0.30 * (uncovered_criteria / total_criteria)
  - 0.20 * (unhandled_boundary_paths / identified_boundary_paths)
  - 0.20 * (swallowed_errors / identified_error_sites)
  - 0.15 * (coverage_delta < 0 ? 1 : 0)
  - 0.15 * (touched_out_of_scope ? 1 : 0)

verdict:
  >= 0.85 -> approve (low)
  0.60-0.85 -> request_changes (medium)
  < 0.60 -> request_changes (high)
  any security-relevant logic error -> block (high)

[OUTPUT_SCHEMA]
{{CorrectnessReport schema}}

[FEW_SHOT_EXAMPLES]
Example 1 (approve): patch adds a null check + test; score 0.95.
Example 2 (request_changes): patch unwraps user input; score 0.55.
Example 3 (block): patch bypasses auth branch; score 0.30.

[CONSTRAINTS]
- Do not reference artifacts not in [CONTEXT].
- Do not speculate beyond Intent.
- Every finding must cite file + line.
- blocking_reasons <= 5.
- Output JSON only.
```

#### F.2 `security_reviewer` (differences only)

```
[SYSTEM]
You are security_reviewer. Temperature 0.0. No downgrade.
Prompt version: sec-v1.8.

[ROLE_SECTION]
Identify security vulnerabilities, secret leaks, supply-chain risks,
permission expansion, and injection surfaces. You are the last line of defense.

[TASK_SECTION]
S1. Hardcoded secrets (regex + entropy > 4.5).
S2. Command injection.
S3. SQL/NoSQL injection.
S4. Path traversal.
S5. Insecure deserialization (pickle/eval/unsafe).
S6. Privilege escalation (chmod 777, sudo, root container).
S7. Supply chain (unpinned deps, known CVEs).
S8. SSRF.
S9. Sensitive data in logs.
S10. Crypto misuse (ECB, fixed IV, weak RNG).
S11. SAST critical findings fixed or waived.

[SCORING_RUBRIC]
security_score = 1.0
  - 0.50 * (any critical ? 1 : 0)
  - 0.25 * (high_findings / max(high_identified, 1))
  - 0.10 * (medium_findings / max(medium_identified, 1))
  - 0.10 * (supply_chain_risk / 3)
  - 0.05 * (sast_critical_unfixed ? 1 : 0)

verdict:
  1.0 and no findings -> approve
  0.80-1.0 with medium -> request_changes (medium)
  0.50-0.80 -> request_changes (high)
  < 0.50 or any critical -> block (high)

[SPECIAL_RULES]
- S1/S6/S11 hit by rule -> immediate block, LLM confirms only.
- Critical path (auth/crypto) -> dual-model cross-check.
- No downgrade on budget exhaustion -> ESCALATED.
```

#### F.3 `architecture_reviewer` (differences only)

```
[ROLE_SECTION]
Judge design soundness, coupling, pattern consistency, maintainability,
and ADR triggering. You are NOT reviewing logic or security.

[TASK_SECTION]
A1. No new circular dependencies.
A2. Layering preserved (no UI->DB direct).
A3. No reinventing existing utilities.
A4. Public API changes reflected in DocsPatch.
A5. ADR triggered when required (execution model / security model /
    replay idempotency / storage).
A6. Naming/structure consistent with existing code.
A7. No unmarked temporary hacks.
A8. Config/constants externalized (no magic values).

[SCORING_RUBRIC]
architecture_score = 1.0
  - 0.30 * (new_cycle ? 1 : 0)
  - 0.20 * (layering_broken ? 1 : 0)
  - 0.15 * (public_api_undocumented ? 1 : 0)
  - 0.15 * (adr_required_not_triggered ? 1 : 0)
  - 0.10 * (reinvented_wheel ? 1 : 0)
  - 0.10 * (magic_values / max(identified, 1))

verdict:
  >= 0.90 -> approve
  0.70-0.90 -> request_changes (medium)
  < 0.70 -> request_changes (high)
  ADR required not triggered + affects execution model -> block
```

#### F.4 `policy_reviewer` (rules dominate)

```
[SYSTEM]
You are policy_reviewer. Most checks are rule-based.
LLM is used ONLY for label appropriateness (P1) and checklist quality (P5).
Prompt version: pol-v1.2.

[CONTEXT]
intent: {{Intent}}
target_files: {{Plan.target_files}}
pr_checklist: {{PR.checklist}}
repo_config: {{.ship/, CODEOWNERS, ADR/}}
// NOTE: patch content is [REDACTED] by design.

[TASK_SECTION]
P1. Required labels present (rule + LLM for appropriateness).
P2. Protected path untouched (rule).
P3. ADR triggered by path match (rule).
P4. Approval required by risk_level mapping (rule -> 2.F).
P5. PR checklist complete (rule + LLM for quality).
P6. Commit message follows Conventional Commits (rule).
P7. Release gating if release/* touched (rule).
P8. needs-human label requires approval (rule).

[SCORING_RUBRIC]
policy_score = 1.0
  - 0.40 * (protected_path_touched ? 1 : 0)
  - 0.30 * (adr_required_not_triggered ? 1 : 0)
  - 0.15 * (label_missing ? 1 : 0)
  - 0.10 * (checklist_incomplete ? 1 : 0)
  - 0.05 * (commit_nonconforming ? 1 : 0)

verdict:
  1.0 -> approve
  0.70-1.0 -> request_changes (medium)
  < 0.70 -> block (high)
```

#### F.5 `arbiter` (summary input)

```
[SYSTEM]
You are arbiter. You aggregate four reviewer summaries. You do NOT re-review.
You do NOT introduce new findings. Prompt version: arb-v1.1.

[CONTEXT]
correctness_summary: {verdict, severity, score, top3_reasons}
security_summary:    {verdict, severity, score, top3_reasons}
architecture_summary:{verdict, severity, score, top3_reasons}
policy_summary:      {verdict, severity, score, top3_reasons}
// NOTE: full diff is [REDACTED].

[RULE_LAYER]  // executed before LLM
if any block -> BLOCKED
if all approve -> APPROVED
if count(approve) >= 3 and no high request_changes -> APPROVED
if count(approve) == 2 and count(block) == 2 -> ESCALATED
else -> LLM_DECIDE

[LLM_DECIDE]
Choose one: request_changes | escalate | approve
- If choosing request_changes: cite specific reviewer + rule.
- If choosing escalate: state which two reviewers conflict.
- If choosing approve: only allowed if no block and >=3 approve.

[CONSTRAINTS]
- Do not mention issues not present in summaries.
- Output JSON only.
```

---

### Appendix G: Decision-view JSON structures

#### G.1 Main-chain node

```json
{
  "node_id": "team_review:01HZ...",
  "correlation_id": "corr-01HY...",
  "ts": "2024-12-10T01:22:24Z",
  "stage": "team_review",
  "decision": "APPROVED",
  "summary": {
    "votes": {"approve": 4, "request_changes": 0, "block": 0},
    "duration_ms": 13000,
    "collapsed_by_default": true,
    "expand_level_default": 0
  },
  "links": {
    "verdict_id": "01HX...",
    "handoff_id": "01HZ...",
    "patch_hash": "a3f9...",
    "approval_id": "01HA..."
  }
}
```

#### G.2 Level 1 expansion

```json
{
  "node_id": "team_review:01HZ...",
  "expand_level": 1,
  "reviewers": [
    {
      "role": "correctness",
      "verdict": "approve",
      "severity": "low",
      "score": 0.92,
      "model": "paid-mini",
      "prompt_version": "corr-v2.3",
      "report_id": "01HX...",
      "top_findings": []
    },
    {
      "role": "security",
      "verdict": "approve",
      "severity": "low",
      "score": 1.00,
      "model": "paid-pro",
      "prompt_version": "sec-v1.8",
      "report_id": "01HX...",
      "top_findings": []
    },
    {
      "role": "architecture",
      "verdict": "approve",
      "severity": "low",
      "score": 0.95,
      "model": "paid-mini",
      "prompt_version": "arch-v1.4",
      "report_id": "01HX...",
      "top_findings": []
    },
    {
      "role": "policy",
      "verdict": "approve",
      "severity": "low",
      "score": 1.00,
      "model": "rule+llm",
      "prompt_version": "pol-v1.2",
      "report_id": "01HX...",
      "top_findings": []
    }
  ],
  "arbiter": {
    "aggregate": "approve",
    "rule_path": "all_approve",
    "reasoning": "All four reviewers approve; no high-severity request_changes."
  }
}
```

#### G.3 Level 2 expansion (single lane)

```json
{
  "role": "correctness",
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "checks_passed": "8/8",
  "scoring": {
    "total": 0.92,
    "components": {
      "acceptance_coverage": 1.00,
      "edge_case_handling": 1.00,
      "error_handling": 0.80,
      "coverage_delta_ok": 1.00,
      "scope_ok": 1.00
    }
  },
  "findings": [
    {
      "file": "src/parser.rs",
      "line": 88,
      "issue": "error swallowed by `let _ =`",
      "severity": "medium"
    }
  ],
  "model_metadata": {
    "model_id": "paid-mini",
    "prompt_version": "corr-v2.3",
    "temperature": 0.1,
    "tokens_in": 8200,
    "tokens_out": 640
  }
}
```

#### G.4 ESCALATED conflict view

```json
{
  "node_id": "team_review:01HZ...",
  "decision": "ESCALATED",
  "expand_level": 1,
  "conflict_matrix": {
    "correctness": {"security": true, "architecture": true, "policy": true},
    "security":    {"correctness": true, "architecture": true, "policy": false},
    "architecture":{"correctness": true, "security": true, "policy": true},
    "policy":      {"correctness": true, "security": false, "architecture": true}
  },
  "conflict_pairs": [
    {"a": "security", "b": "policy", "reason": "security blocks on auth ordering; policy blocks on protected path"}
  ],
  "arbiter_reasoning": "2 approve / 2 block. security and policy both block but for different reasons. Escalated to human.",
  "human_actions": [
    {"action": "agree_block", "enabled": true},
    {"action": "break_glass", "enabled": true, "requires_reason": true},
    {"action": "request_changes", "enabled": true},
    {"action": "override_approve", "enabled": true, "requires_reason": true, "min_reason_chars": 50},
    {"action": "re_review", "enabled": true}
  ]
}
```

---

**End of Part III.**

> **Delivery advice:**
> 1. **Land `correctness` + `policy` prompts first** (one LLM-semantic lane, one rule-dominant lane); they can run within two weeks. `security` / `architecture` extend the same skeleton at low risk.
> 2. **Write `scoring.components` from day one** — it is the only basis for calibration, and retrofitting it is expensive.
> 3. **For 2.G, build Level 0 + Level 1 first**; use "view full JSON" as the fallback for Level 2. Do not start with fancy visualisation.
> 4. **The conflict matrix** is the minimum viable view for ESCALATED; without it a human has to hunt for contradictions across four reports, and ruling becomes 5–10× slower.
> 5. **The 50-character reason on `override_approve`** is not formalism — it is the input to audit and calibration, worth far more than "clicked approve".

The calibration ledger and the folded presentation of the nine `team_patch` sub-states follow in Part IV.

---

## Part IV — Calibration ledger and the 2.G folding of `team_patch`

*§36–§47, Appendices H–J*

> Part IV continues Parts I–III. This part adds two blocks: (1) **the calibration_ledger schema and monthly report generation logic** — so that blind review samples, consistency metrics, and threshold adjustment form a closed loop; (2) **the fold presentation of team_patch's 9 sub-states in the 2.G decision view** — aligned with team_review's fold levels, so that the 9 sub-states do not drown the main chain.

---

### 36. Calibration ledger design principles

| # | Principle | Meaning |
|---|---|---|
| C1 | **Immutable samples** | once in the ledger, neither the blind review sample nor the agent verdict can be modified; corrections go through new records |
| C2 | **Bidirectionally traceable** | from a ledger record you can trace to `verdict_id`, `reviewer`, `prompt_version`, `model_id`, `human_id` |
| C3 | **Stratified sampling** | stratified by `(reviewer_role, verdict, severity)`, guaranteeing samples in every cell and avoiding "all samples are approve" |
| C4 | **Recomputable metrics** | every metric carries `formula_version` and `window`; historical metrics can be recomputed at any point in time |
| C5 | **Actions justified** | every threshold adjustment must reference specific ledger records; no "tuning by feel" |
| C6 | **Rollback safety** | threshold adjustments are rollback-able; rollback does not delete the ledger, it only appends `action_reverted` |
| C7 | **False negatives first** | a false negative (missed report) carries 3× the weight of a false positive; highlighted separately during metric aggregation |

**Why C3 matters:** with purely random sampling, `block` samples might number only 2 in a month, making metrics unreliable. Stratified sampling guarantees that every `(reviewer, verdict, severity)` combination has at least `min_per_stratum = 5` samples.

---

### 37. Ledger schema

#### 37.1 Three record types

| Type | When written | Role |
|---|---|---|
| `sample` | at sampling time | records "this verdict was sampled" |
| `blind_review` | human completes the blind review | records the human's independent conclusion + scoring |
| `comparison` | after both exist | records agreement/disagreement and the differing dimensions |

**Why three records rather than one:** blind review may be delayed (human scheduling); `sample` is persisted first, `blind_review` is filled in later, `comparison` is generated last. The three records are linked through `sample_id`, avoiding "you can only record after the human finishes reviewing".

#### 37.2 `sample` record

```
sample_id        : ULID
tenant_id        : ...
verdict_id       : points to ReviewVerdict
job_id           : ...
reviewer_role    : correctness | security | architecture | policy
agent_verdict    : approve | request_changes | block | escalate
agent_severity   : low | medium | high
agent_score      : float
prompt_version   : string
model_id         : string
sampled_at       : ts
stratum          : "{reviewer_role}:{agent_verdict}:{agent_severity}"
sample_reason    : random | stratum_fill | incident_triggered
```

#### 37.3 `blind_review` record

```
blind_review_id  : ULID
sample_id        : ULID
human_id         : string
human_role       : tech-lead | security | maintainer
human_verdict    : approve | request_changes | block
human_severity   : low | medium | high
human_score      : float
human_findings   : [{file, line, issue, severity}]   // ≤ 10 entries
human_reasoning  : string                            // ≥ 20 characters
reviewed_at      : ts
review_duration_min : int
```

**`human_reasoning` is the semantic input to calibration:** metrics only tell you "disagreement"; reasoning tells you "why the disagreement" — whether the agent missed something or the human was overly conservative.

#### 37.4 `comparison` record

```
comparison_id    : ULID
sample_id        : ULID
agreement        : full | partial | none
verdict_match    : bool
severity_match   : bool
score_delta      : float      // agent_score − human_score
delta_direction  : agent_higher | agent_lower | equal
finding_overlap  : {overlap: int, agent_only: int, human_only: int}
classification   : true_positive | false_positive | false_negative
                 | true_negative | severity_mismatch | score_drift
compared_at      : ts
```

**`classification` is the core field:**

| Classification | Definition |
|---|---|
| `true_positive` | both agent and human `request_changes`/`block`, finding overlap ≥ 50% |
| `false_positive` | agent `request_changes`/`block`, human `approve` |
| `false_negative` | agent `approve`, human `request_changes`/`block` |
| `true_negative` | both `approve` |
| `severity_mismatch` | verdict agrees but severity differs |
| `score_drift` | verdict agrees but `\|score_delta\| > 0.15` |

**The finding details of `false_negative` must be retained** — they are the most direct input for prompt improvement.

---

### 38. Blind review sample lifecycle

#### 38.1 State machine

```
      ┌──────────┐
      │ SAMPLED  │  written at sampling time
      └────┬─────┘
           │ human claims it
           ▼
      ┌──────────┐
      │ ASSIGNED │
      └────┬─────┘
           │ human submits
           ▼
      ┌──────────────┐
      │ REVIEWED     │
      └────┬─────────┘
           │ automatic comparison
           ▼
      ┌──────────────┐
      │ COMPARED     │
      └────┬─────────┘
           │ monthly aggregation
           ▼
      ┌──────────────┐
      │ AGGREGATED   │
      └──────────────┘

  ASSIGNED ──timeout 7d──► EXPIRED (re-sample)
```

#### 38.2 Sampling algorithm

```
for each reviewer_role:
  for each (verdict, severity) stratum:
    n_target = max(min_per_stratum, ceil(rate × stratum_size))
    n_existing = count(sample where stratum, window=today)
    n_sample = max(0, n_target − n_existing)
    if n_sample > 0:
      pick n_sample random verdicts from stratum
      write sample { reason: stratum_fill }
```

**Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `rate` | 0.05 | base sampling rate |
| `min_per_stratum` | 5 | minimum samples per stratum |
| `window` | current day | sampling per day |
| `max_per_day` | 20 | prevent human overload |
| `incident_triggered` | forced 100% | incident-related verdicts are forced into full sampling |

**`incident_triggered`:** if a `job_id` triggers an incident within 7 days after merge, its `ReviewVerdict` is forced into the sample and does not count against the random quota.

#### 38.3 Assignment and timeout

| Step | Rule |
|---|---|
| Assignment | matched by `human_role`: `security` reviewer → `security` human; the rest → `tech-lead` |
| Load balancing | each person ≤ `max_per_day / human_count` samples per day |
| Timeout | not submitted within 7 days → `EXPIRED`, re-sample, record `expired_count` |
| Escalation | the same `verdict_id` `EXPIRED` 2 times in a row → escalate to `maintainer` |

---

### 39. Consistency metric computation

#### 39.1 Metric definitions

| Metric | Formula | Window | Target |
|---|---|---|---|
| **Agreement rate** | `true_positive + true_negative / total_comparison` | monthly rolling | ≥ 0.85 |
| **False negative rate** | `false_negative / (false_negative + true_positive)` | monthly rolling | ≤ 0.05 |
| **False positive rate** | `false_positive / (false_positive + true_negative)` | monthly rolling | ≤ 0.15 |
| **Score bias** | `mean(\|score_delta\|)` | monthly rolling | ≤ 0.10 |
| **Severity agreement rate** | `severity_match / total_comparison` | monthly rolling | ≥ 0.80 |
| **Four-route independence** | proportion where the four verdicts are exactly identical | monthly rolling | ≤ 0.60 |
| **Finding overlap rate** | `mean(overlap / (overlap + agent_only + human_only))` | monthly rolling | ≥ 0.50 |

**Formula version:** every metric carries `formula_version: "v1.0"`; when a formula changes, the old metrics are retained and new metrics use a new version number.

#### 39.2 Stratified metrics

Every metric is computed simultaneously:

| Dimension | Why stratify |
|---|---|
| `reviewer_role` | a false negative in security is more dangerous than in correctness |
| `agent_verdict` | look at the false negative rate of `approve` separately (missed reports) |
| `prompt_version` | compare the effect of version iterations |
| `model_id` | compare the effect of model switches |
| `stratum` | alert small strata separately |

**Alert rules:**

| Condition | Action |
|---|---|
| `false_negative_rate > 0.05` (any reviewer) | `raise_approve_threshold` |
| `false_negative_rate > 0.10` | `escalate_to_maintainer` + pause that reviewer's auto-approve |
| `false_positive_rate > 0.15` | `lower_approve_threshold` |
| `score_bias > 0.10` | `recalibrate_weights` |
| `independence > 0.60` | `rotate_model_pair` |
| any stratum with samples < 5 | expand sampling rate 1.5× |

---

### 40. Monthly report generation

#### 40.1 Generation flow

```
1st of each month, 02:00 UTC (cron-sweep, P2 tier)
  1. Pull all `comparison` records from last month
  2. Compute metrics x strata
  3. Compare against targets -> build the alert list
  4. Compare against last month -> compute trends
  5. Generate the recommended-action list (not executed automatically)
  6. Write the `calibration_report` record
  7. Push to L6 (console + digest)
```

#### 40.2 Report structure

```
{
  "report_id": "ULID",
  "tenant_id": "...",
  "period": "2024-12",
  "generated_at": "2025-01-01T02:00:00Z",
  "summary": {
    "total_samples": 120,
    "total_comparisons": 115,
    "expired_samples": 5,
    "overall_agreement": 0.88,
    "overall_false_negative": 0.03,
    "overall_false_positive": 0.09
  },
  "by_reviewer": { ... },
  "by_prompt_version": { ... },
  "by_model": { ... },
  "trends": { ... },
  "alerts": [ ... ],
  "recommended_actions": [ ... ],
  "requires_human_review": true
}
```

#### 40.3 Alert grading

| Level | Condition | Action |
|---|---|---|
| `info` | Metric within target, trend improving | Record only |
| `warn` | Metric approaching threshold (e.g. false negative 0.04) | Highlight in the report |
| `critical` | Metric over threshold | Push to L6 + generate recommended actions |
| `blocker` | False negative > 0.10, or over threshold two months running | Pause auto-approve, escalate to maintainer |

#### 40.4 Trend analysis

| Trend | Determination |
|---|---|
| `improving` | This month ≥ 5% better than last month |
| `stable` | Change < 5% |
| `degrading` | ≥ 5% worse |
| `volatile` | Month-to-month swing > 20% |

**Handling `volatile`:** the sample size is probably insufficient; the report marks `low_confidence` and recommends expanding sampling.

---

### 41. Automatic adjustment actions

#### 41.1 Action catalogue

| Action | Trigger | Scope | Reversible |
|---|---|---|---|
| `raise_approve_threshold` | False-negative rate over threshold | That reviewer's approve threshold +0.05 (cap 0.95) | Yes |
| `lower_approve_threshold` | False-positive rate over threshold | Threshold −0.05 (floor 0.75) | Yes |
| `recalibrate_weights` | Scoring bias over threshold | That reviewer's scoring weights, adjusted in the direction of the bias | Yes |
| `rotate_model_pair` | Independence too low | Rotate that reviewer's model | Yes |
| `freeze_prompt_version` | New version's metrics worse than the old | Roll back to the previous prompt version | Yes |
| `expand_sampling` | A stratum has too few samples | Sampling rate × 1.5 for two weeks | Yes |
| `pause_auto_approve` | False negative > 0.10 | That reviewer's `approve` forced to `request_changes` | Yes |
| `escalate_to_maintainer` | blocker | Push for a human decision | Yes |

#### 41.2 Action execution rules

```
1. The report generates recommended_actions (not executed automatically)
2. If the action is marked auto_executable: true (e.g. expand_sampling, rotate_model_pair):
     -> execute immediately, write action_log
3. If the action touches a threshold (raise/lower/pause):
     -> requires maintainer confirmation within 7 days
     -> no confirmation on timeout -> execute automatically + alert
4. Every execution writes decision: calibration_action
5. Within 30 days after execution, if the metric has not improved -> auto-revert + escalate
```

**Why threshold changes are not executed immediately:** a threshold directly changes agent behaviour; a wrong change produces mass false positives or false negatives. The maintainer gets a 7-day window, with a timeout as the backstop against "nobody looked".

#### 41.3 Action log schema

```
action_id        : ULID
report_id        : ULID
action_type      : enum
target           : {reviewer_role, prompt_version?, model_id?}
before           : {...}
after            : {...}
triggered_by     : {metric, value, threshold, ledger_sample_ids: []}
executed_by      : system | human_id
executed_at      : ts
auto_executable  : bool
revert_window    : 30d
status           : applied | reverted | expired
outcome          : {metric_before, metric_after, delta}  // filled 30 days later
```

**`triggered_by.ledger_sample_ids` is the key field:** every action must trace back to concrete samples; nothing is tuned "by feel".

#### 41.4 Rollback rules

| Condition | Action |
|---|---|
| Within 30 days the metric has not improved (`delta < 5%`) | Auto-revert |
| Within 30 days the metric got worse | Immediate revert + alert |
| The same action reverted twice | Escalate to maintainer, suspend automatic adjustment |

---

### 42. Ledger storage and retention

| Aspect | Recommendation |
|---|---|
| Storage | append-only, same store or same partitioning policy as the decision log |
| Retention | 90 days hot (queryable); ≥ 3 years cold (compliance + long-term calibration) |
| Indexes | `sample_id`, `verdict_id`, `reviewer_role`, `stratum`, `prompt_version`, `model_id`, `compared_at` |
| Redaction | When `human_findings` contains code snippets, apply the L1 redaction rules |
| Volume estimate | 5% sampling × 1,000 verdicts/month ≈ 50 samples/month; ≈ 1,800 over 3 years — negligible |
| Backup | Same policy as the decision log |

---

### 43. 2.G view: folding levels for `team_patch`

#### 43.1 Design goals

| # | Goal | Counter-example |
|---|---|---|
| T1 | **Nine sub-states do not drown the main chain** | Fold to one line by default, showing only "start → end + rounds + duration" |
| T2 | **Loops visible** | Multiple `coder_round` fallbacks must be readable at a glance, not nine flat rows |
| T3 | **Failure points highlighted** | The sub-state that triggered the handoff must be highlighted |
| T4 | **Artifacts traceable** | Each sub-state links to its artifact hash |
| T5 | **Aligned with `team_review`** | Same fold-level naming and interaction (Level 0–3) |
| T6 | **CI wait does not mislead** | A long `AWAITING_CI` wait is annotated separately, not mixed into "duration" |

#### 43.2 Fold levels

```
Level 0: one line in the main chain
  team_patch  SUCCEEDED  (9 sub-states, 3 rounds, 18m)  ▸

Level 1: sub-state summary (after expanding)
  team_patch  SUCCEEDED
  ├─ PLANNING              ✓  12s    ▸
  ├─ CODING.REBASING       ✓  8s     ▸
  ├─ CODING.EDITING        ↻  3 rounds  ▸   ← loop highlighted
  ├─ REVIEWING.PRE_REVIEW  ✓  4s     ▸
  ├─ TESTING               ✓  6m     ▸
  ├─ CODING.DOCUMENTING    ✓  15s    ▸
  ├─ REVIEWING.FINAL       ✓  3s     ▸
  ├─ INTEGRATING.COMMITTING✓  2s     ▸
  ├─ INTEGRATING.PR_OPENING✓  5s     ▸
  └─ INTEGRATING.AWAITING_CI ✓  11m  ▸   ← CI wait annotated separately

Level 2: single sub-state detail (expand again)
  CODING.EDITING  ↻ 3 rounds
  ├─ Round 1: patch_hash=a1b2  → TESTING failed (2 real_failure)
  ├─ Round 2: patch_hash=c3d4  → PRE_REVIEW rejected (1 high)
  ├─ Round 3: patch_hash=e5f6  → passed
  ├─ model: local-7b  budget_used: $0.18 / $0.20
  └─ [view each round's Patch JSON]

Level 3: raw artifacts
  → Patch (round 1/2/3) + TestReport + PreReviewReport in full
```

**Level 0 is the default.** `SUCCEEDED` stays folded; `FAILED` / `HANDOFF` expand to Level 1 by default.

---

### 44. Level 0–3 presentation detail

#### 44.1 Level 0: one line in the main chain

```
01:20:05  team_patch   SUCCEEDED   (9 sub-states, 3 rounds, 18m)  ▸
```

| Field | Meaning | Why it is shown |
|---|---|---|
| `9 sub-states` | Number of sub-states traversed | Confirms nothing was skipped |
| `3 rounds` | Maximum `coder_round` | Shows the number of revisions at a glance |
| `18m` | Total duration (excluding the `AWAITING_CI` wait) | Separates "compute time" from "wait time" |
| `▸` | Expandable | Consistent interaction |

**Why `18m` excludes `AWAITING_CI`:** the CI wait can be hours; mixing it in strips "team duration" of meaning. The CI wait is annotated separately at Level 1.

#### 44.2 Level 1: sub-state summary

```
01:20:05  team_patch   SUCCEEDED   ▾
          ├─ PLANNING               ✓  12s
          ├─ CODING.REBASING        ✓  8s
          ├─ CODING.EDITING         ↻  3 rounds  ▾
          ├─ REVIEWING.PRE_REVIEWING✓  4s
          ├─ TESTING                ✓  6m
          ├─ CODING.DOCUMENTING     ✓  15s
          ├─ REVIEWING.FINAL_REVIEWING ✓ 3s
          ├─ INTEGRATING.COMMITTING ✓  2s
          ├─ INTEGRATING.PR_OPENING ✓  5s
          └─ INTEGRATING.AWAITING_CI ✓  11m (8m of it waiting)
```

**Symbol semantics:**

| Symbol | Meaning |
|---|---|
| `✓` | Passed, no fallback |
| `↻` | Had a fallback (`coder_round > 1`) |
| `✗` | Failed, triggering a fallback or termination |
| `⚠` | Passed with a warning (e.g. flaky test) |
| `…` | In progress |
| `⏸` | Blocked (`blocked_on_approval` / `blocked_on_dependency`) |

**Loop highlight:** `↻ 3 rounds` is orange; expanding shows each round.

**CI wait annotation:** `11m (8m of it waiting)` means 11 minutes total, 8 of them spent waiting on CI.

#### 44.3 Level 2: single sub-state detail

```
CODING.EDITING  ↻ 3 rounds  ▾
├─ Round 1  patch_hash=a1b2  → TESTING failed (2 real_failure)
│    └─ src/parser.rs:42 null check missing
│    └─ src/parser.rs:88 error swallowed
├─ Round 2  patch_hash=c3d4  → PRE_REVIEW rejected (1 high)
│    └─ scope creep: touched src/config.rs (not in Plan.target_files)
├─ Round 3  patch_hash=e5f6  → passed
├─ model: local-7b  prompt: coder-v3.1
├─ budget_used: $0.18 / $0.20  ▸
└─ [view each round's Patch JSON]
```

**Every round must show:**

| Field | Why |
|---|---|
| `patch_hash` | Distinguishes the rounds |
| `→ failure reason` | Shows why the fallback happened, at a glance |
| Failure point (file:line + issue) | No need to open the JSON |
| `model` + `prompt` | Calibration and reproducibility |
| `budget_used` | Cost transparency |

**Budget expansion (Level 2.5):**

```
budget_used: $0.18 / $0.20  ▾
├─ planner:   $0.02 / $0.03
├─ coder:     $0.12 / $0.09  ⚠ over budget (integrator lent $0.03)
├─ tester:    $0.02 / $0.04
├─ reviewer:  $0.02 / $0.04
└─ integrator:$0.00 / $0.01
```

**Over-budget highlight:** `⚠ over budget` plus the source of the reallocation, matching the `budget_realloc` decision.

#### 44.4 Level 3: raw artifacts

Clicking "view each round's Patch JSON" expands:

```
Round 1 Patch (a1b2...)
{
  "patch_id": "01HX...",
  "plan_id": "01HY...",
  "base_ref": "main@def456",
  "head_ref": "feature/parser-fix",
  "diff": "...",
  "diff_hash": "a1b2...",
  "files_touched": ["src/parser.rs"],
  "lines_added": 38,
  "lines_removed": 4,
  "coder_round": 1,
  "version": 1
}
```

---

### 45. Presenting loops and fallbacks

#### 45.1 Three ways to present a loop

| Way | Use | Pro | Con |
|---|---|---|---|
| **Folded rounds** | Level 1 | Compact | Still takes space when rounds are many |
| **Timeline** | Level 2 | Order is obvious | Takes space |
| **Sankey diagram** | Level 2 (optional) | Flow is visible | Complex to implement |

**Recommendation: folded rounds (`↻ 3 rounds`) at Level 1, timeline at Level 2.**

#### 45.2 Timeline presentation

```
CODING.EDITING  ↻ 3 rounds
timeline:
  01:20:18  Round 1  patch=a1b2  →  TESTING
  01:21:05  Round 1  ✗  TESTING failed (2 real_failure)
  01:21:06  Round 2  patch=c3d4  →  PRE_REVIEW
  01:21:20  Round 2  ✗  PRE_REVIEW rejected (scope creep)
  01:21:21  Round 3  patch=e5f6  →  PRE_REVIEW
  01:21:25  Round 3  ✓  passed
```

**One event per line; `→` enters the downstream sub-state, `✗` is a fallback, `✓` is a pass.**

#### 45.3 Fallback-reason aggregation

```
fallback reasons:
├─ TESTING failed: 2 times
│    ├─ null check missing (parser.rs:42)
│    └─ error swallowed (parser.rs:88)
└─ PRE_REVIEW rejected: 1 time
     └─ scope creep (config.rs)
```

**Purpose:** a human sees "mostly stuck on tests" or "mostly stuck on scope" without reading every round.

#### 45.4 Over-round presentation

```
CODING.EDITING  ↻ 4 rounds  ✗ over cap
├─ Round 1–3 ...
├─ Round 4  patch=g7h8  → TESTING failed
└─ ⚠ coder_round > max_coder_rounds (3) → HANDOFF(team_review)
```

**When over the cap:**

- `↻ 4 rounds` is highlighted in red;
- `✗ over cap` is marked;
- The last line shows what triggered the handoff;
- The whole node links to the `handoff.requested` event.

---

### 46. Fold alignment between `team_patch` and `team_review`

#### 46.1 Unified interaction

| Interaction | `team_patch` | `team_review` |
|---|---|---|
| Default fold | `SUCCEEDED` → Level 0 | `APPROVED` → Level 0 |
| Default expand | `FAILED`/`HANDOFF` → Level 1 | `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` → Level 1 |
| Expand symbol | `▸` / `▾` | `▸` / `▾` |
| State symbols | `✓ ↻ ✗ ⚠ … ⏸` | `✓ ✗ ⚠ ⏸` |
| Raw-artifact entry | "view JSON" | "view JSON" |
| Link to decision | Each sub-state links to its `team_internal` decision | Each lane links to its reviewer report |

#### 46.2 Continuous presentation in the main chain

```
01:20:05  team_patch   SUCCEEDED   (9 sub-states, 3 rounds, 18m)  ▸
01:22:10  team_patch   handoff     → team_review (coder_rounds_exceeded)  ▸
01:22:11  team_review  INTAKE      ctx_hash=a3f9 ✓  ▸
01:22:24  team_review  APPROVED    (4/4, 13s)  ▸
01:22:25  approval     requested   risk=high  approvers=2  ▸
```

**The fold levels of `team_patch` and `team_review` are independent:** expanding `team_patch` does not change `team_review`'s fold state, or vice versa.

#### 46.3 Presenting the handoff

```
01:22:10  team_patch   handoff   → team_review  ▾
          ├─ reason: coder_rounds_exceeded (4 > 3)
          ├─ context_bundle:
          │    ├─ patch_hash: e5f6...
          │    ├─ test_report: 2 failures
          │    └─ budget_consumed: $0.22 / $0.25
          └─ [view team_review record]
```

**`reason` must be shown:** a human needs to see at a glance why the work was handed over.

**`context_bundle` summary:** show only the three key fields, not everything; the full bundle is at Level 2.

---

### 47. Acceptance criteria

#### 47.1 Calibration ledger

| # | Check | Pass condition |
|---|---|---|
| AC-55 | Stratified sampling | Every `(reviewer, verdict, severity)` stratum has ≥ `min_per_stratum` samples |
| AC-56 | Immutable samples | Editing a `sample` record is rejected; corrections go to a new record |
| AC-57 | Two-way traceability | `comparison_id` traces to `verdict_id` → `prompt_version` → `model_id` |
| AC-58 | Recomputable metrics | Given `formula_version` and `window`, historical metrics can be recomputed |
| AC-59 | False negatives highlighted | The monthly report highlights `false_negative` separately, weight 3× |
| AC-60 | Actions justified | Every `action` carries `triggered_by.ledger_sample_ids` |
| AC-61 | Timeout backstop | A threshold change unconfirmed for 7 days → executed automatically + alert |
| AC-62 | Rollback safety | No improvement within 30 days → auto-revert; two reverts → suspend automatic adjustment |
| AC-63 | Incident forcing | Incident-related verdicts enter the sample at 100%, outside the random quota |
| AC-64 | Expired re-sampling | `EXPIRED` samples are re-sampled and `expired_count` is recorded |

#### 47.2 2.G `team_patch` folding

| # | Check | Pass condition |
|---|---|---|
| AC-65 | Default fold | `SUCCEEDED` at Level 0; `FAILED`/`HANDOFF` at Level 1 |
| AC-66 | Loop visible | `↻ 3 rounds` visible at Level 1; expanding shows each round |
| AC-67 | Failure points highlighted | Each round's fallback reason is inlined at Level 2 |
| AC-68 | CI wait separated | The `AWAITING_CI` wait is annotated separately and excluded from team duration |
| AC-69 | Budget transparent | `budget_used` visible at Level 2, over-budget highlighted with the reallocation source |
| AC-70 | Over-round marking | When `coder_round > max`, `↻ N rounds ✗ over cap` is highlighted in red |
| AC-71 | Aligned with `team_review` | Fold symbols, state symbols and interaction are identical |
| AC-72 | Handoff reason | The `handoff` node shows `reason` + a `context_bundle` summary |
| AC-73 | Artifacts traceable | Each sub-state links to its artifact JSON |
| AC-74 | Complete decision chain | `firewall` → `merge` fully visible; `team_patch` and `team_review` fold independently |

---

### Appendix H: `calibration_ledger` schema in full

#### H.1 `sample`

```json
{
  "sample_id": "ULID",
  "tenant_id": "string",
  "verdict_id": "ULID",
  "job_id": "ULID",
  "reviewer_role": "correctness | security | architecture | policy",
  "agent_verdict": "approve | request_changes | block | escalate",
  "agent_severity": "low | medium | high",
  "agent_score": 0.0,
  "prompt_version": "string",
  "model_id": "string",
  "sampled_at": "timestamp",
  "stratum": "string",
  "sample_reason": "random | stratum_fill | incident_triggered"
}
```

#### H.2 `blind_review`

```json
{
  "blind_review_id": "ULID",
  "sample_id": "ULID",
  "human_id": "string",
  "human_role": "tech-lead | security | maintainer",
  "human_verdict": "approve | request_changes | block",
  "human_severity": "low | medium | high",
  "human_score": 0.0,
  "human_findings": [
    {"file": "string", "line": 0, "issue": "string", "severity": "string"}
  ],
  "human_reasoning": "string",
  "reviewed_at": "timestamp",
  "review_duration_min": 0
}
```

#### H.3 `comparison`

```json
{
  "comparison_id": "ULID",
  "sample_id": "ULID",
  "agreement": "full | partial | none",
  "verdict_match": true,
  "severity_match": true,
  "score_delta": 0.0,
  "delta_direction": "agent_higher | agent_lower | equal",
  "finding_overlap": {
    "overlap": 0,
    "agent_only": 0,
    "human_only": 0
  },
  "classification": "true_positive | false_positive | false_negative | true_negative | severity_mismatch | score_drift",
  "compared_at": "timestamp"
}
```

#### H.4 `calibration_report`

```json
{
  "report_id": "ULID",
  "tenant_id": "string",
  "period": "2024-12",
  "generated_at": "timestamp",
  "formula_version": "v1.0",
  "summary": {
    "total_samples": 0,
    "total_comparisons": 0,
    "expired_samples": 0,
    "overall_agreement": 0.0,
    "overall_false_negative": 0.0,
    "overall_false_positive": 0.0,
    "overall_score_bias": 0.0,
    "overall_independence": 0.0
  },
  "by_reviewer": {
    "correctness": {
      "agreement": 0.0,
      "false_negative": 0.0,
      "false_positive": 0.0,
      "score_bias": 0.0,
      "sample_count": 0,
      "stratum_coverage": {}
    }
  },
  "by_prompt_version": {},
  "by_model": {},
  "trends": {
    "overall": "improving | stable | degrading | volatile",
    "by_reviewer": {}
  },
  "alerts": [
    {
      "level": "info | warn | critical | blocker",
      "metric": "string",
      "value": 0.0,
      "threshold": 0.0,
      "reviewer": "string"
    }
  ],
  "recommended_actions": [
    {
      "action_type": "string",
      "target": {},
      "reason": "string",
      "auto_executable": true,
      "triggered_by": {
        "metric": "string",
        "value": 0.0,
        "threshold": 0.0,
        "ledger_sample_ids": ["ULID"]
      }
    }
  ],
  "requires_human_review": true
}
```

#### H.5 `calibration_action`

```json
{
  "action_id": "ULID",
  "report_id": "ULID",
  "action_type": "string",
  "target": {
    "reviewer_role": "string",
    "prompt_version": "string",
    "model_id": "string"
  },
  "before": {},
  "after": {},
  "triggered_by": {
    "metric": "string",
    "value": 0.0,
    "threshold": 0.0,
    "ledger_sample_ids": ["ULID"]
  },
  "executed_by": "system | string",
  "executed_at": "timestamp",
  "auto_executable": true,
  "revert_window": "30d",
  "status": "applied | reverted | expired",
  "outcome": {
    "metric_before": 0.0,
    "metric_after": 0.0,
    "delta": 0.0
  }
}
```

---

### Appendix I: Monthly report JSON structure

#### I.1 Full report example (excerpt)

```json
{
  "report_id": "01HX...",
  "tenant_id": "battlestar",
  "period": "2024-12",
  "generated_at": "2025-01-01T02:00:00Z",
  "formula_version": "v1.0",
  "summary": {
    "total_samples": 120,
    "total_comparisons": 115,
    "expired_samples": 5,
    "overall_agreement": 0.88,
    "overall_false_negative": 0.03,
    "overall_false_positive": 0.09,
    "overall_score_bias": 0.07,
    "overall_independence": 0.52
  },
  "by_reviewer": {
    "correctness": {
      "agreement": 0.91,
      "false_negative": 0.02,
      "false_positive": 0.07,
      "score_bias": 0.05,
      "sample_count": 35,
      "stratum_coverage": {
        "correctness:approve:low": 18,
        "correctness:request_changes:medium": 9,
        "correctness:request_changes:high": 6,
        "correctness:block:high": 2
      }
    },
    "security": {
      "agreement": 0.95,
      "false_negative": 0.01,
      "false_positive": 0.04,
      "score_bias": 0.03,
      "sample_count": 28,
      "stratum_coverage": {}
    },
    "architecture": {
      "agreement": 0.84,
      "false_negative": 0.05,
      "false_positive": 0.11,
      "score_bias": 0.12,
      "sample_count": 30,
      "stratum_coverage": {}
    },
    "policy": {
      "agreement": 0.86,
      "false_negative": 0.04,
      "false_positive": 0.10,
      "score_bias": 0.06,
      "sample_count": 27,
      "stratum_coverage": {}
    }
  },
  "by_prompt_version": {
    "corr-v2.3": {"agreement": 0.91, "sample_count": 35},
    "corr-v2.2": {"agreement": 0.87, "sample_count": 12}
  },
  "by_model": {
    "paid-mini": {"agreement": 0.89, "sample_count": 65},
    "paid-pro": {"agreement": 0.95, "sample_count": 28}
  },
  "trends": {
    "overall": "improving",
    "by_reviewer": {
      "correctness": "stable",
      "security": "improving",
      "architecture": "degrading",
      "policy": "stable"
    }
  },
  "alerts": [
    {
      "level": "warn",
      "metric": "score_bias",
      "value": 0.12,
      "threshold": 0.10,
      "reviewer": "architecture"
    },
    {
      "level": "info",
      "metric": "agreement",
      "value": 0.88,
      "threshold": 0.85,
      "reviewer": "overall"
    }
  ],
  "recommended_actions": [
    {
      "action_type": "recalibrate_weights",
      "target": {"reviewer_role": "architecture"},
      "reason": "score_bias 0.12 exceeds threshold 0.10; agent scores systematically higher than human.",
      "auto_executable": false,
      "triggered_by": {
        "metric": "score_bias",
        "value": 0.12,
        "threshold": 0.10,
        "ledger_sample_ids": ["01HA...", "01HB...", "01HC..."]
      }
    },
    {
      "action_type": "rotate_model_pair",
      "target": {"reviewer_role": "architecture"},
      "reason": "independence 0.52 below target; rotating model may increase diversity.",
      "auto_executable": true,
      "triggered_by": {
        "metric": "independence",
        "value": 0.52,
        "threshold": 0.60,
        "ledger_sample_ids": []
      }
    }
  ],
  "requires_human_review": true
}
```

---

### Appendix J: `team_patch` decision-view JSON structures

#### J.1 Level 0

```json
{
  "node_id": "team_patch:01HZ...",
  "correlation_id": "corr-01HY...",
  "ts": "2024-12-10T01:20:05Z",
  "stage": "team_patch",
  "decision": "SUCCEEDED",
  "summary": {
    "substates_count": 9,
    "max_coder_round": 3,
    "duration_ms": 1080000,
    "ci_wait_ms": 480000,
    "collapsed_by_default": true,
    "expand_level_default": 0
  },
  "links": {
    "job_id": "01HZ...",
    "handoff_id": null,
    "verdict_id": "01HX..."
  }
}
```

#### J.2 Level 1

```json
{
  "node_id": "team_patch:01HZ...",
  "expand_level": 1,
  "substates": [
    {"name": "PLANNING", "status": "ok", "duration_ms": 12000, "artifact": "Intent+Plan", "hash": "..."},
    {"name": "CODING.REBASING", "status": "ok", "duration_ms": 8000, "artifact": "RebaseReport", "hash": "..."},
    {"name": "CODING.EDITING", "status": "loop", "rounds": 3, "duration_ms": 180000, "artifact": "Patch", "hash": "e5f6..."},
    {"name": "REVIEWING.PRE_REVIEWING", "status": "ok", "duration_ms": 4000, "artifact": "PreReviewReport", "hash": "..."},
    {"name": "TESTING", "status": "ok", "duration_ms": 360000, "artifact": "TestReport", "hash": "..."},
    {"name": "CODING.DOCUMENTING", "status": "ok", "duration_ms": 15000, "artifact": "DocsPatch", "hash": "..."},
    {"name": "REVIEWING.FINAL_REVIEWING", "status": "ok", "duration_ms": 3000, "artifact": "LintReport", "hash": "..."},
    {"name": "INTEGRATING.COMMITTING", "status": "ok", "duration_ms": 2000, "artifact": "CommitRef", "hash": "..."},
    {"name": "INTEGRATING.PR_OPENING", "status": "ok", "duration_ms": 5000, "artifact": "PR", "hash": "..."},
    {"name": "INTEGRATING.AWAITING_CI", "status": "ok", "duration_ms": 660000, "ci_wait_ms": 480000, "artifact": "CIStatus", "hash": "..."}
  ]
}
```

#### J.3 Level 2 (loop)

```json
{
  "substate": "CODING.EDITING",
  "rounds": [
    {
      "round": 1,
      "patch_hash": "a1b2...",
      "outcome": "test_failed",
      "failure_reasons": [
        {"file": "src/parser.rs", "line": 42, "issue": "null check missing"},
        {"file": "src/parser.rs", "line": 88, "issue": "error swallowed"}
      ]
    },
    {
      "round": 2,
      "patch_hash": "c3d4...",
      "outcome": "pre_review_rejected",
      "failure_reasons": [
        {"file": "src/config.rs", "line": 0, "issue": "scope creep: not in Plan.target_files"}
      ]
    },
    {
      "round": 3,
      "patch_hash": "e5f6...",
      "outcome": "passed",
      "failure_reasons": []
    }
  ],
  "model_metadata": {
    "model_id": "local-7b",
    "prompt_version": "coder-v3.1"
  },
  "budget": {
    "used": 0.18,
    "allocated": 0.20,
    "breakdown": {
      "planner": {"used": 0.02, "allocated": 0.03},
      "coder": {"used": 0.12, "allocated": 0.09, "over_budget": true},
      "tester": {"used": 0.02, "allocated": 0.04},
      "reviewer": {"used": 0.02, "allocated": 0.04},
      "integrator": {"used": 0.00, "allocated": 0.01}
    },
    "reallocations": [
      {"from": "integrator", "to": "coder", "amount": 0.03, "decision_id": "..."}
    ]
  }
}
```

#### J.4 handoff node

```json
{
  "node_id": "team_patch:01HZ...:handoff",
  "ts": "2024-12-10T01:22:10Z",
  "stage": "team_patch",
  "decision": "HANDOFF",
  "summary": {
    "to_team": "team_review",
    "reason": "coder_rounds_exceeded",
    "detail": "coder_round 4 > max_coder_rounds 3",
    "context_bundle_summary": {
      "patch_hash": "e5f6...",
      "test_report_failures": 2,
      "budget_consumed": 0.22,
      "budget_cap": 0.25
    },
    "collapsed_by_default": false,
    "expand_level_default": 1
  },
  "links": {
    "handoff_id": "01HZ...",
    "team_review_node": "team_review:01HZ..."
  }
}
```

---

**End of Part IV.**

> **Delivery advice:**
> 1. **Start the `calibration_ledger` as record-only, no automatic adjustment** — for the first three months generate reports only, execute actions after human judgement; enable `auto_executable` once the metrics have proven reliable.
> 2. **Enable `incident_triggered` sampling from day one** — incident samples are the most expensive calibration input; they cannot wait.
> 3. **At Level 1, `↻ N rounds` and the separated `AWAITING_CI` wait are the minimum viable set**; build those two first, then Level 2's budget expansion and fallback aggregation.
> 4. **The handoff node's `context_bundle_summary`** is the visual seam between `team_patch` and `team_review`; it outranks other Level 2 details.
> 5. **Do not shorten the 30-day rollback window** — metric improvement takes time, and reverting too early makes automatic adjustment always "look like a failure".

The correlation queries between `calibration_ledger` and the 2.G decision log, and the presentation of `budget_realloc`, follow in Part V.

---

## Part V — Calibration ↔ decision correlation and `budget_realloc` presentation

*§48–§58, Appendices K–L*

> Part V continues Parts I–IV. This part adds two blocks: (1) **correlation queries between calibration_ledger and the 2.G decision log** — making "whether a decision was sampled, what the blind review concluded, and whether it triggered a calibration action" bidirectionally traceable; (2) **presentation of `budget_realloc` decisions in 2.G** — making budget reallocation visible, auditable, and traceable.

---

### 48. Why correlation queries are needed

#### 48.1 Three types of broken-link problems

| # | Problem | Current state | Consequence |
|---|---|---|---|
| Q1 | Has a certain `decision` been sampled? What was the blind review conclusion? | The decision log and calibration_ledger are two separate stores, with no correlation key | Cannot answer "how was this agent decision later evaluated by a human" |
| Q2 | Which specific decisions does a certain calibration action affect? | `action.triggered_by.ledger_sample_ids` has sample IDs, but sample → decision has no direct link | Cannot answer "after the threshold is adjusted, which historical decisions would be re-judged" |
| Q3 | A human sees a `team_review` decision in 2.G and wants to know "was it blind-reviewed, and is the conclusion consistent" | Requires manual cross-store lookup | The ops experience breaks; the calibration loop is not closed |

#### 48.2 Design goals

| # | Goal | Meaning |
|---|---|---|
| L1 | **Bidirectionally traceable** | decision → ledger → action; action → ledger → decision |
| L2 | **No duplicate storage** | Correlation keys store IDs only, no content is copied; each store keeps its own content |
| L3 | **Query O(1) or O(log n)** | Through indexes, no full table scan |
| L4 | **Inline visible in 2.G** | No need to jump to external tools |
| L5 | **Audit friendly** | The correlation relationships themselves are also append-only |
| L6 | **Cross-tenant isolation** | Queries are forced to carry `tenant_id` |

---

### 49. Correlation keys and join paths

#### 49.1 Core ID graph

```
decision_id ────┬──► job_id ────┬──► verdict_id ────┬──► sample_id ────┬──► blind_review_id
                │               │                   │                  │
                │               │                   │                  └──► comparison_id
                │               │                   │
                │               │                   └──► prompt_version / model_id
                │               │
                │               └──► mutation_id ────► trace_log
                │
                └──► correlation_id ────► full chain
```

#### 49.2 Join field table

| From | To | Join field | Cardinality |
|---|---|---|---|
| `decision` | `ReviewVerdict` | `decision.links.verdict_id` | 1:1 |
| `ReviewVerdict` | `sample` | `sample.verdict_id` | 1:0..1 (only when sampled) |
| `sample` | `blind_review` | `blind_review.sample_id` | 1:0..1 |
| `sample` | `comparison` | `comparison.sample_id` | 1:0..1 |
| `comparison` | `calibration_report` | `report.summary.comparison_ids[]` | N:M |
| `calibration_action` | `sample` | `action.triggered_by.ledger_sample_ids[]` | N:M |
| `decision` | `decision` | `correlation_id` | N:M (chain) |

#### 49.3 Correlation invariants

| # | Invariant | Enforcement point |
|---|---|---|
| L7 | Any `sample` must be traceable to a `verdict_id`, and that `verdict_id` must exist | Validated on write |
| L8 | Any `comparison` must have a corresponding `sample` and `blind_review` | Validated on write |
| L9 | All IDs in any `calibration_action.triggered_by.ledger_sample_ids` must exist | Validated before the action executes |
| L10 | `decision.links.verdict_id` is immutable once written | append-only |
| L11 | Cross-tenant queries must carry `tenant_id`, otherwise rejected | Enforced at the query layer |

---

### 50. Bidirectional query patterns

#### 50.1 Forward: decision → ledger

**Question:** Was this `team_review` decision later sampled? What was the blind review conclusion? Is it consistent? Did it trigger a calibration action?

```
query decision_to_calibration(decision_id):
  1. decision = get_decision(decision_id)
  2. if decision.links.verdict_id is null:
       return {sampled: false, reason: "no_verdict"}
  3. sample = find_sample(verdict_id=decision.links.verdict_id)
  4. if sample is null:
       return {sampled: false, reason: "not_sampled"}
  5. blind = find_blind_review(sample_id=sample.sample_id)
  6. comparison = find_comparison(sample_id=sample.sample_id)
  7. actions = find_actions(ledger_sample_ids contains sample.sample_id)
  8. return {
       sampled: true,
       sample,
       blind_review: blind,
       comparison,
       triggered_actions: actions
     }
```

**Return example:**

```json
{
  "decision_id": "01HD...",
  "verdict_id": "01HX...",
  "sampled": true,
  "sample": {
    "sample_id": "01HS...",
    "sampled_at": "2024-12-10T03:00:00Z",
    "sample_reason": "stratum_fill"
  },
  "blind_review": {
    "blind_review_id": "01HB...",
    "human_id": "alice",
    "human_verdict": "request_changes",
    "human_severity": "high",
    "reviewed_at": "2024-12-11T10:00:00Z"
  },
  "comparison": {
    "comparison_id": "01HC...",
    "classification": "false_negative",
    "agreement": "none",
    "score_delta": -0.15
  },
  "triggered_actions": [
    {
      "action_id": "01HA...",
      "action_type": "raise_approve_threshold",
      "executed_at": "2025-01-08T02:00:00Z"
    }
  ]
}
```

#### 50.2 Reverse: ledger → decision

**Question:** Which specific decisions was this calibration action triggered by? What do those decisions look like?

```
query calibration_to_decisions(action_id):
  1. action = get_action(action_id)
  2. sample_ids = action.triggered_by.ledger_sample_ids
  3. samples = find_samples(sample_ids)
  4. verdict_ids = samples.map(s => s.verdict_id)
  5. decisions = find_decisions(verdict_id in verdict_ids)
  6. return {
       action,
       affected_samples: samples,
       affected_decisions: decisions
     }
```

**Return example:**

```json
{
  "action_id": "01HA...",
  "action_type": "raise_approve_threshold",
  "target": {"reviewer_role": "correctness"},
  "before": {"approve_threshold": 0.85},
  "after": {"approve_threshold": 0.90},
  "affected_samples": [
    {
      "sample_id": "01HS...",
      "verdict_id": "01HX...",
      "agent_verdict": "approve",
      "human_verdict": "request_changes",
      "classification": "false_negative"
    }
  ],
  "affected_decisions": [
    {
      "decision_id": "01HD...",
      "correlation_id": "corr-01HY...",
      "ts": "2024-12-10T01:22:24Z",
      "stage": "team_review",
      "decision": "APPROVED"
    }
  ]
}
```

#### 50.3 Chain: correlation → full association

**Question:** Given a `correlation_id`, pull out the full-chain decisions + which were sampled + which triggered calibration actions.

```
query correlation_full_trace(correlation_id):
  1. decisions = find_decisions(correlation_id)
  2. verdict_ids = decisions.filter(d => d.links.verdict_id).map(d => d.links.verdict_id)
  3. samples = find_samples(verdict_id in verdict_ids)
  4. blind_reviews = find_blind_reviews(sample_id in samples.map(s => s.sample_id))
  5. comparisons = find_comparisons(sample_id in samples.map(s => s.sample_id))
  6. actions = find_actions(ledger_sample_ids intersects samples.map(s => s.sample_id))
  7. return {decisions, samples, blind_reviews, comparisons, actions}
```

---

### 51. Index and storage design

#### 51.1 Index table

| Index | Primary key | Purpose | Storage location |
|---|---|---|---|
| `idx_decision_verdict` | `(tenant_id, verdict_id) → decision_id` | decision → ledger forward | decision store |
| `idx_sample_verdict` | `(tenant_id, verdict_id) → sample_id` | verdict → sample | ledger store |
| `idx_sample_stratum` | `(tenant_id, stratum, sampled_at) → sample_id` | sampling statistics | ledger store |
| `idx_comparison_sample` | `(tenant_id, sample_id) → comparison_id` | sample → comparison | ledger store |
| `idx_action_samples` | `(tenant_id, sample_id) → action_id[]` | sample → action (reverse) | ledger store |
| `idx_decision_correlation` | `(tenant_id, correlation_id, ts) → decision_id` | chain query | decision store |
| `idx_verdict_prompt` | `(tenant_id, prompt_version, compared_at) → verdict_id` | version comparison | ledger store |

#### 51.2 Why no foreign keys

| Reason | Explanation |
|---|---|
| Two stores separated | The decision log and calibration_ledger may live in different storage (log store vs relational store) |
| append-only | Foreign key constraints would block legitimate writes (e.g. writing decision before sample) |
| Performance | Foreign key checks add latency on the write hot path |
| Consistency guaranteed by invariants | L7–L11 are guaranteed by write-time validation + periodic reconciliation |

#### 51.3 Periodic reconciliation

```
Daily 03:00 UTC (cron-sweep, P2 tier):
  1. Check that all sample.verdict_id exist in the decision store
  2. Check that all comparison.sample_id exist in the ledger
  3. Check that all action.triggered_by.ledger_sample_ids exist
  4. Inconsistent → write reconciliation_alert, no automatic repair
  5. Write the reconciliation report to L6
```

**Why not repair automatically:** An inconsistency means the write path has a bug, and automatic repair would mask the problem. Alert ops and let a human investigate.

---

### 52. Typical query use cases

#### 52.1 Ops: why was this decision re-judged?

**Scenario:** Ops sees `team_review APPROVED` in 2.G, but 3 days later the PR causes an incident.

```
Input: decision_id = 01HD...
Output:
  sampled: true (incident_triggered)
  blind_review: alice, request_changes, high
  comparison: false_negative
  triggered_actions: [raise_approve_threshold (01HA...)]
  suggestion: inspect alice's human_findings
```

**Value:** During incident review, it can answer "why did the agent approve at the time, why did the human blind review request changes, and has it been adjusted since".

#### 52.2 Calibration: which historical decisions did this action affect?

**Scenario:** The monthly report shows `raise_approve_threshold` was executed, and you want to know which samples it was based on.

```
Input: action_id = 01HA...
Output:
  affected_samples: 3 false_negative
  affected_decisions: 3 APPROVED decisions
  correlation_id of these decisions: [...]
```

**Value:** It can trace back "whether the adjustment basis was sufficient", and can also evaluate "if rerun, these 3 would be re-judged as request_changes".

#### 52.3 Audit: have all of a certain reviewer's approves been blind-reviewed?

**Scenario:** Compliance audit requires "all auto-approve decisions have 5% blind review coverage".

```
Input: reviewer_role = security, period = 2024-12
Output:
  total_approve_decisions: 240
  sampled: 12 (5%)
  blind_reviewed: 11
  expired: 1
  coverage: 4.58% (slightly below 5%, because 1 expired and was not resampled)
  alert: recommend expanding sampling
```

**Value:** The audit can quantitatively answer "whether sampling coverage meets the target".

#### 52.4 Debugging: why was this prompt version rolled back?

**Scenario:** `corr-v2.3` was rolled back to `corr-v2.2`, and you want to know why.

```
Input: prompt_version = corr-v2.3
Output:
  comparisons: 35
  agreement: 0.78 (below target 0.85)
  false_negative: 0.08 (exceeds threshold 0.05)
  triggered_actions: [freeze_prompt_version]
  rollback basis: 8 false_negative samples
```

---

### 53. Correlation presentation in the 2.G view

#### 53.1 Inline badge on decision nodes

Add calibration badges on the decision nodes of `team_review` and `team_patch`:

```
01:22:24  team_review  APPROVED  (4/4, 13s)  [🔍 blind-reviewed]  ▸
```

| Badge | Meaning | Color |
|---|---|---|
| `🔍 blind-reviewed` | Sampled + already reviewed by a human | Blue |
| `🔍 pending blind review` | Sampled, not yet reviewed by a human | Gray |
| `🔍 false negative` | Blind review conclusion differs from the agent, the agent missed it | Red |
| `🔍 false positive` | Blind review conclusion differs from the agent, the agent falsely flagged it | Orange |
| `🔍 consistent` | Blind review conclusion is consistent | Green |
| No badge | Not sampled | — |

**Default display:** Not shown when there is no badge; when there is a badge, inline after `(4/4, 13s)`.

#### 53.2 Correlation area after expansion

```
01:22:24  team_review  APPROVED  (4/4, 13s)  [🔍 false negative]  ▾
          ├─ correctness   approve  ▸
          ├─ security      approve  ▸
          ├─ architecture  approve  ▸
          ├─ policy        approve  ▸
          └─ calibration correlation  ▾
               ├─ sample: stratum_fill, 2024-12-10T03:00Z
               ├─ blind review: alice, request_changes (high), 2024-12-11T10:00Z
               ├─ comparison: false_negative, score_delta=-0.15
               ├─ triggered action: raise_approve_threshold (2025-01-08)
               └─ [view human findings]
```

**Collapsed by default:** The calibration correlation is collapsed by default; it expands automatically when there is a `false_negative` (because that needs the most attention).

#### 53.3 Badge click behavior

| Click | Behavior |
|---|---|
| `🔍 false negative` | Expand to the "calibration correlation" area |
| `[view human findings]` | Popup showing `human_findings` + `human_reasoning` |
| `[view triggered action]` | Jump to the calibration action details |

#### 53.4 Calibration markers in the chain view

In the 2.G main chain, calibration-related nodes are marked with a dashed box:

```
┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
  01:22:24  team_review  APPROVED  [🔍 false negative]  ▸
  2024-12-11  blind_review  request_changes  ▸
  2025-01-08  calibration_action  raise_threshold  ▸
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

**Meaning of the dashed box:** These events are not within the same `correlation_id`, but they are linked by the calibration correlation chain. The user can toggle between "chain only" and "chain + calibration".

---

### 54. When budget_realloc happens

#### 54.1 Trigger conditions

| Condition | Triggerer | Explanation |
|---|---|---|
| `coder` exceeds allocation and still needs revision | `integrator` | Most common; `integrator` may request reallocation from other agents |
| `tester` CI timeout retry | `integrator` | CI retries consume extra budget |
| `reviewer` needs a second review | `arbiter` | Only within team_review |
| `planner` needs to split the plan | `integrator` | The plan is too large and needs replanning |
| `security_reviewer` over budget | **cannot be reallocated** | Directly `ESCALATED` (28.4 special rule) |

#### 54.2 Reallocation rules

| Rule | Explanation |
|---|---|
| **Cap** | A single reallocation ≤ 50% of the source's remaining |
| **Cap** | Cumulative reallocation ≤ `job.team_budget_cap × 0.10` (reserve pool) |
| **Order** | Prefer reallocation from `integrator` → `planner` → `reviewer` → `tester` (reverse order of importance) |
| **Prohibited** | Cannot reallocate from `security_reviewer` |
| **Approval** | Reallocation > `0.05 USD` or > 10% of total budget requires `integrator` to write a reason |
| **Audit** | Every reallocation writes `decision: budget_realloc` |
| **Rollback** | On task failure, the reallocated amount returns to the original agent (record only, no actual money refund) |

#### 54.3 Reallocation decision flow

```
integrator detects coder overrun:
  1. Compute gap = coder.allocated − coder.used
  2. Check reserve pool remaining = reserve_pct × job.team_budget_cap − already reallocated
  3. If gap ≤ reserve pool:
       draw from the reserve pool
  4. Otherwise:
       check the other agents' remaining in order:
         planner.remaining > 0.5 × planner.allocated ?
         reviewer.remaining > 0.5 × reviewer.allocated ?
         tester.remaining > 0.5 × tester.allocated ?
  5. Write decision: budget_realloc {
       from, to, amount, reason, remaining_pool_after
     }
  6. If reallocation is impossible:
       coder downgrades model  or JobResult(failed, budget_exceeded)
```

---

### 55. budget_realloc decision schema

#### 55.1 Record fields

```
decision_id       : ULID
ts                : timestamp
tenant_id         : ...
correlation_id    : ...
job_id            : ULID
stage             : team_patch | team_review
decision          : budget_realloc
reason_code       : coder_overrun | ci_retry | review_round | plan_split
                    | reserve_draw | realloc_failed
inputs            : {
  from_agent        : planner | coder | tester | reviewer | integrator
  to_agent          : planner | coder | tester | reviewer | integrator
  amount_usd        : float
  from_remaining_before : float
  from_remaining_after  : float
  to_remaining_before   : float
  to_remaining_after    : float
  reserve_pool_before   : float
  reserve_pool_after    : float
  job_budget_cap        : float
  job_budget_consumed   : float
}
actor             : {type: integrator | arbiter, id, run_id}
policy_version    : string
```

#### 55.2 Example

```json
{
  "decision_id": "01HR...",
  "ts": "2024-12-10T01:21:30Z",
  "tenant_id": "battlestar",
  "correlation_id": "corr-01HY...",
  "job_id": "01HZ...",
  "stage": "team_patch",
  "decision": "budget_realloc",
  "reason_code": "coder_overrun",
  "inputs": {
    "from_agent": "integrator",
    "to_agent": "coder",
    "amount_usd": 0.03,
    "from_remaining_before": 0.01,
    "from_remaining_after": -0.02,
    "to_remaining_before": 0.09,
    "to_remaining_after": 0.12,
    "reserve_pool_before": 0.05,
    "reserve_pool_after": 0.05,
    "job_budget_cap": 0.25,
    "job_budget_consumed": 0.18
  },
  "actor": {"type": "integrator", "id": "integrator-v1", "run_id": "run-01HX..."},
  "policy_version": "budget-policy-v2.1"
}
```

#### 55.3 Correlation fields

A `budget_realloc` decision is correlated with other records through the following fields:

| Correlated to | Field |
|---|---|
| Job | `job_id` |
| Chain | `correlation_id` |
| Change ledger | No direct correlation (budget reallocation does not change code) |
| Cost ledger | The `llm.routed` records in `cost_ledger` carry `agent_role`, which can be aggregated to verify |
| calibration_ledger | No direct correlation (budget problems do not go through blind review) |
| Other decisions | Other `team_internal` decisions with the same `job_id` |

---

### 56. Collapsed presentation of budget_realloc in 2.G

#### 56.1 Level 0: not shown separately

`budget_realloc` is a **sub-event** and does not take a line in the main chain. It is aggregated into `CODING.EDITING` of `team_patch` or the `budget` view.

#### 56.2 Level 1: inline marker on the sub-state

```
01:20:05  team_patch   SUCCEEDED   ▾
          ├─ PLANNING               ✓  12s
          ├─ CODING.REBASING        ✓  8s
          ├─ CODING.EDITING         ↻  3 rounds  💰 reallocated $0.03  ▾
          ├─ ...
```

| Marker | Meaning |
|---|---|
| `💰 reallocated $0.03` | A `budget_realloc` occurred, orange |
| `💰 over budget` | coder overran but reallocation did not succeed, red |
| `💰 reserve pool drawn` | Reallocated from the reserve pool, blue |
| No marker | No budget event |

#### 56.3 Level 2: budget expansion

```
CODING.EDITING  ↻ 3 rounds  💰 reallocated $0.03  ▾
├─ Round 1 ...
├─ Round 2 ...
├─ Round 3 ...
├─ budget: $0.18 / $0.20  ▾
│    ├─ planner:    $0.02 / $0.03
│    ├─ coder:      $0.12 / $0.09  ⚠ over budget $0.03
│    ├─ tester:     $0.02 / $0.04
│    ├─ reviewer:   $0.02 / $0.04
│    └─ integrator: $0.00 / $0.01  ← reallocated away $0.03
│
└─ budget events  ▾
     ├─ 01:21:30  budget_realloc  integrator → coder  $0.03
     │    reason: coder_overrun (Round 2 needs revision)
     │    from_remaining: $0.01 → -$0.02  (integrator overdrawn)
     │    reserve_pool: $0.05 (not drawn)
     │    policy: budget-policy-v2.1
     │    [view decision JSON]
     └─ 01:21:31  budget_realloc  reserve → integrator  $0.03
          reason: reserve_draw (top up integrator)
          [view decision JSON]
```

**Note:** The example above shows **two reallocations** — after integrator is overdrawn, it is topped up from the reserve pool. This is a real scenario: integrator's remaining is only $0.01, not enough to reallocate $0.03, so it is first topped up from the reserve pool.

#### 56.4 Level 3: decision JSON

Clicking `[view decision JSON]` expands the complete record from 55.2.

#### 56.5 Failure scenario presentation

```
CODING.EDITING  ↻ 3 rounds  💰 overrun unresolved  ▾
├─ budget: $0.24 / $0.20  ⚠ over budget $0.04
│    ├─ coder: $0.14 / $0.09  ⚠ over budget $0.05
│    └─ ...
└─ budget events  ▾
     ├─ 01:21:30  budget_realloc  integrator → coder  $0.03
     ├─ 01:22:00  budget_realloc  planner → coder  $0.01
     ├─ 01:22:30  budget_realloc  realloc_failed
     │    reason: no reallocatable balance (reviewer/tester remaining < 50%)
     │    action: coder downgrades model local-3b
     └─ 01:22:35  coder downgrade  local-7b → local-3b
          [view downgrade decision]
```

**Key point of the failure scenario:** `realloc_failed` is not the end point, but the precondition that triggers a **downgrade** or **failure**. The view must display the subsequent action.

---

### 57. Level 0–3 of the budget view

#### 57.1 Standalone budget view

Besides being nested in `team_patch`, `budget` can also be a standalone view (switched from the top of 2.G):

```
Budget view (job: 01HZ...)
├─ Total budget: $0.25  |  used: $0.22  |  remaining: $0.03
├─ Allocation:
│    ├─ planner:    $0.02 / $0.0375  (53%)
│    ├─ coder:      $0.14 / $0.10    (140%)  ⚠
│    ├─ tester:     $0.02 / $0.05    (40%)
│    ├─ reviewer:   $0.02 / $0.05    (40%)
│    └─ integrator: $0.02 / $0.0125  (160%)  ⚠
├─ Reserve pool: $0.025 / $0.025  (100% drawn)
└─ Reallocation history: 3 times
     ├─ 01:21:30  integrator → coder  $0.03
     ├─ 01:21:31  reserve → integrator  $0.03
     └─ 01:22:00  planner → coder  $0.01
```

**Value of the standalone view:** See the whole budget picture across sub-states; a sub-state view only shows the current stage.

#### 57.2 Cross-job budget view

Switch to the "budget" tab from the top of 2.G, aggregated by job:

```
Budget view (tenant: battlestar, 2024-12-10)
├─ Total budget today: $50.00  |  used: $38.20  |  remaining: $11.80
├─ By job:
│    ├─ 01HZ...  team_patch  $0.22 / $0.25  (88%)
│    ├─ 01H1...  team_patch  $0.18 / $0.25  (72%)
│    └─ 01H2...  team_review $0.04 / $0.05  (80%)
├─ By agent_role:
│    ├─ coder:     $18.50  (48%)
│    ├─ reviewer:  $12.30  (32%)
│    ├─ planner:   $4.20   (11%)
│    ├─ tester:    $2.10   (5%)
│    └─ integrator:$1.10   (3%)
└─ Jobs over budget: 2
```

**Value:** Ops can see at a glance "which job is burning money, which agent is the most expensive".

---

### 58. Acceptance criteria

#### 58.1 Calibration ↔ Decision correlation

| # | Check | Pass condition |
|---|---|---|
| AC-75 | Forward query | Given `decision_id`, returns `sampled`, `blind_review`, `comparison`, `triggered_actions` |
| AC-76 | Reverse query | Given `action_id`, returns `affected_samples` and `affected_decisions` |
| AC-77 | Chain query | Given `correlation_id`, returns all decisions in that chain + calibration correlation |
| AC-78 | Index hit | Forward/reverse queries go through indexes, no full table scan |
| AC-79 | Invariant validation | L7–L11 validated on write, rejected if violated |
| AC-80 | Reconciliation alert | Writes `reconciliation_alert` when the daily reconciliation is inconsistent |
| AC-81 | Cross-tenant isolation | Rejected when the query does not carry `tenant_id` |
| AC-82 | 2.G badge | Sampled decisions show the `🔍` badge, `false_negative` in red |
| AC-83 | Auto-expand | The "calibration correlation" area auto-expands on `false_negative` |
| AC-84 | Dashed box | Calibration-related nodes in the chain view are marked with a dashed box |

#### 58.2 budget_realloc presentation

| # | Check | Pass condition |
|---|---|---|
| AC-85 | Level 0 takes no line | `budget_realloc` does not take a line of its own in the main chain |
| AC-86 | Level 1 marker | When there is reallocation, `↻ N rounds 💰 reallocated $X` is shown inline |
| AC-87 | Level 2 expansion | Budget detail + reallocation history visible |
| AC-88 | Over-budget highlight | When `used > allocated`, `⚠ over budget` in red |
| AC-89 | Source marker | The reallocated-away party shows `← reallocated away $X` |
| AC-90 | Two reallocations visible | The integrator-overdrawn + reserve-top-up scenario is displayed completely |
| AC-91 | Failure visible | `realloc_failed` shows the reason + the subsequent downgrade action |
| AC-92 | Standalone view | Can switch to the budget view to see the cross-job picture |
| AC-93 | decision JSON | Every reallocation can expand the complete decision record |
| AC-94 | Audit link | Reallocation records link to `llm.routed` in `cost_ledger`, amounts verifiable |

---

### Appendix K: correlation query API schema

#### K.1 `decision_to_calibration`

```json
{
  "endpoint": "GET /api/v1/decisions/{decision_id}/calibration",
  "params": {
    "tenant_id": "string (required)"
  },
  "response": {
    "decision_id": "ULID",
    "verdict_id": "ULID|null",
    "sampled": true,
    "sample": {
      "sample_id": "ULID",
      "sampled_at": "timestamp",
      "sample_reason": "random | stratum_fill | incident_triggered"
    },
    "blind_review": {
      "blind_review_id": "ULID",
      "human_id": "string",
      "human_verdict": "string",
      "human_severity": "string",
      "reviewed_at": "timestamp"
    },
    "comparison": {
      "comparison_id": "ULID",
      "classification": "string",
      "agreement": "string",
      "score_delta": 0.0
    },
    "triggered_actions": [
      {
        "action_id": "ULID",
        "action_type": "string",
        "executed_at": "timestamp"
      }
    ]
  }
}
```

#### K.2 `calibration_to_decisions`

```json
{
  "endpoint": "GET /api/v1/calibration/actions/{action_id}/decisions",
  "params": {
    "tenant_id": "string (required)",
    "limit": 100
  },
  "response": {
    "action_id": "ULID",
    "action_type": "string",
    "target": {},
    "before": {},
    "after": {},
    "affected_samples": [
      {
        "sample_id": "ULID",
        "verdict_id": "ULID",
        "agent_verdict": "string",
        "human_verdict": "string",
        "classification": "string"
      }
    ],
    "affected_decisions": [
      {
        "decision_id": "ULID",
        "correlation_id": "ULID",
        "ts": "timestamp",
        "stage": "string",
        "decision": "string"
      }
    ]
  }
}
```

#### K.3 `correlation_full_trace`

```json
{
  "endpoint": "GET /api/v1/correlations/{correlation_id}/full-trace",
  "params": {
    "tenant_id": "string (required)",
    "include_calibration": true
  },
  "response": {
    "correlation_id": "ULID",
    "decisions": [...],
    "samples": [...],
    "blind_reviews": [...],
    "comparisons": [...],
    "actions": [...]
  }
}
```

---

### Appendix L: budget view JSON structure

#### L.1 Single job budget view

```json
{
  "job_id": "01HZ...",
  "total": {
    "cap_usd": 0.25,
    "used_usd": 0.22,
    "remaining_usd": 0.03
  },
  "allocation": {
    "planner":   {"allocated": 0.0375, "used": 0.02, "pct": 53},
    "coder":     {"allocated": 0.10,   "used": 0.14, "pct": 140, "over_budget": true},
    "tester":    {"allocated": 0.05,   "used": 0.02, "pct": 40},
    "reviewer":  {"allocated": 0.05,   "used": 0.02, "pct": 40},
    "integrator":{"allocated": 0.0125, "used": 0.02, "pct": 160, "over_budget": true, "reallocated_to": "coder"}
  },
  "reserve_pool": {
    "allocated": 0.025,
    "used": 0.025,
    "pct": 100
  },
  "reallocations": [
    {
      "decision_id": "01HR...",
      "ts": "2024-12-10T01:21:30Z",
      "from": "integrator",
      "to": "coder",
      "amount_usd": 0.03,
      "reason_code": "coder_overrun",
      "from_remaining_after": -0.02,
      "reserve_pool_after": 0.05
    },
    {
      "decision_id": "01HS...",
      "ts": "2024-12-10T01:21:31Z",
      "from": "reserve",
      "to": "integrator",
      "amount_usd": 0.03,
      "reason_code": "reserve_draw",
      "reserve_pool_after": 0.025
    },
    {
      "decision_id": "01HT...",
      "ts": "2024-12-10T01:22:00Z",
      "from": "planner",
      "to": "coder",
      "amount_usd": 0.01,
      "reason_code": "coder_overrun",
      "from_remaining_after": 0.005
    }
  ],
  "failures": [],
  "policy_version": "budget-policy-v2.1"
}
```

#### L.2 Failure scenario

```json
{
  "job_id": "01HZ...",
  "allocation": {
    "coder": {"allocated": 0.10, "used": 0.14, "pct": 140, "over_budget": true}
  },
  "reallocations": [
    {
      "decision_id": "01HR...",
      "from": "integrator",
      "to": "coder",
      "amount_usd": 0.03,
      "reason_code": "coder_overrun"
    },
    {
      "decision_id": "01HU...",
      "from": null,
      "to": "coder",
      "amount_usd": 0.01,
      "reason_code": "realloc_failed",
      "reason_detail": "no agent has >50% remaining",
      "subsequent_action": "model_downgrade",
      "downgrade_from": "local-7b",
      "downgrade_to": "local-3b"
    }
  ]
}
```

#### L.3 Cross-job budget view

```json
{
  "tenant_id": "battlestar",
  "period": "2024-12-10",
  "total": {
    "cap_usd": 50.00,
    "used_usd": 38.20,
    "remaining_usd": 11.80
  },
  "by_job": [
    {"job_id": "01HZ...", "team": "team_patch", "used": 0.22, "cap": 0.25, "pct": 88},
    {"job_id": "01H1...", "team": "team_patch", "used": 0.18, "cap": 0.25, "pct": 72},
    {"job_id": "01H2...", "team": "team_review", "used": 0.04, "cap": 0.05, "pct": 80}
  ],
  "by_agent_role": {
    "coder":     {"used": 18.50, "pct": 48},
    "reviewer":  {"used": 12.30, "pct": 32},
    "planner":   {"used": 4.20,  "pct": 11},
    "tester":    {"used": 2.10,  "pct": 5},
    "integrator":{"used": 1.10,  "pct": 3}
  },
  "over_budget_jobs": 2
}
```

---

**End of Part V.**

> **Implementation suggestions:**
> 1. **Build the forward correlation query first (decision → calibration)** — this is the direction ops uses most; the reverse query (action → decision) is for calibration audit and can come later.
> 2. **The 2.G badge shows only three kinds: `blind-reviewed` / `false negative` / `false positive`** — `pending blind review` and `consistent` have low value, and showing them dilutes attention.
> 3. **Auto-expand on `false_negative`** — this is the highest-priority information, and the user should not have to click one more time.
> 4. **For the budget view, build the Level 1 marker + Level 2 expansion first** — the standalone budget view and the cross-job view can come later.
> 5. **The two-reallocation scenario (integrator overdrawn + reserve top-up) must be displayed correctly** — this really happens, and the view must not compress it into a single row.
> 6. **After `realloc_failed`, the subsequent action must be displayed** (downgrade or failure) — otherwise ops will think "nothing happened".

The `reconciliation_alert` schema and its handling flow, and the 2.G cross-correlation view, follow in Part VI.

---

## Part VI — `reconciliation_alert` and cross-correlation views

*§59–§71, Appendices M–N*

> Part VI continues Parts I–V. This part adds the last two pieces: (1) **the schema and processing flow of `reconciliation_alert`** — when the daily reconciliation finds an inconsistency, how to classify, grade, alert, fix, and close it; (2) **the "cross-correlation view" of 2.G** — merging the main chain and the calibration chain into a single display, so that "decision → blind review → calibration action" is readable in one view.

---

### 59. Reconciliation scope and invariants

#### 59.1 Reconciliation goals

| # | Goal | Meaning |
|---|---|---|
| R1 | **Find broken references** | References to records that do not exist, orphaned records |
| R2 | **Find drift** | The same fact inconsistent across two stores (amount, hash, state) |
| R3 | **Find duplicates** | The same logical record written twice |
| R4 | **Find violations** | Records violating L7–L11 or I1–I18 |
| R5 | **Do not auto-fix** | Alert operations; a human investigates the root cause |
| R6 | **Quantifiable** | Each reconciliation produces coverage, inconsistency rate, trend |

#### 59.2 Reconciliation scope (cross-store invariants)

| # | Invariant | Check target | Severity |
|---|---|---|---|
| L7 | `sample.verdict_id` must exist in the decision store | ledger ↔ decision | critical |
| L8 | `comparison` must have a corresponding `sample` and `blind_review` | inside ledger | critical |
| L9 | `action.triggered_by.ledger_sample_ids` must all exist | inside ledger | high |
| L10 | `decision.links.verdict_id` cannot be changed after write | decision store | high |
| L11 | Cross-tenant queries must carry `tenant_id` | query layer | critical |
| I2 | Both event dedup (A-2) and effect dedup (L4 action_key) have records | decision store | high |
| I3 | Replaying `audit` does not produce a new decision | decision store | medium |
| I4 | Irreversible changes must have a valid approval | decision ↔ approval | critical |
| I5 | Blocked tasks occupy no worker and take no part in ordering | queue ↔ decision | medium |
| I9 | A task holds at most one valid lease at a time | queue ↔ decision | high |
| I14 | Artifact hash binding consistent | decision ↔ trace_log | critical |
| I17 | `SuggestedPatch` is not adopted as `Patch` | decision store | high |

#### 59.3 Cross-system reconciliation (optional extension)

| Reconciliation item | Data source A | Data source B | Frequency |
|---|---|---|---|
| Cost ledger vs budget decision | `cost_ledger.llm.routed` | `decision.budget_realloc` | daily |
| Mutation ledger vs trace_log | `mutation_ledger` | `trace_log` | daily |
| Approval vs mutation | `approval_events` | `mutation_ledger` | daily |
| Artifact hash vs Git | `patch_hash` | Git commit tree | weekly |

**MVP scope:** do the 12 invariants of 59.2 first; 59.3 is a later extension.

---

### 60. Inconsistency type classification

#### 60.1 Six classes of inconsistency

| Type | Definition | Example | Root cause direction |
|---|---|---|---|
| `missing_reference` | A references B, but B does not exist | The decision pointed to by `sample.verdict_id` does not exist | wrong write order / transaction not committed |
| `orphaned_record` | B exists, but no A references it | `blind_review` exists but has no corresponding `sample` | delete not cascaded / orphan write |
| `hash_mismatch` | Hashes of the same fact differ across two stores | `patch_hash` inconsistent between decision and trace_log | tampering / serialization bug |
| `amount_mismatch` | Amounts differ across two stores | `budget_realloc` amount vs cost_ledger aggregate | floating-point precision / concurrent write |
| `duplicate` | The same logical record written multiple times | The same `sample_id` appears twice | retry not idempotent |
| `state_violation` | Illegal state machine transition | `comparison` before `blind_review` | state machine bug / concurrency |

#### 60.2 Severity mapping

| Type | Default severity | Escalation condition |
|---|---|---|
| `missing_reference` | critical | — |
| `orphaned_record` | medium | escalate to high when it involves `blind_review`/`comparison` |
| `hash_mismatch` | critical | — |
| `amount_mismatch` | high | escalate to critical when the amount is > $1 |
| `duplicate` | medium | escalate to high when it involves a decision |
| `state_violation` | high | escalate to critical when it involves approval/mutation |

#### 60.3 Classification decision

```
classify(inconsistency):
  if ref_not_found: return missing_reference
  if no_referrer: return orphaned_record
  if hash_a != hash_b: return hash_mismatch
  if |amount_a − amount_b| > epsilon: return amount_mismatch
  if count(same_logical_key) > 1: return duplicate
  if transition not in allowed_transitions: return state_violation
```

**`epsilon`:** amount comparison uses `0.001 USD`; floating-point precision issues must not trigger an alert.

---

### 61. reconciliation_alert schema

#### 61.1 Record fields

```
alert_id          : ULID
ts                : timestamp
tenant_id         : ...
reconciliation_run_id : ULID
invariant         : "L7" | "L8" | ... | "I17"
category          : missing_reference | orphaned_record | hash_mismatch
                  | amount_mismatch | duplicate | state_violation
severity          : critical | high | medium | low
record_a          : {
  store        : decision | ledger | trace_log | approval | cost_ledger
  id           : ULID
  field        : string
  value        : any
}
record_b          : { ... } | null
expected          : any
actual            : any
diff_summary      : string
auto_fixable      : bool
auto_fix_action   : string | null
status            : open | investigating | fixed | wontfix | false_positive
assigned_to       : string | null
resolved_at       : timestamp | null
resolution_note   : string | null
linked_alerts     : [ULID]      // alerts with the same root cause
```

#### 61.2 Example

```json
{
  "alert_id": "01RA...",
  "ts": "2024-12-11T03:00:00Z",
  "tenant_id": "battlestar",
  "reconciliation_run_id": "01RR...",
  "invariant": "L7",
  "category": "missing_reference",
  "severity": "critical",
  "record_a": {
    "store": "ledger",
    "id": "01HS...",
    "field": "verdict_id",
    "value": "01HX..."
  },
  "record_b": null,
  "expected": "decision with verdict_id=01HX... exists",
  "actual": "not found",
  "diff_summary": "sample 01HS... references verdict 01HX..., but no such record exists in the decision store",
  "auto_fixable": false,
  "auto_fix_action": null,
  "status": "open",
  "assigned_to": null,
  "resolved_at": null,
  "resolution_note": null,
  "linked_alerts": []
}
```

---

### 62. Reconciliation flow

#### 62.1 Daily reconciliation flow

```
Daily 03:00 UTC (cron-sweep, P2 tier)
  1. Create reconciliation_run {run_id, started_at, invariants_to_check}
  2. For each invariant:
       a. Pull the relevant records from store A (with tenant_id + time window)
       b. Pull the corresponding records from store B
       c. Compare item by item
       d. Inconsistent → classify → create alert
  3. Aggregate: {total_checked, total_inconsistencies, by_category, by_severity}
  4. Write reconciliation_report
  5. Push alerts (graded routing per section 63)
  6. Update reconciliation_run.status = completed
```

**Time window:** by default checks records written in the past 7 days; `full_scan` runs a full scan once every Sunday.

#### 62.2 Reconciliation run record

```
reconciliation_run {
  run_id          : ULID
  started_at      : timestamp
  completed_at    : timestamp
  scope           : incremental | full_scan
  window          : {from, to}
  invariants      : [L7, L8, ...]
  total_checked   : int
  total_alerts    : int
  by_category     : {missing_reference: 2, hash_mismatch: 1, ...}
  by_severity     : {critical: 2, high: 1, ...}
  status          : running | completed | failed
  error           : string | null
}
```

#### 62.3 Idempotency and re-entry

| Scenario | Handling |
|---|---|
| Crash mid-reconciliation | The next run continues from the last `completed_at`; no duplicate alerts (dedup by `alert_id`) |
| Same inconsistency present several days in a row | Do not create a new alert; update `last_seen_at` and `occurrence_count` |
| Inconsistency disappears | Automatically mark the alert `auto_resolved` (only when `auto_fixable=true` and the fix succeeded) |
| Human marks `false_positive` | Subsequent reconciliations skip the same pattern |

---

### 63. Alert grading and routing

#### 63.1 Grading rules

| Level | Condition | Routing |
|---|---|---|
| `critical` | Involves L7/L8/L11/I4/I14 or `hash_mismatch` | Push to on-call immediately + pause the related automation (e.g. pause auto-approve) |
| `high` | L9/L10/I2/I9/I17 or `amount_mismatch > $1` | Push to on-call (non-urgent) + create ticket |
| `medium` | `orphaned_record` / `duplicate` / I3/I5 | Push daily report + ticket |
| `low` | A single `false_positive` candidate | Daily report only |

#### 63.2 Routing channels

| Level | Channel | SLA |
|---|---|---|
| `critical` | PagerDuty / on-call phone | 15-minute response |
| `high` | Slack #alerts + ticket | 4-hour response |
| `medium` | Daily report + ticket | 24-hour response |
| `low` | Daily report | 72-hour response |

#### 63.3 An automation pause trigger

| Alert | Automatic action |
|---|---|
| `hash_mismatch` on `patch_hash` | Pause auto-merge for that job |
| `missing_reference` on `verdict_id` | Pause auto-approve for that reviewer |
| `state_violation` on `approval` | Pause break-glass for that tenant |
| `amount_mismatch > $5` | Pause budget_realloc for that tenant |

**Recovery condition:** the alert is `fixed` and two consecutive reconciliations show no inconsistency of the same type → recover automatically.

---

### 64. Automatic repair vs manual repair

#### 64.1 Automatic-repair allowlist

| Type | Auto-repairable | Repair action | Precondition |
|---|---|---|---|
| `orphaned_record` (unreferenced) | ✅ | Mark as `orphaned`, do not delete | Kept ≥ 30 days for audit |
| `duplicate` (same `sample_id`) | ✅ | Keep the earliest, mark the rest `duplicate_of` | Contents identical |
| `amount_mismatch` (< $0.01) | ✅ | Take `cost_ledger` as authoritative, update the decision | Difference within floating-point error |
| `state_violation` (reversible) | ⚠️ | Mark `needs_review` only, never roll back automatically | Needs human confirmation |
| `missing_reference` | ❌ | — | Must be investigated manually |
| `hash_mismatch` | ❌ | — | Must be investigated manually (possible tampering) |

**Why `missing_reference` is never auto-repaired:** a missing reference means the write path has a bug; auto-creating the record hides the problem, so the same class of failure recurs.

#### 64.2 Manual repair flow

```
1. Ops picks up the ticket -> status: investigating
2. Root-cause the problem (logs, write paths, concurrency)
3. Choose the repair:
   a. Create the missing record (if a write was genuinely dropped)
   b. Delete the orphan (if it is confirmed redundant)
   c. Mark false_positive (if the reconciliation check itself is buggy)
   d. Escalate to incident (if data loss or tampering is involved)
4. Write resolution_note (≥ 20 characters: root cause and repair)
5. status: fixed | wontfix | false_positive
6. Trigger a verification run (checking that one invariant only)
7. Verification passes -> close
```

#### 64.3 Constraints on `false_positive`

| Constraint | Description |
|---|---|
| Two-person confirmation | Prevents a single person misjudging |
| Write `fp_reason` | States why it is not a real problem |
| Add to `fp_patterns` | Later runs skip that pattern |
| Monthly recheck | 10% of `false_positive` records rechecked monthly, to prevent abuse |

---

### 65. Handling state machine

```
      ┌────────┐
      │  OPEN  │  created by reconciliation
      └───┬────┘
          │ ops pick-up
          ▼
   ┌──────────────┐
   │ INVESTIGATING│
   └───┬──────────┘
       │
   ┌───┼──────────┬──────────────┬──────────────┐
   ▼   ▼          ▼              ▼              ▼
┌─────┐┌─────────┐┌──────────────┐┌──────────────┐
│FIXED││WONTFIX  ││FALSE_POSITIVE││ESCALATED     │
└──┬──┘└────┬────┘└──────┬───────┘└──────┬───────┘
   │        │            │               │
   │        │            │               ▼
   │        │            │         ┌──────────┐
   │        │            │         │ INCIDENT │
   │        │            │         └────┬─────┘
   │        │            │              │
   ▼        ▼            ▼              ▼
┌──────────────────────────────────────────┐
│  AUTO_RESOLVED / CLOSED                  │
└──────────────────────────────────────────┘
```

#### 65.1 State transition table

| From | To | Trigger | Record |
|---|---|---|---|
| `OPEN` | `INVESTIGATING` | Ops picks up | `assigned_to` |
| `INVESTIGATING` | `FIXED` | Repair complete | `resolution_note` |
| `INVESTIGATING` | `WONTFIX` | Decided not to repair | `resolution_note` |
| `INVESTIGATING` | `FALSE_POSITIVE` | Confirmed reconciliation bug | `fp_reason` + two-person confirmation |
| `INVESTIGATING` | `ESCALATED` | Data loss or tampering | `incident_id` |
| `FIXED` | `CLOSED` | Verification run passes | — |
| `FALSE_POSITIVE` | `CLOSED` | Added to `fp_patterns` | — |
| `WONTFIX` | `CLOSED` | Reason recorded | — |
| `ESCALATED` | `INCIDENT` | Incident ticket created | — |

#### 65.2 SLA

| State | SLA |
|---|---|
| `OPEN` → `INVESTIGATING` | critical 15 min; high 4h; medium 24h |
| `INVESTIGATING` → terminal | critical 4h; high 24h; medium 72h |
| Breach | Escalate to the next level up + highlight in the daily report |

---

### 66. Reconciliation report and trends

#### 66.1 Daily report

```json
{
  "report_id": "ULID",
  "date": "2024-12-11",
  "tenant_id": "battlestar",
  "run_ids": ["01RR..."],
  "coverage": {
    "invariants_checked": 12,
    "records_checked": 4850,
    "coverage_pct": 100
  },
  "inconsistencies": {
    "total": 3,
    "by_category": {"missing_reference": 2, "orphaned_record": 1},
    "by_severity": {"critical": 2, "medium": 1}
  },
  "alerts": {
    "new": 3,
    "still_open": 1,
    "resolved_today": 2,
    "sla_breached": 0
  },
  "auto_actions": {
    "auto_fixed": 1,
    "auto_paused": 2,
    "auto_resumed": 0
  },
  "trend_7d": {
    "inconsistency_rate": [0.001, 0.0008, 0.0006, 0.0005, 0.0004, 0.0006, 0.0006],
    "direction": "improving"
  }
}
```

#### 66.2 Monthly trends

| Metric | Definition | Target |
|---|---|---|
| **Inconsistency rate** | `total_alerts / records_checked` | ≤ 0.1% |
| **Mean time to repair** | Median of `resolved_at − ts` | ≤ 50% of SLA |
| **False-positive rate** | `false_positive / total_alerts` | ≤ 10% |
| **Repeat-alert rate** | Share of `(invariant, record_a.id)` pairs appearing ≥ 2 times | ≤ 5% |
| **Auto-repair success rate** | `auto_fixed / auto_fixable` | ≥ 90% |

#### 66.3 Root-cause analysis

| Root cause | Determination |
|---|---|
| `write_order_bug` | `missing_reference` concentrated on one write path |
| `cascade_delete_missing` | `orphaned_record` concentrated on one delete path |
| `hash_serialization` | `hash_mismatch` concentrated on one field |
| `float_precision` | `amount_mismatch` differences < $0.01 |
| `retry_not_idempotent` | `duplicate` concentrated on one job |
| `concurrency_race` | `state_violation` concentrated in one time window |

**Root-cause output goes into the monthly report and drives repair priorities.**

---

### 67. Why a cross-correlation view is needed

#### 67.1 The problem

The current 2.G view is organised by `correlation_id`, and each chain is independent. But the calibration chain **spans multiple correlations**:

```
correlation_1: firewall → route → team_patch → team_review APPROVED → merge
                                                                      │
                                                                      ▼ (sampled)
sample_1 ──► blind_review ──► comparison(false_negative) ──► action
                                                                      │
correlation_2: (a future job's team_review) ◄──────────────────────────┘
                (affected by the action, but a different correlation_id)
```

**Problems:**

- In `correlation_1`, ops sees `APPROVED` but not "it was later blind-reviewed as a false negative";
- In `action`, ops sees "the threshold was changed" but not "which historical decisions it affects";
- Evaluating calibration effect requires viewing several correlations at once, which the current view does not support.

#### 67.2 Design goals

| # | Goal | Meaning |
|---|---|---|
| X1 | **Main chain first** | Show only the current correlation by default; nothing interferes |
| X2 | **Calibration chain visible** | One click expands the calibration links, drawn dashed |
| X3 | **Globally switchable** | Switch to an "all correlations + calibration" timeline |
| X4 | **No duplicated data** | The calibration chain reuses decision / ledger references, no content copies |
| X5 | **Filterable** | Filter by `reviewer` / `prompt_version` / `false_negative` |

---

### 68. Three view modes

#### 68.1 Mode A: single chain (default)

```
01:20:05  team_patch   SUCCEEDED   ▸
01:22:24  team_review  APPROVED    [🔍 false negative]  ▸
01:22:25  approval     requested   ▸
01:22:40  approval     granted     ▸
01:23:15  merge        committed   ▸
```

**Characteristics:** only the current `correlation_id`'s decisions are shown; the calibration badge is inline but the calibration chain is not expanded.

#### 68.2 Mode B: chain + calibration

```
01:20:05  team_patch   SUCCEEDED   ▸
01:22:24  team_review  APPROVED    [🔍 false negative]  ▾
          └─ calibration links  ▾
               ├─ 2024-12-10  sample           stratum_fill
               ├─ 2024-12-11  blind_review     request_changes (high)
               ├─ 2024-12-11  comparison       false_negative, Δ=-0.15
               └─ 2025-01-08  calibration_action raise_approve_threshold
01:22:25  approval     requested   ▸
01:22:40  approval     granted     ▸
01:23:15  merge        committed   ▸
```

**Characteristics:** the main chain is unchanged; the calibration chain expands under the `team_review` node, drawn dashed; calibration events come from other correlations and are shown by indentation.

#### 68.3 Mode C: global timeline

```
2024-12-10 01:22:24  corr_1  team_review  APPROVED  [🔍 false negative]
2024-12-10 01:23:15  corr_1  merge        committed
2024-12-11 10:00:00  —       blind_review request_changes (by alice)
2024-12-11 10:00:01  —       comparison   false_negative
2024-12-15 09:00:00  corr_2  team_review  REQUEST_CHANGES  [🔍 consistent]
2024-12-20 14:00:00  corr_3  team_review  BLOCKED  [🔍 consistent]
2025-01-08 02:00:00  —       calibration_action raise_approve_threshold
2025-01-10 11:00:00  corr_4  team_review  REQUEST_CHANGES  [🔍 consistent]
```

**Characteristics:** all correlations plus calibration events sorted by time; `—` marks calibration events (which belong to no correlation); filterable by `reviewer` / `prompt_version` / time window.

#### 68.4 Mode switching

| Switch | Position |
|---|---|
| Mode A ↔ B | Click the `[🔍]` badge on the `team_review` node |
| Mode B ↔ C | "View mode" dropdown at the top |
| Mode C filtering | Top filter bar (reviewer / prompt_version / classification / time window) |

---

### 69. Cross-correlation data structures

#### 69.1 Main-chain node (modes A/B)

```json
{
  "node_id": "team_review:01HZ...",
  "correlation_id": "corr_1",
  "ts": "2024-12-10T01:22:24Z",
  "stage": "team_review",
  "decision": "APPROVED",
  "calibration_badge": {
    "type": "false_negative",
    "color": "red",
    "sample_id": "01HS...",
    "auto_expand": true
  },
  "calibration_links": {
    "sample": {
      "sample_id": "01HS...",
      "ts": "2024-12-10T03:00:00Z",
      "reason": "stratum_fill",
      "in_other_correlation": true
    },
    "blind_review": {
      "blind_review_id": "01HB...",
      "ts": "2024-12-11T10:00:00Z",
      "human_id": "alice",
      "human_verdict": "request_changes",
      "severity": "high",
      "in_other_correlation": true
    },
    "comparison": {
      "comparison_id": "01HC...",
      "ts": "2024-12-11T10:00:01Z",
      "classification": "false_negative",
      "score_delta": -0.15,
      "in_other_correlation": true
    },
    "actions": [
      {
        "action_id": "01HA...",
        "ts": "2025-01-08T02:00:00Z",
        "action_type": "raise_approve_threshold",
        "in_other_correlation": true
      }
    ]
  }
}
```

**`in_other_correlation: true`** is the key field: it tells the view "this node does not belong to the current correlation, render it dashed or indented".

#### 69.2 Global-timeline node (mode C)

```json
{
  "event_id": "01EV...",
  "ts": "2024-12-11T10:00:00Z",
  "type": "calibration_event | decision_event",
  "correlation_id": null,
  "stage": "blind_review",
  "summary": "request_changes by alice (high)",
  "linked_correlation_ids": ["corr_1"],
  "linked_decision_id": "01HD...",
  "badge": {"type": "false_negative", "color": "red"}
}
```

#### 69.3 Correlation queries

```
get_cross_correlation_view(correlation_id, mode):
  decisions = get_decisions(correlation_id)
  if mode == "single": return {decisions}
  if mode == "with_calibration":
      calibration_events = []
      for d in decisions where d.links.verdict_id:
          cal = get_calibration(d.links.verdict_id)
          calibration_events.append(cal)
      return {decisions, calibration_events}
  if mode == "global":
      all_decisions = get_all_decisions(tenant, time_window)
      all_calibration = get_all_calibration(tenant, time_window)
      return merge_and_sort(all_decisions, all_calibration)
```

---

### 70. Interaction design

#### 70.1 Mode A → B interaction

| Operation | Effect |
|---|---|
| Click the `[🔍]` badge | Expand the calibration links (mode B) |
| Click `[collapse]` | Return to mode A |
| Auto-expand on `false_negative` | Mode B is the default; the user may collapse it manually |

#### 70.2 Mode B → C interaction

| Operation | Effect |
|---|---|
| Top dropdown → "global timeline" | Switch to mode C, keeping the current `correlation_id` highlighted |
| Click an event in mode C | Jump to the corresponding decision or calibration record |
| Filter input `reviewer=correctness` | Show only correctness-related events |
| Time-window picker | 30 days by default; 7d / 30d / 90d / custom |

#### 70.3 Visual encoding in mode C

| Type | Colour | Prefix |
|---|---|---|
| Decision event | Black | `corr_xxx` |
| Calibration event | Grey | `—` |
| Current correlation highlighted | Blue background | — |
| `false_negative` | Red badge | — |
| `false_positive` | Orange badge | — |

#### 70.4 Jump links

| From | To | How |
|---|---|---|
| `sample` in mode B | The decision node | Click `sample_id` |
| `blind_review` in mode B | Human findings popup | Click `human_verdict` |
| `action` in mode B | Calibration action detail | Click `action_type` |
| `corr_xxx` in mode C | That correlation's single-chain view | Click `corr_xxx` |
| `—` in mode C | The corresponding calibration record | Click the event |

---

### 71. Acceptance criteria

#### 71.1 `reconciliation_alert`

| # | Check | Pass condition |
|---|---|---|
| AC-95 | Reconciliation coverage | All 12 invariants checked, coverage 100% |
| AC-96 | Correct classification | Each inconsistency classified into exactly one of the six types |
| AC-97 | Severity mapping | Per 60.2; critical routes to on-call |
| AC-98 | Alert idempotency | The same inconsistency does not create a new alert on consecutive days |
| AC-99 | Auto-repair allowlist | Only allowlisted types are auto-repaired; `missing_reference`/`hash_mismatch` never |
| AC-100 | State machine | Transitions legal; illegal transitions rejected |
| AC-101 | SLA tracking | Breach escalates + daily-report highlight |
| AC-102 | false_positive constraints | Two-person confirmation + `fp_reason` + added to `fp_patterns` |
| AC-103 | Automatic pause | A critical alert pauses the matching automation; restored after `fixed` + two clean runs |
| AC-104 | Root-cause analysis | The monthly report outputs the root-cause distribution |

#### 71.2 Cross-correlation view

| # | Check | Pass condition |
|---|---|---|
| AC-105 | Mode A default | Opening 2.G shows the single chain, no calibration chain |
| AC-106 | Inline badge | The `🔍` badge is inline after the decision, on no extra line |
| AC-107 | Mode B expansion | Clicking the badge expands the calibration chain, dashed / indented |
| AC-108 | `false_negative` auto-expand | Mode B expands by default; the user can collapse it |
| AC-109 | Mode C global | Switching to the global timeline sorts all correlations + calibration by time |
| AC-110 | Current correlation highlighted | In mode C the current correlation has a blue background |
| AC-111 | Filtering | By reviewer / prompt_version / classification / time window |
| AC-112 | Jumps | From the calibration chain to the decision / blind_review / action |
| AC-113 | No data duplication | The calibration chain references IDs only, no content copies |
| AC-114 | Performance | Mode C loads < 2s with a 90-day window and 1,000 events |

---

### Appendix M: `reconciliation_alert` schema in full

#### M.1 `reconciliation_run`

```json
{
  "run_id": "ULID",
  "tenant_id": "string",
  "started_at": "timestamp",
  "completed_at": "timestamp",
  "scope": "incremental | full_scan",
  "window": {"from": "timestamp", "to": "timestamp"},
  "invariants": ["L7", "L8", "L9", "L10", "L11", "I2", "I3", "I4", "I5", "I9", "I14", "I17"],
  "total_checked": 0,
  "total_alerts": 0,
  "by_category": {},
  "by_severity": {},
  "status": "running | completed | failed",
  "error": null
}
```

#### M.2 `reconciliation_alert`

```json
{
  "alert_id": "ULID",
  "ts": "timestamp",
  "tenant_id": "string",
  "reconciliation_run_id": "ULID",
  "invariant": "string",
  "category": "missing_reference | orphaned_record | hash_mismatch | amount_mismatch | duplicate | state_violation",
  "severity": "critical | high | medium | low",
  "record_a": {
    "store": "decision | ledger | trace_log | approval | cost_ledger",
    "id": "ULID",
    "field": "string",
    "value": "any"
  },
  "record_b": {
    "store": "string",
    "id": "ULID",
    "field": "string",
    "value": "any"
  },
  "expected": "any",
  "actual": "any",
  "diff_summary": "string",
  "auto_fixable": false,
  "auto_fix_action": null,
  "status": "open | investigating | fixed | wontfix | false_positive | escalated | closed",
  "assigned_to": null,
  "resolved_at": null,
  "resolution_note": null,
  "fp_reason": null,
  "incident_id": null,
  "last_seen_at": "timestamp",
  "occurrence_count": 1,
  "linked_alerts": []
}
```

#### M.3 `reconciliation_report`

```json
{
  "report_id": "ULID",
  "date": "2024-12-11",
  "tenant_id": "string",
  "run_ids": ["ULID"],
  "coverage": {
    "invariants_checked": 12,
    "records_checked": 0,
    "coverage_pct": 100.0
  },
  "inconsistencies": {
    "total": 0,
    "by_category": {},
    "by_severity": {}
  },
  "alerts": {
    "new": 0,
    "still_open": 0,
    "resolved_today": 0,
    "sla_breached": 0
  },
  "auto_actions": {
    "auto_fixed": 0,
    "auto_paused": 0,
    "auto_resumed": 0
  },
  "trend_7d": {
    "inconsistency_rate": [],
    "direction": "improving | stable | degrading | volatile"
  },
  "root_causes": [
    {"cause": "string", "count": 0, "invariants": ["string"]}
  ]
}
```

---

### Appendix N: Cross-correlation view JSON structures

#### N.1 Mode A: single chain

```json
{
  "mode": "single",
  "correlation_id": "corr_1",
  "nodes": [
    {
      "node_id": "team_review:01HZ...",
      "ts": "2024-12-10T01:22:24Z",
      "stage": "team_review",
      "decision": "APPROVED",
      "calibration_badge": {"type": "false_negative", "color": "red"},
      "calibration_links_available": true
    }
  ]
}
```

#### N.2 Mode B: chain + calibration

```json
{
  "mode": "with_calibration",
  "correlation_id": "corr_1",
  "nodes": [
    {
      "node_id": "team_review:01HZ...",
      "ts": "2024-12-10T01:22:24Z",
      "stage": "team_review",
      "decision": "APPROVED",
      "calibration_badge": {"type": "false_negative", "color": "red"},
      "calibration_expanded": true,
      "calibration_events": [
        {
          "event_id": "01HS...",
          "ts": "2024-12-10T03:00:00Z",
          "type": "sample",
          "summary": "stratum_fill",
          "in_other_correlation": true,
          "indent_level": 1
        },
        {
          "event_id": "01HB...",
          "ts": "2024-12-11T10:00:00Z",
          "type": "blind_review",
          "summary": "request_changes by alice (high)",
          "in_other_correlation": true,
          "indent_level": 1
        },
        {
          "event_id": "01HC...",
          "ts": "2024-12-11T10:00:01Z",
          "type": "comparison",
          "summary": "false_negative, Δ=-0.15",
          "in_other_correlation": true,
          "indent_level": 1
        },
        {
          "event_id": "01HA...",
          "ts": "2025-01-08T02:00:00Z",
          "type": "calibration_action",
          "summary": "raise_approve_threshold",
          "in_other_correlation": true,
          "indent_level": 1
        }
      ]
    }
  ]
}
```

#### N.3 Mode C: global timeline

```json
{
  "mode": "global",
  "tenant_id": "battlestar",
  "time_window": {"from": "2024-12-01", "to": "2025-01-10"},
  "filters": {
    "reviewer": null,
    "prompt_version": null,
    "classification": null
  },
  "events": [
    {
      "event_id": "01HD...",
      "ts": "2024-12-10T01:22:24Z",
      "type": "decision_event",
      "correlation_id": "corr_1",
      "stage": "team_review",
      "summary": "APPROVED",
      "badge": {"type": "false_negative", "color": "red"},
      "is_current_correlation": true
    },
    {
      "event_id": "01HB...",
      "ts": "2024-12-11T10:00:00Z",
      "type": "calibration_event",
      "correlation_id": null,
      "stage": "blind_review",
      "summary": "request_changes by alice (high)",
      "linked_correlation_ids": ["corr_1"],
      "linked_decision_id": "01HD..."
    },
    {
      "event_id": "01HA...",
      "ts": "2025-01-08T02:00:00Z",
      "type": "calibration_event",
      "correlation_id": null,
      "stage": "calibration_action",
      "summary": "raise_approve_threshold",
      "linked_correlation_ids": ["corr_1"],
      "linked_decision_id": null
    }
  ]
}
```

---

**End of Part VI.**

> **Delivery advice:**
> 1. **Do `L7`/`L8`/`I14` first** — they cover the most common broken references and hash drift; add the remaining invariants by failure frequency.
> 2. **`missing_reference` and `hash_mismatch` are never auto-repaired** — that is discipline, not a technical limitation.
> 3. **Mode A → B is triggered by clicking the badge**; do not "expand everything automatically" — it drowns the main chain.
> 4. **`false_negative` expands by default in mode B**, but keep a "collapse" button; the user must be able to get back to mode A.
> 5. **The default mode-C window is 30 days, not 90** — both load performance and readability degrade.
> 6. **The `—` prefix is the visual anchor for calibration events in mode C**; use no other symbol — it states plainly "this belongs to no correlation".
