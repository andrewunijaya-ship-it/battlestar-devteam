# UniOrchestra — normative specification (English)

`TC-001R` · [Spec] · 2026-12-10 · status: **draft for CR/QA**
Contract language: English. On any discrepancy with the Chinese corpus, `Final_n` prevails (D3, `MANIFEST.md` §Authority 5).

---

## 0. Hand-off note

### 0.1 What this document is

The English contractual rendering of `Final_1..6` §1-§71, clause-numbered `US-<part>.<section>.<n>`; part `0` holds the programme-wide clauses that come from
`gitlab.md` and `Report_for_User_view.md` rather than from a corpus section.
Part numbers otherwise follow the corpus parts (I…VI); the section number is the corpus section number, so
`US-3.27.4` is Part III, §27.4. Every clause cites the file and section it renders.

A clause is one normative statement. Tables from the corpus that carry contracts (artifact contracts,
transition table, retry caps, class/severity maps, budgets, scoring) are reproduced, not summarised.

### 0.2 What is covered

| Part | Sections | Content |
|---|---|---|
| I | §1-§12, appendices A-C | ship-it → `team_patch` mapping, 11 artifact contracts, state machine, retry caps, config, AC 1-18 |
| II | §13-§24, appendices D-E | end-to-end sequence, CI feedback loop, `team_review` contract/state machine/budget, approval gate, AC 19-36 |
| III | §25-§35, appendices F-G | reviewer prompt contracts and scoring, calibration/blind review, 2.G `team_review` presentation, AC 37-54 |
| IV | §36-§47, appendices H-J | calibration ledger schema/lifecycle/metrics/actions, 2.G `team_patch` folding, AC 55-74 |
| V | §48-§58, appendices K-L | calibration ↔ decision correlation, `budget_realloc`, budget views, AC 75-94 |
| VI | §59-§71, appendices M-N | reconciliation invariants/classes/alerts/handling, cross-correlation views, AC 95-114 |

Contract-bearing appendix material (artifact schemas, record fields, view structures) is folded into the
section that introduces it, not parked in an appendix; §0.3.1 lists exactly what was folded and what
was left in the source as an illustration.

### 0.3 What is not covered

- **No translation.** No MS/EN/ZH deliverable is produced here; the three translator roles are not engaged by this card.
- **No design decisions.** Where the corpus is silent, the spec does not fill the gap. No component, schema column,
  endpoint, storage engine or UI framework is chosen here; those belong to `02-design/`.
- **No implementation status.** Status lives only in `acceptance-matrix.md`, never in this document.
- **No new requirements.** A statement that is not in `Final_1..6` is not in this spec.
- **Arithmetic is evidence, not a rule.** Where the corpus's own numbers do not add up (the budget stack),
  the sum is shown in the conflict register as proof; it is never turned into a requirement here.
- **Corpus gaps are not repaired.** `I12`, `I13` and `I1-I10` are cited by §59 but never defined in the supplied
  corpus; see C12. Nothing was invented to fill them.

### 0.3.1 Appendix coverage

Appendices are not clause-numbered by the corpus (the contract surface is §1-§71), so each is handled
explicitly rather than dropped:

| Appendix | Content | Where it is covered |
|---|---|---|
| A | artifact schemas | field lists rendered in §4 (A.1, A.3) and §5 (A.2, A.4-A.11) |
| B | event catalogue | rendered verbatim as US-1.7.3 |
| C | terminology | merged into `glossary.md` |
| D | `team_review` schemas | field lists rendered in §18 (D.1-D.7) |
| E | Mermaid sequence | the same sequence is rendered as §13; the diagram itself is not reproduced |
| F | full prompt templates | normative prompt principles in §25-§31; the templates are the concrete form and remain in the source for Design/Dev |
| G | `team_review` view JSON | structure rendered in §33 (levels and fields); the JSON sample is not reproduced |
| H | ledger schemas | field lists rendered in §37, §40, §41 |
| I | monthly report JSON | structure rendered in §40.2 |
| J | `team_patch` view JSON | structure rendered in §43-§46; the JSON sample is not reproduced |
| K | correlation API schema | the three operations and their returns are rendered in §50 |
| L | budget view JSON | structure rendered in §57 |
| M | reconciliation schemas | field lists rendered in §61, §62, §66 |
| N | cross-correlation view JSON | structure rendered in §69 |

No appendix introduces a rule that is absent from the section it belongs to; where an appendix only
illustrates a shape (E, F, G, J, L, N), the section carries the normative statement.

### 0.4 Method and precedence

| Step | Rule applied |
|---|---|
| Source | `Final_1..6` are the only normative sources (`MANIFEST.md` §Authority 1). |
| Scope | `gitlab.md` overrides general multi-platform statements: GitLab is the first adapter, not the design. |
| Topology | `Report_for_User_view.md` §5A.3 is normative for deployment topology only. |
| Name | `UniOrchestra.md` fixes the name: system = **UniOrchestra**, `orca` = the coordinator service. |
| Superseded | `Report_Starter_Completed.md` is truncated inside §55 and is never cited. |
| Conflict | A contradiction is recorded in `conflict-register.md` and marked in the clause; it is never resolved silently. |

### 0.5 Source digests (read and used)

`sha256sum -c SHA256SUMS` clean at 2026-12-10T12:50+08:00; recomputed 2026-12-10 before drafting.

| File | Bytes | sha256 |
|---|---:|---|
| `Final_1.md` | 35,056 | `5bf7c48cc6c1c19ea9c08478c4cb056637882a5c245e06e7d4bd1e8db2372fc9` |
| `Final_2.md` | 38,600 | `20ddabb292f8edab98bec1e9bee022be75ce7fcdbdb88ecae3b7ce844ab9ff70` |
| `Final_3.md` | 39,922 | `47d6e062c6185cb16e24852b027cea9d7de71e8af7dca9d7cf335655a6c1c515` |
| `Final_4.md` | 36,730 | `2bc534addf609b8c4b7c286fde52426c49e4fd9d28c1401ba8e8daa2e552c967` |
| `Final_5.md` | 31,172 | `83fcfd93f20c302706478006efdc1a09c1b6f51a1500915b48640827424dae2b` |
| `Final_6.md` | 33,124 | `8e5ced0585be7d091836f1777ed7c6c74d64f957aa1e18af97606b9d73397dbd` |
| `gitlab.md` | 16,905 | `35f0509975823abb1f7c82b0cfb7e61fd7be29b6f5526824db44d758516e696d` |
| `Report_for_User_view.md` | 28,210 | `d5f70c2f1a04026430c2e50d61d9924f8e78a833492af2a097dcc12345f14fba` |
| `UniOrchestra.md` | 37 | `f6ce330119d2950293b513d028a7cfca87e10e7de9b0b2db333ccfdeaf9ac4da` |
| `MANIFEST.md` | 4,031 | `86887de454fd02c82cd7e4b000b6ecda49d11516ae6d59f1f1b3ab34251e34fb` |

`Report_Starter_Completed.md` (108,581 bytes, `180a85cd…`) was read only to confirm it is superseded and truncated
inside §55; it is not cited by any clause.

### 0.6 Note on the task card

TC-001R says "do not read or edit the product repo" and, for deliverable 2, "read the product repo read-only to fill
evidence honestly". The later, specific instruction governs the matrix: the product clone was read **read-only** for
evidence only. The spec body (§1-§71 above the matrix) was written from the corpus, not from the code, so no
implementation choice leaked into a normative clause. No product file was written, and the test suite was executed
read-only to confirm the 361 tests named as evidence actually pass.

---

## Part 0 — programme-wide clauses

- **US-0.0.1** Scope is GitLab-only at launch: one adapter, one event vocabulary (`issue.*`, `merge_request.*`, `pipeline.*`, `note.*`, `push`), GitLab MRs, CI, issues, labels and approvals as the toolchain; GitHub, Jira, Bitbucket and multi-source correlation are out; the control plane, team contract, seven-step pipeline structure, model tiering, independence rule, lease model and decision-log schema stay platform-agnostic. *(gitlab.md; D4)*
- **US-0.0.2** The orca is a control-plane coordinator only: it handles dispatch, lease, heartbeat, result ack, decision log and cost ledger in kilobyte messages and never proxies git traffic, holds model keys or runs CI; each team is the data plane, reaches git/CI/model APIs directly, self-registers, pulls work and holds a 30-minute lease with a 30-second heartbeat. *(Report_for_User_view.md §5A.3 diagrams A, C, D, F)*
- **US-0.0.3** Failure posture: a team crash or OS reboot means the lease expires and the job is requeued; a network partition lets the team work offline and report on reconnect; an orca outage stops new dispatch while in-flight work continues; an external-service outage has no impact on the orca; an OS-specific team being unavailable blocks only that OS's builds, and routing falls back to a same-tier team if one exists. *(Report_for_User_view.md §5A.3 diagram E)*
- **US-0.0.4** A team joins by starting its agent with a local `team.yaml` (`team_id`, `capabilities`, `model_tier`, `os`, `slots`, `budget_cap`, `orca_endpoint`), completing the mTLS handshake and calling `POST /teams/register`; it becomes visible in the router pool without an orca restart, and dropping it happens by stopping the agent and waiting out the heartbeat timeout. *(Report_for_User_view.md §5A.3 diagrams C, H)*
- **US-0.0.5** The team contract is exactly `canHandle / capacity / health / execute / cancel`, and it is the same for every team on every platform. *(gitlab.md; Final_1 §11)*
- **US-0.0.6** The seven-step internal pipeline is `intake → plan → code → test → review → git → PR`; the tools are GitLab but the structure is not. *(gitlab.md)*
- **US-0.0.7** Model tiering (3b → paid) and the independence rule (reviewer ≠ coder model) are orthogonal to the VCS and must not acquire GitLab concepts. *(gitlab.md)*

---

# Part I — ship-it → `team_patch`

Source: `Final_1.md` (Part I, §1-§12, appendices A-C).

## §1 Executive summary

| Item | Conclusion (Final_1 §1) |
|---|---|
| Mapping result | All 9 ship-it steps map onto 5 `team_patch` phases: PLANNING / CODING / TESTING / REVIEWING / INTEGRATING; Rebase, Docs and Commit are embedded sub-steps that add no phase |
| New states | `REBASING`, `DOCUMENTING` under CODING; `PRE_REVIEWING` under REVIEWING; `COMMITTING`, `AWAITING_CI` under INTEGRATING |
| New artifacts | `Intent`, `RebaseReport`, `PreReviewReport`, `DocsPatch`, `LintReport`, `CommitRef`, `CIStatus` |
| Key invariants | artifact hash binding (I14), dual-model review, human-always-merges, `context_hash` approval, no silent spill (I11) |
| Change volume | 0 lines of L3/L4 change; L5 adds the `route_team` decision; `team_patch` goes from 5 agents to 5 agents + 3 sub-states; the repository itself needs only `docs/report.md` and configuration |
| Risk | autopilot migration into background tier needs a canary; dual-model review adds ≈15% cost; the `ship:rebase` lock may reduce concurrency |

- **US-1.1.1** The nine ship-it steps map onto five `team_patch` phases — `PLANNING`, `CODING`, `TESTING`, `REVIEWING`, `INTEGRATING` — and Rebase, Docs and Commit are embedded sub-steps that introduce no new phase. *(Final_1 §1)*
- **US-1.1.2** The new sub-states named by the executive summary are `REBASING` and `DOCUMENTING` (CODING), `PRE_REVIEWING` (REVIEWING), and `COMMITTING` and `AWAITING_CI` (INTEGRATING). *(Final_1 §1; the live set is larger — see C1)*
- **US-1.1.3** The new artifacts are `Intent`, `RebaseReport`, `PreReviewReport`, `DocsPatch`, `LintReport`, `CommitRef` and `CIStatus`. *(Final_1 §1)*
- **US-1.1.4** The key invariants are I14 artifact hash binding, dual-model review, human-always-merges, `context_hash` approval, and I11 no-silent-spill. *(Final_1 §1)*
- **US-1.1.5** The change volume is: zero L3/L4 changes; the L5 layer adds one `route_team` decision; `team_patch` grows from 5 agents to 5 agents + 3 sub-states; the repository gains `docs/report.md` and configuration only. *(Final_1 §1)*
- **US-1.1.6** The declared risks are: the autopilot migration into the background tier requires a canary; dual-model review adds approximately 15% cost; the `ship:rebase` lock may reduce concurrency. *(Final_1 §1)*

## §2 Reference context

### §2.1 The ship-it pipeline

`Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots`

| # | Step | Semantics | Current executor |
|---|---|---|---|
| 1 | Intent | state what changes, why, and the acceptance criteria | human + PM/BA agent |
| 2 | Rebase | sync to `main`, resolve conflicts | human / DevOps agent |
| 3 | Review | code review (correctness + taste) | Tech Lead agent + human |
| 4 | Test | tiered tests (prod mandatory, wip skippable) | QA agent + CI |
| 5 | Docs | update docs, CHANGELOG, README | Docs agent / human |
| 6 | Lint | static checks, formatting | lint tools + CI |
| 7 | Commit | generate the commit message, commit | human / AI per repo policy |
| 8 | PR | open the PR, fill the template, link the issue | DevOps agent |
| 9 | CI/Bots | CI runs tests, bots review, wait for human merge | CI + human |

- **US-1.2.1** The ship-it pipeline is the ordered nine steps `Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots`. *(Final_1 §2.1)*
- **US-1.2.2** Each step keeps the semantics and the current executor recorded in the §2.1 table; the mapping may adjust locally if a repository behaves differently, but the contract shape does not change. *(Final_1 §2.1 and preamble)*

### §2.2 `team_patch`

```
RECEIVED → PLANNING → CODING → TESTING → REVIEWING → INTEGRATING → SUCCEEDED
                                   ↑          │            │
                                   └──────────┘            └→ HANDOFF
```

- **US-1.2.3** `team_patch` has five agents — `planner`, `coder`, `tester`, `reviewer`, `integrator`. *(Final_1 §2.2)*
- **US-1.2.4** Its artifacts are immutable and carry `plan_hash` / `patch_hash` binding, its budget is hard-partitioned, and it exposes only the `TeamExecutor` methods to the outside. *(Final_1 §2.2; the method count is disputed — C6)*

## §3 Mapping principles

| # | Principle | Meaning |
|---|---|---|
| M1 | Phase convergence, sub-state expansion | The 9 ship-it steps do not map one-to-one onto phases; 3 steps are embedded as sub-states to avoid state explosion |
| M2 | Every step yields an artifact | Each ship-it step must produce a hashable, bindable artifact, or it is not auditable |
| M3 | Gates do not skip levels | A failure may only roll back to the **immediately upstream sub-state**; no cross-phase jumps |
| M4 | The human boundary is unchanged | "human always merges" is retained; INTEGRATING ends at PR created + CI green, not at merge |
| M5 | CI goes through the bus | Every CI call is an L4 action (`ci.trigger`), never a direct API call, to guarantee trace + idempotency key |
| M6 | Sub-states aggregate their logs | A sub-state transition writes a `team_internal` decision; 2.G shows the aggregate, avoiding log explosion |

- **US-1.3.1 (M1)** Phase convergence, sub-state expansion: embedded sub-states avoid state-machine explosion. *(Final_1 §3)*
- **US-1.3.2 (M2)** Every ship-it step must emit a hashable, bindable artifact; an unauditable step is not acceptable. *(Final_1 §3)*
- **US-1.3.3 (M3)** A failed step may roll back only to its immediately upstream sub-state, never across a phase. *(Final_1 §3)*
- **US-1.3.4 (M4)** The human boundary is unchanged: INTEGRATING terminates at PR created and CI green, never at merge. *(Final_1 §3)*
- **US-1.3.5 (M5)** Every CI invocation is the L4 bus action `ci.trigger` with a trace and an idempotency key; no direct API call is permitted. *(Final_1 §3)*
- **US-1.3.6 (M6)** Every sub-state transition writes a `team_internal` decision, aggregated for 2.G. *(Final_1 §3)*

## §4 Step-by-step mapping

### Step 1 — Intent → `PLANNING`

- **US-1.4.1** Step 1 maps to phase `PLANNING`, owned by `planner` (a PM/BA agent or Tech Lead agent). *(Final_1 §4 step 1)*
- **US-1.4.2** Its inputs are a `PatchJob` carrying the issue text, repository context and `required_capabilities`; its outputs are the `Intent` and `Plan` artifacts. *(Final_1 §4 step 1)*
- **US-1.4.3** PLANNING has four gates: (1) `Intent.acceptance_criteria` is non-empty; (2) `Plan.target_files` is non-empty and every file exists in the repository; (3) the estimated diff ≤ `template.diff_size_cap`; (4) `Plan.strategy ∈ {minimal, refactor, test_first}`. *(Final_1 §4 step 1)*
- **US-1.4.4** A gate failure produces `PlanRejected(reason)` → `JobResult(failed)` with no retry; the planner's single retry applies only to token trimming. *(Final_1 §4 step 1)*
- **US-1.4.5** The step writes the `team_internal` decision `PLANNING→CODING` with `{intent_hash, plan_hash, target_files, est_diff}`. *(Final_1 §4 step 1)*
- **US-1.4.6** `Intent.acceptance_criteria` is the **only** basis on which `tester` generates tests, and `Intent.out_of_scope` is the basis on which `reviewer` rejects scope creep. *(Final_1 §4 step 1)*
- **US-1.4.7** The `Intent` record has the fields `intent_id`, `issue_ref`, `problem_statement`, `acceptance_criteria[]`, `out_of_scope[]`, `constraints{perf,security,compat}`, `version`, `hash`. *(Final_1 appendix A.1)*

