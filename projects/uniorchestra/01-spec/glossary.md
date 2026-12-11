# UniOrchestra — glossary

`TC-001R` · [Spec] · 2026-12-10 · companion to `uniorchestra-spec.en.md`

One row per state, artifact, invariant (I11-I18), budget record and view construct. The middle column
is the Chinese term as it appears in `Final_1..6`; where the corpus uses an English identifier with no
Chinese term, the column says so rather than inventing one. Source cites are to the file and section
that define the term.

## Names

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| UniOrchestra | 系统名 UniOrchestra（"naming of the system UniOrchestra"） | The system: coordinator plus teams. Documents, UI and package names use this. | `UniOrchestra.md`; D1 |
| orca | orca / 协调器 | The coordinator **service**: router, leases, decision log, cost ledger, health. Control plane only. Retained as the internal name and as the deployable `orca-server`. | `UniOrchestra.md`; `Report_for_User_view.md` §5A.3; D1 |
| team_patch | 团队（编码团队） | The coding team: 5 agents, 10 working states, patch pipeline. | `Final_1` §2.2 |
| team_review | 独立审查团队 | The independent review team: intake, four reviewers, arbiter. | `Final_2` §15.1 |
| team_autopilot | — (English identifier only) | Background-tier autopilot team registered in Phase 1. | `Final_1` §12.1 |
| ship-it | ship-it 流水线 | The nine-step release pipeline being mapped. | `Final_1` §2.1 |
| pigeonhole | 鸽笼 | A team's dispatch slot/queue (`team_patch:standard`, `team_review:critical`). | `Final_1` §12.1; `Final_2` §13.2 |
| control plane | 控制面 | Dispatch, lease, heartbeat, result ack, decision log, cost ledger. | `Report_for_User_view.md` §5A.3 |
| data plane | 数据面 | Git, CI, model APIs, package registries — reached directly by each team. | `Report_for_User_view.md` §5A.3 |
| lease | 租约 | Time-boxed execution right held by a team (TTL 30 min, heartbeat 30 s). | `Report_for_User_view.md` §5A.3 D; `Final_1` §11 |
| spillback | 溢出（spillback） | Returning a job to the global queue when the team pigeonhole is full; never silently dropped (I11). | `Final_1` appendix C |
| poison job | 毒任务 | A job whose repeated failures destabilise a team; isolated in the DLQ. | `Final_1` §8; `Final_2` §22.3 |

## `team_patch` states

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `RECEIVED` | 接收（入站后） | Admitted job, not yet planned. | `Final_1` §6 |
| `PLANNING` | 规划 / 计划 | Planner produces `Intent` + `Plan`; four gates. | `Final_1` §4 step 1 |
| `CODING.REBASING` | 变基（CODING 子状态） | Rebase onto `main`, resolve conflicts, emit `RebaseReport`. | `Final_1` §4 step 2 |
| `CODING.EDITING` | 编码 / 编辑 | Coder produces `Patch`; every rollback returns here. | `Final_1` §4 step 2-3; §6 |
| `REVIEWING.PRE_REVIEWING` | 预审（REVIEWING 子状态） | Cheap reviewer pass before tests; `approve / request_changes / block`. | `Final_1` §4 step 3 |
| `TESTING` | 测试 | Tester runs CI through the bus; emits `TestReport`. | `Final_1` §4 step 4 |
| `CODING.DOCUMENTING` | 文档（CODING 子状态） | Docs update after tests stabilise; emits `DocsPatch`. | `Final_1` §4 step 5 |
| `REVIEWING.FINAL_REVIEWING` | 最终审查（REVIEWING 子状态） | Lint, format and SAST on the final diff; emits `LintReport`. | `Final_1` §4 step 6 |
| `INTEGRATING.COMMITTING` | 提交（INTEGRATING 子状态） | Conventional commit bound to the patch; emits `CommitRef`. | `Final_1` §4 step 7 |
| `INTEGRATING.PR_OPENING` | 创建 PR（INTEGRATING 子状态） | Opens the MR/PR with a complete template; human-always-merges. | `Final_1` §4 step 8 |
| `INTEGRATING.AWAITING_CI` | 等待 CI（INTEGRATING 子状态） | Long wait, no worker slot, 30-min lease with heartbeat. | `Final_1` §4 step 9 |
| `blocked_on_approval` | — (English identifier only) | Side state reached from `PR_OPENING` when risk is irreversible; 2.F gate. | `Final_1` §6 |
| `SUCCEEDED` | 成功 | CI green **and** human merged. | `Final_1` §6 |
| `HANDOFF` | 交接 | Handed to `team_review` after round/conflict exhaustion. | `Final_1` §6 |
| `FAILED` | 失败 | Unrecoverable; row written to the DLQ. | `Final_1` §6 |

