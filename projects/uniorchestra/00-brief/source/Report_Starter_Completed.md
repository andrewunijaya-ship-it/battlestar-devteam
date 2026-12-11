# `battlestar-devteam/docs/report.md` — 完整合并版

> **文件用途：** 本文是六个 Part 的合并版本，作为 `battlestar-devteam` 仓库的架构参考文档。按章节号顺序排列，附录按字母顺序排列。可直接保存为 `docs/report.md`。
>
> **阅读顺序建议：** 先读 §1–§12（主报告，ship-it 映射），再按需展开 Part II–VI。附录作为查询手册，不要求顺序阅读。

---

## 统一目录

**Part I — 主报告：ship-it → team_patch 9 步映射**
1. [执行摘要](#1-执行摘要)
2. [参考上下文](#2-参考上下文)
3. [映射原则](#3-映射原则)
4. [逐步骤映射（9 步）](#4-逐步骤映射9-步)
5. [工件契约汇总](#5-工件契约汇总)
6. [状态机转换表](#6-状态机转换表)
7. [决策日志新增阶段](#7-决策日志新增阶段)
8. [失败与回退语义](#8-失败与回退语义)
9. [配置骨架](#9-配置骨架)
10. [验收标准](#10-验收标准)
11. [与整体架构的集成](#11-与整体架构的集成)
12. [实施路径](#12-实施路径)

**Part II — 端到端时序 + team_review 契约**
13. [端到端时序图](#13-端到端时序图)
14. [CI 反馈循环](#14-ci-反馈循环)
15. [team_review 定位与边界](#15-team_review-定位与边界)
16. [team_review 角色与职责](#16-team_review-角色与职责)
17. [team_review 状态机](#17-team_review-状态机)
18. [team_review 工件契约](#18-team_review-工件契约)
19. [team_review 预算与独立性](#19-team_review-预算与独立性)
20. [team_patch ↔ team_review 反馈协议](#20-team_patch--team_review-反馈协议)
21. [审批门与合并](#21-审批门与合并)
22. [失败与升级语义](#22-失败与升级语义)
23. [team_review 配置骨架](#23-team_review-配置骨架)
24. [team_review 验收标准](#24-team_review-验收标准)

**Part III — reviewer prompt 契约 + 2.G team_review 呈现**
25. [Prompt 契约的设计原则](#25-prompt-契约的设计原则)
26. [通用 prompt 骨架](#26-通用-prompt-骨架)
27. [correctness_reviewer prompt 与评分](#27-correctness_reviewer-prompt-与评分)
28. [security_reviewer prompt 与评分](#28-security_reviewer-prompt-与评分)
29. [architecture_reviewer prompt 与评分](#29-architecture_reviewer-prompt-与评分)
30. [policy_reviewer prompt 与评分](#30-policy_reviewer-prompt-与评分)
31. [arbiter prompt 与聚合](#31-arbiter-prompt-与聚合)
32. [评分校准与盲审](#32-评分校准与盲审)
33. [2.G 决策视图：team_review 呈现](#33-2g-决策视图team_review-呈现)
34. [冲突可视化与人类裁决](#34-冲突可视化与人类裁决)
35. [prompt 与视图验收标准](#35-prompt-与视图验收标准)

**Part IV — calibration ledger + 2.G team_patch 折叠**
36. [Calibration Ledger 设计原则](#36-calibration-ledger-设计原则)
37. [Ledger schema](#37-ledger-schema)
38. [盲审样本生命周期](#38-盲审样本生命周期)
39. [一致性指标计算](#39-一致性指标计算)
40. [月度报告生成](#40-月度报告生成)
41. [自动调整动作](#41-自动调整动作)
42. [Ledger 存储与保留](#42-ledger-存储与保留)
43. [2.G 视图中 team_patch 折叠层级](#43-2g-视图中-team_patch-折叠层级)
44. [Level 0–3 呈现细节](#44-level-03-呈现细节)
45. [循环与回退的呈现](#45-循环与回退的呈现)
46. [team_patch ↔ team_review 折叠对齐](#46-team_patch--team_review-折叠对齐)
47. [Ledger 与折叠验收标准](#47-ledger-与折叠验收标准)

**Part V — calibration ↔ decision 关联 + budget_realloc 呈现**
48. [为什么需要关联查询](#48-为什么需要关联查询)
49. [关联键与连接路径](#49-关联键与连接路径)
50. [双向查询模式](#50-双向查询模式)
51. [索引与存储设计](#51-索引与存储设计)
52. [典型查询用例](#52-典型查询用例)
53. [2.G 视图中的关联呈现](#53-2g-视图中的关联呈现)
54. [budget_realloc 何时发生](#54-budget_realloc-何时发生)
55. [budget_realloc decision schema](#55-budget_realloc-decision-schema)
56. [2.G 中 budget_realloc 的折叠呈现](#56-2g-中-budget_realloc-的折叠呈现)
57. [budget 视图的 Level 0–3](#57-budget-视图的-level-03)
58. [关联与 budget 验收标准](#58-关联与-budget-验收标准)

**Part VI — reconciliation_alert + 跨 correlation 视图**
59. [对账的范围与不变量](#59-对账的范围与不变量)
60. [不一致类型分类](#60-不一致类型分类)
61. [reconciliation_alert schema](#61-reconciliation_alert-schema)
62. [对账流程](#62-对账流程)
63. [告警分级与路由](#63-告警分级与路由)
64. [自动修复 vs 人工修复](#64-自动修复-vs-人工修复)
65. [处理状态机](#65-处理状态机)
66. [对账报告与趋势](#66-对账报告与趋势)
67. [为什么需要跨 correlation 视图](#67-为什么需要跨-correlation-视图)
68. [三种视图模式](#68-三种视图模式)
69. [跨 correlation 数据结构](#69-跨-correlation-数据结构)
70. [交互设计](#70-交互设计)
71. [对账与视图验收标准](#71-对账与视图验收标准)

**附录（按字母顺序）**
- [附录 A：team_patch 工件 schema](#附录-ateam_patch-工件-schema)
- [附录 B：事件目录](#附录-b事件目录)
- [附录 C：术语表](#附录-c术语表)
- [附录 D：team_review 工件 schema](#附录-dteam_review-工件-schema)
- [附录 E：完整时序（Mermaid）](#附录-e完整时序mermaid)
- [附录 F：reviewer prompt 模板全文](#附录-freviewer-prompt-模板全文)
- [附录 G：team_review 决策视图 JSON](#附录-gteam_review-决策视图-json)
- [附录 H：calibration_ledger schema](#附录-hcalibration_ledger-schema)
- [附录 I：月度报告 JSON](#附录-i月度报告-json)
- [附录 J：team_patch 决策视图 JSON](#附录-jteam_patch-决策视图-json)
- [附录 K：关联查询 API schema](#附录-k关联查询-api-schema)
- [附录 L：budget 视图 JSON](#附录-lbudget-视图-json)
- [附录 M：reconciliation_alert schema](#附录-mreconciliation_alert-schema)
- [附录 N：跨 correlation 视图 JSON](#附录-n跨-correlation-视图-json)

---

# Part I — 主报告：ship-it → team_patch 9 步映射

> **Scope.** 把 `battlestar-devteam` 仓库的 9 步 ship-it 流水线（Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots）逐步映射到 `team_patch` 内部状态机与 agent 契约。目标是：**不推倒仓库现有流程，而是把它显性化、可路由、可门控、可审计**。

## 1. 执行摘要

| 项目 | 结论 |
|---|---|
| **映射结果** | 9 个 ship-it 步骤全部可映射到 `team_patch` 的 5 个阶段（PLANNING / CODING / TESTING / REVIEWING / INTEGRATING），其中 3 个步骤（Rebase、Docs、Commit）是**嵌入型子步骤**，不引入新阶段 |
| **新增状态** | `REBASING`、`DOCUMENTING` 作为 CODING 的子状态；`PRE_REVIEWING` 作为 REVIEWING 的子状态；`COMMITTING`、`AWAITING_CI` 作为 INTEGRATING 的子状态 |
| **新增工件** | `Intent`、`RebaseReport`、`PreReviewReport`、`DocsPatch`、`LintReport`、`CommitRef`、`CIStatus` |
| **关键不变量** | 工件哈希绑定（I14）、双模型审查、human-always-merges、context_hash 审批、溢出不丢弃（I11） |
| **改造量** | 0 行 L3/L4 改动；L5 新增 `route_team` 决策；team_patch 内部由 5 agent 扩为 5 agent + 3 子状态；battlestar-devteam 仓库本身只需加 `docs/report.md` 与配置 |
| **风险** | Autopilot 迁入 background-tier 需要灰度；双模型审查增加成本约 15%；`ship:rebase` 锁可能降低并发 |

## 2. 参考上下文

### 2.1 ship-it 流水线

```
Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots
```

| # | 步骤 | 语义 | 现行执行者 |
|---|---|---|---|
| 1 | Intent | 明确“要改什么、为什么、验收标准” | 人类 + PM/BA agent |
| 2 | Rebase | 同步到 `main`，解决冲突 | 人类 / DevOps agent |
| 3 | Review | 代码审查（correctness + taste） | Tech Lead agent + 人类 |
| 4 | Test | 按 tier 跑测试（prod 必跑，wip 可跳） | QA agent + CI |
| 5 | Docs | 更新文档、CHANGELOG、README | Docs agent / 人类 |
| 6 | Lint | 静态检查、格式 | Lint 工具 + CI |
| 7 | Commit | 生成 commit message、提交 | 人类 / AI（按仓库政策） |
| 8 | PR | 创建 PR、填模板、关联 issue | DevOps agent |
| 9 | CI/Bots | CI 跑测试、bots 审查、等待人类合并 | CI + 人类 |

### 2.2 team_patch

```
RECEIVED → PLANNING → CODING → TESTING → REVIEWING → INTEGRATING → SUCCEEDED
                                   ↑          │            │
                                   └──────────┘            └→ HANDOFF
```

五个 agent：`planner`、`coder`、`tester`、`reviewer`、`integrator`；工件不可变、带 `plan_hash`/`patch_hash` 绑定；预算硬隔离；对外只暴露 `TeamExecutor` 三方法。

## 3. 映射原则

| # | 原则 | 含义 |
|---|---|---|
| M1 | **阶段收敛，子状态展开** | ship-it 的 9 步不一一对应 team_patch 的阶段；3 个步骤作为子状态嵌入 |
| M2 | **每步产出工件** | 每个 ship-it 步骤必须产出可哈希、可绑定的工件 |
| M3 | **门控不跳级** | 任何步骤失败只能回退到**直接上游子状态** |
| M4 | **人类边界不变** | “human always merges”保留；INTEGRATING 的终点是 PR 已创建 + CI 绿 |
| M5 | **CI 走总线** | 任何 CI 调用是 L4 动作（`ci.trigger`） |
| M6 | **子状态聚合日志** | 子状态转换写 `team_internal` decision，聚合后进 2.G |

## 4. 逐步骤映射（9 步）

### 4.1 步骤 1：Intent → `PLANNING`

| 维度 | 映射 |
|---|---|
| **阶段** | `PLANNING` |
| **agent** | `planner` |
| **输入** | `PatchJob` |
| **输出** | `Intent` + `Plan` |
| **门控** | ① `Intent.acceptance_criteria` 非空；② `Plan.target_files` 非空且存在；③ 估算 diff ≤ `template.diff_size_cap`；④ `Plan.strategy ∈ {minimal, refactor, test_first}` |
| **失败** | `PlanRejected(reason)` → `JobResult(failed)` |
| **决策** | `team_internal: PLANNING→CODING` `{intent_hash, plan_hash, target_files, est_diff}` |

**`Intent` 工件：**

```
Intent {
  intent_id: ULID
  issue_ref: object_ref
  problem_statement: string
  acceptance_criteria: [string]
  out_of_scope: [string]
  constraints: {perf, security, compat}
  version: int
  hash: sha256
}
```

`Intent.acceptance_criteria` 是 `tester` 生成测试的唯一依据；`out_of_scope` 是 `reviewer` 拒绝 scope creep 的依据。

### 4.2 步骤 2：Rebase → `CODING.REBASING`

| 维度 | 映射 |
|---|---|
| **阶段** | `CODING` 子状态 `REBASING` |
| **agent** | `coder` + `planner`（冲突策略） |
| **输出** | `RebaseReport` |
| **转换** | `PLANNING → CODING.REBASING → CODING.EDITING` |
| **门控** | ① 冲突文件 ⊆ `Plan.target_files`；② rebase 后 `base_ref` = `main` 最新 commit；③ 无未解决冲突 |
| **失败** | 冲突超 `max_conflict_files`（默认 5）→ `HandoffRequest(team_review)`；rebase 失败 → 重试 1 次 |
| **资源锁** | `ship:rebase` + `repo:…:branch:main`（只读） |
| **决策** | `team_internal: REBASING→EDITING` `{base_sha, conflicts_resolved[], rebase_report_hash}` |

**`RebaseReport` 工件：** 见附录 A.3。

### 4.3 步骤 3：Review（预审）→ `REVIEWING.PRE_REVIEWING`

| 维度 | 映射 |
|---|---|
| **阶段** | `REVIEWING` 子状态 `PRE_REVIEWING` |
| **agent** | `reviewer`（Tech Lead，**与 coder 不同模型**） |
| **输出** | `PreReviewReport` |
| **转换** | `CODING.EDITING → REVIEWING.PRE_REVIEWING → TESTING`（或回 `CODING.EDITING`） |
| **门控** | ① `patch_hash` 匹配；② `verdict ≠ block`；③ scope 检查；④ `out_of_scope` 未触碰 |
| **失败** | `request_changes` → 回 `CODING.EDITING`；`block` → `FAILED`；`coder_round++`，超 `max_coder_rounds=3` → `HANDOFF(team_review)` |
| **双模型** | `reviewer.model_id ≠ coder.model_id` |
| **决策** | `team_internal: PRE_REVIEWING→TESTING` `{patch_hash, verdict, violations[], model_pair}` |

**`PreReviewReport` 工件：** 见附录 A.5。

**为什么预审在测试之前：** 测试贵（CI 时间 + token），预审便宜（一次 LLM 调用）。先预审过滤明显问题，再跑测试，符合 ship-it 的“Review → Test”顺序。

### 4.4 步骤 4：Test → `TESTING`

| 维度 | 映射 |
|---|---|
| **阶段** | `TESTING` |
| **agent** | `tester` |
| **输出** | `TestReport` |
| **门控** | ① `patch_hash` 匹配；② `passed = true`；③ `coverage_delta ≥ -0.02`；④ 无 `real_failure`（flaky 单独标记）；⑤ CI 在 `ci_timeout=15m` 内完成 |
| **失败** | `real_failure` → 回 `CODING.EDITING`；`timeout` → 重试 CI 1 次；`coverage_drop` → 回 `CODING.EDITING` |
| **CI** | 走总线 `ci.trigger`，action_key 幂等 |
| **决策** | `team_internal: TESTING→REVIEWING` `{patch_hash, passed, failures[], ci_run_id, coverage_delta}` |

**tier 映射：** prod → `full`；wip → `fast`。

**`TestReport` 工件：** 见附录 A.6。

### 4.5 步骤 5：Docs → `CODING.DOCUMENTING`

| 维度 | 映射 |
|---|---|
| **阶段** | `CODING` 子状态 `DOCUMENTING` |
| **agent** | `coder`（docs 子技能）或独立 `docs_agent` |
| **输出** | `DocsPatch` |
| **转换** | `TESTING → CODING.DOCUMENTING → REVIEWING.FINAL_REVIEWING` |
| **门控** | ① 公共 API/CLI 变更 → docs 必须更新；② `DocsPatch.diff_hash` 绑定主 `patch_hash`；③ 无拼写/链接检查错误 |
| **失败** | 文档缺失且公共 API 变更 → `block`；链接错误 → 自动修复后重试 1 次 |
| **决策** | `team_internal: TESTING→DOCUMENTING→FINAL_REVIEWING` `{docs_required, docs_patch_hash, links_checked}` |

**为什么 Docs 在 Test 之后：** 测试可能改变 API 表面，文档必须在测试稳定后更新。

**`DocsPatch` 工件：** 见附录 A.7。

### 4.6 步骤 6：Lint → `REVIEWING.FINAL_REVIEWING`

| 维度 | 映射 |
|---|---|
| **阶段** | `REVIEWING` 子状态 `FINAL_REVIEWING` |
| **agent** | `reviewer`（工具链 + LLM 二次确认） |
| **输出** | `LintReport` |
| **转换** | `DOCUMENTING → FINAL_REVIEWING → INTEGRATING.COMMITTING` |
| **门控** | ① lint 全绿；② 格式检查通过；③ SAST 无 `critical`；④ `patch_hash` 匹配 |
| **失败** | 格式错误 → 自动修复后重跑；SAST `critical` → `block` |
| **决策** | `team_internal: FINAL_REVIEWING→COMMITTING` `{lint_status, sast_findings[], auto_fixes_applied}` |

**`LintReport` 工件：** 见附录 A.8。

### 4.7 步骤 7：Commit → `INTEGRATING.COMMITTING`

| 维度 | 映射 |
|---|---|
| **阶段** | `INTEGRATING` 子状态 `COMMITTING` |
| **agent** | `integrator` |
| **输出** | `CommitRef` |
| **转换** | `FINAL_REVIEWING → COMMITTING → PR_OPENING` |
| **门控** | ① 上游工件哈希一致；② commit message 符合 Conventional Commits；③ 无 `Co-authored-by` 冲突；④ GPG 签名（若要求） |
| **失败** | 签名失败 → 重试 1 次；message 不合规 → 自动生成后重试；哈希不匹配 → `stale_input` |
| **决策** | `team_internal: COMMITTING→PR_OPENING` `{commit_sha, message_hash, signed}` |

**`CommitRef` 工件：** 见附录 A.9。

**关键约束：** `CommitRef.patch_hash` 必须等于当前 `Patch.diff_hash`。

### 4.8 步骤 8：PR → `INTEGRATING.PR_OPENING`

| 维度 | 映射 |
|---|---|
| **阶段** | `INTEGRATING` 子状态 `PR_OPENING` |
| **agent** | `integrator` |
| **输出** | `PR` |
| **转换** | `COMMITTING → PR_OPENING → AWAITING_CI` |
| **门控** | ① PR 模板齐全；② `Intent.acceptance_criteria` 映射到 checklist；③ 不自动合并；④ 风险 = `irreversible` → 触发审批 |
| **失败** | 模板缺失 → 自动补齐后重试；PR API 失败 → 重试 3 次；审批未通过 → `blocked_on_approval` |
| **决策** | `team_internal: PR_OPENING→AWAITING_CI` `{pr_number, pr_url, approval_id?}` |

**`PR` 工件：** 见附录 A.10。

**审批绑定：** `approval.context_hash = PR.body_hash + CommitRef.patch_hash`。

### 4.9 步骤 9：CI/Bots → `INTEGRATING.AWAITING_CI`

| 维度 | 映射 |
|---|---|
| **阶段** | `INTEGRATING` 子状态 `AWAITING_CI` |
| **agent** | `integrator` + 外部 bot |
| **输出** | `CIStatus` + 最终 `JobResult` |
| **转换** | `PR_OPENING → AWAITING_CI → SUCCEEDED`（或 `HANDOFF`/`FAILED`） |
| **门控** | ① CI 全绿；② bots 无 `block`；③ 无 merge conflict；④ 人类合并（不自动） |
| **失败** | CI 红 → 回 `CODING.EDITING`；bot `block` → 回 `FINAL_REVIEWING`；merge conflict → 回 `REBASING`；人类拒绝 → `FAILED` |
| **决策** | `team_internal: AWAITING_CI→SUCCEEDED` `{ci_status, bot_findings[], human_merge_sha}` |

**`CIStatus` 工件：** 见附录 A.11。

**关键约束：** `AWAITING_CI` 是唯一允许长时间等待的子状态；不占用 worker 槽位（`blocked_on_ci` 单独计数）。

## 5. 工件契约汇总

| 工件 | 产出步骤 | 绑定 | 下游消费者 |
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
| `PR` | 8 | `commit_sha` | `integrator`, 人类 |
| `CIStatus` | 9 | `head_sha` | `integrator`, 人类 |

**I14 不变量：** 任一工件被下游消费时，其绑定哈希必须匹配当前上游工件；否则返回 `stale_input`。

## 6. 状态机转换表

| 从 | 到 | 触发 | 工件 | 门控 |
|---|---|---|---|---|
| `RECEIVED` | `PLANNING` | 任务准入 | — | `required_capabilities` 匹配 |
| `PLANNING` | `CODING.REBASING` | `Plan` 有效 | `Intent`, `Plan` | 4 项门控 |
| `CODING.REBASING` | `CODING.EDITING` | rebase 成功 | `RebaseReport` | 冲突 ⊆ target_files |
| `CODING.EDITING` | `REVIEWING.PRE_REVIEWING` | patch 生成 | `Patch` | diff 合法、无 secret |
| `REVIEWING.PRE_REVIEWING` | `TESTING` | 预审通过 | `PreReviewReport` | verdict ≠ block |
| `REVIEWING.PRE_REVIEWING` | `CODING.EDITING` | 预审拒绝 | `PreReviewReport.violations` | `coder_round++` |
| `TESTING` | `CODING.EDITING` | 测试失败 | `TestReport.failures` | `coder_round++` |
| `TESTING` | `CODING.DOCUMENTING` | 测试通过 | `TestReport` | passed=true |
| `CODING.DOCUMENTING` | `REVIEWING.FINAL_REVIEWING` | docs 完成 | `DocsPatch` | 公共 API 已覆盖 |
| `REVIEWING.FINAL_REVIEWING` | `INTEGRATING.COMMITTING` | lint 通过 | `LintReport` | 无 critical |
| `REVIEWING.FINAL_REVIEWING` | `CODING.EDITING` | lint 失败 | `LintReport` | 自动修复后重试 |
| `INTEGRATING.COMMITTING` | `INTEGRATING.PR_OPENING` | commit 成功 | `CommitRef` | hash 绑定一致 |
| `INTEGRATING.PR_OPENING` | `INTEGRATING.AWAITING_CI` | PR 创建 | `PR` | 模板齐全 |
| `INTEGRATING.PR_OPENING` | `blocked_on_approval` | 风险=irreversible | `PR` | 2.F 审批 |
| `INTEGRATING.AWAITING_CI` | `SUCCEEDED` | CI 绿 + 人类合并 | `CIStatus` | 全绿 |
| `INTEGRATING.AWAITING_CI` | `CODING.EDITING` | CI 红 | `CIStatus.failures` | `coder_round++` |
| `INTEGRATING.AWAITING_CI` | `REVIEWING.FINAL_REVIEWING` | bot block | `CIStatus.bot_reviews` | — |
| `INTEGRATING.AWAITING_CI` | `CODING.REBASING` | merge conflict | `CIStatus` | — |
| 任意 | `HANDOFF` | 超轮次/超预算/内部 block | — | `max_handoffs` |
| 任意 | `FAILED` | 不可恢复 | — | 写 DLQ |

**回退上限：** `coder_round` 最多 3；超限 → `HANDOFF(team_review)` 或 `FAILED`。`rebase_retry` 最多 1。`ci_retry` 最多 1。

## 7. 决策日志新增阶段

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

**聚合规则：** 每条 `team_internal` 记录带 `job_id` + `correlation_id`；2.G 视图默认折叠为“阶段 + 结果”。

## 8. 失败与回退语义

| 失败类型 | 回退到 | 重试上限 | 终态 |
|---|---|---|---|
| `PlanRejected` | — | 0 | `FAILED` |
| `RebaseConflict > 5` | — | 0 | `HANDOFF(team_review)` |
| `RebaseFailed` | `CODING.REBASING` | 1 | `FAILED` |
| `PreReview block` | — | 0 | `FAILED` |
| `PreReview request_changes` | `CODING.EDITING` | 3 | `HANDOFF` |
| `TestReport.real_failure` | `CODING.EDITING` | 3 | `HANDOFF` |
| `TestReport.timeout` | `TESTING` | 1 | `FAILED` |
| `DocsMissing`（公共 API） | `CODING.EDITING` | 2 | `FAILED` |
| `LintCritical` | — | 0 | `FAILED` |
| `CommitSignFailed` | `COMMITTING` | 1 | `FAILED` |
| `PRTemplateMissing` | `PR_OPENING` | 1 | `FAILED` |
| `CI red` | `CODING.EDITING` | 3 | `HANDOFF` |
| `Bot block` | `FINAL_REVIEWING` | 2 | `FAILED` |
| `MergeConflict` | `CODING.REBASING` | 1 | `FAILED` |
| `HumanRejected` | — | 0 | `FAILED` |
| `BudgetExceeded` | — | 0 | `FAILED` |
| `StaleInput` | 最近有效状态 | 1 | `FAILED` |

**毒任务：** 同一 `job_id` 连续 2 次 `FAILED` → 进团队 DLQ + 全局 DLQ，标 `poison`。

## 9. 配置骨架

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

## 10. 验收标准

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 工件绑定 | 修改 `Patch` 后 `TestReport` 被拒（`stale_input`） |
| 2 | 信息隔离 | `coder` 看不到 issue 原文，只看到 `Plan` |
| 3 | 幂等 | 同一轮 `coder` 重试不产生新 diff |
| 4 | 预算隔离 | `coder` 超分配额不挪用 `planner` 的预算 |
| 5 | 回退上限 | 第 4 轮 `coder` 触发 `HANDOFF` 或 `FAILED` |
| 6 | 双模型审查 | `reviewer.model_id ≠ coder.model_id` |
| 7 | CI 走总线 | `tester` 调 CI 产生 `ci.trigger` trace + action_key |
| 8 | Rebase 锁 | 两个任务不能同时 rebase 同一分支 |
| 9 | Docs 强制 | 公共 API 变更未更新 docs → `block` |
| 10 | Lint 顺序 | lint 在 docs 之后运行，`patch_hash` 稳定 |
| 11 | Commit 绑定 | `CommitRef.patch_hash ≠ Patch.diff_hash` → 拒绝 |
| 12 | 不自动合并 | `PR` 创建后状态为 `AWAITING_CI`，不是 `SUCCEEDED` |
| 13 | 审批绑定 | `PR.body_hash` 变化 → 审批失效 |
| 14 | CI 阻塞不占槽 | `AWAITING_CI` 期间 worker 可接其他任务 |
| 15 | 毒任务隔离 | 连续失败 2 次进 DLQ |
| 16 | 重放安全 | `audit` 重放不重跑 agent |
| 17 | 决策链完整 | `correlation_id` 从 firewall 到 merge 可见 9 个子状态 |
| 18 | Autopilot 可观测 | autopilot 任务走同一总线，产生 `team_internal` 决策 |

## 11. 与整体架构的集成

| 机制 | 在 ship-it 映射中的体现 |
|---|---|
| **P3 边界** | 团队内部 agent 间同步 RPC；对外只走总线 |
| **2.A 重放** | `audit` 重放重建 9 个子状态，不重跑 agent |
| **2.B 变更账本** | `CommitRef` 和 `PR` 进账本；`push` compensatable，`merge` 不可逆 |
| **2.C 评分** | `job.team_budget_cap` 来自 `risk_score.cost_ratio` |
| **2.D 资源锁** | `ship:rebase` + `repo:…:branch:main` + `repo:…:pr:{n}` |
| **2.E 成本** | 按 `(template_id, agent_role)` 聚合 |
| **2.F 审批** | `PR` 触发审批；`context_hash = PR.body_hash + CommitRef.patch_hash` |
| **2.G 决策** | 9 个子状态 + 12 个 `reason_code` |
| **A-4.3 契约** | 只实现 `canHandle/capacity/health/execute/cancel` |
| **A-4.4 租约** | 子状态转换时刷新租约；`AWAITING_CI` 用长租约（TTL 30m） |
| **A-4.5 交接** | `HANDOFF(team_review)` 在 `coder_round` 超限时触发 |
| **I14 工件绑定** | 11 个工件全部带 `hash` |

## 12. 实施路径

### 阶段 1 — 只读观测（2 周）
- 加 `docs/report.md`（本文件）。
- 把 ship-it 9 步包装成 `team_internal` 决策记录，不改变行为。
- 注册 `team_code`、`team_review`、`team_autopilot` 三个团队 + 对应 `worker_class`。
- 验证：给定一个 PR，能回答“它经过了哪些子状态、每个子状态谁做了决策、为什么卡住”。

### 阶段 2 — 路由接管（2–4 周）
- 新任务走能力路由；旧任务走原路径；A/B 对比。
- 启用 `ship:rebase` 锁和 `repo:…:pr:{n}` 锁。
- 启用 `context_hash` 审批绑定（先对 `high`/`critical`）。

### 阶段 3 — 内部契约显性化（4–6 周）
- 把 ship-it 的 Review/Test/Lint 映射到 `PreReviewReport`/`TestReport`/`LintReport`，工件带哈希。
- 启用双模型审查（`coder=local-7b`, `reviewer=paid-mini`）。
- Autopilot 迁入 `team_autopilot` background-tier，走同一总线。

### 阶段 4 — 溢出与扩容（持续）
- 启用 spillback、熔断、公平份额。
- 根据决策日志调整 `route_score` 权重和鸽笼 cap。
- 按 `(template_id, agent_role)` 校准 2.E 成本估算。

---

# Part II — 端到端时序 + team_review 契约

## 13. 端到端时序图

### 13.1 总览（ASCII）

```
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────────┐   ┌────────────┐   ┌──────────┐
│ Webhook  │──►│ A-2      │──►│ 全局队列  │──►│ A-4.2 路由    │──►│ team_patch │──►│ 审批门   │
│ (L2)     │   │ Firewall │   │ (A-1)    │   │ (能力匹配)    │   │ (9 子状态)  │   │ (2.F)    │
└──────────┘   └──────────┘   └──────────┘   └──────┬───────┘   └─────┬──────┘   └────┬─────┘
                                                    │                 │                │
                                                    │                 ▼                │
                                                    │          ┌──────────────┐        │
                                                    │          │ team_review  │        │
                                                    │          │ (独立审查)    │        │
                                                    │          └──────┬───────┘        │
                                                    │                 │                │
                                                    │                 ▼                │
                                                    │          ┌──────────────┐        │
                                                    └─────────►│ 人类合并      │◄───────┘
                                                               │ (maintainer) │
                                                               └──────────────┘
```

### 13.2 阶段 A：入站与准入

```
Webhook (L2) ──► TypedEvent ──► L3 总线
                                   │
                                   ▼
                            A-2 Firewall
                            ├─ dedup_key = (source, object_ref, event_type, payload_hash, window_id)
                            ├─ HIT  → decision: firewall.reject(duplicate)
                            └─ MISS → persist key → A-1 全局队列
                                   │
                                   ▼
                            A-1 全局队列 (tier = critical | standard | background)
                                   │
                                   ▼
                            A-3 priority_score = 0.45×sla + 0.35×dep + 0.20×wait
                                   │
                                   ▼
                            A-4.2 route_team
                            ├─ 候选 = teams.filter(capabilities ⊇ required ∧ placement ∧ healthy ∧ depth<cap)
                            ├─ route_score = 0.40×least_loaded + 0.25×slo_slack + 0.20×cost + 0.10×affinity + 0.05×fair_share
                            └─ decision: route_team.routed {candidates, scores, chosen}
                                   │
                                   ▼
                            team_patch 鸽笼 (team_patch:standard)
```

**关键决策点：**

| 决策 | reason_code | 可观测字段 |
|---|---|---|
| 去重拒绝 | `firewall.duplicate` | `dedup_key, original_job_id` |
| 限流拒绝 | `firewall.rate_cap_exceeded` | `source_id, bucket_level` |
| 队列满 | `firewall.queue_full` | `queue_depth, cap` |
| 能力缺口 | `route_team.no_capable_team` | `candidates: []` |
| 路由成功 | `route_team.routed` | `chosen, route_score, fair_share` |

### 13.3 阶段 B：team_patch 9 子状态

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
TESTING ──► TestReport ──(ci.trigger 走总线)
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

### 13.4 阶段 C：handoff 到 team_review

触发条件（任一）：

| 触发 | reason_code |
|---|---|
| `coder_round > 3` | `handoff.coder_rounds_exceeded` |
| `rebase conflict > 5` | `handoff.conflict_overflow` |
| `PreReview.block` | `handoff.pre_review_block` |
| `risk_level = high/critical` | `handoff.risk_escalation` |
| `PR` 涉及 protected path | `handoff.protected_path` |
| `Intent` 含 `security` 标签 | `handoff.security_review_required` |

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
A-4.5 交接协议
├─ max_handoffs 检查 (默认 3)
├─ context_hash 校验 (diff_hash 匹配)
├─ budget_consumed 累加
└─ decision: handoff.accepted
   │
   ▼
team_review 鸽笼 (team_review:standard | team_review:critical)
```

## 14. CI 反馈循环

### 14.1 循环图

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  team_patch.TESTING                                          │
│       │                                                     │
│       ▼ ci.trigger (L4 动作，走总线)                          │
│  L3 总线 ──► L4 CI trigger ──► 外部 CI                       │
│       ▲                          │                          │
│       │                          ▼                          │
│       │                    ci.finished (系统事件)             │
│       │                          │                          │
│       └──────────────────────────┘                          │
│       │                                                     │
│       ▼                                                     │
│  team_patch.tester 解析 → TestReport                         │
│       │                                                     │
│       ├─ passed → CODING.DOCUMENTING                         │
│       ├─ real_failure → CODING.EDITING (coder_round++)       │
│       └─ timeout → 重试 1 次 → FAILED                         │
│                                                             │
│  team_patch.AWAITING_CI                                      │
│       │                                                     │
│       ▼ ci.status.poll (长租约 TTL 30m + 心跳)                │
│  CIStatus                                                    │
│       │                                                     │
│       ├─ all_green → 等待人类合并                             │
│       ├─ ci_red → CODING.EDITING                             │
│       ├─ bot_block → FINAL_REVIEWING                         │
│       └─ merge_conflict → CODING.REBASING                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 14.2 CI 事件契约

```
ci.finished {
  event_id, ci_run_id,
  job_id, patch_hash,
  status: success | failure | cancelled | timeout,
  checks: [{name, status, duration}],
  failures: [{test, error, stack_hash}],
  coverage_delta: float,
  flaky: [test_name]
}
```

**幂等：** `ci.finished` 可能重复投递；`tester` 用 `(ci_run_id, patch_hash)` 作为 action_key 去重。

### 14.3 反馈循环上限

| 循环 | 上限 | 超限动作 |
|---|---|---|
| `TESTING → CODING.EDITING → TESTING` | `max_coder_rounds = 3` | `HANDOFF(team_review)` |
| `AWAITING_CI → CODING.EDITING → …` | 同上 | 同上 |
| `AWAITING_CI → FINAL_REVIEWING → …` | `max_bot_rounds = 2` | `FAILED` |
| `AWAITING_CI → REBASING → …` | `max_rebase_retries = 1` | `FAILED` |

## 15. team_review 定位与边界

### 15.1 定位

| 维度 | 说明 |
|---|---|
| **是什么** | 独立的、多视角的代码审查团队 |
| **不是什么** | 不是 team_patch 的“加长版审查”，不是审批门，不是合并执行者 |
| **核心价值** | **独立性**：不同模型、不同上下文、不同视角 |
| **输入** | `handoff.requested` 的 `context_bundle` |
| **输出** | `ReviewVerdict`（approve / request_changes / block / escalate） |
| **终点** | 通过 → 审批门；拒绝 → 反馈 team_patch；阻断 → 人类介入 |

### 15.2 与 team_patch 的边界

| 维度 | team_patch | team_review |
|---|---|---|
| 职责 | 生成、修订、测试、提交 | 独立审查、风险评估、策略校验 |
| 模型 | coder = `local-7b` | 全部 reviewer ≠ coder 模型 |
| 上下文 | 读 `Plan` + 文件内容 | 读 `Intent` + `Patch` + 全部上游工件 |
| 预算 | 生成成本 | 审查成本 |
| 可否修改代码 | 是 | **否**（只读 + 建议） |
| 是否可 handoff 回 | 接收 review 反馈 | 发起 handoff 回 team_patch |

**I15：** team_review **不得修改工件**，只能产出 `ReviewVerdict` 和建议补丁（`SuggestedPatch`，可选）。

### 15.3 与审批门（2.F）的边界

| 维度 | team_review | 审批门（2.F） |
|---|---|---|
| 决策者 | agent | 人类（或 bot for low） |
| 依据 | 技术正确性、安全性、策略 | 风险等级、可逆性、预算 |
| 输出 | `ReviewVerdict` | `approval.granted/denied` |
| 时机 | `PR` 创建前后均可 | `PR` 创建后、合并前 |

**顺序：** team_review **先于**审批门。team_review `approve` 才进入审批门；`block` 直接终止。

## 16. team_review 角色与职责

| Agent | 职责 | 模型 | 预算份额 | 独立性要求 |
|---|---|---|---|---|
| `intake` | 校验 handoff、重建上下文、检查工件哈希 | 无（规则） | 0% | — |
| `correctness_reviewer` | 逻辑、边界、错误处理、测试覆盖 | `paid-mini` | 30% | ≠ coder |
| `security_reviewer` | SAST、密钥、供应链、权限、注入 | `paid-pro` 或专用安全模型 | 30% | ≠ coder，≠ correctness |
| `architecture_reviewer` | 设计、耦合、模式、可维护性 | `paid-mini` | 20% | ≠ coder |
| `policy_reviewer` | label 策略、ADR 触发、protected path、审批规则 | 无（规则 + 小模型） | 10% | — |
| `arbiter` | 聚合四路 verdict，决定最终结论 | `local-7b` | 10% | ≠ 所有 reviewer |

**总预算：** `team_review.budget_pct` 相对 job 总预算，默认 20%。

**四路审查并行：** `correctness`、`security`、`architecture`、`policy` 可并行执行；`arbiter` 等全部完成后聚合。

**信息隔离（I16）：** 每个 reviewer 只看自己需要的工件：

| Reviewer | 可见工件 | 不可见 |
|---|---|---|
| `correctness` | `Intent`, `Plan`, `Patch`, `TestReport` | `LintReport`, `PR` |
| `security` | `Intent`, `Patch`, `LintReport.sast`, 依赖变更 | `TestReport` 细节 |
| `architecture` | `Intent`, `Plan`, `Patch`, `DocsPatch` | `TestReport`, `LintReport` |
| `policy` | `Intent`, `PR.checklist`, `Plan.target_files`, repo 配置 | `Patch` 内容 |

## 17. team_review 状态机

```
                    ┌─────────────┐
                    │  INTAKE     │  校验 handoff、哈希、预算
                    └──────┬──────┘
                           │ 校验失败 → HANDOFF_REJECTED
                           ▼
                    ┌─────────────┐
                    │  REVIEWING  │  四路并行审查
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
   → 审批门           → team_patch      → 人类介入
   (2.F)             (coder 修订)        (escalated)
```

### 17.1 子状态转换表

| 从 | 到 | 触发 | 工件 |
|---|---|---|---|
| `INTAKE` | `REVIEWING` | 校验通过 | `HandoffContext` |
| `INTAKE` | `HANDOFF_REJECTED` | 哈希不匹配 / 预算超限 / 上下文缺失 | `RejectReport` |
| `REVIEWING` | `ARBITRATING` | 四路全部完成 | 四份 report |
| `ARBITRATING` | `APPROVED` | 四路无 `block`，且 ≥3 路 `approve` | `ReviewVerdict(approve)` |
| `ARBITRATING` | `REQUEST_CHANGES` | 任一路 `request_changes`，无 `block` | `ReviewVerdict(request_changes)` |
| `ARBITRATING` | `BLOCKED` | 任一路 `block` | `ReviewVerdict(block)` |
| `ARBITRATING` | `ESCALATED` | 结论冲突（2 approve / 2 block） | `ReviewVerdict(escalate)` |

### 17.2 仲裁规则（arbiter）

```
arbiter.aggregate(verdicts[4]):
  if any(v == block): return BLOCKED
  if all(v == approve): return APPROVED
  if count(approve) >= 3 and none(request_changes with severity=high):
      return APPROVED
  if count(approve) == 2 and count(block) == 2:
      return ESCALATED
  return REQUEST_CHANGES
```

**严重度加权：** `request_changes` 带 `severity ∈ {low, medium, high}`；`high` 的 `request_changes` 等同 `block` 处理。

## 18. team_review 工件契约

### 18.1 四路审查报告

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
  adr_required: bool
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

### 18.2 聚合结论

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
  suggested_patch: SuggestedPatch | null
  requires_human: bool
  model_pair: {coder, correctness, security, architecture, arbiter}
  hash: sha256
}

SuggestedPatch {
  base_patch_hash: sha256
  diff: unified_diff
  rationale: string
  author: reviewer_role
}
```

**I17：** `SuggestedPatch` 只能作为 `REQUEST_CHANGES` 的附件，**不能**被 team_patch 直接采纳为 `Patch`；coder 必须重新生成。

## 19. team_review 预算与独立性

### 19.1 预算分配

```
ReviewBudget {
  total_usd: job.team_budget_cap × 0.20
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

| 规则 | 说明 |
|---|---|
| 硬上限 | 任一 reviewer 超分配额 → 降级模型或返回 `request_changes(insufficient_review)` |
| 安全优先 | `security_reviewer` 超预算时**不降级**，改为 `ESCALATED` 到人类 |
| 跨 reviewer 挪用 | 仅 `arbiter` 可申请，写 `budget_realloc` decision |

### 19.2 独立性保障

| 保障 | 机制 |
|---|---|
| **模型独立** | `security_reviewer` 用 `paid-pro`，`correctness` 用 `paid-mini`，`arbiter` 用 `local-7b`，全部 ≠ coder 的 `local-7b` |
| **上下文独立** | 每个 reviewer 只看自己需要的工件（16 节信息隔离表） |
| **执行独立** | 四路并行，互不可见中间结论 |
| **历史独立** | `security_reviewer` 不读取 team_patch 的内部决策日志，只看工件 |
| **模型轮换** | 每周轮换一次 reviewer 模型对（`model_pair_rotation`） |
| **双盲抽样** | 5% 的 `APPROVED` 由人类盲审，与 agent 结论对比 |

**I18：** `ReviewVerdict.model_pair` 必须记录全部 5 个模型 ID；任两个相同 → 拒绝执行。

## 20. team_patch ↔ team_review 反馈协议

### 20.1 反馈流程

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
   ▼ A-4.5 校验 (max_handoffs, context_hash)
   │
   ▼ team_patch 鸽笼
   │
   ▼ CODING.EDITING (coder_round++，feedback = blocking_reasons 摘要)
```

### 20.2 反馈约束

| 约束 | 说明 |
|---|---|
| **轮次上限** | `max_review_rounds = 2`（第 3 次 review 直接 escalate） |
| **反馈摘要** | 只传 `blocking_reasons`（≤ 5 条）和 `suggested_patch.rationale`（≤ 200 字） |
| **哈希绑定** | 反馈绑定 `patch_hash`；coder 修订后旧反馈失效 |
| **不可跳过** | team_patch 不能“忽略” `block` 级反馈直接提交 |
| **升级路径** | 第 3 次 review 仍 `request_changes` → `ESCALATED` 到人类 |

### 20.3 反馈循环图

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
    ├── handoff.requested ────────►│  (第 2 轮)
    │                              ├── REVIEWING
    │◄──── handoff (approved) ─────│
    │                              │
    ▼                              │
审批门 (2.F)                        │
```

## 21. 审批门与合并

### 21.1 顺序

```
team_review.APPROVED
   │
   ▼
2.F 审批门
├─ risk_level = low    → auto-grant
├─ risk_level = medium → 1 人审批
├─ risk_level = high   → 1-2 人审批
└─ risk_level = critical → 2 人 + break-glass 事后复核
   │
   ▼ approval.granted (context_hash = ReviewVerdict.hash + CommitRef.patch_hash)
   │
   ▼ 人类合并 (human always merges)
   │
   ▼ mutation.committed (进 2.B 变更账本)
   │
   ▼ job SUCCEEDED
```

### 21.2 审批绑定

```
approval.context_hash = sha256(
    ReviewVerdict.hash
  + CommitRef.patch_hash
  + PR.body_hash
)
```

**失效条件：** 审批后任一哈希变化 → 审批失效，重新请求。

### 21.3 人类合并的职责

| 职责 | 说明 |
|---|---|
| 最终合并决策 | agent 不自动合并（`human_always_merges: true`） |
| 可查看完整链路 | 2.G 视图展示 firewall → route → team_patch → team_review → approval |
| 可拒绝 | `JobResult(failed, human_rejected)` |
| 可要求修改 | 触发 `handoff.requested` 回 team_patch |
| 可 break-glass | P0 场景，事后复核 |

## 22. 失败与升级语义

### 22.1 team_review 失败类型

| 失败 | 回退/升级 | 重试 |
|---|---|---|
| `INTAKE` 哈希不匹配 | `HANDOFF_REJECTED` → team_patch 重新生成 | 0 |
| `INTAKE` 预算超限 | `HANDOFF_REJECTED` → 人类 | 0 |
| reviewer 超时（默认 10m） | 重试 1 次 → `request_changes(insufficient_review)` | 1 |
| reviewer 预算耗尽 | 降级模型 → 仍耗尽则 `request_changes` | 1 |
| `security_reviewer` 预算耗尽 | **不降级**，直接 `ESCALATED` | 0 |
| 结论冲突（2/2） | `ESCALATED` | 0 |
| `arbiter` 崩溃 | 租约过期 → 任务重回鸽笼 | 按 A-4.4 |
| 连续 2 次 `ESCALATED` | 进 DLQ，标 `poison` | 0 |

### 22.2 升级路径

```
agent review → ESCALATED → 人类 reviewer → (同意/拒绝/要求修改)
                              │
                              ├─ 同意 → 审批门
                              ├─ 拒绝 → FAILED
                              └─ 要求修改 → handoff 回 team_patch
```

**SLA：** `ESCALATED` 后 4h 内人类必须响应；超时 → 升级到 on-call；24h 无响应 → 自动 `FAILED`。

### 22.3 毒任务

| 条件 | 动作 |
|---|---|
| 同一 `job_id` 连续 2 次 `ESCALATED` | 进 DLQ，标 `poison` |
| 同一 `patch_hash` 连续 3 次 `block` | 进 DLQ，`coder` 模型标记可疑 |
| team_review 连续 3 次 `INTAKE` 失败 | 团队熔断 `open` |

## 23. team_review 配置骨架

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
    approve_threshold:     3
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

## 24. team_review 验收标准

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 时序完整 | 给定 `correlation_id`，从 webhook 到 merge 可见 9 子状态 + team_review + 审批 |
| 2 | CI 反馈闭环 | `ci.finished` 事件回灌到 `TESTING` / `AWAITING_CI` |
| 3 | CI 幂等 | 重复 `ci.finished` 不产生重复 `TestReport` |
| 4 | 哈希绑定 | 修改 `Patch` 后 team_review `INTAKE` 拒绝（`stale_input`） |
| 5 | 信息隔离 | `correctness_reviewer` 看不到 `LintReport` |
| 6 | 模型多样性 | `ReviewVerdict.model_pair` 中任两个模型不同 |
| 7 | 并行审查 | 四路 reviewer 并行执行，总耗时 ≤ 最慢一路 + arbiter |
| 8 | 仲裁规则 | 2 approve / 2 block → `ESCALATED` |
| 9 | 反馈上限 | 第 3 次 review 仍 `request_changes` → `ESCALATED` |
| 10 | 安全不降级 | `security_reviewer` 超预算 → `ESCALATED` |
| 11 | 审批绑定 | `ReviewVerdict.hash` 变化 → 审批失效 |
| 12 | 人类合并 | `APPROVED` 后状态为“等待人类合并” |
| 13 | 升级 SLA | `ESCALATED` 后 4h 无响应 → 升级 on-call |
| 14 | 毒任务 | 连续 2 次 `ESCALATED` → DLQ |
| 15 | 重放安全 | `audit` 重放不重跑 reviewer |
| 16 | 决策链完整 | 2.G 视图可见 `team_review` 四路报告 + arbiter 结论 |
| 17 | 预算隔离 | `correctness` 超预算不挪用 `security` 的预算 |
| 18 | 反馈摘要 | team_patch 收到的 `feedback` ≤ 5 条 + 200 字 |

---

# Part III — reviewer prompt 契约 + 2.G team_review 呈现

## 25. Prompt 契约的设计原则

| # | 原则 | 含义 |
|---|---|---|
| R1 | **输入白名单** | 每个 reviewer 的 prompt 只注入自己的可见工件；不可见工件用 `[REDACTED]` 替代 |
| R2 | **输出结构化** | 输出必须是 JSON；解析失败 → `request_changes(parse_error)` |
| R3 | **评分可解释** | 每个 verdict 必须附带 `scoring` 对象；禁止“黑盒 approve” |
| R4 | **版本化** | 每个 prompt 带 `prompt_version`；`ReviewVerdict` 记录 `prompt_version` |
| R5 | **温度固定** | reviewer 温度固定 `0.1`（安全 reviewer `0.0`） |
| R6 | **禁止跨 reviewer 可见** | prompt 中不出现其他 reviewer 的结论 |
| R7 | **示例内嵌** | 每个 prompt 带 2–3 个 few-shot 示例 |
| R8 | **确定性优先** | 能规则判定的先走规则，LLM 只做语义判断 |

## 26. 通用 prompt 骨架

```
[SYSTEM]
You are {role_name}, an independent code reviewer on {team_review}.
You review ONE patch at a time. You do NOT modify code.
You output ONLY valid JSON matching the schema below.
Temperature is 0.1; be deterministic. If uncertain, choose request_changes, not approve.
Prompt version: {prompt_version}.

[CONTEXT]
intent: {Intent}
plan: {Plan}
patch: {Patch}
{visible_artifacts}

[ROLE_SECTION]
{reviewer 专属职责描述}

[TASK_SECTION]
{reviewer 专属检查清单}

[SCORING_RUBRIC]
{reviewer 专属评分标准}

[OUTPUT_SCHEMA]
{JSON schema}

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

**注入长度控制：** `patch.diff` 按文件分段注入；单文件超 500 行时只注入变更块 ±20 行上下文；总 token 上限 `reviewer.max_tokens = 16000`。

## 27. correctness_reviewer prompt 与评分

### 27.1 可见工件

`Intent`、`Plan`、`Patch`、`TestReport`。**不可见：** `LintReport`、`PR`、`DocsPatch`。

### 27.2 检查清单

| # | 检查项 | 判定 |
|---|---|---|
| C1 | `acceptance_criteria` 每条是否被覆盖 | 逐条映射 |
| C2 | 空值/边界/异常路径是否处理 | 看 diff |
| C3 | 错误是否被吞掉 | 看 diff |
| C4 | 并发/重入/幂等是否被破坏 | 看 diff |
| C5 | `coverage_delta` 是否与改动匹配 | 看 `TestReport` |
| C6 | `failures` 是否真的与本次改动无关 | 看 `failures` |
| C7 | 是否触碰 `out_of_scope` | 看 diff + `Intent` |
| C8 | 是否有“测试通过但断言错误”的模式 | 看 diff |

### 27.3 评分标准

```
correctness_score = 1.0
  − 0.30 × (未覆盖的 acceptance_criteria 条数 / 总条数)
  − 0.20 × (未处理的边界路径数 / 识别出的边界路径数)
  − 0.20 × (吞错误点数 / 识别出的错误点总数)
  − 0.15 × (coverage_delta < 0 ? 1 : 0)
  − 0.15 × (触碰 out_of_scope ? 1 : 0)
```

| `correctness_score` | verdict | severity |
|---|---|---|
| ≥ 0.85 | `approve` | low |
| 0.60–0.85 | `request_changes` | medium |
| < 0.60 | `request_changes` | high |
| 任一项为“安全相关逻辑错误” | `block` | high |

**安全相关逻辑错误**（触发 block）：认证/授权分支、加密调用、输入校验、资源释放。

### 27.4 输出示例

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "reviewer_model": "paid-mini",
  "logic_issues": [
    {"file": "src/parser.rs", "line": 42, "issue": "未处理空输入，unwrap() 会 panic", "severity": "high"},
    {"file": "src/parser.rs", "line": 88, "issue": "错误被 `let _ =` 吞掉", "severity": "medium"}
  ],
  "edge_cases_missed": ["input length = 0", "input contains non-UTF8"],
  "test_coverage_gaps": ["空输入路径无测试"],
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

## 28. security_reviewer prompt 与评分

### 28.1 可见工件

`Intent`、`Patch`、`LintReport.sast`、依赖变更。**不可见：** `TestReport` 细节、`PR`、`DocsPatch`。

### 28.2 检查清单

| # | 检查项 | 判定 |
|---|---|---|
| S1 | 硬编码密钥/token/密码（正则 + 熵 > 4.5） | 规则 + LLM 确认 |
| S2 | 命令注入 | 看 diff |
| S3 | SQL/NoSQL 注入 | 看 diff |
| S4 | 路径遍历 | 看 diff |
| S5 | 反序列化不安全 | 看 diff |
| S6 | 权限提升 | 看 diff |
| S7 | 供应链（新依赖未固定版本、已知 CVE） | 看依赖 diff + CVE DB |
| S8 | SSRF | 看 diff |
| S9 | 日志泄漏敏感信息 | 看 diff |
| S10 | 加密误用 | 看 diff |
| S11 | SAST `critical` 是否被修复或豁免 | 看 `LintReport.sast` |

### 28.3 评分标准

```
security_score = 1.0
  − 0.50 × (critical 发现数 > 0 ? 1 : 0)
  − 0.25 × (high 发现数 / max(high 识别数, 1))
  − 0.10 × (medium 发现数 / max(medium 识别数, 1))
  − 0.10 × (供应链风险等级 / 3)
  − 0.05 × (SAST 未修复 critical ? 1 : 0)
```

| `security_score` | verdict | severity |
|---|---|---|
| 1.0 且无任何发现 | `approve` | low |
| 0.80–1.0 且有 medium | `request_changes` | medium |
| 0.50–0.80 | `request_changes` | high |
| < 0.50 或任一 critical | `block` | high |

**安全 reviewer 的特殊规则：**

| 规则 | 说明 |
|---|---|
| `temperature = 0.0` | 完全确定性 |
| `no_downgrade: true` | 预算耗尽时不降级模型，直接 `ESCALATED` |
| 双模型交叉 | 关键路径（认证/加密）由 `paid-pro` + 专用安全模型各跑一次 |
| 规则优先 | S1/S6/S11 先走规则，命中直接 `block` |
| 不可豁免 | `block` 级发现不允许 arbiter 覆盖，只能人类 break-glass |

### 28.4 输出示例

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

## 29. architecture_reviewer prompt 与评分

### 29.1 可见工件

`Intent`、`Plan`、`Patch`、`DocsPatch`。**不可见：** `TestReport`、`LintReport`。

### 29.2 检查清单

| # | 检查项 | 判定 |
|---|---|---|
| A1 | 是否引入循环依赖 | 看 import diff |
| A2 | 是否破坏分层 | 看 diff |
| A3 | 是否重复造轮子 | 看 diff + `Plan` |
| A4 | 公共 API 变更是否更新 `DocsPatch` | 看 `DocsPatch` |
| A5 | 是否触发 ADR | 看 diff + 仓库 ADR 规则 |
| A6 | 命名/结构是否与既有代码一致 | 看 diff + 上下文 |
| A7 | 是否有“临时 hack”未标记 `TODO` | 看 diff |
| A8 | 配置/常量是否外置 | 看 diff |

### 29.3 评分标准

```
architecture_score = 1.0
  − 0.30 × (循环依赖新增 ? 1 : 0)
  − 0.20 × (分层破坏 ? 1 : 0)
  − 0.15 × (公共 API 变更未更新 DocsPatch ? 1 : 0)
  − 0.15 × (ADR 应触发未触发 ? 1 : 0)
  − 0.10 × (重复造轮子 ? 1 : 0)
  − 0.10 × (硬编码魔法值数 / max(识别数, 1))
```

| `architecture_score` | verdict | severity |
|---|---|---|
| ≥ 0.90 | `approve` | low |
| 0.70–0.90 | `request_changes` | medium |
| < 0.70 | `request_changes` | high |
| ADR 应触发未触发 + 影响执行模型 | `block` | high |

### 29.4 输出示例

```json
{
  "report_id": "01HX...",
  "patch_hash": "a3f9...",
  "reviewer_model": "paid-mini",
  "design_issues": [
    {"pattern": "layering", "issue": "handler 直接调用 db，跳过 service 层", "suggestion": "通过 service 层"}
  ],
  "coupling_concerns": ["新增 handler → db 的直接依赖"],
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

## 30. policy_reviewer prompt 与评分

### 30.1 可见工件

`Intent`、`Plan.target_files`、`PR.checklist`、repo 配置。**不可见：** `Patch` 内容。

**为什么 policy 不看 diff：** policy 判断的是“这个变更是否触发了某条治理规则”，依据是文件路径、label、checklist、目标文件，不是代码内容。

### 30.2 检查清单（大部分走规则）

| # | 检查项 | 判定方式 |
|---|---|---|
| P1 | 关联 issue 是否有必要 label | 规则 + LLM |
| P2 | 是否触碰 protected path | 规则 |
| P3 | 是否触发 ADR | 规则 |
| P4 | 是否触发审批 | 规则 + 2.F |
| P5 | `PR.checklist` 是否完整 | 规则 + LLM |
| P6 | commit message 是否符合 Conventional Commits | 规则 |
| P7 | 是否涉及 release 门控 | 规则 |
| P8 | 是否有 `needs-human` label 但未审批 | 规则 |

### 30.3 评分标准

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

### 30.4 输出示例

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

## 31. arbiter prompt 与聚合

### 31.1 可见工件

四路报告**的摘要**（不是全文）：每路的 `verdict`、`severity`、`scoring` 总分、`blocking_reasons` 前 3 条。**不可见：** 原始 diff、其他 reviewer 的完整报告。

### 31.2 职责

**聚合，不重新审查。** 判断依据是四路结论，不是代码本身。

### 31.3 聚合规则（规则优先，LLM 兜底）

```
arbiter.aggregate(reports):
  # 规则层（不调 LLM）
  if any(r.verdict == block): return BLOCKED
  if all(r.verdict == approve): return APPROVED
  if count(approve) >= 3 and no(request_changes with severity=high):
      return APPROVED
  if count(approve) == 2 and count(block) == 2:
      return ESCALATED
  # LLM 层（仅当规则无法判定）
  return llm_arbitrate(reports)
```

**LLM arbiter 的 prompt 约束：**

| 约束 | 说明 |
|---|---|
| 输入只有摘要 | 不给全文 diff，防止 arbiter 越权重审 |
| 输出只有 3 个值 | `request_changes` / `escalate` / `approve` |
| 必须引用 | 选择 `request_changes` 时必须引用具体 reviewer 的 `blocking_reasons` |
| 不允许新增发现 | arbiter 不能提出四路都没提的问题 |

### 31.4 输出示例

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
  "arbiter_reasoning": "correctness 和 architecture 均为 high severity request_changes，security 和 policy approve；按规则 3/4 不满足 approve 阈值，返回 request_changes。",
  "hash": "sha256"
}
```

## 32. 评分校准与盲审

### 32.1 校准回路

```
agent ReviewVerdict ──► 人类盲审样本 (5%) ──► 差异记录
                                                    │
                                                    ▼
                                          月度校准报告
                                                    │
                          ┌─────────────────────────┼─────────────────────────┐
                          ▼                         ▼                         ▼
                   prompt 调整              评分权重调整              model_pair 轮换
```

### 32.2 校准指标

| 指标 | 定义 | 目标 |
|---|---|---|
| **一致率** | 人类盲审与 agent 结论一致的比例 | ≥ 85% |
| **假阴性率** | agent `approve` 但人类 `block/request_changes` 的比例 | ≤ 5% |
| **假阳性率** | agent `block/request_changes` 但人类 `approve` 的比例 | ≤ 15% |
| **评分偏差** | agent `scoring` 总分与人类评分的平均差 | ≤ 0.10 |
| **四路独立性** | 四路结论完全相同的比例 | ≤ 60% |

**假阴性是最高优先级：** 漏掉问题比误报更危险。

### 32.3 盲审流程

```
1. 从 APPROVED 的 verdict 中随机抽 5%（按 reviewer 分层）
2. 人类 reviewer 不看 agent 结论，独立审查
3. 记录人类 verdict + scoring
4. 比对，写入 calibration_ledger
5. 月度汇总，触发调整
```

### 32.4 配置骨架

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

## 33. 2.G 决策视图：team_review 呈现

### 33.1 设计目标

| # | 目标 | 反例 |
|---|---|---|
| V1 | **一眼看懂结论** | 不要让人读完四份报告才知道 approve 还是 block |
| V2 | **冲突可定位** | 2 approve / 2 block 时，高亮冲突维度 |
| V3 | **扣分可解释** | 每个 verdict 展开后能看到 `scoring` 各维度 |
| V4 | **工件可追溯** | 每个报告链到 `patch_hash`、`prompt_version`、`model_id` |
| V5 | **不淹没主链路** | team_review 默认折叠为一行 |
| V6 | **人类操作可达** | ESCALATED 时，裁决按钮在 1 次点击内 |

### 33.2 折叠层级

```
Level 0: 主链路一行
  team_review  APPROVED  (4/4 approve, 12s)  ▸

Level 1: 四路摘要（展开后）
  team_review  APPROVED
  ├─ correctness   approve   score 0.92   ▸
  ├─ security      approve   score 1.00   ▸
  ├─ architecture  approve   score 0.95   ▸
  └─ policy        approve   score 1.00   ▸

Level 2: 单路详情（再展开）
  correctness   approve   score 0.92
  ├─ 检查项: 8/8 通过
  ├─ scoring: {acceptance: 1.0, edge: 1.0, error: 0.8, coverage: 1.0, scope: 1.0}
  ├─ 发现: 1 条 medium（src/parser.rs:88 错误被吞）
  ├─ model: paid-mini  prompt: v2.3
  └─ 报告: [查看完整 JSON]

Level 3: 原始工件
  → CorrectnessReport 全文 + patch_hash + hash
```

**默认展开 Level 0。** APPROVED 默认折叠；REQUEST_CHANGES / BLOCKED / ESCALATED 默认展开到 Level 1。

### 33.3 主链路中的呈现

```
01:20:03  firewall       admit           key=03514b
01:20:04  route_team     routed          chosen=team_patch score=0.81
01:20:05  team_patch     PLANNING→…      9 子状态（折叠）
01:22:10  team_patch     handoff         → team_review (coder_rounds_exceeded)
01:22:11  team_review    INTAKE          ctx_hash=a3f9 ✓
01:22:23  team_review    REVIEWING       4 路并行完成
01:22:24  team_review    APPROVED        (4/4, 13s)  ▸
01:22:25  approval       requested       risk=high approvers=2
01:22:40  approval       granted         by=alice,bob context_hash=b7c2
01:23:15  merge          committed       by=alice sha=def456
```

**关键信息密度：**

| 字段 | 为什么显示 |
|---|---|
| `ctx_hash ✓` | 一眼确认工件绑定没被篡改 |
| `4 路并行完成` | 确认没有 reviewer 超时/跳过 |
| `(4/4, 13s)` | 结论 + 投票数 + 耗时 |
| `▸` | 可展开标记 |

### 33.4 REQUEST_CHANGES 的呈现

```
01:22:24  team_review    REQUEST_CHANGES  (2/4, 13s)  ▾
          ├─ correctness   request_changes  high    ▾
          │    └─ src/parser.rs:42 未处理空输入，unwrap() 会 panic
          │    └─ 缺失测试: 空输入路径
          ├─ architecture  request_changes  high    ▾
          │    └─ handler 直接调用 db，跳过 service 层
          ├─ security      approve           —
          └─ policy        approve           —
```

### 33.5 BLOCKED 的呈现

```
01:22:24  team_review    BLOCKED  (1 block, 3 approve, 13s)  ▾
          ├─ security      block     critical  ▾
          │    └─ src/exec.rs:17 command_injection (SAST critical)
          │    └─ 规则命中: S2 命令注入
          ├─ correctness   approve   —
          ├─ architecture  approve   —
          └─ policy        approve   —
```

### 33.6 ESCALATED 的呈现

```
01:22:24  team_review    ESCALATED  (2 approve / 2 block, 13s)  ▾
          ├─ correctness   approve           —
          ├─ architecture  approve           —
          ├─ security      block     high    ▾
          │    └─ src/auth.rs:55 权限检查顺序错误（可能绕过）
          └─ policy        block     high    ▾
               └─ 触碰 protected path: .github/CODEOWNERS
          ┌─────────────────────────────────────────────┐
          │ 冲突: security 与 policy 均 block，但      │
          │ correctness 与 architecture 均 approve。    │
          │ 需要人类裁决。                              │
          │ [同意 block] [break-glass] [要求修改]       │
          └─────────────────────────────────────────────┘
```

### 33.7 审批门呈现

```
01:22:25  approval       requested  risk=high  approvers=2  ▾
          ├─ 待审批: alice (tech-lead), bob (security)
          ├─ context_hash: b7c2 (绑定 ReviewVerdict + CommitRef + PR)
          ├─ 超时: 4h 后升级, 24h 后拒绝
          └─ [查看 ReviewVerdict]
```

## 34. 冲突可视化与人类裁决

### 34.1 冲突矩阵

```
              corr   sec    arch   policy
correctness    —     ✓      ✓      ✓
security       ✓     —      ✓      ✗
architecture   ✓     ✓      —      ✓
policy         ✓     ✗      ✓      —
```

- `✓` = 两路结论一致
- `✗` = 两路结论冲突
- `—` = 对角线

### 34.2 人类裁决选项

| 选项 | 条件 | 动作 |
|---|---|---|
| **同意 block** | 任一路 block | `JobResult(failed, human_block)` |
| **break-glass** | 任一路 block | 记录 `mode: break_glass`，要求填写原因，24h 后复核 |
| **要求修改** | 任一路 request_changes | `handoff` 回 team_patch |
| **override approve** | 仅 ESCALATED | 记录 `mode: human_override`，审计高亮，不自动合并 |
| **重新审查** | 任一路结论可疑 | 触发新 `handoff` 到 team_review |

**override approve 的约束：**

- 仅 `ESCALATED` 状态可用；
- 必须填写原因（≥ 50 字）；
- 不自动合并，仍需走审批门 + 人类合并；
- 写 `decision: human_override`，审计高亮 30 天。

### 34.3 裁决决策记录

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

## 35. prompt 与视图验收标准

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 输入白名单 | 任一 reviewer 的 prompt 不含不可见工件 |
| 2 | 输出结构化 | 输出可解析为附录 D schema；解析失败 → `request_changes(parse_error)` |
| 3 | 评分可解释 | 任一 verdict 展开后可见 `scoring.components` |
| 4 | prompt 版本化 | `ReviewVerdict` 记录 4 个 `prompt_version` + arbiter |
| 5 | 温度固定 | reviewer `temperature ≤ 0.1`，security `= 0.0` |
| 6 | 规则优先 | protected path / label / 密钥模式命中时，规则先于 LLM |
| 7 | 安全不降级 | `security_reviewer` 超预算 → `ESCALATED` |
| 8 | 四路并行 | 总耗时 ≤ max(四路) + arbiter |
| 9 | 仲裁规则 | 2 approve / 2 block → `ESCALATED` |
| 10 | arbiter 不越权 | arbiter prompt 不含完整 diff；不新增发现 |
| 11 | 折叠层级 | APPROVED 默认 Level 0；其余默认 Level 1 |
| 12 | 冲突矩阵 | ESCALATED 时矩阵可见 |
| 13 | 裁决可达 | ESCALATED 时人类操作按钮 1 次点击可达 |
| 14 | override 约束 | `override_approve` 仅 ESCALATED 可用，原因 ≥ 50 字 |
| 15 | context_hash 链接 | 审批门 `context_hash` 可跳到 `ReviewVerdict` |
| 16 | 校准回路 | 盲审样本写入 `calibration_ledger` |
| 17 | 假阴性告警 | 假阴性率 > 5% 时该 reviewer `approve` 阈值自动上调 |
| 18 | 决策链完整 | 2.G 视图从 `handoff.requested` 到 `human_override` 全链路可见 |

---

# Part IV — calibration ledger + 2.G team_patch 折叠

## 36. Calibration Ledger 设计原则

| # | 原则 | 含义 |
|---|---|---|
| C1 | **样本不可变** | 一旦入 ledger，盲审样本与 agent verdict 都不可修改 |
| C2 | **双向可追溯** | 从 ledger 记录可追到 `verdict_id`、`reviewer`、`prompt_version`、`model_id`、`human_id` |
| C3 | **分层抽样** | 按 `(reviewer_role, verdict, severity)` 分层，保证每格有样本 |
| C4 | **指标可复算** | 每个指标带 `formula_version` 和 `window` |
| C5 | **动作有据** | 每次阈值调整必须引用具体 ledger 记录 |
| C6 | **回滚安全** | 阈值调整可回滚；回滚不删除 ledger |
| C7 | **假阴性优先** | 假阴性的权重是假阳性的 3 倍 |

## 37. Ledger schema

### 37.1 三种记录类型

| 类型 | 何时写 | 作用 |
|---|---|---|
| `sample` | 抽样时 | 记录“这个 verdict 被抽中了” |
| `blind_review` | 人类完成盲审 | 记录人类独立结论 + scoring |
| `comparison` | 两者都有后 | 记录一致/不一致、差异维度 |

### 37.2 `sample` 记录

```
sample_id        : ULID
tenant_id        : ...
verdict_id       : 指向 ReviewVerdict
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

### 37.3 `blind_review` 记录

```
blind_review_id  : ULID
sample_id        : ULID
human_id         : string
human_role       : tech-lead | security | maintainer
human_verdict    : approve | request_changes | block
human_severity   : low | medium | high
human_score      : float
human_findings   : [{file, line, issue, severity}]
human_reasoning  : string
reviewed_at      : ts
review_duration_min : int
```

### 37.4 `comparison` 记录

```
comparison_id    : ULID
sample_id        : ULID
agreement        : full | partial | none
verdict_match    : bool
severity_match   : bool
score_delta      : float
delta_direction  : agent_higher | agent_lower | equal
finding_overlap  : {overlap: int, agent_only: int, human_only: int}
classification   : true_positive | false_positive | false_negative
                 | true_negative | severity_mismatch | score_drift
compared_at      : ts
```

**`classification` 定义：**

| 分类 | 定义 |
|---|---|
| `true_positive` | agent 与人类都 `request_changes`/`block`，finding 重叠 ≥ 50% |
| `false_positive` | agent `request_changes`/`block`，人类 `approve` |
| `false_negative` | agent `approve`，人类 `request_changes`/`block` |
| `true_negative` | 都 `approve` |
| `severity_mismatch` | verdict 一致但 severity 不同 |
| `score_drift` | verdict 一致但 `|score_delta| > 0.15` |

## 38. 盲审样本生命周期

### 38.1 状态机

```
      ┌──────────┐
      │ SAMPLED  │
      └────┬─────┘
           ▼
      ┌──────────┐
      │ ASSIGNED │
      └────┬─────┘
           ▼
      ┌──────────┐
      │ REVIEWED │
      └────┬─────┘
           ▼
      ┌──────────┐
      │ COMPARED │
      └────┬─────┘
           ▼
      ┌──────────┐
      │AGGREGATED│
      └──────────┘

  ASSIGNED ──超时 7d──► EXPIRED（重新抽样）
```

### 38.2 抽样算法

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

| 参数 | 默认 | 说明 |
|---|---|---|
| `rate` | 0.05 | 基础抽样率 |
| `min_per_stratum` | 5 | 每层最少样本 |
| `window` | 当日 | 按天抽样 |
| `max_per_day` | 20 | 防止人类超载 |
| `incident_triggered` | 强制 100% | 事故相关的 verdict 强制全抽 |

### 38.3 分配与超时

| 步骤 | 规则 |
|---|---|
| 分配 | `security` reviewer → `security` 人类；其余 → `tech-lead` |
| 负载均衡 | 每人每日 ≤ `max_per_day / human_count` |
| 超时 | 7 天未提交 → `EXPIRED`，重新抽样 |
| 升级 | 同一 `verdict_id` 连续 2 次 `EXPIRED` → 升级到 `maintainer` |

## 39. 一致性指标计算

### 39.1 指标定义

| 指标 | 公式 | 窗口 | 目标 |
|---|---|---|---|
| **一致率** | `true_positive + true_negative / total_comparison` | 月度滚动 | ≥ 0.85 |
| **假阴性率** | `false_negative / (false_negative + true_positive)` | 月度滚动 | ≤ 0.05 |
| **假阳性率** | `false_positive / (false_positive + true_negative)` | 月度滚动 | ≤ 0.15 |
| **评分偏差** | `mean(|score_delta|)` | 月度滚动 | ≤ 0.10 |
| **严重度一致率** | `severity_match / total_comparison` | 月度滚动 | ≥ 0.80 |
| **四路独立性** | 四路 verdict 完全相同的比例 | 月度滚动 | ≤ 0.60 |
| **finding 重叠率** | `mean(overlap / (overlap + agent_only + human_only))` | 月度滚动 | ≥ 0.50 |

### 39.2 分层指标

每个指标同时按 `reviewer_role`、`agent_verdict`、`prompt_version`、`model_id`、`stratum` 分层。

### 39.3 告警规则

| 条件 | 动作 |
|---|---|
| `false_negative_rate > 0.05` | `raise_approve_threshold` |
| `false_negative_rate > 0.10` | `escalate_to_maintainer` + 暂停 auto-approve |
| `false_positive_rate > 0.15` | `lower_approve_threshold` |
| `score_bias > 0.10` | `recalibrate_weights` |
| `independence > 0.60` | `rotate_model_pair` |
| 任一 stratum 样本 < 5 | 扩大抽样率 1.5× |

## 40. 月度报告生成

### 40.1 生成流程

```
每月 1 日 02:00 UTC（cron-sweep，P2 tier）
  1. 拉取上月全部 comparison 记录
  2. 按指标 × 分层计算
  3. 与目标对比 → 生成告警列表
  4. 与上月对比 → 生成趋势
  5. 生成建议动作列表（不自动执行）
  6. 写 calibration_report 记录
  7. 推送到 L6（console + digest）
```

### 40.2 报告结构

```json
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
  "by_reviewer": {},
  "by_prompt_version": {},
  "by_model": {},
  "trends": {},
  "alerts": [],
  "recommended_actions": [],
  "requires_human_review": true
}
```

### 40.3 告警分级

| 级别 | 条件 | 动作 |
|---|---|---|
| `info` | 指标在目标内 | 仅记录 |
| `warn` | 接近阈值 | 报告高亮 |
| `critical` | 超阈值 | 推送 L6 + 建议动作 |
| `blocker` | 假阴性 > 0.10 或连续 2 月超阈值 | 暂停 auto-approve |

### 40.4 趋势分析

| 趋势 | 判定 |
|---|---|
| `improving` | 本月比上月改善 ≥ 5% |
| `stable` | 变化 < 5% |
| `degrading` | 恶化 ≥ 5% |
| `volatile` | 月度间波动 > 20% |

## 41. 自动调整动作

### 41.1 动作目录

| 动作 | 触发 | 影响范围 | 可回滚 |
|---|---|---|---|
| `raise_approve_threshold` | 假阴性超阈值 | 阈值 +0.05（上限 0.95） | 是 |
| `lower_approve_threshold` | 假阳性超阈值 | 阈值 −0.05（下限 0.75） | 是 |
| `recalibrate_weights` | 评分偏差超阈值 | scoring 权重调整 | 是 |
| `rotate_model_pair` | 独立性过低 | 轮换模型 | 是 |
| `freeze_prompt_version` | 新版本劣于旧版本 | 回滚 prompt | 是 |
| `expand_sampling` | 某层样本不足 | 抽样率 × 1.5 | 是 |
| `pause_auto_approve` | 假阴性 > 0.10 | `approve` 强制转 `request_changes` | 是 |
| `escalate_to_maintainer` | blocker | 推送人工决策 | 是 |

### 41.2 动作执行规则

```
1. 报告生成 recommended_actions（不自动执行）
2. 若动作标记 auto_executable: true → 自动执行，写 action_log
3. 若动作涉及阈值 → 需 maintainer 在 7 天内确认
   → 超时未确认 → 自动执行 + 告警
4. 每次执行写 decision: calibration_action
5. 执行后 30 天内，若指标未改善 → 自动回滚 + 升级
```

### 41.3 动作日志 schema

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
outcome          : {metric_before, metric_after, delta}
```

### 41.4 回滚规则

| 条件 | 动作 |
|---|---|
| 30 天内指标未改善（`delta < 5%`） | 自动回滚 |
| 30 天内指标恶化 | 立即回滚 + 告警 |
| 连续 2 次回滚同一动作 | 升级 maintainer，暂停自动调整 |

## 42. Ledger 存储与保留

| 方面 | 建议 |
|---|---|
| 存储 | append-only，与 decision 日志同库 |
| 保留 | 热 90 天；冷 ≥ 3 年 |
| 索引 | `sample_id`、`verdict_id`、`reviewer_role`、`stratum`、`prompt_version`、`model_id`、`compared_at` |
| 脱敏 | `human_findings` 含代码片段时走 L1 脱敏规则 |
| 量级估算 | 5% 抽样 × 1000 verdict/月 ≈ 50 samples/月 |
| 备份 | 与 decision 日志同备份策略 |

## 43. 2.G 视图中 team_patch 折叠层级

### 43.1 设计目标

| # | 目标 | 反例 |
|---|---|---|
| T1 | **9 子状态不淹没主链路** | 默认折叠为一行 |
| T2 | **循环可见** | `coder_round` 的多次回退要能一眼看出 |
| T3 | **失败点高亮** | 触发 handoff 的子状态必须高亮 |
| T4 | **工件可追溯** | 每个子状态链到对应工件哈希 |
| T5 | **与 team_review 对齐** | 折叠层级命名和交互一致 |
| T6 | **CI 等待不误导** | `AWAITING_CI` 的长时间等待要单独标注 |

### 43.2 折叠层级

```
Level 0: 主链路一行
  team_patch  SUCCEEDED  (9 子状态, 3 轮, 18m)  ▸

Level 1: 子状态摘要（展开后）
  team_patch  SUCCEEDED
  ├─ PLANNING              ✓  12s    ▸
  ├─ CODING.REBASING       ✓  8s     ▸
  ├─ CODING.EDITING        ↻  3 轮   ▸
  ├─ REVIEWING.PRE_REVIEW  ✓  4s     ▸
  ├─ TESTING               ✓  6m     ▸
  ├─ CODING.DOCUMENTING    ✓  15s    ▸
  ├─ REVIEWING.FINAL       ✓  3s     ▸
  ├─ INTEGRATING.COMMITTING✓  2s     ▸
  ├─ INTEGRATING.PR_OPENING✓  5s     ▸
  └─ INTEGRATING.AWAITING_CI ✓  11m (等待中 8m)  ▸

Level 2: 单子状态详情（再展开）
  CODING.EDITING  ↻ 3 轮
  ├─ Round 1: patch_hash=a1b2  → TESTING 失败 (2 real_failure)
  ├─ Round 2: patch_hash=c3d4  → PRE_REVIEW 拒绝 (1 high)
  ├─ Round 3: patch_hash=e5f6  → 通过
  ├─ model: local-7b  budget_used: $0.18 / $0.20
  └─ [查看每轮 Patch JSON]

Level 3: 原始工件
  → Patch (round 1/2/3) + TestReport + PreReviewReport 全文
```

## 44. Level 0–3 呈现细节

### 44.1 Level 0：主链路一行

```
01:20:05  team_patch   SUCCEEDED   (9 子状态, 3 轮, 18m)  ▸
```

| 字段 | 含义 |
|---|---|
| `9 子状态` | 走过的子状态数 |
| `3 轮` | `coder_round` 最大值 |
| `18m` | 总耗时（不含 `AWAITING_CI` 等待） |

### 44.2 Level 1：子状态摘要

```
01:20:05  team_patch   SUCCEEDED   ▾
          ├─ PLANNING               ✓  12s
          ├─ CODING.REBASING        ✓  8s
          ├─ CODING.EDITING         ↻  3 轮     ▾
          ├─ REVIEWING.PRE_REVIEWING✓  4s
          ├─ TESTING                ✓  6m
          ├─ CODING.DOCUMENTING     ✓  15s
          ├─ REVIEWING.FINAL_REVIEWING ✓ 3s
          ├─ INTEGRATING.COMMITTING ✓  2s
          ├─ INTEGRATING.PR_OPENING ✓  5s
          └─ INTEGRATING.AWAITING_CI ✓  11m (等待中 8m)
```

**符号语义：**

| 符号 | 含义 |
|---|---|
| `✓` | 通过，无回退 |
| `↻` | 有回退（`coder_round > 1`） |
| `✗` | 失败，触发回退或终止 |
| `⚠` | 通过但有警告 |
| `…` | 进行中 |
| `⏸` | 阻塞 |

### 44.3 Level 2：单子状态详情

```
CODING.EDITING  ↻ 3 轮  ▾
├─ Round 1  patch_hash=a1b2  → TESTING 失败 (2 real_failure)
│    └─ src/parser.rs:42 null check missing
│    └─ src/parser.rs:88 error swallowed
├─ Round 2  patch_hash=c3d4  → PRE_REVIEW 拒绝 (1 high)
│    └─ scope creep: touched src/config.rs (not in Plan.target_files)
├─ Round 3  patch_hash=e5f6  → 通过
├─ model: local-7b  prompt: coder-v3.1
├─ budget_used: $0.18 / $0.20  ▸
└─ [查看每轮 Patch JSON]
```

**budget 展开（Level 2.5）：**

```
budget_used: $0.18 / $0.20  ▾
├─ planner:   $0.02 / $0.03
├─ coder:     $0.12 / $0.09  ⚠ 超额（integrator 挪用 $0.03）
├─ tester:    $0.02 / $0.04
├─ reviewer:  $0.02 / $0.04
└─ integrator:$0.00 / $0.01
```

### 44.4 Level 3：原始工件

点击“查看每轮 Patch JSON”展开：

```json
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

## 45. 循环与回退的呈现

### 45.1 循环的三种呈现方式

| 方式 | 适用 | 优点 | 缺点 |
|---|---|---|---|
| **折叠轮次** | Level 1 | 紧凑 | 轮次多时仍占空间 |
| **时间线** | Level 2 | 直观看到顺序 | 占空间 |
| **Sankey 图** | Level 2（可选） | 看到流动 | 实现复杂 |

**推荐：Level 1 用折叠轮次（`↻ 3 轮`），Level 2 用时间线。**

### 45.2 时间线呈现

```
CODING.EDITING  ↻ 3 轮
时间线:
  01:20:18  Round 1  patch=a1b2  →  TESTING
  01:21:05  Round 1  ✗  TESTING 失败 (2 real_failure)
  01:21:06  Round 2  patch=c3d4  →  PRE_REVIEW
  01:21:20  Round 2  ✗  PRE_REVIEW 拒绝 (scope creep)
  01:21:21  Round 3  patch=e5f6  →  PRE_REVIEW
  01:21:25  Round 3  ✓  通过
```

### 45.3 回退原因聚合

```
回退原因:
├─ TESTING 失败: 2 次
│    ├─ null check missing (parser.rs:42)
│    └─ error swallowed (parser.rs:88)
└─ PRE_REVIEW 拒绝: 1 次
     └─ scope creep (config.rs)
```

### 45.4 超轮次呈现

```
CODING.EDITING  ↻ 4 轮  ✗ 超上限
├─ Round 1–3 ...
├─ Round 4  patch=g7h8  → TESTING 失败
└─ ⚠ coder_round > max_coder_rounds (3) → HANDOFF(team_review)
```

## 46. team_patch ↔ team_review 折叠对齐

### 46.1 统一交互

| 交互 | team_patch | team_review |
|---|---|---|
| 默认折叠 | `SUCCEEDED` → Level 0 | `APPROVED` → Level 0 |
| 默认展开 | `FAILED`/`HANDOFF` → Level 1 | `REQUEST_CHANGES`/`BLOCKED`/`ESCALATED` → Level 1 |
| 展开符号 | `▸` / `▾` | `▸` / `▾` |
| 状态符号 | `✓ ↻ ✗ ⚠ … ⏸` | `✓ ✗ ⚠ ⏸` |
| 原始工件入口 | “查看 JSON” | “查看 JSON” |
| 链到 decision | 每个子状态链到 `team_internal` decision | 每路链到 reviewer report |

### 46.2 主链路中的连续呈现

```
01:20:05  team_patch   SUCCEEDED   (9 子状态, 3 轮, 18m)  ▸
01:22:10  team_patch   handoff     → team_review (coder_rounds_exceeded)  ▸
01:22:11  team_review  INTAKE      ctx_hash=a3f9 ✓  ▸
01:22:24  team_review  APPROVED    (4/4, 13s)  ▸
01:22:25  approval     requested   risk=high  approvers=2  ▸
```

### 46.3 handoff 的呈现

```
01:22:10  team_patch   handoff   → team_review  ▾
          ├─ reason: coder_rounds_exceeded (4 > 3)
          ├─ context_bundle:
          │    ├─ patch_hash: e5f6...
          │    ├─ test_report: 2 次失败
          │    └─ budget_consumed: $0.22 / $0.25
          └─ [查看 team_review 记录]
```

## 47. Ledger 与折叠验收标准

### 47.1 Calibration Ledger

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 分层抽样 | 每个 `(reviewer, verdict, severity)` 层有 ≥ `min_per_stratum` 样本 |
| 2 | 样本不可变 | 尝试修改 `sample` 记录被拒 |
| 3 | 双向追溯 | 从 `comparison_id` 可追到 `verdict_id` → `prompt_version` → `model_id` |
| 4 | 指标可复算 | 给定 `formula_version` 和 `window`，历史指标可重算 |
| 5 | 假阴性高亮 | 月度报告中 `false_negative` 单独高亮，权重 3× |
| 6 | 动作有据 | 每个 `action` 带 `triggered_by.ledger_sample_ids` |
| 7 | 超时兜底 | 阈值调整 7 天未确认 → 自动执行 + 告警 |
| 8 | 回滚安全 | 30 天未改善 → 自动回滚 |
| 9 | incident 强制 | 事故相关 verdict 100% 进样本 |
| 10 | 过期重抽 | `EXPIRED` 样本重新抽样 |

### 47.2 2.G team_patch 折叠

| # | 检查 | 通过条件 |
|---|---|---|
| 11 | 默认折叠 | `SUCCEEDED` 默认 Level 0 |
| 12 | 循环可见 | `↻ 3 轮` 在 Level 1 可见 |
| 13 | 失败点高亮 | 每轮回退原因在 Level 2 内联显示 |
| 14 | CI 等待分离 | `AWAITING_CI` 的等待时间单独标注 |
| 15 | 预算透明 | `budget_used` 在 Level 2 可见，超额高亮 |
| 16 | 超轮次标记 | `↻ N 轮 ✗ 超上限` 红色高亮 |
| 17 | 与 team_review 对齐 | 折叠符号、状态符号、交互一致 |
| 18 | handoff 原因 | `handoff` 节点显示 `reason` + `context_bundle` 摘要 |
| 19 | 工件可追溯 | 每个子状态链到对应工件 JSON |
| 20 | 决策链完整 | 从 `firewall` 到 `merge` 全链路可见 |

---

# Part V — calibration ↔ decision 关联 + budget_realloc 呈现

## 48. 为什么需要关联查询

### 48.1 三类断链问题

| # | 问题 | 后果 |
|---|---|---|
| Q1 | 某条 `decision` 被抽样了吗？盲审结论是什么？ | 无法回答“这个 agent 决策后来被人类如何评价” |
| Q2 | 某个校准动作影响哪些具体决策？ | 无法回答“调整阈值后，哪些历史决策会被重新判定” |
| Q3 | 人类在 2.G 中看到一条决策，想知道“它是否被盲审过” | 运维体验断裂 |

### 48.2 设计目标

| # | 目标 | 含义 |
|---|---|---|
| L1 | **双向可追** | decision → ledger → action；action → ledger → decision |
| L2 | **不重复存储** | 关联键只存 ID |
| L3 | **查询 O(1) 或 O(log n)** | 通过索引 |
| L4 | **2.G 内联可见** | 不需要跳转外部工具 |
| L5 | **审计友好** | 关联关系本身也是 append-only |
| L6 | **跨租户隔离** | 查询强制带 `tenant_id` |

## 49. 关联键与连接路径

### 49.1 核心 ID 图

```
decision_id ────┬──► job_id ────┬──► verdict_id ────┬──► sample_id ────┬──► blind_review_id
                │               │                   │                  │
                │               │                   │                  └──► comparison_id
                │               │                   │
                │               │                   └──► prompt_version / model_id
                │               │
                │               └──► mutation_id ────► trace_log
                │
                └──► correlation_id ────► 全链路
```

### 49.2 连接字段表

| 从 | 到 | 连接字段 | 基数 |
|---|---|---|---|
| `decision` | `ReviewVerdict` | `decision.links.verdict_id` | 1:1 |
| `ReviewVerdict` | `sample` | `sample.verdict_id` | 1:0..1 |
| `sample` | `blind_review` | `blind_review.sample_id` | 1:0..1 |
| `sample` | `comparison` | `comparison.sample_id` | 1:0..1 |
| `comparison` | `calibration_report` | `report.summary.comparison_ids[]` | N:M |
| `calibration_action` | `sample` | `action.triggered_by.ledger_sample_ids[]` | N:M |
| `decision` | `decision` | `correlation_id` | N:M |

### 49.3 关联不变量

| # | 不变量 | 强制点 |
|---|---|---|
| L7 | 任一 `sample` 必须能追到 `verdict_id`，且 `verdict_id` 必须存在 | 写入时校验 |
| L8 | 任一 `comparison` 必须有对应的 `sample` 和 `blind_review` | 写入时校验 |
| L9 | 任一 `calibration_action.triggered_by.ledger_sample_ids` 必须全部存在 | 动作执行前校验 |
| L10 | `decision.links.verdict_id` 一旦写入不可改 | append-only |
| L11 | 跨租户查询必须带 `tenant_id` | 查询层强制 |

## 50. 双向查询模式

### 50.1 正向：decision → ledger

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
  8. return {sampled: true, sample, blind_review: blind, comparison, triggered_actions: actions}
```

### 50.2 反向：ledger → decision

```
query calibration_to_decisions(action_id):
  1. action = get_action(action_id)
  2. sample_ids = action.triggered_by.ledger_sample_ids
  3. samples = find_samples(sample_ids)
  4. verdict_ids = samples.map(s => s.verdict_id)
  5. decisions = find_decisions(verdict_id in verdict_ids)
  6. return {action, affected_samples: samples, affected_decisions: decisions}
```

### 50.3 链路：correlation → 全量关联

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

## 51. 索引与存储设计

### 51.1 索引表

| 索引 | 主键 | 用途 | 存储位置 |
|---|---|---|---|
| `idx_decision_verdict` | `(tenant_id, verdict_id) → decision_id` | decision → ledger 正向 | decision 库 |
| `idx_sample_verdict` | `(tenant_id, verdict_id) → sample_id` | verdict → sample | ledger 库 |
| `idx_sample_stratum` | `(tenant_id, stratum, sampled_at) → sample_id` | 抽样统计 | ledger 库 |
| `idx_comparison_sample` | `(tenant_id, sample_id) → comparison_id` | sample → comparison | ledger 库 |
| `idx_action_samples` | `(tenant_id, sample_id) → action_id[]` | sample → action（反向） | ledger 库 |
| `idx_decision_correlation` | `(tenant_id, correlation_id, ts) → decision_id` | 链路查询 | decision 库 |
| `idx_verdict_prompt` | `(tenant_id, prompt_version, compared_at) → verdict_id` | 版本对比 | ledger 库 |

### 51.2 为什么不建外键

| 原因 | 说明 |
|---|---|
| 两库分离 | decision 日志和 calibration_ledger 可能在不同存储 |
| append-only | 外键约束会阻止合法写入 |
| 性能 | 外键检查在写入热路径上增加延迟 |
| 一致性由不变量保证 | L7–L11 通过写入时校验 + 定期对账保证 |

### 51.3 定期对账

```
每日 03:00 UTC（cron-sweep，P2 tier）:
  1. 检查所有 sample.verdict_id 在 decision 库中存在
  2. 检查所有 comparison.sample_id 在 ledger 中存在
  3. 检查所有 action.triggered_by.ledger_sample_ids 存在
  4. 不一致 → 写 reconciliation_alert，不自动修复
  5. 写对账报告到 L6
```

## 52. 典型查询用例

### 52.1 运维：这条决策为什么被重新判定？

```
输入: decision_id = 01HD...
输出:
  sampled: true (incident_triggered)
  blind_review: alice, request_changes, high
  comparison: false_negative
  triggered_actions: [raise_approve_threshold (01HA...)]
  建议: 查看 alice 的 human_findings
```

### 52.2 校准：这个动作影响了哪些历史决策？

```
输入: action_id = 01HA...
输出:
  affected_samples: 3 条 false_negative
  affected_decisions: 3 条 APPROVED 决策
  这些决策的 correlation_id: [...]
```

### 52.3 审计：某 reviewer 的 approve 是否都被盲审过？

```
输入: reviewer_role = security, period = 2024-12
输出:
  total_approve_decisions: 240
  sampled: 12 (5%)
  blind_reviewed: 11
  expired: 1
  覆盖率: 4.58%
  告警: 建议扩大抽样
```

### 52.4 调试：为什么这个 prompt 版本被回滚？

```
输入: prompt_version = corr-v2.3
输出:
  comparisons: 35
  agreement: 0.78
  false_negative: 0.08
  triggered_actions: [freeze_prompt_version]
  回滚依据: 8 条 false_negative 样本
```

## 53. 2.G 视图中的关联呈现

### 53.1 决策节点内联徽章

```
01:22:24  team_review  APPROVED  (4/4, 13s)  [🔍 已盲审]  ▸
```

| 徽章 | 含义 | 颜色 |
|---|---|---|
| `🔍 已盲审` | 被抽样 + 人类已审 | 蓝色 |
| `🔍 待盲审` | 被抽样，人类未审 | 灰色 |
| `🔍 假阴性` | agent 漏报 | 红色 |
| `🔍 假阳性` | agent 误报 | 橙色 |
| `🔍 一致` | 盲审结论一致 | 绿色 |
| 无徽章 | 未被抽样 | — |

### 53.2 展开后的关联区

```
01:22:24  team_review  APPROVED  (4/4, 13s)  [🔍 假阴性]  ▾
          ├─ correctness   approve  ▸
          ├─ security      approve  ▸
          ├─ architecture  approve  ▸
          ├─ policy        approve  ▸
          └─ 校准关联  ▾
               ├─ 抽样: stratum_fill, 2024-12-10T03:00Z
               ├─ 盲审: alice, request_changes (high), 2024-12-11T10:00Z
               ├─ 比对: false_negative, score_delta=-0.15
               ├─ 触发动作: raise_approve_threshold (2025-01-08)
               └─ [查看人类 findings]
```

### 53.3 徽章点击行为

| 点击 | 行为 |
|---|---|
| `🔍 假阴性` | 展开到“校准关联”区 |
| `[查看人类 findings]` | 弹窗显示 `human_findings` + `human_reasoning` |
| `[查看触发动作]` | 跳转到校准动作详情 |

### 53.4 链路视图中的校准标记

```
┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
  01:22:24  team_review  APPROVED  [🔍 假阴性]  ▸
  2024-12-11  blind_review  request_changes  ▸
  2025-01-08  calibration_action  raise_threshold  ▸
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

## 54. budget_realloc 何时发生

### 54.1 触发条件

| 条件 | 触发者 | 说明 |
|---|---|---|
| `coder` 超分配额且仍需修订 | `integrator` | 最常见 |
| `tester` CI 超时重试 | `integrator` | CI 重试消耗额外预算 |
| `reviewer` 需二次审查 | `arbiter` | 仅 team_review 内 |
| `planner` 需拆分计划 | `integrator` | 计划过大需重新规划 |
| `security_reviewer` 超预算 | **不可挪用** | 直接 `ESCALATED` |

### 54.2 挪用规则

| 规则 | 说明 |
|---|---|
| **上限** | 单次挪用 ≤ 被挪用方剩余的 50% |
| **上限** | 累计挪用 ≤ `job.team_budget_cap × 0.10`（预留池） |
| **顺序** | 优先从 `integrator` → `planner` → `reviewer` → `tester` 挪用 |
| **禁止** | 不可从 `security_reviewer` 挪用 |
| **审批** | 挪用 > `0.05 USD` 或 > 总预算 10% 时需 `integrator` 写 reason |
| **审计** | 每次挪用写 `decision: budget_realloc` |
| **回滚** | 任务失败时，挪用金额退回原 agent（仅记录，不实际退钱） |

### 54.3 挪用决策流程

```
integrator 检测 coder 超支:
  1. 计算缺口 = coder.allocated − coder.used
  2. 检查预留池剩余 = reserve_pct × job.team_budget_cap − 已挪用
  3. 若缺口 ≤ 预留池: 从预留池挪用
  4. 否则: 按顺序检查其他 agent 剩余
  5. 写 decision: budget_realloc {from, to, amount, reason, remaining_pool_after}
  6. 若无法挪用: coder 降级模型 或 JobResult(failed, budget_exceeded)
```

## 55. budget_realloc decision schema

### 55.1 记录字段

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