### Step 2 — Rebase → `CODING.REBASING`

- **US-1.4.8** Step 2 maps to the CODING sub-state `REBASING`, owned by `coder` (DevOps sub-skill) with `planner` confirming the conflict strategy. *(Final_1 §4 step 2)*
- **US-1.4.9** Its inputs are the `Plan`, the current branch and the `main` HEAD; its output is the `RebaseReport`. *(Final_1 §4 step 2)*
- **US-1.4.10** The sub-state path is `PLANNING → CODING.REBASING → CODING.EDITING`. *(Final_1 §4 step 2)*
- **US-1.4.11** REBASING has three gates: (1) the conflicted files are a subset of `Plan.target_files` (otherwise back to PLANNING to extend the plan); (2) the post-rebase `base_ref` is the latest `main` commit; (3) no unresolved conflict markers remain. *(Final_1 §4 step 2)*
- **US-1.4.12** Conflicts exceeding `max_conflict_files` (default 5) produce a `HandoffRequest(team_review)` or failure; a failed rebase returns to `REBASING` and is retried once. *(Final_1 §4 step 2; the "or failure" alternative is disputed — C4 note)*
- **US-1.4.13** REBASING takes the resource locks `ship:rebase` (exclusive) and `repo:…:branch:main` (read check). *(Final_1 §4 step 2)*
- **US-1.4.14** The step writes `team_internal: REBASING→EDITING` with `{base_sha, conflicts_resolved[], rebase_report_hash}`. *(Final_1 §4 step 2)*
- **US-1.4.15** The `RebaseReport` fields are `rebase_id`, `from_sha`, `to_sha`, `conflicts[{file,resolution,strategy}]`, `conflict_count`, `resolved_by`, `hash`; `resolution ∈ {ours, theirs, manual}`. *(Final_1 §4 step 2, appendix A.3)*
- **US-1.4.16** Rebase is a sub-state, not a phase, because it is a coder preparation action that yields no deliverable artifact. *(Final_1 §4 step 2)*

### Step 3 — Review (pre-review) → `REVIEWING.PRE_REVIEWING`

- **US-1.4.17** Step 3 maps to the REVIEWING sub-state `PRE_REVIEWING`, owned by `reviewer` (Tech Lead agent) on a **different model from `coder`**. *(Final_1 §4 step 3)*
- **US-1.4.18** Its inputs are the `Plan`, the draft `Patch` and `Intent.acceptance_criteria`; its output is the `PreReviewReport`. *(Final_1 §4 step 3)*
- **US-1.4.19** The path is `CODING.EDITING → REVIEWING.PRE_REVIEWING → TESTING`, or back to `CODING.EDITING`. *(Final_1 §4 step 3)*
- **US-1.4.20** PRE_REVIEWING has four gates: (1) `patch_hash` matches; (2) `PreReviewReport.verdict ≠ block`; (3) modified files ⊆ `Plan.target_files`; (4) `Intent.out_of_scope` is untouched. *(Final_1 §4 step 3)*
- **US-1.4.21** `request_changes` returns to `CODING.EDITING` with `violations[]`; `block` produces `JobResult(failed)`; `coder_round` increments, and exceeding `max_coder_rounds=3` produces `HANDOFF(team_review)`. *(Final_1 §4 step 3; `block` is disputed — C4)*
- **US-1.4.22** Dual-model review requires `reviewer.model_id ≠ coder.model_id` and records the `model_pair`. *(Final_1 §4 step 3)*
- **US-1.4.23** The step writes `team_internal: PRE_REVIEWING→TESTING` with `{patch_hash, verdict, violations[], model_pair}`. *(Final_1 §4 step 3)*
- **US-1.4.24** The `PreReviewReport` fields are `patch_hash`, `reviewer_model`, `coder_model`, `checks[{name,status,detail}]`, `scope_check{passed,out_of_scope_touched[]}`, `violations[{rule,severity,file,line}]`, `verdict ∈ {approve,request_changes,block}`, `hash`. *(Final_1 appendix A.5)*
- **US-1.4.25** Pre-review precedes testing because testing is expensive (CI time + tokens) and pre-review is cheap (one LLM call); this also matches ship-it's Review → Test order. *(Final_1 §4 step 3)*

### Step 4 — Test → `TESTING`

- **US-1.4.26** Step 4 maps to phase `TESTING`, owned by `tester` (QA agent). *(Final_1 §4 step 4)*
- **US-1.4.27** Its inputs are the `Patch`, `PreReviewReport` and `Intent.acceptance_criteria`; its output is the `TestReport`. *(Final_1 §4 step 4)*
- **US-1.4.28** TESTING has five gates: (1) `TestReport.patch_hash` matches; (2) `passed = true`; (3) `coverage_delta ≥ -0.02`; (4) no `real_failure` (flaky is marked separately); (5) CI completes within `ci_timeout=15m`. *(Final_1 §4 step 4)*
- **US-1.4.29** `real_failure` returns to `CODING.EDITING` with `failures[]`; `timeout` retries CI once; `coverage_drop` returns to `CODING.EDITING`; flaky is marked and execution continues. *(Final_1 §4 step 4)*
- **US-1.4.30** The CI call goes through the bus as `ci.trigger`, producing an `action_key` and a trace record. *(Final_1 §4 step 4)*
- **US-1.4.31** The step writes `team_internal: TESTING→REVIEWING` with `{patch_hash, passed, failures[], ci_run_id, coverage_delta}`. *(Final_1 §4 step 4)*
- **US-1.4.32** `template.test_tier` selects the tier behaviour: `prod → full` must run everything with `ci_timeout` 15m; `wip → fast` runs affected modules only with `ci_timeout` 5m and marks a timeout as flaky then continues. *(Final_1 §4 step 4)*
- **US-1.4.33** The `TestReport` fields are `patch_id`, `patch_hash`, `tests_run[{name,status,duration}]`, `coverage_delta`, `failures[{test,error,stack_hash}]`, `flaky[]`, `ci_run_id`, `passed`, `hash`. *(Final_1 appendix A.6)*

### Step 5 — Docs → `CODING.DOCUMENTING`

- **US-1.4.34** Step 5 maps to the CODING sub-state `DOCUMENTING`, which may run in parallel or in series with `EDITING`, owned by `coder` (docs sub-skill) or a registered `docs_agent`. *(Final_1 §4 step 5)*
- **US-1.4.35** Its inputs are the `Patch`, `Plan` and repository documentation conventions; its output is `DocsPatch`, which may be merged into `Patch` or stand alone. *(Final_1 §4 step 5)*
- **US-1.4.36** The path is `TESTING → CODING.DOCUMENTING → REVIEWING.FINAL_REVIEWING`. *(Final_1 §4 step 5)*
- **US-1.4.37** DOCUMENTING has three gates: (1) if `Patch` touches a public API or CLI, docs must be updated; (2) `DocsPatch.diff_hash` is bound to the main `patch_hash`; (3) no spelling or link errors. *(Final_1 §4 step 5)*
- **US-1.4.38** Missing docs with a public API change produces `block` and returns to `CODING.EDITING`; a link error is auto-fixed and retried once. *(Final_1 §4 step 5)*
- **US-1.4.39** The step writes `team_internal: TESTING→DOCUMENTING→FINAL_REVIEWING` with `{docs_required, docs_patch_hash, links_checked}`. *(Final_1 §4 step 5)*
- **US-1.4.40** Docs follow tests because a test fix can change the API surface; documenting before the signature is stable would document the old signature. *(Final_1 §4 step 5)*
- **US-1.4.41** The `DocsPatch` fields are `docs_patch_id`, `main_patch_hash`, `files[{path,change_type}]`, `links_checked`, `public_api_touched`, `hash`. *(Final_1 §4 step 5, appendix A.7)*

### Step 6 — Lint → `REVIEWING.FINAL_REVIEWING`

- **US-1.4.42** Step 6 maps to the REVIEWING sub-state `FINAL_REVIEWING`, separate from pre-review, owned by `reviewer` (toolchain plus LLM confirmation). *(Final_1 §4 step 6)*
- **US-1.4.43** Its inputs are the `Patch`, `TestReport` and `DocsPatch`; its output is the `LintReport`. *(Final_1 §4 step 6)*
- **US-1.4.44** The path is `DOCUMENTING → FINAL_REVIEWING → INTEGRATING.COMMITTING`. *(Final_1 §4 step 6)*
- **US-1.4.45** FINAL_REVIEWING has four gates: (1) lint is fully green; (2) the format check passes; (3) the SAST scan has no `critical`; (4) `LintReport.patch_hash` matches. *(Final_1 §4 step 6)*
- **US-1.4.46** A format error is auto-fixed (the `coder` executes `format`) and re-run; a SAST `critical` produces `block` and `JobResult(failed, security_block)`. *(Final_1 §4 step 6)*
- **US-1.4.47** The step writes `team_internal: FINAL_REVIEWING→COMMITTING` with `{lint_status, sast_findings[], auto_fixes_applied}`. *(Final_1 §4 step 6)*
- **US-1.4.48** Lint runs at final review rather than pre-review because it needs the final diff including docs, and auto-formatting mutates the diff; running it earlier would make `patch_hash` unstable. *(Final_1 §4 step 6)*
- **US-1.4.49** The `LintReport` fields are `patch_hash`, `linters[{name,version,status,errors}]`, `formatter{name,applied}`, `sast{findings[{type,severity,file,line}]}`, `passed`, `hash`. *(Final_1 appendix A.8)*

### Step 7 — Commit → `INTEGRATING.COMMITTING`

- **US-1.4.50** Step 7 maps to the INTEGRATING sub-state `COMMITTING`, owned by `integrator` (DevOps agent). *(Final_1 §4 step 7)*
- **US-1.4.51** Its inputs are all artifacts (`Plan`, `Patch`, `TestReport`, `DocsPatch`, `LintReport`); its output is `CommitRef`. *(Final_1 §4 step 7)*
- **US-1.4.52** The path is `FINAL_REVIEWING → COMMITTING → PR_OPENING`. *(Final_1 §4 step 7)*
- **US-1.4.53** COMMITTING has four gates: (1) every upstream artifact hash binds consistently; (2) the commit message follows Conventional Commits; (3) there is no `Co-authored-by` conflict; (4) the signature is present if the repository requires GPG. *(Final_1 §4 step 7)*
- **US-1.4.54** A signature failure is retried once; a non-conforming message is regenerated and retried; a hash mismatch produces `stale_input` and returns to `FINAL_REVIEWING`. *(Final_1 §4 step 7)*
- **US-1.4.55** The step writes `team_internal: COMMITTING→PR_OPENING` with `{commit_sha, message_hash, signed}`. *(Final_1 §4 step 7)*
- **US-1.4.56** `CommitRef.patch_hash` must equal the current `Patch.diff_hash`; otherwise the diff changed after commit and `integrator` must refuse and roll back. *(Final_1 §4 step 7)*
- **US-1.4.57** The `CommitRef` fields are `commit_sha`, `parent_sha`, `message`, `message_hash`, `signed`, `authored_by`, `co_authors[]`, `patch_hash`, `hash`. *(Final_1 appendix A.9)*

### Step 8 — PR → `INTEGRATING.PR_OPENING`

- **US-1.4.58** Step 8 maps to the INTEGRATING sub-state `PR_OPENING`, owned by `integrator`. *(Final_1 §4 step 8)*
- **US-1.4.59** Its inputs are `CommitRef`, `Intent` and `Plan`; its output is `PR`. *(Final_1 §4 step 8)*
- **US-1.4.60** The path is `COMMITTING → PR_OPENING → AWAITING_CI`. *(Final_1 §4 step 8)*
- **US-1.4.61** PR_OPENING has four gates: (1) every PR template field is present (description, test plan, linked issue); (2) `Intent.acceptance_criteria` map onto the PR checklist; (3) no auto-merge (human always merges); (4) risk = `irreversible` triggers the 2.F approval gate. *(Final_1 §4 step 8)*
- **US-1.4.62** A missing template field is auto-completed and retried; a PR API failure is retried 3 times with exponential backoff; a rejected approval yields `blocked_on_approval`, which does not consume a worker. *(Final_1 §4 step 8)*
- **US-1.4.63** The step writes `team_internal: PR_OPENING→AWAITING_CI` with `{pr_number, pr_url, approval_id?}`. *(Final_1 §4 step 8)*
- **US-1.4.64** If the PR triggers a 2.F approval, `approval.context_hash = PR.body_hash + CommitRef.patch_hash`; a later diff change invalidates the approval. *(Final_1 §4 step 8; superseded by the three-term formula in §21.2 — C8)*
- **US-1.4.65** The `PR` fields are `pr_number`, `pr_url`, `head_sha`, `base_branch`, `title`, `body_hash`, `linked_issues[]`, `checklist[{item,checked}]`, `approval_id`, `hash`. *(Final_1 appendix A.10)*

### Step 9 — CI/Bots → `INTEGRATING.AWAITING_CI`

- **US-1.4.66** Step 9 maps to the INTEGRATING sub-state `AWAITING_CI`, owned by `integrator` plus external bots (review bot, security bot). *(Final_1 §4 step 9)*
- **US-1.4.67** Its inputs are `PR` and `CommitRef`; its outputs are `CIStatus` and the final `JobResult`. *(Final_1 §4 step 9)*
- **US-1.4.68** The path is `PR_OPENING → AWAITING_CI → SUCCEEDED`, or to `HANDOFF` / `FAILED`. *(Final_1 §4 step 9)*
- **US-1.4.69** AWAITING_CI has four gates: (1) CI is fully green; (2) no bot comment is `block` level; (3) there is no merge conflict (the base branch has not advanced); (4) a human merges — never the automation. *(Final_1 §4 step 9)*
- **US-1.4.70** Red CI returns to `CODING.EDITING` with `CIStatus.failures[]`; a bot `block` returns to `FINAL_REVIEWING`; a merge conflict returns to `REBASING`; a human refusal produces `JobResult(failed, human_rejected)`. *(Final_1 §4 step 9)*
- **US-1.4.71** The step writes `team_internal: AWAITING_CI→SUCCEEDED` with `{ci_status, bot_findings[], human_merge_sha}`. *(Final_1 §4 step 9)*
- **US-1.4.72** `AWAITING_CI` is the only sub-state allowed a long wait; it holds no worker slot (`blocked_on_ci` is counted separately), consistent with the `blocked` semantics of A-1. *(Final_1 §4 step 9)*
- **US-1.4.73** The `CIStatus` fields are `pr_number`, `head_sha`, `checks[{name,status,duration,url}]`, `bot_reviews[{bot,verdict,findings[]}]`, `all_green`, `hash`. *(Final_1 appendix A.11)*

## §5 Artifact contracts

| Artifact | Producing step | Binding | Downstream consumers |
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

- **US-1.5.1** There are eleven artifacts with exactly the producer step, binding hash and consumer set in the table above. *(Final_1 §5)*
- **US-1.5.2 (I14)** Whenever a downstream consumer reads an artifact, its binding hash must match the current upstream artifact; otherwise the engine returns `stale_input` and rolls back to the most recent valid state. *(Final_1 §5)*
- **US-1.5.3 (I14)** All eleven artifacts carry a `hash` field and are verified before consumption. *(Final_1 §11)*
- **US-1.5.4** The `Plan` fields are `plan_id`, `intent_id`, `target_files[{path,reason,expected_change}]`, `strategy ∈ {minimal,refactor,test_first}`, `risk_notes[]`, `context_blocks[{source,content_hash,tokens}]`, `version`, `hash`. *(Final_1 appendix A.2)*
- **US-1.5.5** The `Patch` fields are `patch_id`, `plan_id`, `base_ref`, `head_ref`, `diff`, `diff_hash`, `files_touched[]`, `lines_added`, `lines_removed`, `coder_round`, `version`; the patch is identified by its diff. *(Final_1 appendix A.4)*

## §6 State-machine transition table

| From | To | Trigger | Artifact | Gate |
|---|---|---|---|---|
| `RECEIVED` | `PLANNING` | task admission | — | `required_capabilities` match |
| `PLANNING` | `CODING.REBASING` | valid `Plan` | `Intent`, `Plan` | the four gates of §4 step 1 |
| `CODING.REBASING` | `CODING.EDITING` | rebase succeeded | `RebaseReport` | conflicts ⊆ target_files |
| `CODING.EDITING` | `REVIEWING.PRE_REVIEWING` | patch generated | `Patch` | legal diff, no secret |
| `REVIEWING.PRE_REVIEWING` | `TESTING` | pre-review passed | `PreReviewReport` | verdict ≠ block |
| `REVIEWING.PRE_REVIEWING` | `CODING.EDITING` | pre-review rejected | `PreReviewReport.violations` | `coder_round++` |
| `TESTING` | `CODING.EDITING` | tests failed | `TestReport.failures` | `coder_round++` |
| `TESTING` | `CODING.DOCUMENTING` | tests passed | `TestReport` | passed = true |
| `CODING.DOCUMENTING` | `REVIEWING.FINAL_REVIEWING` | docs done | `DocsPatch` | public API covered |
| `REVIEWING.FINAL_REVIEWING` | `INTEGRATING.COMMITTING` | lint passed | `LintReport` | no critical |
| `REVIEWING.FINAL_REVIEWING` | `CODING.EDITING` | lint failed | `LintReport` | retry after auto-fix |
| `INTEGRATING.COMMITTING` | `INTEGRATING.PR_OPENING` | commit succeeded | `CommitRef` | hashes bound consistently |
| `INTEGRATING.PR_OPENING` | `INTEGRATING.AWAITING_CI` | PR created | `PR` | template complete |
| `INTEGRATING.PR_OPENING` | `blocked_on_approval` | risk = irreversible | `PR` | 2.F approval |
| `INTEGRATING.AWAITING_CI` | `SUCCEEDED` | CI green + human merge | `CIStatus` | all green |
| `INTEGRATING.AWAITING_CI` | `CODING.EDITING` | CI red | `CIStatus.failures` | `coder_round++` |
| `INTEGRATING.AWAITING_CI` | `REVIEWING.FINAL_REVIEWING` | bot block | `CIStatus.bot_reviews` | — |
| `INTEGRATING.AWAITING_CI` | `CODING.REBASING` | merge conflict | `CIStatus` | — |
| any | `HANDOFF` | rounds/budget exceeded or internal block | — | `max_handoffs` |
| any | `FAILED` | unrecoverable | — | write DLQ |