## `team_review` states

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `INTAKE` | 校验 / 准入 | Validates hashes, budget and context; emits `HandoffContext` or `RejectReport`. | `Final_2` §17 |
| `REVIEWING` | 四路并行审查 | Correctness, security, architecture and policy run in parallel. | `Final_2` §17 |
| `ARBITRATING` | 仲裁 / 聚合 | Arbiter aggregates four reports; rules first, LLM only as fallback. | `Final_2` §17.2; `Final_3` §31.3 |
| `APPROVED` | 通过 | No block, ≥3 approve; proceeds to the approval gate. | `Final_2` §17.1 |
| `REQUEST_CHANGES` | 要求修改 | Any request_changes, no block; feeds back to `team_patch`. | `Final_2` §17.1 |
| `BLOCKED` | 阻断 | Any block; terminates, human break-glass only. | `Final_2` §17.1 |
| `ESCALATED` | 升级 | Conflict (2 approve / 2 block) or security budget exhaustion; human decides. | `Final_2` §17.1, §22.1 |
| `HANDOFF_REJECTED` | 拒绝交接 | Intake refused: hash mismatch, budget exceeded or missing context. | `Final_2` §17.1 |

## Calibration sample states

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `SAMPLED` | 抽样 | A verdict was drawn into the ledger. | `Final_4` §38.1 |
| `ASSIGNED` | 已分配 | A human took the sample. | `Final_4` §38.1 |
| `REVIEWED` | 已盲审 | The human submitted an independent verdict. | `Final_4` §38.1 |
| `COMPARED` | 已比对 | Agent and human conclusions were compared. | `Final_4` §38.1 |
| `AGGREGATED` | 已汇总 | The comparison entered the monthly aggregation. | `Final_4` §38.1 |
| `EXPIRED` | 过期 | Not submitted within 7 days; re-drawn. | `Final_4` §38.1, §38.3 |

## Reconciliation alert states

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `OPEN` | 打开 | Alert created by a reconciliation run. | `Final_6` §65 |
| `INVESTIGATING` | 调查中 | An operator took the alert. | `Final_6` §65 |
| `FIXED` | 已修复 | Repair complete, awaiting verification. | `Final_6` §65 |
| `WONTFIX` | 不修复 | Deliberate decision not to fix. | `Final_6` §65 |
| `FALSE_POSITIVE` | 误报 | Confirmed reconciliation bug; needs two confirmations. | `Final_6` §64.3, §65 |
| `ESCALATED` | 已升级 | Data loss or tampering; becomes an incident. | `Final_6` §65 |
| `INCIDENT` | 事故 | Incident ticket created. | `Final_6` §65 |
| `CLOSED` | 关闭 | Terminal after verification or pattern registration. | `Final_6` §65.1 |
| `AUTO_RESOLVED` | 自动消解 | Inconsistency disappeared and the whitelisted fix succeeded. | `Final_6` §62.3 |

