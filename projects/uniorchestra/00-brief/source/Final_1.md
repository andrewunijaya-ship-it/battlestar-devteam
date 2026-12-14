# Report: Mapping `battlestar-devteam` Ship-it → `team_patch`

> **Scope.** 把 `battlestar-devteam` 仓库的 9 步 ship-it 流水线（Intent → Rebase → Review → Test → Docs → Lint → Commit → PR → CI/Bots）逐步映射到前文定义的 `team_patch` 内部状态机与 agent 契约。目标是：**不推倒仓库现有流程，而是把它显性化、可路由、可门控、可审计**。
>
> **Assumptions.** 仓库具体实现细节以公开文档/README 为准；本文对每个 ship-it 步骤的“内部行为”描述基于该流程的标准语义（intent 确认、rebase 到 main、review `<sha>..HEAD`、tier 化 test、docs 更新、lint、commit、PR 创建、CI/bots 反馈）。若仓库实际行为有差异，映射表可局部调整，但**契约形状**不变。

---

## 目录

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
- [附录 A：工件 schema](#附录-a工件-schema)
- [附录 B：事件目录](#附录-b事件目录)
- [附录 C：术语表](#附录-c术语表)

---

## 1. 执行摘要

| 项目 | 结论 |
|---|---|
| **映射结果** | 9 个 ship-it 步骤全部可映射到 `team_patch` 的 5 个阶段（PLANNING / CODING / TESTING / REVIEWING / INTEGRATING），其中 3 个步骤（Rebase、Docs、Commit）是**嵌入型子步骤**，不引入新阶段 |
| **新增状态** | `REBASING`、`DOCUMENTING` 作为 CODING 的子状态；`PRE_REVIEWING` 作为 REVIEWING 的子状态；`COMMITTING`、`AWAITING_CI` 作为 INTEGRATING 的子状态 |
| **新增工件** | `Intent`、`RebaseReport`、`PreReviewReport`、`DocsPatch`、`LintReport`、`CommitRef`、`CIStatus` |
| **关键不变量** | 工件哈希绑定（I14）、双模型审查、human-always-merges、context_hash 审批、溢出不丢弃（I11） |
| **改造量** | 0 行 L3/L4 改动；L5 新增 `route_team` 决策；team_patch 内部由 5 agent 扩为 5 agent + 3 子状态；battlestar-devteam 仓库本身只需加 `docs/report.md` 与配置 |
| **风险** | Autopilot 迁入 background-tier 需要灰度；双模型审查增加成本约 15%；`ship:rebase` 锁可能降低并发 |

---

## 2. 参考上下文

### 2.1 ship-it 流水线（battlestar-devteam）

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

### 2.2 team_patch（前文定义）

```
RECEIVED → PLANNING → CODING → TESTING → REVIEWING → INTEGRATING → SUCCEEDED
                                   ↑          │            │
                                   └──────────┘            └→ HANDOFF
```

五个 agent：`planner`、`coder`、`tester`、`reviewer`、`integrator`；工件不可变、带 `plan_hash`/`patch_hash` 绑定；预算硬隔离；对外只暴露 `TeamExecutor` 三方法。

---

## 3. 映射原则

| # | 原则 | 含义 |
|---|---|---|
| M1 | **阶段收敛，子状态展开** | ship-it 的 9 步不一一对应 team_patch 的阶段；3 个步骤作为子状态嵌入，避免状态机爆炸 |
| M2 | **每步产出工件** | 每个 ship-it 步骤必须产出可哈希、可绑定的工件，否则不可审计 |
| M3 | **门控不跳级** | 任何步骤失败只能回退到**直接上游子状态**，不能跨阶段跳 |
| M4 | **人类边界不变** | “human always merges”保留；INTEGRATING 的终点是 PR 已创建 + CI 绿，不是合并 |
| M5 | **CI 走总线** | 任何 CI 调用是 L4 动作（`ci.trigger`），不直接调 API，保证 trace + 幂等键 |
| M6 | **子状态聚合日志** | 子状态转换写 `team_internal` decision，聚合后进 2.G，避免日志爆炸 |

---

## 4. 逐步骤映射（9 步）

### 步骤 1：Intent → `PLANNING`

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `PLANNING` |
| **负责 agent** | `planner`（PM/BA agent 或 Tech Lead agent） |
| **输入** | `PatchJob`（含 issue 原文、repo 上下文、`required_capabilities`） |
| **输出工件** | `Intent` + `Plan` |
| **子状态** | 无（PLANNING 本身即入口） |
| **门控** | ① `Intent.acceptance_criteria` 非空；② `Plan.target_files` 非空且在 repo 中存在；③ 估算 diff ≤ `template.diff_size_cap`；④ `Plan.strategy ∈ {minimal, refactor, test_first}` |
| **失败动作** | `PlanRejected(reason)` → `JobResult(failed)`，不重试（planner 重试上限 1 次仅对 token 裁剪） |
| **决策日志** | `team_internal: PLANNING→CODING` `{intent_hash, plan_hash, target_files, est_diff}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Intent` 确认；battlestar-devteam 的 PM/BA agent 输出人工审查矩阵在此生效 |

**`Intent` 工件（新增）：**

```
Intent {
  intent_id: ULID
  issue_ref: object_ref
  problem_statement: string        // 为什么改
  acceptance_criteria: [string]    // 验收标准
  out_of_scope: [string]           // 明确不做什么
  constraints: {perf, security, compat}
  version: int
  hash: sha256
}
```

**关键约束：** `Intent.acceptance_criteria` 是 `tester` 生成测试的**唯一依据**；`out_of_scope` 是 `reviewer` 拒绝 scope creep 的依据。

---

### 步骤 2：Rebase → `CODING.REBASING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `CODING` 的子状态 `REBASING` |
| **负责 agent** | `coder`（DevOps 子技能）+ `planner`（冲突策略确认） |
| **输入** | `Plan` + 当前分支 + `main` HEAD |
| **输出工件** | `RebaseReport` |
| **子状态转换** | `PLANNING → CODING.REBASING → CODING.EDITING` |
| **门控** | ① 冲突文件 ⊆ `Plan.target_files`（否则回 PLANNING 扩 plan）；② rebase 后 `base_ref` = `main` 最新 commit；③ 无未解决冲突标记 |
| **失败动作** | 冲突超 `max_conflict_files`（默认 5）→ `HandoffRequest(team_review)` 或失败；rebase 失败 → 回 `REBASING` 重试 1 次 |
| **资源锁** | `ship:rebase`（互斥）+ `repo:…:branch:main`（只读检查） |
| **决策日志** | `team_internal: REBASING→EDITING` `{base_sha, conflicts_resolved[], rebase_report_hash}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Rebase`；battlestar-devteam 的 `ship:rebase` 锁在此生效 |

**`RebaseReport` 工件（新增）：**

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

**为什么是子状态而非独立阶段：** rebase 是 coder 的**准备动作**，不产出可交付工件；把它独立成阶段会让状态机多一个无意义节点。子状态保留可观测性，同时不增加阶段数。

---

### 步骤 3：Review（预审）→ `REVIEWING.PRE_REVIEWING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `REVIEWING` 的子状态 `PRE_REVIEWING` |
| **负责 agent** | `reviewer`（Tech Lead agent，**与 coder 不同模型**） |
| **输入** | `Plan` + `Patch`（草稿） + `Intent.acceptance_criteria` |
| **输出工件** | `PreReviewReport` |
| **子状态转换** | `CODING.EDITING → REVIEWING.PRE_REVIEWING → TESTING`（或回 `CODING.EDITING`） |
| **门控** | ① `patch_hash` 匹配；② `PreReviewReport.verdict ≠ block`；③ scope 检查：修改文件 ⊆ `Plan.target_files`；④ `Intent.out_of_scope` 未被触碰 |
| **失败动作** | `request_changes` → 回 `CODING.EDITING` 带 `violations[]`；`block` → `JobResult(failed)`；`coder_round++`，超 `max_coder_rounds=3` → `HANDOFF(team_review)` |
| **双模型** | `reviewer.model_id ≠ coder.model_id`；记录 `model_pair` |
| **决策日志** | `team_internal: PRE_REVIEWING→TESTING` `{patch_hash, verdict, violations[], model_pair}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Review`；battlestar-devteam 的“correctness + taste”审查在此落地 |

**`PreReviewReport` 工件（新增）：**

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

**为什么预审在测试之前：** 测试贵（CI 时间 + token），预审便宜（一次 LLM 调用）。先预审过滤明显问题，再跑测试，符合 ship-it 的“Review → Test”顺序，也符合成本优化。

---

### 步骤 4：Test → `TESTING`

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `TESTING` |
| **负责 agent** | `tester`（QA agent） |
| **输入** | `Patch` + `PreReviewReport` + `Intent.acceptance_criteria` |
| **输出工件** | `TestReport` |
| **子状态** | 无（TESTING 本身即阶段） |
| **门控** | ① `TestReport.patch_hash` 匹配；② `passed = true`；③ `coverage_delta ≥ -0.02`；④ 无 `real_failure`（flaky 单独标记）；⑤ CI 在 `ci_timeout=15m` 内完成 |
| **失败动作** | `real_failure` → 回 `CODING.EDITING` 带 `failures[]`；`timeout` → 重试 CI 1 次；`coverage_drop` → 回 `CODING.EDITING`；flaky → 标记后继续 |
| **CI 调用** | 走总线 `ci.trigger`，产生 action_key，trace 记录 |
| **决策日志** | `team_internal: TESTING→REVIEWING` `{patch_hash, passed, failures[], ci_run_id, coverage_delta}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Test`；battlestar-devteam 的 prod/wip tier 在此由 `template.test_tier` 决定 |

**`TestReport` 工件：** 见附录 A。

**tier 映射：**

| battlestar-devteam tier | `template.test_tier` | tester 行为 |
|---|---|---|
| prod | `full` | 必须跑全量；`ci_timeout` 15m |
| wip | `fast` | 只跑受影响模块；`ci_timeout` 5m，超时标 flaky 继续 |

---

### 步骤 5：Docs → `CODING.DOCUMENTING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `CODING` 的子状态 `DOCUMENTING`（与 `EDITING` 并行/串行均可） |
| **负责 agent** | `coder`（docs 子技能）或独立 `docs_agent`（若注册） |
| **输入** | `Patch` + `Plan` + repo 文档约定 |
| **输出工件** | `DocsPatch`（可合并进 `Patch`，也可独立） |
| **子状态转换** | `TESTING → CODING.DOCUMENTING → REVIEWING.FINAL_REVIEWING`（见注） |
| **门控** | ① 若 `Patch` 触碰公共 API/CLI → docs 必须更新；② `DocsPatch.diff_hash` 绑定主 `patch_hash`；③ 无拼写/链接检查错误 |
| **失败动作** | 文档缺失且公共 API 变更 → `block`（回 `CODING.EDITING`）；链接错误 → 自动修复后重试 1 次 |
| **决策日志** | `team_internal: TESTING→DOCUMENTING→FINAL_REVIEWING` `{docs_required, docs_patch_hash, links_checked}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Docs`；battlestar-devteam 的 CHANGELOG/README 更新在此强制 |

**为什么 Docs 在 Test 之后：** 测试可能改变 API 表面（例如修复导致签名变化），文档必须在测试稳定后更新，否则会基于旧签名写文档。这与 ship-it 的“Test → Docs”顺序一致。

**`DocsPatch` 工件（新增）：**

```
DocsPatch {
  docs_patch_id: ULID
  main_patch_hash: sha256       // 绑定主补丁
  files: [{path, change_type}]
  links_checked: int
  public_api_touched: bool
  hash: sha256
}
```

---

### 步骤 6：Lint → `REVIEWING.FINAL_REVIEWING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `REVIEWING` 的子状态 `FINAL_REVIEWING`（与预审分离） |
| **负责 agent** | `reviewer`（工具链 + LLM 二次确认） |
| **输入** | `Patch` + `TestReport` + `DocsPatch` |
| **输出工件** | `LintReport` |
| **子状态转换** | `DOCUMENTING → FINAL_REVIEWING → INTEGRATING.COMMITTING` |
| **门控** | ① lint 全绿；② 格式检查通过；③ 安全扫描（SAST）无 `critical`；④ `LintReport.patch_hash` 匹配 |
| **失败动作** | 格式错误 → 自动修复（`coder` 执行 `format` 动作）后重跑；SAST `critical` → `block`，`JobResult(failed, security_block)` |
| **决策日志** | `team_internal: FINAL_REVIEWING→COMMITTING` `{lint_status, sast_findings[], auto_fixes_applied}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Lint`；battlestar-devteam 的 lint 工具在此挂载 |

**`LintReport` 工件（新增）：**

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

**为什么 Lint 在最终审查而非预审：** lint 依赖最终 diff（含 docs），且格式自动修复会改 diff；放在预审之前会导致 `patch_hash` 反复变化。放在最终审查，hash 稳定，审查一次到位。

---

### 步骤 7：Commit → `INTEGRATING.COMMITTING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `INTEGRATING` 的子状态 `COMMITTING` |
| **负责 agent** | `integrator`（DevOps agent） |
| **输入** | 全部工件（`Plan`、`Patch`、`TestReport`、`DocsPatch`、`LintReport`） |
| **输出工件** | `CommitRef` |
| **子状态转换** | `FINAL_REVIEWING → COMMITTING → PR_OPENING` |
| **门控** | ① 所有上游工件 `hash` 绑定一致；② commit message 符合仓库约定（Conventional Commits）；③ 无 `Co-authored-by` 冲突；④ 签名（若仓库要求 GPG） |
| **失败动作** | 签名失败 → 重试 1 次；message 不合规 → 自动生成后重试；工件 hash 不匹配 → `stale_input` 回 `FINAL_REVIEWING` |
| **决策日志** | `team_internal: COMMITTING→PR_OPENING` `{commit_sha, message_hash, signed}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `Commit`；battlestar-devteam 的 “AI-generated commit message” 政策在此生效 |

**`CommitRef` 工件（新增）：**

```
CommitRef {
  commit_sha: string
  parent_sha: string
  message: string
  message_hash: sha256
  signed: bool
  authored_by: agent_role
  co_authors: [string]
  patch_hash: sha256           // 绑定
  hash: sha256
}
```

**关键约束：** `CommitRef.patch_hash` 必须等于当前 `Patch.diff_hash`；否则说明 commit 后 diff 被篡改，`integrator` 必须拒绝并回退。

---

### 步骤 8：PR → `INTEGRATING.PR_OPENING`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `INTEGRATING` 的子状态 `PR_OPENING` |
| **负责 agent** | `integrator` |
| **输入** | `CommitRef` + `Intent` + `Plan` |
| **输出工件** | `PR` |
| **子状态转换** | `COMMITTING → PR_OPENING → AWAITING_CI` |
| **门控** | ① PR 模板字段齐全（描述、测试计划、关联 issue）；② `Intent.acceptance_criteria` 映射到 PR checklist；③ 不自动合并（human always merges）；④ 风险 = `irreversible` → 触发 2.F 审批 |
| **失败动作** | 模板缺失 → 自动补齐后重试；PR 创建 API 失败 → 重试 3 次（指数退避）；审批未通过 → `blocked_on_approval`（不占 worker） |
| **决策日志** | `team_internal: PR_OPENING→AWAITING_CI` `{pr_number, pr_url, approval_id?}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `PR`；battlestar-devteam 的 “human always merges” 在此强制 |

**`PR` 工件（新增）：**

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
  approval_id: ULID|null      // 若触发审批
  hash: sha256
}
```

**审批绑定：** 若 `PR` 触发 2.F 审批，`approval.context_hash` = `PR.body_hash + CommitRef.patch_hash`；审批后 diff 变化 → 审批失效。

---

### 步骤 9：CI/Bots → `INTEGRATING.AWAITING_CI`（子状态）

| 维度 | 映射 |
|---|---|
| **team_patch 阶段** | `INTEGRATING` 的子状态 `AWAITING_CI` |
| **负责 agent** | `integrator` + 外部 bot（reviewer bot、security bot） |
| **输入** | `PR` + `CommitRef` |
| **输出工件** | `CIStatus` + 最终 `JobResult` |
| **子状态转换** | `PR_OPENING → AWAITING_CI → SUCCEEDED`（或 `HANDOFF`/`FAILED`） |
| **门控** | ① CI 全绿；② bots 无 `block` 级评论；③ 无 merge conflict（`base_branch` 未前进）；④ 人类合并（**不自动**） |
| **失败动作** | CI 红 → 回 `CODING.EDITING`（带 `CIStatus.failures[]`）；bot `block` → 回 `FINAL_REVIEWING`；merge conflict → 回 `REBASING`；人类拒绝 → `JobResult(failed, human_rejected)` |
| **决策日志** | `team_internal: AWAITING_CI→SUCCEEDED` `{ci_status, bot_findings[], human_merge_sha}` |
| **与 ship-it 对齐** | 对应 ship-it 的 `CI/Bots`；battlestar-devteam 的 autopilot 在此作为 background-tier 任务并行运行 |

**`CIStatus` 工件（新增）：**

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

**关键约束：** `AWAITING_CI` 是**唯一允许长时间等待**的子状态；它不占用 worker 槽位（`blocked_on_ci` 单独计数），与 A-1 的 `blocked` 语义一致。

---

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

**I14 不变量：** 任一工件被下游消费时，其绑定哈希必须匹配当前上游工件；否则返回 `stale_input` 并回退到最近有效状态。

---

## 6. 状态机转换表

| 从 | 到 | 触发 | 工件 | 门控 |
|---|---|---|---|---|
| `RECEIVED` | `PLANNING` | 任务准入 | — | `required_capabilities` 匹配 |
| `PLANNING` | `CODING.REBASING` | `Plan` 有效 | `Intent`, `Plan` | 4 项门控（见 4.1） |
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

---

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

**聚合规则：** 每条 `team_internal` 记录带 `job_id` + `correlation_id`；2.G 视图默认折叠为“阶段 + 结果”，展开看工件哈希。

---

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

**毒任务：** 同一 `job_id` 连续 2 次 `FAILED` → 进团队 DLQ + 全局 DLQ，标 `poison`，团队重启。

---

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

---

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
| 15 | 毒任务隔离 | 连续失败 2 次进 DLQ，不影响其他任务 |
| 16 | 重放安全 | `audit` 重放不重跑 agent，只重建内部状态 |
| 17 | 决策链完整 | `correlation_id` 从 firewall 到 merge 可见 9 个子状态 |
| 18 | Autopilot 可观测 | autopilot 任务走同一总线，产生 `team_internal` 决策 |

---

## 11. 与整体架构的集成

| 机制 | 在 ship-it 映射中的体现 |
|---|---|
| **P3 边界** | 团队内部 agent 间同步 RPC；对外只走总线（`ci.trigger`、`handoff.requested`、`mutation.proposed`） |
| **2.A 重放** | `audit` 重放重建 9 个子状态，不重跑 agent；`re-execute` 产生新 `lease_id` |
| **2.B 变更账本** | `CommitRef` 和 `PR` 进账本；`push` 可 compensatable（`git revert`），`merge` 不可逆 |
| **2.C 评分** | `job.team_budget_cap` 来自 `risk_score.cost_ratio`；`priority_score` 决定进哪个团队鸽笼 |
| **2.D 资源锁** | `ship:rebase` 互斥；`repo:…:branch:main` 保护 main；`repo:…:pr:{n}` 保护 PR |
| **2.E 成本** | 按 `(template_id, agent_role)` 聚合；`reviewer` 用 `paid-mini` 是成本热点 |
| **2.F 审批** | `PR` 触发审批；`context_hash = PR.body_hash + CommitRef.patch_hash`；human always merges |
| **2.G 决策** | 9 个子状态 + 12 个 `reason_code`；按 `correlation_id` 串链 |
| **A-4.3 契约** | 只实现 `canHandle/capacity/health/execute/cancel`；内部 9 子状态封装 |
| **A-4.4 租约** | 子状态转换时刷新租约；`AWAITING_CI` 用长租约（TTL 30m）+ 心跳 |
| **A-4.5 交接** | `HANDOFF(team_review)` 在 `coder_round` 超限或 `rebase conflict` 超限时触发 |
| **I14 工件绑定** | 11 个工件全部带 `hash`；下游消费前校验 |

---

## 12. 实施路径

### 阶段 1 — 只读观测（2 周）

- 在 `battlestar-devteam` 加 `docs/report.md`（本文件）。
- 把现有 ship-it 9 步包装成 `team_internal` 决策记录，**不改变行为**。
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

## 附录 A：工件 schema

### A.1 `Intent`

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

### A.2 `Plan`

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

### A.3 `RebaseReport`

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

### A.4 `Patch`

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

### A.5 `PreReviewReport`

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

### A.6 `TestReport`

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

### A.7 `DocsPatch`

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

### A.8 `LintReport`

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

### A.9 `CommitRef`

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

### A.10 `PR`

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

### A.11 `CIStatus`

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

## 附录 B：事件目录

| 事件 | 何时发出 | 消费者 |
|---|---|---|
| `team.rebase.requested` | `REBASING` 开始 | `coder` |
| `ci.trigger` | `TESTING` / `AWAITING_CI` | L4 CI trigger |
| `mutation.proposed` | `PR_OPENING` 创建 PR | 2.B 变更账本 |
| `approval.requested` | `PR_OPENING` 风险=irreversible | 2.F 审批门 |
| `handoff.requested` | `coder_round` 超限 / `rebase conflict` 超限 | A-4.5 交接协议 |
| `team.health.changed` | 熔断器状态变化 | A-4.8 |
| `team_internal.*` | 每个子状态转换 | 2.G 决策日志（聚合） |

---

## 附录 C：术语表

| 术语 | 含义 |
|---|---|
| **ship-it** | battlestar-devteam 的 9 步发布流水线 |
| **team_patch** | 前文定义的 agentic 编码团队（5 agent + 内部状态机） |
| **子状态** | team_patch 阶段内部的状态（如 `CODING.REBASING`） |
| **工件绑定** | 下游工件携带上游哈希，防止 stale input（I14） |
| **human always merges** | battlestar-devteam 治理规则：最终合并由人类执行 |
| **双模型审查** | coder 与 reviewer 使用不同模型，降低同源偏差 |
| **上下文哈希** | `context_hash` 绑定审批时的 diff/成本/影响面（2.F） |
| **溢出（spillback）** | 团队鸽笼满时任务退回全局队列，绝不静默丢弃（I11） |
| **租约（lease）** | worker 拉取任务时获得的有 TTL 的执行权（A-4.4） |
| **毒任务** | 连续失败导致团队不稳定的任务，进 DLQ 隔离 |

---

**报告结束。**

> **下一步建议：** 把本文件保存为 `battlestar-devteam/docs/report.md`，在阶段 1 只读观测时作为团队内部参考；阶段 2 开始作为决策日志的 schema 依据。若需要，我可以继续展开 **`team_review`（独立审查团队）** 的契约，或画出 **`ship-it → team_patch` 的完整时序图（含审批门与 CI 反馈循环）**。