- **US-1.6.1** The transition table above is the complete legal edge set; a transition not in this table is illegal. *(Final_1 §6)*
- **US-1.6.2** `coder_round` is capped at 3; exceeding it produces `HANDOFF(team_review)` or `FAILED`. *(Final_1 §6)*
- **US-1.6.3** `rebase_retry` is capped at 1. *(Final_1 §6)*
- **US-1.6.4** `ci_retry` is capped at 1. *(Final_1 §6)*

## §7 Decision-log stages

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

- **US-1.7.1** The twelve `team_internal` reason codes and their input fields are exactly those in the table above. *(Final_1 §7)*
- **US-1.7.2** Every `team_internal` record carries `job_id` and `correlation_id`; 2.G folds it to "stage + result" by default and reveals artifact hashes on expansion. *(Final_1 §7)*

### §7.3 Event catalogue (appendix B)

| Event | Emitted when | Consumer |
|---|---|---|
| `team.rebase.requested` | `REBASING` starts | `coder` |
| `ci.trigger` | `TESTING` / `AWAITING_CI` | L4 CI trigger |
| `mutation.proposed` | `PR_OPENING` creates the PR | 2.B change ledger |
| `approval.requested` | `PR_OPENING` with risk = irreversible | 2.F approval gate |
| `handoff.requested` | `coder_round` exceeded / conflict overflow | A-4.5 handoff protocol |
| `team.health.changed` | circuit-breaker state change | A-4.8 |
| `team_internal.*` | every sub-state transition | 2.G decision log (aggregated) |

- **US-1.7.3** These seven events are emitted at the moments and consumed by the parties stated; `team_internal.*` is aggregated by 2.G. *(Final_1 appendix B)*

## §8 Failure and rollback semantics

| Failure type | Roll back to | Retry cap | Terminal state |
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

- **US-1.8.1** Each failure type rolls back only to the state in the table and observes the stated retry cap and terminal state. *(Final_1 §8)*
- **US-1.8.2** The same `job_id` failing twice consecutively enters the team DLQ and the global DLQ, is marked `poison`, and the team restarts. *(Final_1 §8)*

## §9 Configuration skeleton

| Key | Value |
|---|---|
| `agents.planner` | `model: local-7b`, `budget_pct: 0.15`, `max_tokens: 4000` |
| `agents.coder` | `model: local-7b`, `budget_pct: 0.40`, `max_tokens: 8000` |
| `agents.tester` | `model: none`, `budget_pct: 0.20` |
| `agents.reviewer` | `model: paid-mini`, `budget_pct: 0.20`, `independent: true` |
| `agents.integrator` | `model: local-7b`, `budget_pct: 0.05` |
| `limits.max_coder_rounds` | 3 |
| `limits.max_rebase_retries` | 1 |
| `limits.max_ci_retries` | 1 |
| `limits.max_conflict_files` | 5 |
| `limits.max_planner_retries` | 1 |
| `limits.ci_timeout` | 15m |
| `limits.diff_size_cap` | 400 |
| `limits.coverage_drop_threshold` | 0.02 |
| `internal_gates.scope_creep` | reject |
| `internal_gates.secret_leak` | block |
| `internal_gates.protected_path` | block |
| `internal_gates.dual_model_review` | true |
| `internal_gates.docs_required_on_public_api` | true |
| `internal_gates.human_always_merges` | true |
| `budget.reserve_pct` | 0.10 |
| `budget.realloc_by` | integrator |
| `ship_it.rebase_lock` | `ship:rebase` |
| `ship_it.test_tier.prod` | full |
| `ship_it.test_tier.wip` | fast |
| `ship_it.commit.conventional` | true |
| `ship_it.commit.sign` | true |
| `ship_it.pr.template_fields` | `[description, test_plan, linked_issue]` |
| `ship_it.pr.auto_merge` | false |

- **US-1.9.1** The five agent budgets are `planner 0.15`, `coder 0.40`, `tester 0.20`, `reviewer 0.20`, `integrator 0.05` of the job cap. *(Final_1 §9)*
- **US-1.9.2** The limits, internal gates, budget policy and `ship_it` settings are the values in the table above; no default may drift from them. *(Final_1 §9)*
- **US-1.9.3** `reviewer.independent` and `dual_model_review` are true, and `human_always_merges` is true. *(Final_1 §9)*
- **US-1.9.4** The budget carries `reserve_pct: 0.10` and reallocation is executed by `integrator`. *(Final_1 §9)*
- **US-1.9.5** `auto_merge` is false and the PR template requires `description`, `test_plan` and `linked_issue`. *(Final_1 §9)*

## §10 Acceptance criteria (Part I)

Rendered as clauses so the corpus is complete; graded in `acceptance-matrix.md` as `AC-P1-01`…`AC-P1-18`.

| AC | Check | Pass condition |
|---|---|---|
| AC-P1-01 | artifact binding | after `Patch` is modified, `TestReport` is refused (`stale_input`) |
| AC-P1-02 | information isolation | `coder` cannot see the issue text, only `Plan` |
| AC-P1-03 | idempotency | a retry in the same `coder` round produces no new diff |
| AC-P1-04 | budget isolation | `coder` exceeding its allocation cannot take `planner` budget |
| AC-P1-05 | rollback cap | the 4th `coder` round triggers `HANDOFF` or `FAILED` |
| AC-P1-06 | dual-model review | `reviewer.model_id ≠ coder.model_id` |
| AC-P1-07 | CI through the bus | a `tester` CI call produces a `ci.trigger` trace and `action_key` |
| AC-P1-08 | rebase lock | two jobs cannot rebase the same branch simultaneously |
| AC-P1-09 | docs enforced | a public API change without docs produces `block` |
| AC-P1-10 | lint ordering | lint runs after docs and `patch_hash` is stable |
| AC-P1-11 | commit binding | `CommitRef.patch_hash ≠ Patch.diff_hash` is refused |
| AC-P1-12 | no auto-merge | after PR creation the state is `AWAITING_CI`, not `SUCCEEDED` |
| AC-P1-13 | approval binding | a change to `PR.body_hash` invalidates the approval |
| AC-P1-14 | CI wait holds no slot | during `AWAITING_CI` the worker can take other work |
| AC-P1-15 | poison isolation | two consecutive failures enter the DLQ without affecting others |
| AC-P1-16 | replay safety | `audit` replay does not re-run agents, it only rebuilds internal state |
| AC-P1-17 | complete decision chain | `correlation_id` shows 9 sub-states from firewall to merge |
| AC-P1-18 | autopilot observable | an autopilot job uses the same bus and emits `team_internal` decisions |

- **US-1.10.1** Part I has these eighteen acceptance criteria with these pass conditions and no others. *(Final_1 §10)*

## §11 Integration with the overall architecture

| Mechanism | How it appears in the ship-it mapping |
|---|---|
| P3 boundary | internal agents use synchronous RPC; externally only the bus is used (`ci.trigger`, `handoff.requested`, `mutation.proposed`) |
| 2.A replay | `audit` replay rebuilds the 9 sub-states without re-running agents; `re-execute` yields a new `lease_id` |
| 2.B change ledger | `CommitRef` and `PR` enter the ledger; `push` is compensatable (`git revert`), `merge` is irreversible |
| 2.C scoring | `job.team_budget_cap` derives from `risk_score.cost_ratio`; `priority_score` picks the team pigeonhole |
| 2.D resource locks | `ship:rebase` is exclusive; `repo:…:branch:main` protects main; `repo:…:pr:{n}` protects the PR |
| 2.E cost | aggregated by `(template_id, agent_role)`; `reviewer` on `paid-mini` is the cost hotspot |
| 2.F approval | the `PR` triggers approval; `context_hash = PR.body_hash + CommitRef.patch_hash`; human always merges |
| 2.G decision | 9 sub-states + 12 `reason_code`s chained by `correlation_id` |
| A-4.3 contract | implements only `canHandle/capacity/health/execute/cancel`; the internal 9 sub-states are encapsulated |
| A-4.4 lease | the lease is renewed on each sub-state transition; `AWAITING_CI` uses a long lease (TTL 30m) plus heartbeat |
| A-4.5 handoff | `HANDOFF(team_review)` fires when `coder_round` or rebase conflicts exceed their cap |
| I14 binding | all 11 artifacts carry `hash`; verified before downstream consumption |

- **US-1.11.1** Each mechanism in the table is binding in the form stated; in particular P3 keeps internal RPC inside the team and the bus outside it, and A-4.3 exposes exactly five methods. *(Final_1 §11)*
- **US-1.11.2** `AWAITING_CI` renews a 30-minute lease with a heartbeat. *(Final_1 §11)*
- **US-1.11.3** If `correlation_id` is preserved, the chain from firewall to merge shows the nine sub-states. *(Final_1 §11)*

## §12 Implementation path

- **US-1.12.1** Phase 1 (read-only observation, 2 weeks): add `docs/report.md`; wrap the existing nine ship-it steps as `team_internal` decision records without changing behaviour; register the `team_code`, `team_review` and `team_autopilot` teams with their `worker_class`; verify that for a given PR the system can answer which sub-states it passed, who decided each, and why it is stuck. *(Final_1 §12; `team_code` is a stale name — C9)*
- **US-1.12.2** Phase 2 (routing takeover, 2-4 weeks): new jobs take capability routing while old jobs keep the old path, with A/B comparison; enable the `ship:rebase` and `repo:…:pr:{n}` locks; enable `context_hash` approval binding for `high`/`critical` first. *(Final_1 §12)*
- **US-1.12.3** Phase 3 (internal contracts explicit, 4-6 weeks): map Review/Test/Lint onto `PreReviewReport`/`TestReport`/`LintReport` with hashed artifacts; enable dual-model review (`coder=local-7b`, `reviewer=paid-mini`); move autopilot into `team_autopilot` on the background tier over the same bus. *(Final_1 §12)*
- **US-1.12.4** Phase 4 (overflow and scaling, ongoing): enable spillback, circuit breaking and fair share; tune `route_score` weights and pigeonhole caps from the decision log; calibrate the 2.E cost estimate by `(template_id, agent_role)`. *(Final_1 §12)*

---

# Part II — end-to-end sequence and `team_review`

Source: `Final_2.md` (Part II, §13-§24, appendices D-E).

## §13 End-to-end sequence

### §13.1 Overview

```
Webhook (L2) → A-2 Firewall → global queue (A-1) → A-4.2 routing (capability match)
  → team_patch (9 sub-states) → team_review (independent review) → human merge
```

- **US-2.13.1** The end-to-end path is webhook → firewall → global queue → routing → `team_patch` → `team_review` → 2.F approval gate → human merge. *(Final_2 §13.1)*

### §13.2 Inbound and admission

- **US-2.13.2** A webhook (L2) becomes a `TypedEvent` on the L3 bus and enters the A-2 firewall. *(Final_2 §13.2)*
- **US-2.13.3** The firewall computes `dedup_key = (source, object_ref, event_type, payload_hash, window_id)`; a HIT produces `firewall.reject(duplicate)` and a MISS persists the key and enqueues to the A-1 global queue. *(Final_2 §13.2)*
- **US-2.13.4** The global queue has tiers `critical | standard | background`. *(Final_2 §13.2)*
- **US-2.13.5** `priority_score = 0.45×sla + 0.35×dep + 0.20×wait`. *(Final_2 §13.2)*
- **US-2.13.6** Routing candidates are `teams.filter(capabilities ⊇ required ∧ placement ∧ healthy ∧ depth < cap)`. *(Final_2 §13.2)*
- **US-2.13.7** `route_score = 0.40×least_loaded + 0.25×slo_slack + 0.20×cost + 0.10×affinity + 0.05×fair_share`, and the decision is `route_team.routed {candidates, scores, chosen}`. *(Final_2 §13.2)*
- **US-2.13.8** The admission decisions carry the following observable fields: duplicate rejection `firewall.duplicate {dedup_key, original_job_id}`; rate rejection `firewall.rate_cap_exceeded {source_id, bucket_level}`; queue full `firewall.queue_full {queue_depth, cap}`; capability gap `route_team.no_capable_team {candidates: []}`; routing success `route_team.routed {chosen, route_score, fair_share}`. *(Final_2 §13.2)*

### §13.3 `team_patch` nine sub-states

- **US-2.13.9** The nine sub-states run in the order RECEIVED → PLANNING → CODING.REBASING → CODING.EDITING → REVIEWING.PRE_REVIEWING → TESTING → CODING.DOCUMENTING → REVIEWING.FINAL_REVIEWING → INTEGRATING.COMMITTING → INTEGRATING.PR_OPENING → INTEGRATING.AWAITING_CI → SUCCEEDED, with the rollback edges of §6. *(Final_2 §13.3; the count is disputed — C1)*
- **US-2.13.10** Each transition emits its `team_internal` decision (`planning_done`, `rebasing_done`, `pre_review_done`, `testing_done`, `docs_done`, `lint_done`, `commit_done`, `pr_opened`, `ci_done`). *(Final_2 §13.3)*
- **US-2.13.11** `request_changes` and `real_failure` return to `CODING.EDITING` with `coder_round++`; `ci_red` does the same; `bot_block` returns to `REVIEWING.FINAL_REVIEWING`; `merge_conflict` returns to `CODING.REBASING`; only `all_green + human merge` reaches `SUCCEEDED`. *(Final_2 §13.3)*

### §13.4 Handoff to `team_review`

- **US-2.13.12** A handoff to `team_review` is triggered by any of: `coder_round > 3` (`handoff.coder_rounds_exceeded`), rebase conflict > 5 (`handoff.conflict_overflow`), `PreReview.block` (`handoff.pre_review_block`), `risk_level = high/critical` (`handoff.risk_escalation`), a PR touching a protected path (`handoff.protected_path`), or an `Intent` carrying the `security` label (`handoff.security_review_required`). *(Final_2 §13.4; `PreReview.block` also has a direct-fail reading — C4)*
- **US-2.13.13** The handoff message is `handoff.requested {job_id, from_team: team_patch, to_team: team_review, context_bundle{intent_hash, plan_hash, patch_hash, pre_review_report, test_report, docs_patch, lint_report, commit_ref, pr, ci_status, budget_consumed, coder_round}, reason: enum}`. *(Final_2 §13.4)*
- **US-2.13.14** The A-4.5 handoff protocol checks `max_handoffs` (default 3), verifies `context_hash` against `diff_hash`, adds `budget_consumed`, and writes `handoff.accepted` before the job enters the `team_review:standard | team_review:critical` pigeonhole. *(Final_2 §13.4)*

## §14 CI feedback loop

- **US-2.14.1** CI is bidirectional: `team_patch` triggers CI and the result is fed back into the state machine; `team_review` also reads CI results. *(Final_2 §14)*
- **US-2.14.2** `TESTING` calls `ci.trigger` on the L3 bus → L4 CI trigger → external CI → `ci.finished`; the tester parses it into a `TestReport`; `passed` moves to `CODING.DOCUMENTING`, `real_failure` to `CODING.EDITING` with `coder_round++`, `timeout` retries once then `FAILED`. *(Final_2 §14.1)*
- **US-2.14.3** `AWAITING_CI` polls with `ci.status.poll` under a 30-minute lease plus heartbeat; `all_green` waits for a human merge, `ci_red` returns to `CODING.EDITING`, `bot_block` to `FINAL_REVIEWING`, `merge_conflict` to `CODING.REBASING`. *(Final_2 §14.1)*
- **US-2.14.4** The `ci.finished` event is `{event_id, ci_run_id, job_id, patch_hash, status ∈ {success,failure,cancelled,timeout}, checks[{name,status,duration}], failures[{test,error,stack_hash}], coverage_delta, flaky[test_name]}`. *(Final_2 §14.2)*
- **US-2.14.5** `ci.finished` may be delivered more than once; `tester` de-duplicates on the action key `(ci_run_id, patch_hash)`. *(Final_2 §14.2)*
- **US-2.14.6** Feedback caps: `TESTING → CODING.EDITING → TESTING` and `AWAITING_CI → CODING.EDITING` are capped by `max_coder_rounds = 3` → `HANDOFF(team_review)`; `AWAITING_CI → FINAL_REVIEWING` by `max_bot_rounds = 2` → `FAILED`; `AWAITING_CI → REBASING` by `max_rebase_retries = 1` → `FAILED`. *(Final_2 §14.3)*
- **US-2.14.7** CI failure is a repairable problem inside the same team, not a handoff; only round exhaustion or risk escalation triggers a handoff. *(Final_2 §14.3)*