## Artifacts

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `Intent` | 意图 | Problem, acceptance criteria, out-of-scope, constraints; binding hash `intent_hash`. | `Final_1` §4 step 1, A.1 |
| `Plan` | 计划 | Target files, strategy, risk notes, context blocks; `plan_hash`. | `Final_1` A.2 |
| `RebaseReport` | 变基报告 | From/to SHA, conflicts and resolutions; `rebase_report_hash`. | `Final_1` A.3 |
| `Patch` | 补丁 | Unified diff, touched files, round, `diff_hash`; identified by its diff. | `Final_1` A.4 |
| `PreReviewReport` | 预审报告 | Checks, scope check, violations, verdict; bound to `patch_hash`. | `Final_1` A.5 |
| `TestReport` | 测试报告 | Tests run, coverage delta, failures, flaky list, CI run id. | `Final_1` A.6 |
| `DocsPatch` | 文档补丁 | Files changed, links checked, public-API flag; bound to `main_patch_hash`. | `Final_1` A.7 |
| `LintReport` | 静态检查报告 | Linters, formatter, SAST findings, pass flag. | `Final_1` A.8 |
| `CommitRef` | 提交引用 | Commit SHA, message hash, signature, `patch_hash` binding. | `Final_1` A.9 |
| `PR` | 合并请求（PR / MR） | Number, URL, head SHA, base branch, body hash, checklist, approval id. | `Final_1` A.10 |
| `CIStatus` | CI 状态 | Checks, bot reviews, `all_green`; bound to `head_sha`. | `Final_1` A.11 |
| `CorrectnessReport` | 正确性审查报告 | Logic issues, missed edge cases, coverage gaps, verdict, severity. | `Final_2` §18.1, D.2 |
| `SecurityReport` | 安全审查报告 | SAST findings, secret leaks, supply chain, permission changes. | `Final_2` §18.1, D.3 |
| `ArchitectureReport` | 架构审查报告 | Design issues, coupling concerns, ADR flag. | `Final_2` §18.1, D.4 |
| `PolicyReport` | 策略审查报告 | Label check, protected-path check, approval/ADR flags. | `Final_2` §18.1, D.5 |
| `ReviewVerdict` | 审查结论 | Four reports, aggregate verdict, blocking reasons, `model_pair`, hash. | `Final_2` §18.2, D.6 |
| `SuggestedPatch` | 建议补丁 | Advisory diff on `REQUEST_CHANGES`; never adoptable (I17). | `Final_2` §18.2 |
| `HandoffContext` | 交接上下文 | Hash bundle, budget consumed, `coder_round`, `context_hash`. | `Final_2` D.1 |
| `RejectReport` | 拒绝报告 | `hash_mismatch`, `budget_exceeded` or `missing_context` + detail. | `Final_2` D.7 |
| `sample` | 样本 | A sampled verdict with stratum and reason. | `Final_4` §37.2 |
| `blind_review` | 盲审记录 | Human verdict, severity, score, findings, reasoning. | `Final_4` §37.3 |
| `comparison` | 比对记录 | Agreement, match flags, score delta, classification. | `Final_4` §37.4 |
| `calibration_report` | 校准报告 | Monthly metrics, strata, trends, alerts, recommended actions. | `Final_4` §40.2, H.4 |
| `calibration_action` | 校准动作 | Threshold/weight/model action with evidence and outcome. | `Final_4` §41.3, H.5 |
| `reconciliation_run` | 对账运行 | Scope, window, invariants, counts, status. | `Final_6` §62.2, M.1 |
| `reconciliation_alert` | 对账告警 | Invariant, class, severity, records, expected/actual, handling state. | `Final_6` §61.1, M.2 |
| `reconciliation_report` | 对账报告 | Coverage, inconsistencies, alert counts, trends, root causes. | `Final_6` §66.1, M.3 |
| `decision` | 决策记录 | Append-only, hash-chained row: stage, reason code, inputs, actor. | `Final_1` §7; `Final_5` §55 |

## Invariants I11-I18

