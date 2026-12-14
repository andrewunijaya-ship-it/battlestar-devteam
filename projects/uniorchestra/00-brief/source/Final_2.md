# Report 补充篇：ship-it → team_patch 完整时序 + team_review 契约

> 承接上一份 `report.md`。本篇补两块：(1) **端到端时序图**（webhook → firewall → route → team_patch 9 子状态 → handoff → team_review → 审批 → 合并），含 CI 反馈循环；(2) **team_review 独立审查团队的完整契约**。可直接追加为 `report.md` 的 Part II。

---

## 目录（补充篇）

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
23. [配置骨架](#23-配置骨架)
24. [验收标准](#24-验收标准)
- [附录 D：team_review 工件 schema](#附录-dteam_review-工件-schema)
- [附录 E：完整时序（Mermaid）](#附录-e完整时序mermaid)

---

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
| --- | --- | --- |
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
| --- | --- |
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

---

## 14. CI 反馈循环

CI 不是单向的“跑完就完”，而是**双向反馈**：team_patch 触发 CI，CI 结果回灌到 team_patch 的状态机；同时 team_review 也读取 CI 结果。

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
  job_id, patch_hash,           // 绑定
  status: success | failure | cancelled | timeout,
  checks: [{name, status, duration}],
  failures: [{test, error, stack_hash}],
  coverage_delta: float,
  flaky: [test_name]
}
```

**幂等：** `ci.finished` 可能重复投递（CI 重试）；`tester` 用 `(ci_run_id, patch_hash)` 作为 action_key 去重。

### 14.3 反馈循环上限

| 循环 | 上限 | 超限动作 |
| --- | --- | --- |
| `TESTING → CODING.EDITING → TESTING` | `max_coder_rounds = 3` | `HANDOFF(team_review)` |
| `AWAITING_CI → CODING.EDITING → …` | 同上 | 同上 |
| `AWAITING_CI → FINAL_REVIEWING → …` | `max_bot_rounds = 2` | `FAILED` |
| `AWAITING_CI → REBASING → …` | `max_rebase_retries = 1` | `FAILED` |

**为什么 CI 反馈不算 handoff：** CI 失败是**同一团队内的可修复问题**（改代码），不是“交给另一个团队”。只有轮次超限或风险升级才触发 handoff。

---

## 15. team_review 定位与边界

### 15.1 定位

| 维度 | 说明 |
| --- | --- |
| **是什么** | 独立的、多视角的代码审查团队 |
| **不是什么** | 不是 team_patch 的“加长版审查”，不是审批门，不是合并执行者 |
| **核心价值** | **独立性**：不同模型、不同上下文、不同视角，降低同源偏差 |
| **输入** | `handoff.requested` 的 `context_bundle` |
| **输出** | `ReviewVerdict`（approve / request_changes / block / escalate） |
| **终点** | 通过 → 交回 team_patch 或直接进审批门；拒绝 → 反馈给 team_patch；阻断 → 人类介入 |

### 15.2 与 team_patch 的边界

| 维度 | team_patch | team_review |
| --- | --- | --- |
| 职责 | 生成、修订、测试、提交 | 独立审查、风险评估、策略校验 |
| 模型 | coder = `local-7b` | 全部 reviewer ≠ coder 模型 |
| 上下文 | 读 `Plan` + 文件内容 | 读 `Intent` + `Patch` + 全部上游工件（含 `TestReport`） |
| 预算 | 生成成本 | 审查成本（通常更低，但独立模型更贵） |
| 可否修改代码 | 是 | **否**（只读 + 给建议） |
| 是否可 handoff 回 | 接收 review 反馈 | 发起 handoff 回 team_patch |

**关键约束（I15）：** team_review **不得修改工件**，只能产出 `ReviewVerdict` 和建议补丁（`SuggestedPatch`，可选，不作为正式 `Patch`）。

### 15.3 与审批门（2.F）的边界

| 维度 | team_review | 审批门（2.F） |
| --- | --- | --- |
| 决策者 | agent | 人类（或 bot for low） |
| 依据 | 技术正确性、安全性、策略 | 风险等级、可逆性、预算 |
| 输出 | `ReviewVerdict` | `approval.granted/denied` |
| 时机 | `PR` 创建前后均可 | `PR` 创建后、合并前 |

**顺序：** team_review **先于**审批门。team_review `approve` 才进入审批门；`block` 直接终止，不进审批门。

---

## 16. team_review 角色与职责

| Agent | 职责 | 模型 | 预算份额 | 独立性要求 |
| --- | --- | --- | --- | --- |
| `intake` | 校验 handoff、重建上下文、检查工件哈希 | 无（规则） | 0% | — |
| `correctness_reviewer` | 逻辑、边界、错误处理、测试覆盖 | `paid-mini` | 30% | ≠ coder |
| `security_reviewer` | SAST、密钥、供应链、权限、注入 | `paid-pro` 或专用安全模型 | 30% | ≠ coder，≠ correctness |
| `architecture_reviewer` | 设计、耦合、模式、可维护性 | `paid-mini` | 20% | ≠ coder |
| `policy_reviewer` | label 策略、ADR 触发、protected path、审批规则 | 无（规则 + 小模型） | 10% | — |
| `arbiter` | 聚合四路 verdict，决定最终结论 | `local-7b` | 10% | ≠ 所有 reviewer |

**总预算：** `team_review.budget_pct` 相对 job 总预算，默认 20%。

**四路审查并行：** `correctness`、`security`、`architecture`、`policy` 可并行执行；`arbiter` 等全部完成后聚合。这与 ship-it 的串行 review 不同——**独立审查团队的价值在于并行多视角**。

**信息隔离（I16）：** 每个 reviewer 只看自己需要的工件：

| Reviewer | 可见工件 | 不可见 |
| --- | --- | --- |
| `correctness` | `Intent`, `Plan`, `Patch`, `TestReport` | `LintReport`, `PR` |
| `security` | `Intent`, `Patch`, `LintReport.sast`, 依赖变更 | `TestReport` 细节 |
| `architecture` | `Intent`, `Plan`, `Patch`, `DocsPatch` | `TestReport`, `LintReport` |
| `policy` | `Intent`, `PR.checklist`, `Plan.target_files`, repo 配置 | `Patch` 内容 |

这样每个 reviewer 的结论**不被其他 reviewer 污染**，聚合时才有独立信息量。

---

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
| --- | --- | --- | --- |
| `INTAKE` | `REVIEWING` | 校验通过 | `HandoffContext` |
| `INTAKE` | `HANDOFF_REJECTED` | 哈希不匹配 / 预算超限 / 上下文缺失 | `RejectReport` |
| `REVIEWING` | `ARBITRATING` | 四路全部完成 | `CorrectnessReport`, `SecurityReport`, `ArchitectureReport`, `PolicyReport` |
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
      return ESCALATED   // 冲突，人类裁决
  return REQUEST_CHANGES
```

**严重度加权：** `request_changes` 带 `severity ∈ {low, medium, high}`；`high` 的 `request_changes` 等同 `block` 处理。

**可配置：** 租户可调 `approve_threshold`（默认 3/4）和 `block_on_any`（默认 true）。

---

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
  adr_required: bool          // 是否触发 ADR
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
  suggested_patch: SuggestedPatch | null   // 可选，仅供参考
  requires_human: bool
  model_pair: {coder, correctness, security, architecture, arbiter}
  hash: sha256
}

SuggestedPatch {           // 不作为正式 Patch
  base_patch_hash: sha256
  diff: unified_diff
  rationale: string
  author: reviewer_role
}
```

**I17：** `SuggestedPatch` 只能作为 `REQUEST_CHANGES` 的附件，**不能**被 team_patch 直接采纳为 `Patch`；coder 必须重新生成，保证 `Patch` 的生成责任在 coder。

---

## 19. team_review 预算与独立性

### 19.1 预算分配

```
ReviewBudget {
  total_usd: job.team_budget_cap × 0.20   // 默认 20%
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
| --- | --- |
| 硬上限 | 任一 reviewer 超分配额 → 降级模型或返回 `request_changes(insufficient_review)` |
| 安全优先 | `security_reviewer` 超预算时**不降级**，改为 `ESCALATED` 到人类 |
| 跨 reviewer 挪用 | 仅 `arbiter` 可申请，写 `budget_realloc` decision |

### 19.2 独立性保障

| 保障 | 机制 |
| --- | --- |
| **模型独立** | `security_reviewer` 用 `paid-pro`，`correctness` 用 `paid-mini`，`arbiter` 用 `local-7b`，全部 ≠ coder 的 `local-7b` |
| **上下文独立** | 每个 reviewer 只看自己需要的工件（见 16 节信息隔离表） |
| **执行独立** | 四路并行，互不可见中间结论 |
| **历史独立** | `security_reviewer` 不读取 team_patch 的内部决策日志，只看工件 |
| **模型轮换** | 每周轮换一次 reviewer 模型对（`model_pair_rotation`），防止模型固化偏差 |
| **双盲抽样** | 5% 的 `APPROVED` 由人类盲审，与 agent 结论对比，用于校准 |

**I18：** `ReviewVerdict.model_pair` 必须记录全部 5 个模型 ID；任两个相同 → 拒绝执行。

---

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
| --- | --- |
| **轮次上限** | `max_review_rounds = 2`（review → revise → review → revise → 第 3 次 review 直接 escalate） |
| **反馈摘要** | team_review 只传 `blocking_reasons`（≤ 5 条）和 `suggested_patch.rationale`（≤ 200 字），不传完整报告，控制 token |
| **哈希绑定** | 反馈绑定 `patch_hash`；coder 修订后 `patch_hash` 变化，旧反馈失效 |
| **不可跳过** | team_patch 不能“忽略” `block` 级反馈直接提交；必须生成新 `Patch` 并重新进入 `PRE_REVIEWING` |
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

---

## 21. 审批门与合并

### 21.1 顺序

```
team_review.APPROVED
   │
   ▼
2.F 审批门
├─ risk_level = low    → auto-grant (记录 policy_version)
├─ risk_level = medium → 1 人审批 (repo-owner / tech-lead)
├─ risk_level = high   → 1-2 人审批 (tech-lead + security)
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
| --- | --- |
| 最终合并决策 | agent 不自动合并（`human_always_merges: true`） |
| 可查看完整链路 | 2.G 视图展示 firewall → route → team_patch → team_review → approval |
| 可拒绝 | `JobResult(failed, human_rejected)`，写 decision |
| 可要求修改 | 触发 `handoff.requested` 回 team_patch |
| 可 break-glass | P0 场景，事后复核 |

---

## 22. 失败与升级语义

### 22.1 team_review 失败类型

| 失败 | 回退/升级 | 重试 |
| --- | --- | --- |
| `INTAKE` 哈希不匹配 | `HANDOFF_REJECTED` → team_patch 重新生成 | 0 |
| `INTAKE` 预算超限 | `HANDOFF_REJECTED` → 人类 | 0 |
| reviewer 超时（默认 10m） | 重试 1 次 → `request_changes(insufficient_review)` | 1 |
| reviewer 预算耗尽 | 降级模型 → 仍耗尽则 `request_changes(insufficient_review)` | 1 |
| `security_reviewer` 预算耗尽 | **不降级**，直接 `ESCALATED` 到人类 | 0 |
| 结论冲突（2/2） | `ESCALATED` 到人类 | 0 |
| `arbiter` 崩溃 | 租约过期 → 任务重回 team_review 鸽笼 | 按 A-4.4 |
| 连续 2 次 `ESCALATED` | 进 DLQ，标 `poison` | 0 |

### 22.2 升级路径

```
agent review → ESCALATED → 人类 reviewer → (同意/拒绝/要求修改)
                              │
                              ├─ 同意 → 审批门
                              ├─ 拒绝 → FAILED
                              └─ 要求修改 → handoff 回 team_patch
```

**SLA：** `ESCALATED` 后 4h 内人类必须响应；超时 → 升级到 on-call；24h 无响应 → 自动 `FAILED`（`human_timeout`）。

### 22.3 毒任务

| 条件 | 动作 |
| --- | --- |
| 同一 `job_id` 连续 2 次 `ESCALATED` | 进团队 DLQ + 全局 DLQ，标 `poison` |
| 同一 `patch_hash` 连续 3 次 `block` | 进 DLQ，`coder` 模型标记可疑，触发模型审查 |
| team_review 连续 3 次 `INTAKE` 失败 | 团队熔断 `open`，路由排除 |

---

## 23. 配置骨架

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
    approve_threshold:     3     # 4 路中 ≥3 approve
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

## 24. 验收标准

| # | 检查 | 通过条件 |
| --- | --- | --- |
| 1 | 时序完整 | 给定 `correlation_id`，从 webhook 到 merge 可见 9 子状态 + team_review + 审批 |
| 2 | CI 反馈闭环 | `ci.finished` 事件回灌到 `TESTING` / `AWAITING_CI`，状态机正确转换 |
| 3 | CI 幂等 | 重复 `ci.finished` 不产生重复 `TestReport` |
| 4 | 哈希绑定 | 修改 `Patch` 后 team_review `INTAKE` 拒绝（`stale_input`） |
| 5 | 信息隔离 | `correctness_reviewer` 看不到 `LintReport` |
| 6 | 模型多样性 | `ReviewVerdict.model_pair` 中任两个模型不同 |
| 7 | 并行审查 | 四路 reviewer 并行执行，总耗时 ≤ 最慢一路 + arbiter |
| 8 | 仲裁规则 | 2 approve / 2 block → `ESCALATED` |
| 9 | 反馈上限 | 第 3 次 review 仍 `request_changes` → `ESCALATED` |
| 10 | 安全不降级 | `security_reviewer` 超预算 → `ESCALATED`，不降级 |
| 11 | 审批绑定 | `ReviewVerdict.hash` 变化 → 审批失效 |
| 12 | 人类合并 | `APPROVED` 后状态为“等待人类合并”，不是 `SUCCEEDED` |
| 13 | 升级 SLA | `ESCALATED` 后 4h 无响应 → 升级 on-call |
| 14 | 毒任务 | 连续 2 次 `ESCALATED` → DLQ |
| 15 | 重放安全 | `audit` 重放不重跑 reviewer，只重建 `ReviewVerdict` |
| 16 | 决策链完整 | 2.G 视图可见 `team_review` 四路报告 + arbiter 结论 |
| 17 | 预算隔离 | `correctness` 超预算不挪用 `security` 的预算 |
| 18 | 反馈摘要 | team_patch 收到的 `feedback` ≤ 5 条 + 200 字 |

---

## 附录 D：team_review 工件 schema

### D.1 `HandoffContext`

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

### D.2 `CorrectnessReport`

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

### D.3 `SecurityReport`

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

### D.4 `ArchitectureReport`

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

### D.5 `PolicyReport`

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

### D.6 `ReviewVerdict`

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

### D.7 `RejectReport`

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

## 附录 E：完整时序（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant WH as Webhook (L2)
    participant FW as A-2 Firewall
    participant GQ as A-1 全局队列
    participant RT as A-4.2 路由
    participant TP as team_patch
    participant CI as CI (L4)
    participant TR as team_review
    participant AP as 审批门 (2.F)
    participant HM as 人类合并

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
        TP->>TP: 回 CODING.EDITING (coder_round++)
    end
    Note over TP: TESTING
    TP->>CI: ci.trigger
    CI-->>TP: ci.finished
    TP->>TP: tester → TestReport
    alt real_failure
        TP->>TP: 回 CODING.EDITING
    end
    Note over TP: CODING.DOCUMENTING
    TP->>TP: docs → DocsPatch
    Note over TP: REVIEWING.FINAL_REVIEWING
    TP->>TP: reviewer → LintReport
    Note over TP: INTEGRATING.COMMITTING
    TP->>TP: integrator → CommitRef
    Note over TP: INTEGRATING.PR_OPENING
    TP->>TP: integrator → PR

    alt risk = high/critical 或 coder_round > 3
        TP->>TR: handoff.requested
        Note over TR: INTAKE
        TR->>TR: 校验哈希 + 预算
        Note over TR: REVIEWING (四路并行)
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
        TP->>TP: 回 CODING.EDITING
    else bot_block
        TP->>TP: 回 FINAL_REVIEWING
    else merge_conflict
        TP->>TP: 回 CODING.REBASING
    end

    AP->>AP: risk_level → approvers
    AP-->>HM: approval.granted (context_hash)
    HM->>HM: 人工合并
    HM-->>TP: mutation.committed
    TP-->>TP: SUCCEEDED
```

---

**补充篇结束。**

> **建议落地顺序：**
>
> 1. 先把 **13 节时序图** 作为阶段 1 只读观测的“期望链路”，对照现有 ship-it 找差异点。
> 2. **team_review 先以“单 reviewer + 规则”最小化上线**（correctness + policy），验证 handoff 协议和反馈循环；再逐步加 security / architecture。
> 3. **security_reviewer 的 `no_downgrade` 和 `blind_human_sample`** 建议从第一天就启用——它们是独立审查团队的核心价值，后加成本高。
> 4. 把 **附录 E 的 Mermaid** 直接放进 `docs/report.md`，作为团队 onboarding 的第一张图。