## §15 `team_review` positioning and boundary

- **US-2.15.1** `team_review` is an independent, multi-perspective code-review team; it is not an extended `team_patch` review, not an approval gate, and not a merge executor. *(Final_2 §15.1)*
- **US-2.15.2** Its core value is independence — different models, different context, different perspectives — to reduce same-source bias. *(Final_2 §15.1)*
- **US-2.15.3** Its input is the `context_bundle` of `handoff.requested`; its output is a `ReviewVerdict` (`approve | request_changes | block | escalate`); pass returns to `team_patch` or goes to the approval gate, rejection feeds back to `team_patch`, blocking escalates to a human. *(Final_2 §15.1)*
- **US-2.15.4** The responsibility split is: `team_patch` generates, revises, tests and commits; `team_review` independently reviews, assesses risk and validates policy. *(Final_2 §15.2)*
- **US-2.15.5** `team_review` may not modify code; it is read-only and may only give suggestions. *(Final_2 §15.2)*
- **US-2.15.6 (I15)** `team_review` must not modify artifacts; it may produce only a `ReviewVerdict` and, optionally, a advisory `SuggestedPatch` that is not a formal `Patch`. *(Final_2 §15.2)*
- **US-2.15.7** Decision authority differs: `team_review` decides technically as an agent, the approval gate decides as a human (or a bot for low risk); `team_review` outputs a verdict, the gate outputs `approval.granted/denied`. *(Final_2 §15.3)*
- **US-2.15.8** `team_review` precedes the approval gate: only an `approve` enters the gate; a `block` terminates and never reaches the gate. *(Final_2 §15.3; the ordering is disputed — C4)*

## §16 `team_review` roles

| Agent | Responsibility | Model | Budget share | Independence |
|---|---|---|---|---|
| `intake` | validate handoff, rebuild context, check artifact hashes | none (rules) | 0% | — |
| `correctness_reviewer` | logic, boundaries, error handling, test coverage | `paid-mini` | 30% | ≠ coder |
| `security_reviewer` | SAST, secrets, supply chain, permissions, injection | `paid-pro` or a dedicated security model | 30% | ≠ coder, ≠ correctness |
| `architecture_reviewer` | design, coupling, patterns, maintainability | `paid-mini` | 20% | ≠ coder |
| `policy_reviewer` | label policy, ADR trigger, protected path, approval rules | none (rules + small model) | 10% | — |
| `arbiter` | aggregate the four verdicts into the final conclusion | `local-7b` | 10% | ≠ all reviewers |

- **US-2.16.1** The six agents, their responsibilities, models, budget shares and independence requirements are those in the table. *(Final_2 §16)*
- **US-2.16.2** `team_review.budget_pct` is 20% of the job budget by default. *(Final_2 §16)*
- **US-2.16.3** The four reviews (`correctness`, `security`, `architecture`, `policy`) run in parallel; `arbiter` aggregates only after all four finish. *(Final_2 §16)*
- **US-2.16.4 (I16)** Each reviewer sees only the artifacts it needs: correctness sees `Intent`, `Plan`, `Patch`, `TestReport` but not `LintReport` or `PR`; security sees `Intent`, `Patch`, `LintReport.sast` and dependency changes but not `TestReport` details; architecture sees `Intent`, `Plan`, `Patch`, `DocsPatch` but not `TestReport` or `LintReport`; policy sees `Intent`, `PR.checklist`, `Plan.target_files` and repo config but not `Patch` contents. *(Final_2 §16)*
- **US-2.16.5** Isolation exists so that no reviewer's conclusion is contaminated by another's before aggregation. *(Final_2 §16)*

## §17 `team_review` state machine

```
INTAKE → REVIEWING (four in parallel) → ARBITRATING → APPROVED | REQUEST_CHANGES | BLOCKED | ESCALATED
```

| From | To | Trigger | Artifact |
|---|---|---|---|
| `INTAKE` | `REVIEWING` | validation passed | `HandoffContext` |
| `INTAKE` | `HANDOFF_REJECTED` | hash mismatch / budget exceeded / missing context | `RejectReport` |
| `REVIEWING` | `ARBITRATING` | all four finished | `CorrectnessReport`, `SecurityReport`, `ArchitectureReport`, `PolicyReport` |
| `ARBITRATING` | `APPROVED` | no `block` and ≥3 `approve` | `ReviewVerdict(approve)` |
| `ARBITRATING` | `REQUEST_CHANGES` | any `request_changes`, none `block` | `ReviewVerdict(request_changes)` |
| `ARBITRATING` | `BLOCKED` | any `block` | `ReviewVerdict(block)` |
| `ARBITRATING` | `ESCALATED` | conclusion conflict (2 approve / 2 block) | `ReviewVerdict(escalate)` |

- **US-2.17.1** The `team_review` states and legal transitions are those in the table; validation failure goes to `HANDOFF_REJECTED` with a `RejectReport`. *(Final_2 §17, §17.1)*
- **US-2.17.2** The arbiter rule order is: any `block` → `BLOCKED`; all `approve` → `APPROVED`; ≥3 `approve` with no high-severity `request_changes` → `APPROVED`; exactly 2 approve and 2 block → `ESCALATED`; otherwise `REQUEST_CHANGES`. *(Final_2 §17.2)*
- **US-2.17.3** A `request_changes` carries `severity ∈ {low, medium, high}`; a `high` `request_changes` is treated as `block`. *(Final_2 §17.2)*
- **US-2.17.4** `approve_threshold` (default 3/4) and `block_on_any` (default true) are tenant-configurable. *(Final_2 §17.2)*

## §18 Artifact contracts

- **US-2.18.1** `CorrectnessReport` fields: `report_id`, `patch_hash`, `reviewer_model`, `logic_issues[{file,line,issue,severity}]`, `edge_cases_missed[]`, `test_coverage_gaps[]`, `verdict`, `severity`, `hash`. *(Final_2 §18.1, appendix D.2)*
- **US-2.18.2** `SecurityReport` fields: `report_id`, `patch_hash`, `reviewer_model`, `sast_findings[{type,severity,file,line}]`, `secret_leaks[{type,file,line}]`, `supply_chain[{dependency,issue,severity}]`, `permission_changes[{file,before,after}]`, `verdict`, `severity`, `hash`. *(Final_2 §18.1, appendix D.3)*
- **US-2.18.3** `ArchitectureReport` fields: `report_id`, `patch_hash`, `reviewer_model`, `design_issues[{pattern,issue,suggestion}]`, `coupling_concerns[]`, `adr_required`, `verdict`, `severity`, `hash`. *(Final_2 §18.1, appendix D.4)*
- **US-2.18.4** `PolicyReport` fields: `report_id`, `patch_hash`, `policy_version`, `label_check{passed,missing[]}`, `protected_path_check{passed,touched[]}`, `approval_required`, `adr_required`, `verdict`, `severity`, `hash`. *(Final_2 §18.1, appendix D.5)*
- **US-2.18.5** `ReviewVerdict` fields: `verdict_id`, `job_id`, `patch_hash`, `handoff_id`, `reports{correctness,security,architecture,policy}`, `aggregate ∈ {approve,request_changes,block,escalate}`, `blocking_reasons[{reviewer,rule,severity}]`, `suggested_patch`, `requires_human`, `model_pair{coder,correctness,security,architecture,arbiter}`, `hash`. *(Final_2 §18.2, appendix D.6)*
- **US-2.18.6** `SuggestedPatch` fields are `base_patch_hash`, `diff`, `rationale`, `author`, and it is explicitly not a formal `Patch`. *(Final_2 §18.2)*
- **US-2.18.7 (I17)** A `SuggestedPatch` may only be an attachment to `REQUEST_CHANGES`; `team_patch` may not adopt it as a `Patch` — the coder must regenerate, keeping generation responsibility with the coder. *(Final_2 §18.2)*
- **US-2.18.8** `HandoffContext` fields: `handoff_id`, `job_id`, `from_team`, `to_team`, `context_bundle{intent_hash,plan_hash,patch_hash,pre_review_report_hash,test_report_hash,docs_patch_hash,lint_report_hash,commit_ref_hash,pr_hash,ci_status_hash,budget_consumed,coder_round}`, `reason`, `context_hash`. *(Final_2 appendix D.1)*
- **US-2.18.9** `RejectReport` fields: `report_id`, `handoff_id`, `reason ∈ {hash_mismatch,budget_exceeded,missing_context}`, `detail`, `hash`. *(Final_2 appendix D.7)*

## §19 Budget and independence

- **US-2.19.1** `ReviewBudget.total_usd = job.team_budget_cap × 0.20` by default. *(Final_2 §19.1)*
- **US-2.19.2** The allocation is `intake 0.0`, `correctness 0.30`, `security 0.30`, `architecture 0.20`, `policy 0.10`, `arbiter 0.10`, tracked with `reserve_pct: 0.05`. *(Final_2 §19.1; allocation + reserve exceed 1.00 — C3)*
- **US-2.19.3** A reviewer exceeding its allocation is downgraded or returns `request_changes(insufficient_review)` — except `security_reviewer`, which is never downgraded and is `ESCALATED` to a human when over budget. *(Final_2 §19.1)*
- **US-2.19.4** Only `arbiter` may request cross-reviewer reallocation, and it writes a `budget_realloc` decision. *(Final_2 §19.1)*
- **US-2.19.5** Independence is maintained by model independence (`security=paid-pro`, `correctness=paid-mini`, `arbiter=local-7b`, all ≠ coder), context independence (the §16 whitelists), execution independence (four parallel runs, no shared intermediate conclusions), history independence (`security` never reads `team_patch` internal decision logs), weekly `model_pair_rotation`, and 5% blind human sampling of `APPROVED`. *(Final_2 §19.2)*
- **US-2.19.6 (I18)** `ReviewVerdict.model_pair` must record all five model IDs; if any two are identical the execution is refused. *(Final_2 §19.2; the canonical config assigns `local-7b` to both coder and arbiter — C7)*

## §20 Feedback protocol

- **US-2.20.1** On `REQUEST_CHANGES`, `team_review` sends `handoff.requested` back to `team_patch` with `{verdict_id, patch_hash, blocking_reasons, suggested_patch}` and reason `review_request_changes`; `team_patch` re-enters `CODING.EDITING` with `coder_round++` and the blocking reasons as feedback. *(Final_2 §20.1)*
- **US-2.20.2** `max_review_rounds = 2`: review → revise → review → revise → the third review escalates directly. *(Final_2 §20.2)*
- **US-2.20.3** Feedback carries at most 5 `blocking_reasons` and at most 200 characters of `suggested_patch.rationale`, never the full report. *(Final_2 §20.2)*
- **US-2.20.4** Feedback is bound to `patch_hash`; after the coder revises, the old feedback is stale. *(Final_2 §20.2)*
- **US-2.20.5** `team_patch` may not ignore `block`-level feedback: it must produce a new `Patch` and re-enter `PRE_REVIEWING`. *(Final_2 §20.2)*
- **US-2.20.6** A third `request_changes` escalates to a human. *(Final_2 §20.2)*

## §21 Approval gate and merge

- **US-2.21.1** Only after `team_review.APPROVED` does the job enter the 2.F gate: `low` → auto-grant (recording `policy_version`); `medium` → one approver (repo-owner / tech-lead); `high` → 1-2 approvers (tech-lead + security); `critical` → 2 approvers + break-glass post-review. *(Final_2 §21.1)*
- **US-2.21.2** `approval.granted` carries `context_hash = sha256(ReviewVerdict.hash + CommitRef.patch_hash + PR.body_hash)`. *(Final_2 §21.2)*
- **US-2.21.3** If any of those hashes changes after approval, the approval is invalid and must be re-requested. *(Final_2 §21.2)*
- **US-2.21.4** The human merge responsibility is: final merge decision (agents never auto-merge, `human_always_merges: true`); full-chain visibility (firewall → route → team_patch → team_review → approval); refusal (`JobResult(failed, human_rejected)` with a decision); requesting changes (a `handoff.requested` back to `team_patch`); and break-glass for P0 with post-review. *(Final_2 §21.3)*

## §22 Failure and escalation

| Failure | Rollback / escalation | Retry |
|---|---|---|
| `INTAKE` hash mismatch | `HANDOFF_REJECTED` → `team_patch` regenerates | 0 |
| `INTAKE` budget exceeded | `HANDOFF_REJECTED` → human | 0 |
| reviewer timeout (default 10m) | retry once → `request_changes(insufficient_review)` | 1 |
| reviewer budget exhausted | downgrade model → if still exhausted `request_changes(insufficient_review)` | 1 |
| `security_reviewer` budget exhausted | no downgrade, `ESCALATED` to human | 0 |
| conclusion conflict (2/2) | `ESCALATED` to human | 0 |
| `arbiter` crash | lease expiry → job returns to the `team_review` pigeonhole | per A-4.4 |
| two consecutive `ESCALATED` | DLQ, marked `poison` | 0 |

- **US-2.22.1** The failure behaviours above are binding, including the 10-minute reviewer timeout and the no-downgrade rule for security. *(Final_2 §22.1)*
- **US-2.22.2** The escalation path is agent review → `ESCALATED` → human reviewer → agree (approval gate) / refuse (`FAILED`) / request changes (handoff back). *(Final_2 §22.2)*
- **US-2.22.3** `ESCALATED` requires a human response within 4h; timeout escalates to on-call, and 24h without response auto-fails with `human_timeout`. *(Final_2 §22.2)*
- **US-2.22.4** Poison rules: the same `job_id` twice `ESCALATED` → team DLQ + global DLQ, marked `poison`; the same `patch_hash` three times `block` → DLQ, `coder` model marked suspect and a model review triggered; `team_review` three consecutive `INTAKE` failures → team circuit breaker `open` and excluded from routing. *(Final_2 §22.3)*

## §23 Configuration skeleton

| Key | Value |
|---|---|
| `agents.intake` | `model: none`, `budget_pct: 0.00` |
| `agents.correctness_reviewer` | `model: paid-mini`, `budget_pct: 0.30` |
| `agents.security_reviewer` | `model: paid-pro`, `budget_pct: 0.30`, `no_downgrade: true` |
| `agents.architecture_reviewer` | `model: paid-mini`, `budget_pct: 0.20` |
| `agents.policy_reviewer` | `model: none`, `budget_pct: 0.10` |
| `agents.arbiter` | `model: local-7b`, `budget_pct: 0.10` |
| `limits.reviewer_timeout` | 10m |
| `limits.max_review_rounds` | 2 |
| `limits.max_handoffs` | 3 |
| `limits.escalate_timeout` | 4h |
| `limits.human_timeout` | 24h |
| `limits.max_blocking_reasons` | 5 |
| `limits.max_feedback_chars` | 200 |
| `arbitration.approve_threshold` | 3 (≥3 of 4 approve) |
| `arbitration.block_on_any` | true |
| `arbitration.high_severity_as_block` | true |
| `arbitration.conflict_resolution` | escalate |
| `independence.require_model_diversity` | true |
| `independence.model_pair_rotation` | weekly |
| `independence.blind_human_sample` | 0.05 |
| `budget.total_pct_of_job` | 0.20 |
| `budget.reserve_pct` | 0.05 |
| `budget.security_no_downgrade` | true |
| `escalation.on_conflict` | human |
| `escalation.on_security_budget` | human |
| `escalation.on_review_rounds` | human |
| `escalation.on_timeout` | oncall |

- **US-2.23.1** The `team_review` configuration is exactly the table above; `policy_reviewer` runs with `model: none` while §30.3 permits an LLM for P1/P5 (C10). *(Final_2 §23)*

## §24 Acceptance criteria (Part II)

| AC | Check | Pass condition |
|---|---|---|
| AC-P2-01 | sequence complete | given a `correlation_id`, the 9 sub-states + `team_review` + approval are visible from webhook to merge |
| AC-P2-02 | CI loop closed | `ci.finished` feeds back into `TESTING` / `AWAITING_CI` and the state machine transitions correctly |
| AC-P2-03 | CI idempotent | a duplicate `ci.finished` produces no duplicate `TestReport` |
| AC-P2-04 | hash binding | after `Patch` is modified, `team_review` `INTAKE` refuses (`stale_input`) |
| AC-P2-05 | information isolation | `correctness_reviewer` cannot see `LintReport` |
| AC-P2-06 | model diversity | no two models in `ReviewVerdict.model_pair` are the same |
| AC-P2-07 | parallel review | four reviewers run in parallel; total ≤ slowest + arbiter |
| AC-P2-08 | arbitration rule | 2 approve / 2 block → `ESCALATED` |
| AC-P2-09 | feedback cap | a third review still `request_changes` → `ESCALATED` |
| AC-P2-10 | no security downgrade | `security_reviewer` over budget → `ESCALATED`, never downgraded |
| AC-P2-11 | approval binding | a change to `ReviewVerdict.hash` invalidates the approval |
| AC-P2-12 | human merge | after `APPROVED` the state is "waiting for human merge", not `SUCCEEDED` |
| AC-P2-13 | escalation SLA | 4h without response after `ESCALATED` → on-call |
| AC-P2-14 | poison job | two consecutive `ESCALATED` → DLQ |
| AC-P2-15 | replay safety | `audit` replay does not re-run reviewers, it rebuilds the `ReviewVerdict` |
| AC-P2-16 | complete decision chain | 2.G shows the four `team_review` reports plus the arbiter conclusion |
| AC-P2-17 | budget isolation | `correctness` over budget cannot take `security` budget |
| AC-P2-18 | feedback summary | the feedback received by `team_patch` is ≤5 reasons and ≤200 characters |