| ID | English | Chinese (source) | Statement | Source |
|---|---|---|---|---|
| I11 | no silent spill | 溢出不丢弃 | When a team pigeonhole is full the job returns to the global queue; it is never silently dropped. | `Final_1` §1, appendix C |
| I12 | **not defined** | — | The corpus never defines I12. Do not invent one; see C12. | `Final_6` §59.1 (range citation only) |
| I13 | **not defined** | — | The corpus never defines I13. Do not invent one; see C12. | `Final_6` §59.1 (range citation only) |
| I14 | artifact binding | 工件哈希绑定 | A consumed artifact's binding hash must match the current upstream artifact; otherwise `stale_input` and roll back. | `Final_1` §5, §11 |
| I15 | review does not modify | 不得修改工件 | `team_review` may not modify artifacts; it emits only `ReviewVerdict` and an advisory `SuggestedPatch`. | `Final_2` §15.2 |
| I16 | reviewer visibility | 信息隔离 | Each reviewer sees only its whitelisted artifacts; everything else is `[REDACTED]`. | `Final_2` §16 |
| I17 | no adoption | `SuggestedPatch` 不被采纳 | A `SuggestedPatch` may only accompany `REQUEST_CHANGES`; the coder must regenerate the `Patch`. | `Final_2` §18.2 |
| I18 | model independence | 模型独立性 | `ReviewVerdict.model_pair` records five model IDs; any two identical means the run is refused. | `Final_2` §19.2 |

## Budget records

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `budget_pct` | 预算份额 / 预算比例 | An agent's share of the job cap (`planner 0.15`, `coder 0.40`, `tester 0.20`, `reviewer 0.20`, `integrator 0.05`). | `Final_1` §9 |
| `reserve_pct` | 预留池 | Job-level reserve for transfers (`0.10` of the cap). | `Final_1` §9; `Final_5` §54.2 |
| `ReviewBudget` | 审查预算 | `total_usd = cap × 0.20`, per-reviewer allocation, consumed, reserve `0.05`. | `Final_2` §19.1 |
| `budget_realloc` | 预算挪用 | Decision record for a transfer: from/to, amount, before/after balances, reserve pool, actor, policy version. | `Final_5` §55.1 |
| `reserve_draw` | 预留池动用 | Reason code for drawing from the reserve. | `Final_5` §55.1 |
| `realloc_failed` | 挪用失败 | Reason code: nothing transferable; precedes downgrade or failure. | `Final_5` §55.1, §56.5 |
| transfer cap | 单次挪用上限 | A single transfer is at most 50% of the source's remaining budget; cumulative ≤ `cap × 0.10`. | `Final_5` §54.2 (disputed by C13) |
| `cost_ledger` / `llm.routed` | 成本账本 | Cost rows per `agent_role`; the audit link for a transfer. | `Final_5` §55.3, §58.2 |
| `policy_version` | 策略版本 | Version stamp on a budget decision (`budget-policy-v2.1` in the example). | `Final_5` §55.2 |
| `action_log` | 动作日志 | `calibration_action` record with before/after, evidence, 30-day revert window, outcome. | `Final_4` §41.3 |
| `formula_version` | 公式版本 | Version stamp that makes a metric recomputable (`v1.0`). | `Final_4` §39.1 |

## View constructs

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| 2.G decision view | 2.G 决策视图 | The decision-log view: main chain, folding, artefact traceability, human actions. | `Final_3` §33; `Final_4` §43 |
| main chain | 主链路 | The ordered decision timeline for one `correlation_id`. | `Final_3` §33.3; `Final_6` §68 |
| Level 0 | Level 0 / 主链路一行 | One line: state, rounds, duration, CI wait, budget, expand marker. | `Final_4` §44.1 |
| Level 1 | Level 1 / 子状态摘要 | One row per sub-state (or per reviewer) with status, rounds, span, last reason. | `Final_4` §44.2; `Final_3` §33.2 |
| Level 2 | Level 2 / 单子状态详情 | Per-sub-state detail: rounds, failure point, model, prompt, budget. | `Final_4` §44.3 |
| Level 2.5 | 预算展开 | Per-agent budget breakdown under Level 2. | `Final_4` §44.3 |
| Level 3 | Level 3 / 原始工件 | Raw artifact / decision JSON. | `Final_4` §44.4 |
| fold | 折叠 | Collapsing a node to its default level. | `Final_4` §43; `Final_3` §33.2 |
| expand marker | `▸` / `▾` | The interaction symbol for fold state. | `Final_4` §46.1 |
| status symbols | `✓ ↻ ✗ ⚠ … ⏸` | Passed / looped / failed / warned / in progress / blocked. | `Final_4` §44.2 |
| loop badge | `↻ N 轮` | `coder_round` count, orange when looping. | `Final_4` §44.2 |
| CI wait | 等待中 / `ci_wait` | Time spent waiting for CI, excluded from team duration. | `Final_4` §44.1 |
| team minutes | 团队耗时 | Compute time, excluding CI wait. | `Final_4` §44.1 |
| calibration badge | `🔍` 徽章 | Sampled / pending / false-negative / false-positive / agreement marker on a decision. | `Final_5` §53.1 |
| calibration section | 校准关联 | Expanded sample → blind review → comparison → action chain. | `Final_5` §53.2 |
| dashed frame | 虚线框 | Frame for calibration nodes outside the current correlation. | `Final_5` §53.4 |
| conflict matrix | 冲突矩阵 | 4×4 agreement/conflict grid for `ESCALATED`. | `Final_3` §34.1 |
| mode A | 模式 A：单链路 | Single `correlation_id`, badges inline, no calibration expansion. | `Final_6` §68.1 |
| mode B | 模式 B：链路 + 校准 | Main chain plus expanded calibration events, indented/dashed. | `Final_6` §68.2 |
| mode C | 模式 C：全局时间线 | All correlations + calibration events sorted by time, `—` prefix for calibration. | `Final_6` §68.3 |
| `in_other_correlation` | — (English field only) | Marks a calibration event that belongs to another correlation. | `Final_6` §69.1 |
| timeline | 时间线 | One event per line, `→` downstream, `✗` rollback, `✓` pass. | `Final_4` §45.2 |
| budget view | 预算视图 | Standalone per-job or cross-job budget picture. | `Final_5` §57 |
| overrun marker | `⚠ 超额` | `used > allocated` marker. | `Final_5` §56.2 |
| transfer marker | `💰 挪用 $X` | Inline marker on a sub-state that received a transfer. | `Final_5` §56.2 |
| handoff node | handoff 节点 | Node showing `reason` + `context_bundle` summary. | `Final_4` §46.3 |
| decision chain | 决策链 / 链路 | All decisions sharing a `correlation_id`, from firewall to merge. | `Final_1` §11; `Final_2` §24 |
| severity map | 严重度映射 | Class → severity → route table for reconciliation. | `Final_6` §60.2, §63.1 |
| SLA | SLA | Response/resolution clock per severity. | `Final_2` §22.2; `Final_6` §63.2, §65.2 |

## Stage and reason-code vocabulary

| English | Chinese (source) | Meaning | Source |
|---|---|---|---|
| `team_internal` | 团队内部（决策阶段） | Decision stage for every sub-state transition. | `Final_1` §7 |
| `firewall` / `route_team` | 防火墙 / 团队路由 | Admission and routing decision stages. | `Final_1` §13.2; `Final_2` §13.2 |
| `handoff` | 交接 | Handoff decision stage. | `Final_2` §13.4 |
| `approval` | 审批门 | 2.F approval stage. | `Final_2` §21 |
| `merge` / `mutation.committed` | 合并 / 变更提交 | Human merge and change-ledger commit. | `Final_2` §21.1 |
| `calibration_action` | 校准动作 | Decision written when a calibration action executes. | `Final_4` §41.2 |
| `team_review_resolution` | 人类裁决 | Decision written when a human adjudicates a conflict. | `Final_3` §34.3 |
| `human_override` | 人工覆盖 | Decision written for an override approve. | `Final_3` §34.2 |
| `human_block` / `human_rejected` | 人类拒绝 | Decision/result written when a human refuses. | `Final_3` §34.2; `Final_2` §21.3 |
| `insufficient_review` | 审查不足 | Returned when a reviewer's budget or time ran out. | `Final_2` §22.1 |
| `parse_error` | 解析失败 | Returned when reviewer output is not valid JSON. | `Final_3` §25 |