- **US-2.24.1** Part II has these eighteen acceptance criteria with these pass conditions and no others. *(Final_2 §24)*

---

# Part III — reviewer prompt contracts and 2.G presentation

Source: `Final_3.md` (Part III, §25-§35, appendices F-G).

## §25 Prompt-contract design principles

| # | Principle | Meaning |
|---|---|---|
| R1 | Input whitelist | each reviewer's prompt receives only its visible artifacts (§16); invisible artifacts are replaced by the literal placeholder `[REDACTED]`, preventing prompt leakage |
| R2 | Structured output | output must be JSON matching the appendix D schema; a parse failure yields `request_changes(parse_error)` with no retry |
| R3 | Explainable scoring | every verdict carries a `scoring` object listing dimension scores and deductions; "black-box approve" is forbidden |
| R4 | Versioned | every prompt carries `prompt_version`; `ReviewVerdict` records it for calibration and rollback |
| R5 | Fixed temperature | reviewer temperature is fixed at `0.1` (security reviewer `0.0`); sampling drift is forbidden |
| R6 | No cross-reviewer visibility | a prompt never contains another reviewer's conclusion; `arbiter` is the only aggregation point |
| R7 | Embedded examples | each prompt carries 2-3 few-shot examples covering approve / request_changes / block |
| R8 | Determinism first | rule-decidable checks (protected path, label, secret patterns) run as rules before the LLM judges semantics |

- **US-3.25.1** R1-R8 are binding on every reviewer prompt; a prompt that violates one is non-conforming. *(Final_3 §25)*
- **US-3.25.2** The reason R3 exists is that a bare `approve` cannot show whether the agent understood the patch; `scoring` makes the deduction visible at a glance. *(Final_3 §25)*

## §26 Common prompt skeleton

```
[SYSTEM]     role, "review ONE patch", "do NOT modify code", JSON only,
             temperature 0.1, "if uncertain choose request_changes", prompt version
[CONTEXT]    intent, plan (or [REDACTED]), patch, {visible_artifacts}
[ROLE_SECTION]
[TASK_SECTION]
[SCORING_RUBRIC]
[OUTPUT_SCHEMA]
[FEW_SHOT_EXAMPLES]   approve / request_changes / block
[CONSTRAINTS] no artifacts outside [CONTEXT]; no speculation beyond Intent;
              every finding cites file + line; blocking_reasons ≤ 5 (top 5 by severity);
              JSON only
```

- **US-3.26.1** All reviewers share the skeleton above; only `role_section`, `task_section` and `scoring_rubric` differ. *(Final_3 §26)*
- **US-3.26.2** Injection limits: `patch.diff` is injected per file; a file over 500 lines injects only the changed hunks ±20 lines of context; total tokens are capped at `reviewer.max_tokens = 16000`. *(Final_3 §26)*
- **US-3.26.3** Every finding cites file and line; `blocking_reasons` is capped at 5, keeping the top 5 by severity. *(Final_3 §26)*

## §27 `correctness_reviewer`

- **US-3.27.1** Visible artifacts: `Intent`, `Plan`, `Patch`, `TestReport`; not visible: `LintReport`, `PR`, `DocsPatch`. *(Final_3 §27.1)*
- **US-3.27.2** Its duty is to decide whether the patch is logically correct, covers the acceptance criteria, handles boundaries and is adequately tested. *(Final_3 §27.2)*
- **US-3.27.3** Its checklist is C1 each `acceptance_criteria` entry covered by code or tests; C2 null/boundary/exception paths handled; C3 no swallowed errors (empty `catch`, ignored returns); C4 concurrency/reentrancy/idempotency not broken; C5 `coverage_delta` consistent with the change; C6 `TestReport.failures` genuinely unrelated (flaky) and not hidden regressions; C7 `Intent.out_of_scope` untouched; C8 no "test passes but assertion is wrong" patterns. *(Final_3 §27.3)*
- **US-3.27.4** `correctness_score = 1.0 − 0.30×(uncovered_criteria/total_criteria) − 0.20×(unhandled_boundary_paths/identified_boundary_paths) − 0.20×(swallowed_errors/identified_error_sites) − 0.15×(coverage_delta<0 ? 1 : 0) − 0.15×(touched_out_of_scope ? 1 : 0)`. *(Final_3 §27.4)*
- **US-3.27.5** Correctness thresholds: ≥0.85 → `approve` (low); 0.60-0.85 → `request_changes` (medium); <0.60 → `request_changes` (high); any security-relevant logic error → `block` (high). *(Final_3 §27.4)*
- **US-3.27.6** Security-relevant logic errors are: authentication/authorization branches, encryption calls, input validation, resource release. *(Final_3 §27.4)*

## §28 `security_reviewer`

- **US-3.28.1** Visible artifacts: `Intent`, `Patch`, `LintReport.sast`, dependency changes (`Cargo.toml` / `package.json` diff); not visible: `TestReport` details, `PR`, `DocsPatch`. *(Final_3 §28.1)*
- **US-3.28.2** Its duty is to identify vulnerabilities, secret leaks, supply-chain risk, permission expansion and injection surface. *(Final_3 §28.2)*
- **US-3.28.3** Its checklist is S1 hardcoded secrets (regex + entropy > 4.5); S2 command injection; S3 SQL/NoSQL injection; S4 path traversal; S5 unsafe deserialization (`pickle`, `eval`, `unsafe`); S6 privilege escalation (`chmod 777`, `sudo`, root container); S7 supply chain (unpinned dependency, known CVE); S8 SSRF; S9 sensitive data in logs; S10 crypto misuse (ECB, fixed IV, weak RNG); S11 SAST `critical` fixed or waived. *(Final_3 §28.3)*
- **US-3.28.4** `security_score = 1.0 − 0.50×(critical>0 ? 1 : 0) − 0.25×(high/max(high_identified,1)) − 0.10×(medium/max(medium_identified,1)) − 0.10×(supply_chain_risk/3) − 0.05×(sast_critical_unfixed ? 1 : 0)`. *(Final_3 §28.4)*
- **US-3.28.5** Security thresholds: 1.0 with no findings → `approve`; 0.80-1.0 with medium → `request_changes` (medium); 0.50-0.80 → `request_changes` (high); <0.50 or any critical → `block` (high). *(Final_3 §28.4)*
- **US-3.28.6** The security reviewer runs at `temperature = 0.0`, is `no_downgrade: true` (budget exhaustion escalates rather than downgrades), cross-checks critical auth/crypto paths with `paid-pro` plus a dedicated security model (disagreement → `ESCALATED`), applies rules first for S1/S6/S11 (a rule hit is an immediate `block` with the LLM confirming), and its `block` findings cannot be overridden by the arbiter — only a human break-glass. *(Final_3 §28.4)*

## §29 `architecture_reviewer`

- **US-3.29.1** Visible artifacts: `Intent`, `Plan`, `Patch`, `DocsPatch`; not visible: `TestReport`, `LintReport`. *(Final_3 §29.1)*
- **US-3.29.2** Its duty is to judge design soundness, coupling, pattern consistency, maintainability and ADR triggering. *(Final_3 §29.2)*
- **US-3.29.3** Its checklist is A1 no new circular dependency; A2 layering preserved (no UI→DB direct call); A3 no reinvention of existing utilities; A4 public API changes reflected in `DocsPatch`; A5 ADR triggered when required (execution model, security model, replay idempotency, storage); A6 naming/structure consistent with existing code; A7 no unmarked temporary hack; A8 config/constants externalized with no magic values. *(Final_3 §29.3)*
- **US-3.29.4** `architecture_score = 1.0 − 0.30×(new_cycle ? 1 : 0) − 0.20×(layering_broken ? 1 : 0) − 0.15×(public_api_undocumented ? 1 : 0) − 0.15×(adr_required_not_triggered ? 1 : 0) − 0.10×(reinvented_wheel ? 1 : 0) − 0.10×(magic_values/max(identified,1))`. *(Final_3 §29.4)*
- **US-3.29.5** Architecture thresholds: ≥0.90 → `approve`; 0.70-0.90 → `request_changes` (medium); <0.70 → `request_changes` (high); ADR required but not triggered and affecting the execution model → `block` (high). *(Final_3 §29.4)*

## §30 `policy_reviewer`

- **US-3.30.1** Visible artifacts: `Intent`, `Plan.target_files`, `PR.checklist`, repository configuration (`.ship/`, `CODEOWNERS`, `ADR/`); `Patch` contents are not visible. *(Final_3 §30.1)*
- **US-3.30.2** Policy does not read the diff because it judges whether a change triggers a governance rule, based on paths, labels, checklist and target files; reading the diff would let policy drift into correctness. *(Final_3 §30.1)*
- **US-3.30.3** Its checks are P1 required labels present (`bug`/`feature`/`security`); P2 protected path untouched (`.github/`, `CODEOWNERS`, `ship/`); P3 ADR triggered by `ADR_TRIGGER_PATHS`; P4 approval required by the `risk_level` mapping (rules + 2.F); P5 `PR.checklist` complete; P6 commit message follows Conventional Commits; P7 release gating (`release/*` branches, version files); P8 a `needs-human` label without approval. *(Final_3 §30.3)*
- **US-3.30.4** The LLM participates only in the semantic judgement of P1 (label appropriateness) and P5 (checklist quality); every other check is a rule. *(Final_3 §30.3)*
- **US-3.30.5** `policy_score = 1.0 − 0.40×(protected_path_touched ? 1 : 0) − 0.30×(adr_required_not_triggered ? 1 : 0) − 0.15×(label_missing ? 1 : 0) − 0.10×(checklist_incomplete ? 1 : 0) − 0.05×(commit_message_nonconforming ? 1 : 0)`. *(Final_3 §30.4)*
- **US-3.30.6** Policy thresholds: 1.0 → `approve`; 0.70-1.0 → `request_changes` (medium); <0.70 → `block` (high). *(Final_3 §30.4)*

## §31 `arbiter`

- **US-3.31.1** The arbiter sees summaries of the four reports — each verdict, severity, total `scoring`, and the top 3 blocking reasons — never the raw diff or another reviewer's full report. *(Final_3 §31.1)*
- **US-3.31.2** The arbiter aggregates; it does not re-review. Its value is conflict adjudication and priority ordering. *(Final_3 §31.2)*
- **US-3.31.3** The aggregation order is: any `block` → `BLOCKED`; all `approve` → `APPROVED`; ≥3 `approve` with no high `request_changes` → `APPROVED`; exactly 2 approve and 2 block → `ESCALATED`; otherwise the LLM layer decides. *(Final_3 §31.3)*
- **US-3.31.4** The LLM layer is invoked only for (a) 3 `request_changes` + 1 `approve` with inconsistent severity, or (b) 2 `request_changes` + 2 `approve` without block. *(Final_3 §31.3)*
- **US-3.31.5** LLM arbiter constraints: summary-only input; output one of `request_changes | escalate | approve` (approve only when no block and ≥3 approve); must cite a specific reviewer's `blocking_reasons` when choosing `request_changes`; may not introduce a finding none of the four raised. *(Final_3 §31.3)*

## §32 Calibration and blind review

- **US-3.32.1** The calibration loop is: agent `ReviewVerdict` → 5% human blind sample → difference recorded → monthly calibration report → prompt adjustment, scoring-weight adjustment, `model_pair` rotation. *(Final_3 §32.1)*
- **US-3.32.2** Calibration metrics and targets: agreement ≥85%; false-negative rate ≤5%; false-positive rate ≤15%; scoring bias ≤0.10; four-way independence ≤60% (higher means isolation failed). *(Final_3 §32.2)*
- **US-3.32.3** False negatives have the highest priority: if the false-negative rate exceeds 5%, that reviewer's approve threshold is raised (e.g. 0.85 → 0.90). *(Final_3 §32.2)*
- **US-3.32.4** The blind-review flow is: sample 5% of `APPROVED` verdicts stratified by reviewer → the human reviews independently without seeing the agent verdict → record human verdict + scoring → compare and write to `calibration_ledger` → aggregate monthly and trigger adjustments. *(Final_3 §32.3)*
- **US-3.32.5** The blind sample is at least 20 samples per reviewer per month; below that the sampling rate is increased. *(Final_3 §32.3)*
- **US-3.32.6** The calibration config is `blind_sample_rate: 0.05`, `min_samples_per_month: 20`, metric targets as in §32.2, actions `false_negative_exceeded → raise_approve_threshold`, `false_positive_exceeded → lower_approve_threshold`, `bias_exceeded → recalibrate_weights`, `independence_low → rotate_model_pair`, and `model_pair_rotation: weekly`. *(Final_3 §32.4)*

## §33 2.G decision view: `team_review`

- **US-3.33.1** The presentation goals are V1 see the conclusion at a glance; V2 conflicts locatable; V3 deductions explainable; V4 artifacts traceable to `patch_hash`, `prompt_version` and `model_id`; V5 the main chain is not drowned (default one line); V6 human action reachable within one click when `ESCALATED`. *(Final_3 §33.1)*
- **US-3.33.2** Folding has four levels: L0 one main-chain line (`APPROVED (4/4 approve, 12s)`); L1 four-way summary (verdict, score per reviewer); L2 one-run detail (checks passed, `scoring` components, findings, model, prompt version); L3 the raw artifact JSON. *(Final_3 §33.2)*
- **US-3.33.3** `APPROVED` defaults to L0; `REQUEST_CHANGES`, `BLOCKED` and `ESCALATED` default to L1. *(Final_3 §33.2)*
- **US-3.33.4** The main-chain line shows `ctx_hash ✓`, `4 路并行完成`, `(4/4, 13s)` and the expand marker; these four fields are the required information density. *(Final_3 §33.3)*
- **US-3.33.5** `REQUEST_CHANGES` expands to L1 and highlights the `request_changes` rows, with `blocking_reasons` inlined without another click. *(Final_3 §33.4)*
- **US-3.33.6** `BLOCKED` highlights the security row in red and marks the rule hit; a human may click `break-glass` but must give a reason. *(Final_3 §33.5)*
- **US-3.33.7** `ESCALATED` is the only state that defaults to L1 with action buttons visible (`同意 block`, `break-glass`, `要求修改`); the conflict reason comes from `arbiter_reasoning`, not a re-review. *(Final_3 §33.6)*
- **US-3.33.8** The approval gate is displayed separately from `team_review`, but its `context_hash` links to `ReviewVerdict.hash`, and "查看 ReviewVerdict" jumps to the L1/L2 view. *(Final_3 §33.7)*

## §34 Conflict visualisation and human adjudication

- **US-3.34.1** When the four conclusions disagree, a 4×4 conflict matrix is shown, where `✓` means agreement, `✗` means conflict and `—` is the diagonal. *(Final_3 §34.1)*
- **US-3.34.2** The human adjudication options are: agree block (`JobResult(failed, human_block)`); break-glass (record `mode: break_glass`, require a reason, review after 24h); request changes (handoff back with a conflict summary); override approve (only for `ESCALATED`, record `mode: human_override`, audit-highlighted, never auto-merged); and re-review (new handoff to `team_review`, `review_round++`). *(Final_3 §34.2)*
- **US-3.34.3** `override approve` is available only in `ESCALATED` (`BLOCKED` may only break-glass), requires a reason of at least 50 characters, never auto-merges, writes `decision: human_override`, and is audit-highlighted for 30 days. *(Final_3 §34.2)*
- **US-3.34.4** The adjudication record is `decision: team_review_resolution` with inputs `{verdict_id, conflict_matrix, chosen_action ∈ {block,break_glass,request_changes,override_approve,re_review}, human_id, reason, review_round}`. *(Final_3 §34.3)*

## §35 Acceptance criteria (Part III)

| AC | Check | Pass condition |
|---|---|---|
| AC-P3-01 | input whitelist | no reviewer prompt contains an invisible artifact; `[REDACTED]` is visible |
| AC-P3-02 | structured output | any reviewer output parses as the appendix D schema; a parse failure yields `request_changes(parse_error)` |
| AC-P3-03 | explainable scoring | any expanded verdict shows every `scoring.components` dimension |
| AC-P3-04 | prompt versioning | `ReviewVerdict` records four `prompt_version`s plus the arbiter's |
| AC-P3-05 | fixed temperature | reviewer `temperature ≤ 0.1`, security `= 0.0` |
| AC-P3-06 | rules first | protected path / label / secret patterns are decided before the LLM |
| AC-P3-07 | no security downgrade | `security_reviewer` over budget → `ESCALATED`, never downgraded |
| AC-P3-08 | four-way parallel | total ≤ max(four) + arbiter; never serial |
| AC-P3-09 | arbitration rule | 2 approve / 2 block → `ESCALATED`; ≥3 approve with no high → `APPROVED` |
| AC-P3-10 | arbiter does not overreach | the arbiter prompt has no full diff and adds no findings |
| AC-P3-11 | folding levels | `APPROVED` defaults to L0; `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` default to L1 |
| AC-P3-12 | conflict matrix | on `ESCALATED` the matrix is visible and the conflicting pair is highlighted |
| AC-P3-13 | action reachable | on `ESCALATED` the human action buttons are one click away |
| AC-P3-14 | override constraint | `override_approve` is only available in `ESCALATED`, reason ≥50 characters |
| AC-P3-15 | context_hash link | the approval gate's `context_hash` links to the `ReviewVerdict` |
| AC-P3-16 | calibration loop | blind samples are written to `calibration_ledger` and the monthly report is generated |
| AC-P3-17 | false-negative alert | a false-negative rate >5% raises that reviewer's approve threshold automatically |
| AC-P3-18 | complete decision chain | 2.G shows the full chain from `handoff.requested` to `human_override` |

- **US-3.35.1** Part III has these eighteen acceptance criteria with these pass conditions and no others. *(Final_3 §35)*

---

# Part IV — calibration ledger and 2.G `team_patch` folding

Source: `Final_4.md` (Part IV, §36-§47, appendices H-J).

## §36 Calibration-ledger design principles

| # | Principle | Meaning |
|---|---|---|
| C1 | Samples immutable | once written to the ledger, the blind sample and the agent verdict cannot be changed; a correction is a new record |
| C2 | Bidirectional traceability | a ledger record traces to `verdict_id`, `reviewer`, `prompt_version`, `model_id`, `human_id` |
| C3 | Stratified sampling | strata by `(reviewer_role, verdict, severity)` so every cell has samples and "all approve" cannot happen |
| C4 | Metrics recomputable | every metric carries `formula_version` and `window`, so any historical value can be recomputed |
| C5 | Actions evidenced | every threshold change cites specific ledger records; "adjusting by feel" is forbidden |
| C6 | Rollback safe | a threshold change can be rolled back; rollback never deletes ledger rows, it appends `action_reverted` |
| C7 | False negatives first | a false negative weighs 3× a false positive and is highlighted separately in aggregation |

- **US-4.36.1** C1-C7 are binding on the ledger, its metrics and its actions. *(Final_4 §36)*
- **US-4.36.2** Stratification guarantees at least `min_per_stratum = 5` samples per `(reviewer, verdict, severity)` combination; plain random sampling would leave a `block` stratum with about two samples a month. *(Final_4 §36)*

## §37 Ledger schema

- **US-4.37.1** The ledger has three record types: `sample` (written at sampling time, records that a verdict was drawn), `blind_review` (written when the human finishes, records the independent verdict and scoring), and `comparison` (written when both exist, records agreement and the differing dimension). *(Final_4 §37.1)*
- **US-4.37.2** The three records are separate because a blind review may be delayed: `sample` lands first, `blind_review` later, `comparison` last, all joined by `sample_id`. *(Final_4 §37.1)*
- **US-4.37.3** A `sample` record has `sample_id`, `tenant_id`, `verdict_id`, `job_id`, `reviewer_role ∈ {correctness,security,architecture,policy}`, `agent_verdict ∈ {approve,request_changes,block,escalate}`, `agent_severity ∈ {low,medium,high}`, `agent_score`, `prompt_version`, `model_id`, `sampled_at`, `stratum = "{reviewer_role}:{agent_verdict}:{agent_severity}"`, `sample_reason ∈ {random,stratum_fill,incident_triggered}`. *(Final_4 §37.2, appendix H.1)*
- **US-4.37.4** A `blind_review` record has `blind_review_id`, `sample_id`, `human_id`, `human_role ∈ {tech-lead,security,maintainer}`, `human_verdict ∈ {approve,request_changes,block}`, `human_severity`, `human_score`, `human_findings[{file,line,issue,severity}]` (≤10), `human_reasoning` (≥20 characters), `reviewed_at`, `review_duration_min`. *(Final_4 §37.3, appendix H.2)*
- **US-4.37.5** `human_reasoning` is the semantic input to calibration: the metric says "disagreement", the reasoning says whether the agent missed something or the human was over-cautious. *(Final_4 §37.3)*
- **US-4.37.6** A `comparison` record has `comparison_id`, `sample_id`, `agreement ∈ {full,partial,none}`, `verdict_match`, `severity_match`, `score_delta = agent_score − human_score`, `delta_direction ∈ {agent_higher,agent_lower,equal}`, `finding_overlap{overlap,agent_only,human_only}`, `classification`, `compared_at`. *(Final_4 §37.4, appendix H.3)*
- **US-4.37.7** `classification` is one of `true_positive` (both request_changes/block, finding overlap ≥50%), `false_positive` (agent requests changes/blocks, human approves), `false_negative` (agent approves, human requests changes/blocks), `true_negative` (both approve), `severity_mismatch` (same verdict, different severity), `score_drift` (same verdict, |score_delta| > 0.15). *(Final_4 §37.4)*
- **US-4.37.8** The finding detail of a `false_negative` must be retained; it is the most direct input to prompt improvement. *(Final_4 §37.4)*

## §38 Blind-sample lifecycle

- **US-4.38.1** A sample moves `SAMPLED → ASSIGNED → REVIEWED → COMPARED → AGGREGATED`; an `ASSIGNED` sample that times out after 7 days becomes `EXPIRED` and is re-sampled. *(Final_4 §38.1)*
- **US-4.38.2** The sampling algorithm, per reviewer role and per `(verdict, severity)` stratum, computes `n_target = max(min_per_stratum, ceil(rate × stratum_size))`, subtracts existing samples for today, and draws the difference at random with `reason: stratum_fill`. *(Final_4 §38.2)*
- **US-4.38.3** Sampling parameters: `rate = 0.05`, `min_per_stratum = 5`, `window = daily`, `max_per_day = 20`, `incident_triggered = 100%`. *(Final_4 §38.2)*
- **US-4.38.4** An incident-triggered sample is mandatory: if a `job_id` triggers an incident within 7 days of merge, its `ReviewVerdict` enters the sample set at 100% and does not consume the random quota. *(Final_4 §38.2)*
- **US-4.38.5** Assignment matches `human_role`: a `security` reviewer sample goes to a `security` human, the rest to `tech-lead`; each person takes at most `max_per_day / human_count` samples per day; a sample unsubmitted after 7 days expires and is re-drawn (`expired_count` recorded); the same `verdict_id` expiring twice escalates to `maintainer`. *(Final_4 §38.3)*

## §39 Consistency metrics

| Metric | Formula | Window | Target |
|---|---|---|---|
| agreement | `(true_positive + true_negative) / total_comparison` | monthly rolling | ≥ 0.85 |
| false-negative rate | `false_negative / (false_negative + true_positive)` | monthly rolling | ≤ 0.05 |
| false-positive rate | `false_positive / (false_positive + true_negative)` | monthly rolling | ≤ 0.15 |
| scoring bias | `mean abs(score_delta)` | monthly rolling | ≤ 0.10 |
| severity agreement | `severity_match / total_comparison` | monthly rolling | ≥ 0.80 |
| four-way independence | proportion of runs where all four verdicts are identical | monthly rolling | ≤ 0.60 |
| finding overlap | `mean(overlap / (overlap + agent_only + human_only))` | monthly rolling | ≥ 0.50 |

- **US-4.39.1** The seven metrics, formulas, windows and targets are those in the table. *(Final_4 §39.1)*
- **US-4.39.2** Every metric carries `formula_version: "v1.0"`; when a formula changes the old metrics are kept and new ones use the new version. *(Final_4 §39.1)*
- **US-4.39.3** Every metric is also computed per `reviewer_role`, `agent_verdict`, `prompt_version`, `model_id` and `stratum`; security false negatives matter more than correctness, and small strata alert separately. *(Final_4 §39.2)*
- **US-4.39.4** Alert rules: `false_negative_rate > 0.05` (any reviewer) → `raise_approve_threshold`; `> 0.10` → `escalate_to_maintainer` and pause that reviewer's auto-approve; `false_positive_rate > 0.15` → `lower_approve_threshold`; `score_bias > 0.10` → `recalibrate_weights`; `independence > 0.60` → `rotate_model_pair`; any stratum with fewer than 5 samples → widen sampling by 1.5×. *(Final_4 §39.2)*

## §40 Monthly report

- **US-4.40.1** The report is generated on the 1st of each month at 02:00 UTC (cron-sweep, P2 tier): pull all comparisons for the previous month → compute metrics × strata → compare to targets and build the alert list → compare to the previous month for trends → produce recommended actions (not executed) → write a `calibration_report` → push to L6 (console + digest). *(Final_4 §40.1)*
- **US-4.40.2** The report has `report_id`, `tenant_id`, `period`, `generated_at`, `formula_version`, `summary{total_samples,total_comparisons,expired_samples,overall_agreement,overall_false_negative,overall_false_positive,overall_score_bias,overall_independence}`, `by_reviewer`, `by_prompt_version`, `by_model`, `trends`, `alerts[]`, `recommended_actions[]`, `requires_human_review`. *(Final_4 §40.2, appendix H.4)*
- **US-4.40.3** Alert levels: `info` (within target, improving) recorded only; `warn` (near threshold, e.g. false negative 0.04) highlighted; `critical` (threshold exceeded) pushed to L6 with recommended actions; `blocker` (false negative > 0.10 or two consecutive months over threshold) pauses auto-approve and escalates to maintainer. *(Final_4 §40.3)*
- **US-4.40.4** Trend classification: `improving` (≥5% better than last month), `stable` (<5% change), `degrading` (≥5% worse), `volatile` (month-to-month swing >20%); `volatile` is annotated `low_confidence` and recommends wider sampling. *(Final_4 §40.4)*

## §41 Automatic adjustment actions

| Action | Trigger | Scope | Reversible |
|---|---|---|---|
| `raise_approve_threshold` | false negative over threshold | that reviewer's approve threshold +0.05 (ceiling 0.95) | yes |
| `lower_approve_threshold` | false positive over threshold | threshold −0.05 (floor 0.75) | yes |
| `recalibrate_weights` | scoring bias over threshold | that reviewer's scoring weights, in the bias direction | yes |
| `rotate_model_pair` | independence too low | rotate that reviewer's model | yes |
| `freeze_prompt_version` | new version worse than old | roll back to the previous prompt version | yes |
| `expand_sampling` | a stratum is short of samples | sampling rate ×1.5 for 2 weeks | yes |
| `pause_auto_approve` | false negative > 0.10 | that reviewer's `approve` is forced to `request_changes` | yes |
| `escalate_to_maintainer` | blocker | push to human decision | yes |

- **US-4.41.1** The eight actions, their triggers, scopes and reversibility are those in the table. *(Final_4 §41.1)*
- **US-4.41.2** Execution rules: the report produces `recommended_actions` without executing; an action marked `auto_executable: true` (`expand_sampling`, `rotate_model_pair`) executes automatically and writes `action_log`; a threshold action (`raise`/`lower`/`pause`) needs maintainer confirmation within 7 days, otherwise it auto-executes with an alert; every execution writes `decision: calibration_action`; if the metric has not improved within 30 days the action auto-rolls back and escalates. *(Final_4 §41.2)*
- **US-4.41.3** Threshold actions are not immediate because a wrong threshold floods the system with false positives or negatives; the 7-day window plus timeout keeps a human in the loop without letting the action stall. *(Final_4 §41.2)*
- **US-4.41.4** The action log has `action_id`, `report_id`, `action_type`, `target{reviewer_role,prompt_version,model_id}`, `before`, `after`, `triggered_by{metric,value,threshold,ledger_sample_ids[]}`, `executed_by`, `executed_at`, `auto_executable`, `revert_window: 30d`, `status ∈ {applied,reverted,expired}`, `outcome{metric_before,metric_after,delta}`. *(Final_4 §41.3, appendix H.5)*
- **US-4.41.5** `triggered_by.ledger_sample_ids` is mandatory: every action must trace to concrete samples. *(Final_4 §41.3)*
- **US-4.41.6** Rollback rules: no improvement within 30 days (`delta < 5%`) → automatic rollback; deterioration within 30 days → immediate rollback plus alert; the same action rolled back twice consecutively → escalate to maintainer and pause automatic adjustment. *(Final_4 §41.4)*

## §42 Ledger storage and retention

- **US-4.42.1** The ledger is append-only, in the same database or partition policy as the decision log, retained hot for 90 days (queryable) and cold for at least 3 years (compliance + long-term calibration). *(Final_4 §42)*
- **US-4.42.2** It is indexed on `sample_id`, `verdict_id`, `reviewer_role`, `stratum`, `prompt_version`, `model_id`, `compared_at`; `human_findings` containing code fragments pass the L1 masking rule; the estimated volume is 5% × 1000 verdicts/month ≈ 50 samples/month, ≈1800 rows over 3 years; backup follows the decision-log policy. *(Final_4 §42)*

## §43 2.G `team_patch` folding

- **US-4.43.1** The presentation goals are T1 the nine sub-states do not drown the main chain (default one line with start → end, rounds, duration); T2 loops visible (multiple `coder_round` rollbacks at a glance, not nine flat rows); T3 failure point highlighted (the sub-state that triggered the handoff); T4 artifacts traceable (each sub-state links to its artifact hash); T5 aligned with `team_review` (same Level 0-3 naming and interaction); T6 CI waiting not misleading (`AWAITING_CI` wait annotated separately, not inside duration). *(Final_4 §43.1)*
- **US-4.43.2** Folding has four levels: L0 `team_patch SUCCEEDED (9 sub-states, 3 rounds, 18m)`; L1 one row per sub-state with status, rounds and duration; L2 one sub-state's detail (each round's `patch_hash`, failure reason, model, prompt, budget used); L3 the raw artifact JSON. *(Final_4 §43.2)*
- **US-4.43.3** `SUCCEEDED` defaults to L0; `FAILED` and `HANDOFF` default to L1. *(Final_4 §43.2)*

## §44 Level 0-3 detail

- **US-4.44.1** The L0 line shows the sub-state count, the maximum `coder_round`, and total duration excluding `AWAITING_CI`; CI wait is annotated separately because it may be hours and would destroy the meaning of team time. *(Final_4 §44.1)*
- **US-4.44.2** The status symbols are `✓` passed with no rollback; `↻` had a rollback (`coder_round > 1`); `✗` failed, triggering a rollback or termination; `⚠` passed with a warning (e.g. flaky test); `…` in progress; `⏸` blocked (`blocked_on_approval` / `blocked_on_dependency`). *(Final_4 §44.2)*
- **US-4.44.3** `↻ 3 轮` is highlighted in orange; `11m (等待中 8m)` means 11 minutes total of which 8 were CI wait. *(Final_4 §44.2)*
- **US-4.44.4** Each round at L2 shows `patch_hash`, the failure outcome, the failing point (file:line + issue), model + prompt version, and `budget_used`. *(Final_4 §44.3)*
- **US-4.44.5** The budget sub-level (L2.5) shows per-agent `used / allocated` and marks an overrun with `⚠ 超额` plus the reallocation source, corresponding to the `budget_realloc` decision. *(Final_4 §44.3)*
- **US-4.44.6** L3 exposes the full artifact JSON for each round (the `Patch` record with `patch_id`, `plan_id`, `base_ref`, `head_ref`, `diff`, `diff_hash`, `files_touched`, `lines_added`, `lines_removed`, `coder_round`, `version`). *(Final_4 §44.4)*

## §45 Loops and rollbacks in the view

- **US-4.45.1** Loops are presented as folded rounds at L1, a timeline at L2, and an optional Sankey diagram at L2; the recommended combination is folded rounds at L1 and a timeline at L2. *(Final_4 §45.1)*
- **US-4.45.2** The timeline renders one event per line, with `→` entering the downstream state, `✗` a rollback and `✓` a pass. *(Final_4 §45.2)*
- **US-4.45.3** Rollback reasons are aggregated by cause with counts and file:line detail. *(Final_4 §45.3)*
- **US-4.45.4** An over-limit round shows `↻ 4 轮 ✗ 超上限` in red, the last line states the handoff trigger, and the row links to the `handoff.requested` event. *(Final_4 §45.4)*

## §46 `team_patch` ↔ `team_review` alignment

- **US-4.46.1** Both views share one interaction model: default collapsed for `SUCCEEDED`/`APPROVED` at L0; default expanded for `FAILED`/`HANDOFF` and `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` at L1; the same `▸`/`▾` markers; the same status symbols (`✓ ↻ ✗ ⚠ … ⏸` for `team_patch`, `✓ ✗ ⚠ ⏸` for `team_review`); the same "view JSON" entry; each sub-state links to its `team_internal` decision and each reviewer to its report. *(Final_4 §46.1)*
- **US-4.46.2** The two folds are independent: expanding `team_patch` does not change `team_review`'s fold state and vice versa. *(Final_4 §46.2)*
- **US-4.46.3** The handoff node shows `reason` (mandatory), and a three-field `context_bundle` summary (`patch_hash`, test report failures, `budget_consumed`); the full bundle is at L2. *(Final_4 §46.3)*

## §47 Acceptance criteria (Part IV)

### §47.1 Calibration ledger

| AC | Check | Pass condition |
|---|---|---|
| AC-P4-01 | stratified sampling | every `(reviewer, verdict, severity)` stratum has ≥ `min_per_stratum` samples |
| AC-P4-02 | samples immutable | modifying a `sample` record is refused; corrections append a new record |
| AC-P4-03 | bidirectional traceability | from `comparison_id` one can reach `verdict_id` → `prompt_version` → `model_id` |
| AC-P4-04 | metrics recomputable | given `formula_version` and `window`, historical metrics recompute |
| AC-P4-05 | false-negative highlight | the monthly report highlights `false_negative` separately with 3× weight |
| AC-P4-06 | actions evidenced | every action carries `triggered_by.ledger_sample_ids` |
| AC-P4-07 | timeout fallback | a threshold change unconfirmed for 7 days auto-executes with an alert |
| AC-P4-08 | rollback safe | no improvement in 30 days auto-rolls back; two consecutive rollbacks pause auto-adjustment |
| AC-P4-09 | incident mandatory | incident-related verdicts enter the sample at 100% without consuming random quota |
| AC-P4-10 | expiry re-draw | `EXPIRED` samples are re-drawn and `expired_count` is recorded |

### §47.2 2.G `team_patch` folding

| AC | Check | Pass condition |
|---|---|---|
| AC-P4-11 | default fold | `SUCCEEDED` defaults to L0; `FAILED`/`HANDOFF` default to L1 |
| AC-P4-12 | loops visible | `↻ 3 轮` is visible at L1 and expands to each round |
| AC-P4-13 | failure point highlighted | each round's rollback reason is inlined at L2 |
| AC-P4-14 | CI wait separated | `AWAITING_CI` wait is annotated separately and excluded from team duration |
| AC-P4-15 | budget transparent | `budget_used` is visible at L2, with overrun highlighted and the reallocation source named |
| AC-P4-16 | over-round marker | `coder_round > max` renders `↻ N 轮 ✗ 超上限` in red |
| AC-P4-17 | aligned with `team_review` | fold markers, status symbols and interaction are consistent |
| AC-P4-18 | handoff reason | the `handoff` node shows `reason` plus the `context_bundle` summary |
| AC-P4-19 | artifacts traceable | each sub-state links to its artifact JSON |
| AC-P4-20 | complete decision chain | the chain from `firewall` to `merge` is visible and the two folds are independent |

- **US-4.47.1** Part IV has these twenty acceptance criteria with these pass conditions and no others. *(Final_4 §47)*

---

# Part V — calibration ↔ decision correlation and `budget_realloc`

Source: `Final_5.md` (Part V, §48-§58, appendices K-L).

## §48 Why correlation queries are needed

| # | Problem | Current state | Consequence |
|---|---|---|---|
| Q1 | was this `decision` sampled, and what did the blind review conclude? | decision log and `calibration_ledger` are two stores with no join key | cannot answer "how did a human later judge this agent decision" |
| Q2 | which decisions did a calibration action affect? | `action.triggered_by.ledger_sample_ids` has sample ids, but sample → decision has no link | cannot answer "which historical decisions would be re-judged after a threshold change" |
| Q3 | a human sees a `team_review` decision in 2.G and wants to know whether it was blind-reviewed and whether the conclusions agree | requires a manual cross-store query | the ops experience is broken and the calibration loop is not closed |

- **US-5.48.1** The three broken-link problems Q1-Q3 are the reason the correlation layer exists. *(Final_5 §48.1)*
- **US-5.48.2** Its goals are L1 bidirectional traceability (decision → ledger → action and back); L2 no duplicated storage (keys only, contents stay in their own store); L3 O(1) or O(log n) queries via indexes, never a full scan; L4 inline visibility in 2.G; L5 audit friendliness (the relation itself is append-only); L6 cross-tenant isolation (a query always carries `tenant_id`). *(Final_5 §48.2)*

## §49 Join keys and paths

```
decision_id ──┬── job_id ──┬── verdict_id ──┬── sample_id ──┬── blind_review_id
              │            │                │               └── comparison_id
              │            │                └── prompt_version / model_id
              │            └── mutation_id ── trace_log
              └── correlation_id ── full chain
```

| From | To | Join field | Cardinality |
|---|---|---|---|
| `decision` | `ReviewVerdict` | `decision.links.verdict_id` | 1:1 |
| `ReviewVerdict` | `sample` | `sample.verdict_id` | 1:0..1 (only if sampled) |
| `sample` | `blind_review` | `blind_review.sample_id` | 1:0..1 |
| `sample` | `comparison` | `comparison.sample_id` | 1:0..1 |
| `comparison` | `calibration_report` | `report.summary.comparison_ids[]` | N:M |
| `calibration_action` | `sample` | `action.triggered_by.ledger_sample_ids[]` | N:M |
| `decision` | `decision` | `correlation_id` | N:M (chain) |

- **US-5.49.1** The ID graph and join fields are those above. *(Final_5 §49.1, §49.2)*
- **US-5.49.2 (L7)** Every `sample` must resolve to an existing `verdict_id`, validated at write. *(Final_5 §49.3)*
- **US-5.49.3 (L8)** Every `comparison` must have a corresponding `sample` and `blind_review`, validated at write. *(Final_5 §49.3)*
- **US-5.49.4 (L9)** Every `calibration_action.triggered_by.ledger_sample_ids` entry must exist, validated before execution. *(Final_5 §49.3)*
- **US-5.49.5 (L10)** `decision.links.verdict_id` is immutable once written (append-only). *(Final_5 §49.3)*
- **US-5.49.6 (L11)** A cross-tenant query without `tenant_id` is refused at the query layer. *(Final_5 §49.3)*

## §50 Bidirectional query modes

- **US-5.50.1** Forward `decision_to_calibration(decision_id)`: read the decision; if `links.verdict_id` is null return `{sampled:false, reason:"no_verdict"}`; find the sample by `verdict_id` and return `{sampled:false, reason:"not_sampled"}` if absent; otherwise return the sample, blind review, comparison and triggered actions. *(Final_5 §50.1)*
- **US-5.50.2** Reverse `calibration_to_decisions(action_id)`: read the action, resolve `triggered_by.ledger_sample_ids` to samples, map their `verdict_id`s to decisions, and return `{action, affected_samples, affected_decisions}`. *(Final_5 §50.2)*
- **US-5.50.3** Chain `correlation_full_trace(correlation_id)`: return all decisions for the correlation plus their samples, blind reviews, comparisons and actions. *(Final_5 §50.3)*

## §51 Indexes and storage

| Index | Key | Purpose | Store |
|---|---|---|---|
| `idx_decision_verdict` | `(tenant_id, verdict_id) → decision_id` | decision → ledger forward | decision store |
| `idx_sample_verdict` | `(tenant_id, verdict_id) → sample_id` | verdict → sample | ledger store |
| `idx_sample_stratum` | `(tenant_id, stratum, sampled_at) → sample_id` | sampling statistics | ledger store |
| `idx_comparison_sample` | `(tenant_id, sample_id) → comparison_id` | sample → comparison | ledger store |
| `idx_action_samples` | `(tenant_id, sample_id) → action_id[]` | sample → action (reverse) | ledger store |
| `idx_decision_correlation` | `(tenant_id, correlation_id, ts) → decision_id` | chain query | decision store |
| `idx_verdict_prompt` | `(tenant_id, prompt_version, compared_at) → verdict_id` | version comparison | ledger store |

- **US-5.51.1** The seven indexes above are required; forward and reverse queries must use an index and never scan the ledger tables. *(Final_5 §51.1)*
- **US-5.51.2** No foreign keys are declared because the two stores may differ in kind (log store vs relational), append-only ordering would make FK constraints reject legal writes (decision before sample), FK checks add latency on the hot write path, and consistency is guaranteed by L7-L11 plus periodic reconciliation. *(Final_5 §51.2)*
- **US-5.51.3** Daily reconciliation at 03:00 UTC (cron-sweep, P2 tier) checks that every `sample.verdict_id` exists in the decision store, every `comparison.sample_id` exists in the ledger and every `action.triggered_by.ledger_sample_ids` entry exists; a mismatch writes a `reconciliation_alert` and is **not** auto-fixed; the report goes to L6. *(Final_5 §51.3)*
- **US-5.51.4** Inconsistency is not auto-fixed because it indicates a write-path bug, and a repair would hide the bug. *(Final_5 §51.3)*

## §52 Typical queries

- **US-5.52.1** Ops ("why was this decision re-judged?"): given a `decision_id`, show `sampled` (with reason), the blind review (human, verdict, severity), the comparison classification and any triggered actions; this answers why the agent approved, why the human disagreed, and whether the system has adjusted. *(Final_5 §52.1)*
- **US-5.52.2** Calibration ("which historical decisions did this action affect?"): given an `action_id`, show the affected false-negative samples, the affected decisions and their correlations. *(Final_5 §52.2)*
- **US-5.52.3** Audit ("were a reviewer's approvals blind-sampled?"): given a reviewer and period, report total approve decisions, sampled count at 5%, blind-reviewed count, expired count and the coverage percentage, with an alert if coverage is short. *(Final_5 §52.3)*
- **US-5.52.4** Debug ("why was this prompt version rolled back?"): given a `prompt_version`, report comparisons, agreement, false-negative rate, the triggered actions and the sample count behind the rollback. *(Final_5 §52.4)*

## §53 Calibration in the 2.G view

- **US-5.53.1** Decision nodes carry an inline calibration badge: `已盲审` (blue), `待盲审` (grey), `假阴性` (red), `假阳性` (orange), `一致` (green); no badge means not sampled. *(Final_5 §53.1)*
- **US-5.53.2** The badge is inline after `(4/4, 13s)` and is not shown when absent. *(Final_5 §53.1)*
- **US-5.53.3** Expanding shows a calibration section: sample (reason, time), blind review (human, verdict, severity, time), comparison (classification, `score_delta`), triggered action, and a link to the human findings. *(Final_5 §53.2)*
- **US-5.53.4** The calibration section is collapsed by default but auto-expands on `false_negative`. *(Final_5 §53.2)*
- **US-5.53.5** Clicking `假阴性` expands the calibration section; clicking the findings link shows `human_findings` + `human_reasoning`; clicking the action link jumps to the action detail. *(Final_5 §53.3)*
- **US-5.53.6** In the chain view, calibration-related nodes are drawn in a dashed box; these events are outside the current `correlation_id` but linked by the calibration chain, and the user may switch between "chain only" and "chain + calibration". *(Final_5 §53.4)*

## §54 When `budget_realloc` happens

| Condition | Triggered by | Note |
|---|---|---|
| `coder` over allocation and still revising | `integrator` | most common; integrator may request a transfer from another agent |
| `tester` CI timeout retry | `integrator` | the retry consumes extra budget |
| `reviewer` needs a second review | `arbiter` | inside `team_review` only |
| `planner` needs to split the plan | `integrator` | the plan is too large and needs re-planning |
| `security_reviewer` over budget | **not allowed** | direct `ESCALATED` (§28.4) |

- **US-5.54.1** The five conditions and their triggers are those in the table; `security_reviewer` budget is never reallocated. *(Final_5 §54.1)*
- **US-5.54.2** Transfer rules: a single transfer is at most 50% of the source's remaining budget; cumulative transfers are at most `job.team_budget_cap × 0.10` (the reserve pool); the order is `integrator → planner → reviewer → tester` (reverse importance); no transfer from `security_reviewer`; a transfer above `0.05 USD` or above 10% of total budget requires a written reason by `integrator`; every transfer writes `decision: budget_realloc`; on job failure the amount is returned to the source in the record only (no money moves). *(Final_5 §54.2; the reserve percentage conflicts with §55.2/§57.1 — C3)*
- **US-5.54.3** The flow is: compute the gap = `coder.allocated − coder.used`; check the reserve pool `reserve_pct × job.team_budget_cap − already transferred`; if the gap fits the reserve, draw from the reserve; otherwise check other agents in order, each only if its remaining > 50% of its allocation; write `decision: budget_realloc {from,to,amount,reason,remaining_pool_after}`; if nothing can be transferred, downgrade the coder model or return `JobResult(failed, budget_exceeded)`. *(Final_5 §54.3)*

## §55 `budget_realloc` decision schema

- **US-5.55.1** The record fields are `decision_id`, `ts`, `tenant_id`, `correlation_id`, `job_id`, `stage ∈ {team_patch,team_review}`, `decision: budget_realloc`, `reason_code ∈ {coder_overrun,ci_retry,review_round,plan_split,reserve_draw,realloc_failed}`, `inputs{from_agent,to_agent,amount_usd,from_remaining_before,from_remaining_after,to_remaining_before,to_remaining_after,reserve_pool_before,reserve_pool_after,job_budget_cap,job_budget_consumed}`, `actor{type ∈ {integrator,arbiter}, id, run_id}`, `policy_version`. *(Final_5 §55.1)*
- **US-5.55.2** The agents in `from_agent`/`to_agent` are drawn from `{planner, coder, tester, reviewer, integrator}`. *(Final_5 §55.1)*
- **US-5.55.3** The worked example in §55.2 uses `amount_usd 0.03`, `from_remaining_before 0.01` → `after -0.02`, `to_remaining_before 0.09` → `after 0.12`, `reserve_pool_before 0.05` and `after 0.05`, `job_budget_cap 0.25`, `job_budget_consumed 0.18`, `policy_version budget-policy-v2.1`; it is normative for field shape, not for the reserve arithmetic (C3). *(Final_5 §55.2)*
- **US-5.55.4** The decision correlates to the job by `job_id`, to the chain by `correlation_id`, to the cost ledger through `llm.routed` rows carrying `agent_role`, and to other decisions of the same `job_id`; it has no link to the change ledger or to the calibration ledger. *(Final_5 §55.3)*

## §56 `budget_realloc` in 2.G

- **US-5.56.1** At L0 a `budget_realloc` is a sub-event and occupies no main-chain row; it aggregates into `CODING.EDITING` or the budget view. *(Final_5 §56.1)*
- **US-5.56.2** At L1 the sub-state row carries an inline marker: `💰 挪用 $0.03` (orange) for a transfer, `💰 超额` (red) for an overrun not resolved by transfer, `💰 预留池动用` (blue) when the reserve was used, and no marker when nothing happened. *(Final_5 §56.2)*
- **US-5.56.3** At L2 the budget expands to per-agent `used / allocated`, marks `⚠ 超额 $X`, marks the source with `← 被挪用 $X`, and lists each budget event with reason, `from_remaining` delta, reserve pool, policy version and a link to the decision JSON. *(Final_5 §56.3)*
- **US-5.56.4** Two consecutive transfers (integrator overdrawn, then reserve topping up integrator) must both be shown; this is a real scenario and must not be collapsed into one row. *(Final_5 §56.3)*
- **US-5.56.5** The failure scenario shows total and per-agent overrun, each attempted transfer, the `realloc_failed` row with its reason (`no transferable balance`), the subsequent action (`coder` downgrade local-7b → local-3b) and a link to the downgrade decision; `realloc_failed` is a precondition for downgrade or failure, not an endpoint. *(Final_5 §56.5)*

## §57 Budget view levels

- **US-5.57.1** A standalone budget view (switchable from the 2.G header) shows total cap/used/remaining, per-agent `used / allocated` with percentage, the reserve pool with percentage, and the transfer history. *(Final_5 §57.1)*
- **US-5.57.2** A cross-job budget view aggregates by job and by `agent_role` for a tenant and day, showing over-budget jobs. *(Final_5 §57.2)*

## §58 Acceptance criteria (Part V)

### §58.1 Calibration ↔ decision correlation

| AC | Check | Pass condition |
|---|---|---|
| AC-P5-01 | forward query | given a `decision_id`, return `sampled`, `blind_review`, `comparison`, `triggered_actions` |
| AC-P5-02 | reverse query | given an `action_id`, return `affected_samples` and `affected_decisions` |
| AC-P5-03 | chain query | given a `correlation_id`, return all decisions plus calibration links |
| AC-P5-04 | index hit | forward/reverse queries use an index and do not scan the tables |
| AC-P5-05 | invariant check | L7-L11 are validated at write and violations are refused |
| AC-P5-06 | reconciliation alert | a daily mismatch writes a `reconciliation_alert` |
| AC-P5-07 | cross-tenant isolation | a query without `tenant_id` is refused |
| AC-P5-08 | 2.G badge | a sampled decision shows the `🔍` badge, `false_negative` in red |
| AC-P5-09 | auto expand | the calibration section auto-expands on `false_negative` |
| AC-P5-10 | dashed frame | calibration nodes are framed with a dashed box in the chain view |

### §58.2 `budget_realloc` presentation

| AC | Check | Pass condition |
|---|---|---|
| AC-P5-11 | L0 no row | `budget_realloc` does not occupy a main-chain row |
| AC-P5-12 | L1 marker | an inline `↻ N 轮 💰 挪用 $X` when a transfer happened |
| AC-P5-13 | L2 expansion | budget detail plus transfer history visible |
| AC-P5-14 | overrun highlight | `used > allocated` renders `⚠ 超额` in red |
| AC-P5-15 | source marked | the source agent shows `← 被挪用 $X` |
| AC-P5-16 | two transfers visible | the integrator-overdrawn + reserve-top-up scenario is shown completely |
| AC-P5-17 | failure visible | `realloc_failed` shows the reason and the subsequent downgrade |
| AC-P5-18 | standalone view | a budget view shows the cross-job picture |
| AC-P5-19 | decision JSON | every transfer expands to the full decision record |
| AC-P5-20 | audit link | the transfer links to the `cost_ledger` `llm.routed` rows so the amount can be verified |

- **US-5.58.1** Part V has these twenty acceptance criteria with these pass conditions and no others. *(Final_5 §58)*

---

# Part VI — reconciliation and cross-correlation views

Source: `Final_6.md` (Part VI, §59-§71, appendices M-N).

## §59 Reconciliation scope and invariants

| # | Goal | Meaning |
|---|---|---|
| R1 | find broken links | references to non-existent records, orphan records |
| R2 | find drift | the same fact differs between two stores (amount, hash, state) |
| R3 | find duplicates | one logical record written twice |
| R4 | find violations | records violating L7-L11 or I1-I18 |
| R5 | no auto-fix | alert the operator and find the root cause manually |
| R6 | quantifiable | every run yields coverage, inconsistency rate and trend |

- **US-6.59.1** Reconciliation has goals R1-R6. *(Final_6 §59.1)*
- **US-6.59.2** The MVP scope is the twelve cross-store invariants below; the cross-system checks are a later extension. *(Final_6 §59.2, §59.3)*

| # | Invariant | Checked across | Severity |
|---|---|---|---|
| L7 | `sample.verdict_id` exists in the decision store | ledger ↔ decision | critical |
| L8 | `comparison` has a corresponding `sample` and `blind_review` | ledger internal | critical |
| L9 | every `action.triggered_by.ledger_sample_ids` exists | ledger internal | high |
| L10 | `decision.links.verdict_id` is immutable after write | decision store | high |
| L11 | cross-tenant queries carry `tenant_id` | query layer | critical |
| I2 | event dedup (A-2) and effect dedup (L4 `action_key`) both have records | decision store | high |
| I3 | `audit` replay creates no new decision | decision store | medium |
| I4 | irreversible changes have a valid approval | decision ↔ approval | critical |
| I5 | blocked tasks hold no worker and are not ordered | queue ↔ decision | medium |
| I9 | a task has at most one active lease | queue ↔ decision | high |
| I14 | artifact hash binding is consistent | decision ↔ `trace_log` | critical |
| I17 | a `SuggestedPatch` is never adopted as a `Patch` | decision store | high |

- **US-6.59.3** The twelve invariants, their checked stores and severities are those in the table. *(Final_6 §59.2)*
- **US-6.59.4** The optional cross-system checks are cost ledger vs `budget_realloc` (daily), change ledger vs `trace_log` (daily), approvals vs mutations (daily) and artifact hash vs Git tree (weekly); they are out of the MVP. *(Final_6 §59.3)*

## §60 Inconsistency classes

| Class | Definition | Example | Root-cause direction |
|---|---|---|---|
| `missing_reference` | A references B, B does not exist | `sample.verdict_id` points at a decision that does not exist | write-order error / uncommitted transaction |
| `orphaned_record` | B exists, no A references it | `blind_review` exists without a `sample` | delete without cascade / orphan write |
| `hash_mismatch` | the same fact hashes differently in two stores | `patch_hash` differs between decision and `trace_log` | tampering / serialisation bug |
| `amount_mismatch` | the same amount differs | `budget_realloc` amount vs cost-ledger sum | float precision / concurrent write |
| `duplicate` | one logical record written more than once | the same `sample_id` appears twice | retry without idempotency |
| `state_violation` | illegal state-machine transition | `comparison` before `blind_review` | state-machine bug / concurrency |

- **US-6.60.1** There are exactly six inconsistency classes, with the definitions and root-cause directions above. *(Final_6 §60.1)*
- **US-6.60.2** Default severities are: `missing_reference` critical; `orphaned_record` medium (raised to high when a `blind_review`/`comparison` is involved); `hash_mismatch` critical; `amount_mismatch` high (raised to critical above $1); `duplicate` medium (raised to high when a decision is involved); `state_violation` high (raised to critical when approval or mutation is involved). *(Final_6 §60.2)*
- **US-6.60.3** Classification order is: missing reference → orphan → hash mismatch → amount mismatch → duplicate → state violation. *(Final_6 §60.3)*
- **US-6.60.4** Amount comparison uses `epsilon = 0.001 USD`; float noise must not raise an alert. *(Final_6 §60.3)*

## §61 `reconciliation_alert` schema

- **US-6.61.1** The alert fields are `alert_id`, `ts`, `tenant_id`, `reconciliation_run_id`, `invariant`, `category` (six classes), `severity ∈ {critical,high,medium,low}`, `record_a{store ∈ {decision,ledger,trace_log,approval,cost_ledger}, id, field, value}`, `record_b{...}|null`, `expected`, `actual`, `diff_summary`, `auto_fixable`, `auto_fix_action`, `status ∈ {open,investigating,fixed,wontfix,false_positive}`, `assigned_to`, `resolved_at`, `resolution_note`, `linked_alerts[]`. *(Final_6 §61.1)*
- **US-6.61.2** `linked_alerts` groups alerts sharing one root cause. *(Final_6 §61.1)*
- **US-6.61.3** The appendix M.2 rendering adds `fp_reason`, `incident_id`, `last_seen_at`, `occurrence_count` and an `escalated`/`closed` status to the §61.1 set. *(Final_6 appendix M.2)*

## §62 Reconciliation process

- **US-6.62.1** Daily at 03:00 UTC (cron-sweep, P2 tier): create a `reconciliation_run`; for each invariant pull the A-side records with `tenant_id` and time window, pull the B-side records, compare row by row and classify inconsistencies into alerts; summarise `{total_checked, total_inconsistencies, by_category, by_severity}`; write a `reconciliation_report`; dispatch alerts per §63; mark the run `completed`. *(Final_6 §62.1)*
- **US-6.62.2** The default window is the last 7 days; a `full_scan` runs every Sunday. *(Final_6 §62.1)*
- **US-6.62.3** The run record has `run_id`, `started_at`, `completed_at`, `scope ∈ {incremental,full_scan}`, `window{from,to}`, `invariants[]`, `total_checked`, `total_alerts`, `by_category`, `by_severity`, `status ∈ {running,completed,failed}`, `error`. *(Final_6 §62.2)*
- **US-6.62.4** Idempotency: a crash resumes from the last `completed_at` without re-alerting (dedup by `alert_id`); the same inconsistency on consecutive days updates `last_seen_at` and `occurrence_count` instead of opening a new alert; a disappeared inconsistency is `auto_resolved` only when `auto_fixable=true` and the fix succeeded; a human `false_positive` makes later runs skip the same pattern. *(Final_6 §62.3)*

## §63 Alert grading and routing

| Level | Condition | Route |
|---|---|---|
| `critical` | L7/L8/L11/I4/I14 or `hash_mismatch` | immediate on-call + pause related automation (e.g. auto-approve) |
| `high` | L9/L10/I2/I9/I17 or `amount_mismatch > $1` | non-urgent on-call + ticket |
| `medium` | `orphaned_record` / `duplicate` / I3/I5 | daily digest + ticket |
| `low` | a single `false_positive` candidate | daily digest only |

| Level | Channel | SLA |
|---|---|---|
| `critical` | PagerDuty / on-call phone | 15-minute response |
| `high` | Slack #alerts + ticket | 4-hour response |
| `medium` | daily digest + ticket | 24-hour response |
| `low` | daily digest | 72-hour response |

- **US-6.63.1** Alert levels, their conditions and routing are those in the two tables. *(Final_6 §63.1, §63.2)*
- **US-6.63.2** Automatic pauses: a `hash_mismatch` on `patch_hash` pauses auto-merge for that job; a `missing_reference` on `verdict_id` pauses auto-approve for that reviewer; a `state_violation` on `approval` pauses break-glass for that tenant; an `amount_mismatch > $5` pauses `budget_realloc` for that tenant. *(Final_6 §63.3)*
- **US-6.63.3** Automation resumes when the alert is `fixed` and two consecutive reconciliations show no inconsistency of the same class. *(Final_6 §63.3)*

## §64 Automatic vs manual repair

| Class | Auto-fixable | Action | Precondition |
|---|---|---|---|
| `orphaned_record` (no reference) | ✅ | mark `orphaned`, do not delete | keep ≥30 days for audit |
| `duplicate` (same `sample_id`) | ✅ | keep the earliest, mark the rest `duplicate_of` | contents identical |
| `amount_mismatch` (< $0.01) | ✅ | take the cost ledger as truth, update the decision | difference within float error |
| `state_violation` (reversible) | ⚠️ | mark `needs_review`, do not roll back | requires human confirmation |
| `missing_reference` | ❌ | — | must be investigated manually |
| `hash_mismatch` | ❌ | — | must be investigated manually (possible tampering) |

- **US-6.64.1** The auto-fix whitelist is exactly the table above; `missing_reference` and `hash_mismatch` are never auto-fixed. *(Final_6 §64.1)*
- **US-6.64.2** `missing_reference` is not auto-fixed because a missing reference indicates a write-path bug and back-filling hides it. *(Final_6 §64.1)*
- **US-6.64.3** The manual flow is: take the alert → `investigating`; find the root cause; choose a repair (back-fill, delete the orphan, mark `false_positive`, or escalate to incident); write a `resolution_note` of at least 20 characters stating cause and fix; set `fixed | wontfix | false_positive`; run a verification reconciliation for that invariant only; close on pass. *(Final_6 §64.2)*
- **US-6.64.4** A `false_positive` needs two confirmations, an `fp_reason`, entry into `fp_patterns` so later runs skip the pattern, and a monthly 10% spot-check of all `false_positive` marks. *(Final_6 §64.3)*

## §65 Handling state machine

```
OPEN → INVESTIGATING → FIXED | WONTFIX | FALSE_POSITIVE | ESCALATED
FIXED → CLOSED;  FALSE_POSITIVE → CLOSED;  WONTFIX → CLOSED;  ESCALATED → INCIDENT
```

| From | To | Trigger | Record |
|---|---|---|---|
| `OPEN` | `INVESTIGATING` | operator takes it | `assigned_to` |
| `INVESTIGATING` | `FIXED` | repair complete | `resolution_note` |
| `INVESTIGATING` | `WONTFIX` | decided not to fix | `resolution_note` |
| `INVESTIGATING` | `FALSE_POSITIVE` | confirmed a reconciliation bug | `fp_reason` + two confirmations |
| `INVESTIGATING` | `ESCALATED` | data loss or tampering involved | `incident_id` |
| `FIXED` | `CLOSED` | verification reconciliation passes | — |
| `FALSE_POSITIVE` | `CLOSED` | added to `fp_patterns` | — |
| `WONTFIX` | `CLOSED` | reason recorded | — |
| `ESCALATED` | `INCIDENT` | incident ticket created | — |

- **US-6.65.1** The handling states and legal transitions are those in the table; an illegal jump is refused. *(Final_6 §65, §65.1)*
- **US-6.65.2** SLA: `OPEN → INVESTIGATING` within 15 minutes for critical, 4 hours for high, 24 hours for medium; `INVESTIGATING → terminal` within 4 hours for critical, 24 hours for high, 72 hours for medium; a breach escalates to the manager and is highlighted in the daily report. *(Final_6 §65.2)*

## §66 Reconciliation reports and trends

- **US-6.66.1** The daily report has `report_id`, `date`, `tenant_id`, `run_ids[]`, `coverage{invariants_checked, records_checked, coverage_pct}`, `inconsistencies{total, by_category, by_severity}`, `alerts{new, still_open, resolved_today, sla_breached}`, `auto_actions{auto_fixed, auto_paused, auto_resumed}`, `trend_7d{inconsistency_rate[], direction}`, `root_causes[]`. *(Final_6 §66.1, appendix M.3)*
- **US-6.66.2** Monthly trend targets: inconsistency rate `total_alerts / records_checked` ≤0.1%; median repair time ≤50% of SLA; false-positive rate ≤10%; duplicate-alert rate ≤5%; auto-fix success rate ≥90%. *(Final_6 §66.2)*
- **US-6.66.3** Root-cause mapping: `write_order_bug` (missing references concentrated on one write path); `cascade_delete_missing` (orphans on one delete path); `hash_serialization` (hash mismatches on one field); `float_precision` (amount difference < $0.01); `retry_not_idempotent` (duplicates in one job); `concurrency_race` (state violations in one time window); root causes feed the monthly report and prioritise repairs. *(Final_6 §66.3)*

## §67 Why a cross-correlation view is needed

- **US-6.67.1** 2.G is organised by `correlation_id`, but the calibration chain spans correlations, so an operator seeing `APPROVED` in correlation 1 cannot see that it was later blind-reviewed as a false negative, and an operator seeing an adjusted threshold cannot see which historical decisions it affects. *(Final_6 §67.1)*
- **US-6.67.2** Its goals are X1 main chain first (default only the current correlation); X2 calibration chain visible (one expansion, dashed); X3 globally switchable (all correlations + calibration as a timeline); X4 no duplicated data (references only); X5 filterable by `reviewer`, `prompt_version`, `false_negative`. *(Final_6 §67.2)*

## §68 Three view modes

- **US-6.68.1** Mode A (single chain, default) shows only the current `correlation_id` with inline calibration badges but no expanded calibration chain. *(Final_6 §68.1)*
- **US-6.68.2** Mode B (chain + calibration) keeps the main chain unchanged and expands the calibration chain under the `team_review` node, indented, with each event marked as belonging to another correlation. *(Final_6 §68.2)*
- **US-6.68.3** Mode C (global timeline) sorts all correlations and calibration events by time, uses `—` as the prefix for calibration events that belong to no correlation, and supports filtering. *(Final_6 §68.3)*
- **US-6.68.4** Switching: A ↔ B by clicking the `[🔍]` badge on the `team_review` node; B ↔ C by the top "view mode" dropdown; mode C filtering from the top filter bar (`reviewer` / `prompt_version` / `classification` / time window). *(Final_6 §68.4)*

## §69 Cross-correlation data structures

- **US-6.69.1** A main-chain node (modes A/B) has `node_id`, `correlation_id`, `ts`, `stage`, `decision`, `calibration_badge{type,color,sample_id,auto_expand}`, `calibration_links{sample,blind_review,comparison,actions[]}`; each linked event carries `in_other_correlation: true`, which is what tells the view to draw it dashed or indented. *(Final_6 §69.1)*
- **US-6.69.2** A global-timeline node (mode C) has `event_id`, `ts`, `type ∈ {calibration_event,decision_event}`, `correlation_id` (null for calibration events), `stage`, `summary`, `linked_correlation_ids[]`, `linked_decision_id`, `badge{type,color}`. *(Final_6 §69.2)*
- **US-6.69.3** `get_cross_correlation_view(correlation_id, mode)` returns `{decisions}` for `single`, `{decisions, calibration_events}` for `with_calibration`, and the merged, time-sorted set for `global`. *(Final_6 §69.3)*

## §70 Interaction design

- **US-6.70.1** Mode A → B: clicking `[🔍]` expands the calibration links; `[收起]` returns to A; `false_negative` auto-expands but the user may collapse it. *(Final_6 §70.1)*
- **US-6.70.2** Mode B → C: the top dropdown switches to the global timeline while keeping the current `correlation_id` highlighted; clicking an event jumps to the corresponding decision or calibration record; the filter accepts `reviewer=…`; the time window defaults to the last 30 days with 7d / 30d / 90d / custom options. *(Final_6 §70.2)*
- **US-6.70.3** Mode C visual encoding: decision events black with a `corr_xxx` prefix; calibration events grey with `—`; the current correlation has a blue background; `false_negative` is a red badge and `false_positive` an orange badge. *(Final_6 §70.3)*
- **US-6.70.4** Jump links: a mode-B `sample` → its decision node; a mode-B `blind_review` → the human findings dialog; a mode-B `action` → the action detail; a mode-C `corr_xxx` → that correlation's single-chain view; a mode-C `—` → the calibration record. *(Final_6 §70.4)*

## §71 Acceptance criteria (Part VI)

### §71.1 `reconciliation_alert`

| AC | Check | Pass condition |
|---|---|---|
| AC-P6-01 | reconciliation coverage | all 12 invariants are checked, coverage 100% |
| AC-P6-02 | correct classification | every inconsistency is classified as one of the 6 classes |
| AC-P6-03 | severity mapping | severity follows §60.2 and critical routes to on-call |
| AC-P6-04 | alert idempotency | the same inconsistency on consecutive days does not open a new alert |
| AC-P6-05 | auto-fix whitelist | only whitelisted classes auto-fix; `missing_reference`/`hash_mismatch` never do |
| AC-P6-06 | state machine | transitions are legal and illegal transitions are refused |
| AC-P6-07 | SLA tracking | a breach escalates and is highlighted in the daily report |
| AC-P6-08 | false_positive constraint | ≥2 confirmations + `fp_reason` + entry into `fp_patterns` |
| AC-P6-09 | automatic pause | a critical alert pauses the matching automation; it resumes after `fixed` + two clean runs |
| AC-P6-10 | root-cause analysis | the monthly report shows the root-cause distribution |

### §71.2 Cross-correlation view

| AC | Check | Pass condition |
|---|---|---|
| AC-P6-11 | default mode A | 2.G opens on the single chain and shows no calibration chain |
| AC-P6-12 | inline badge | the `🔍` badge is inline after the decision and adds no line |
| AC-P6-13 | mode B expansion | clicking the badge expands the calibration chain, dashed/indented |
| AC-P6-14 | `false_negative` auto-expand | mode B expands by default and the user can collapse it |
| AC-P6-15 | mode C global | the global timeline sorts every correlation + calibration event by time |
| AC-P6-16 | current correlation highlighted | the current correlation has a blue background in mode C |
| AC-P6-17 | filtering | filter by `reviewer` / `prompt_version` / `classification` / time window |
| AC-P6-18 | jump | calibration-chain events jump to the decision / blind review / action |
| AC-P6-19 | no duplicated data | the calibration chain references IDs and copies no content |
| AC-P6-20 | performance | mode C loads a 90-day window with 1000 events in < 2s |

- **US-6.71.1** Part VI has these twenty acceptance criteria with these pass conditions and no others. *(Final_6 §71)*

