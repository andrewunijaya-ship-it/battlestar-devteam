# Report 补充篇 IV：calibration ↔ decision 关联查询 + budget_realloc 呈现

> 承接 `report.md`、Part II、III、IV。本篇补两块：(1) **calibration_ledger 与 2.G 决策日志的关联查询**——让“某条决策是否被抽样、盲审结论是什么、是否触发了校准动作”可双向追溯；(2) **`budget_realloc` 决策在 2.G 中的呈现**——让预算挪用可见、可审计、可回溯。可直接追加为 `report.md` 的 Part V。

---

## 目录（补充篇 IV）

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
58. [验收标准](#58-验收标准)
- [附录 K：关联查询 API schema](#附录-k关联查询-api-schema)
- [附录 L：budget 视图 JSON 结构](#附录-lbudget-视图-json-结构)

---

## 48. 为什么需要关联查询

### 48.1 三类断链问题

| # | 问题 | 现状 | 后果 |
|---|---|---|---|
| Q1 | 某条 `decision` 被抽样了吗？盲审结论是什么？ | decision 日志与 calibration_ledger 是两套存储，无关联键 | 无法回答“这个 agent 决策后来被人类如何评价” |
| Q2 | 某个校准动作影响哪些具体决策？ | `action.triggered_by.ledger_sample_ids` 有样本 ID，但样本 → decision 无直接链接 | 无法回答“调整阈值后，哪些历史决策会被重新判定” |
| Q3 | 人类在 2.G 中看到一条 `team_review` 决策，想知道“它是否被盲审过、结论一致吗” | 需要手动跨库查 | 运维体验断裂，校准回路不闭环 |

### 48.2 设计目标

| # | 目标 | 含义 |
|---|---|---|
| L1 | **双向可追** | decision → ledger → action；action → ledger → decision |
| L2 | **不重复存储** | 关联键只存 ID，不复制内容；内容各存各库 |
| L3 | **查询 O(1) 或 O(log n)** | 通过索引，不扫全表 |
| L4 | **2.G 内联可见** | 不需要跳转外部工具 |
| L5 | **审计友好** | 关联关系本身也是 append-only |
| L6 | **跨租户隔离** | 查询强制带 `tenant_id` |

---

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
| `ReviewVerdict` | `sample` | `sample.verdict_id` | 1:0..1（抽样才有） |
| `sample` | `blind_review` | `blind_review.sample_id` | 1:0..1 |
| `sample` | `comparison` | `comparison.sample_id` | 1:0..1 |
| `comparison` | `calibration_report` | `report.summary.comparison_ids[]` | N:M |
| `calibration_action` | `sample` | `action.triggered_by.ledger_sample_ids[]` | N:M |
| `decision` | `decision` | `correlation_id` | N:M（链路） |

### 49.3 关联不变量

| # | 不变量 | 强制点 |
|---|---|---|
| L7 | 任一 `sample` 必须能追到 `verdict_id`，且 `verdict_id` 必须存在 | 写入时校验 |
| L8 | 任一 `comparison` 必须有对应的 `sample` 和 `blind_review` | 写入时校验 |
| L9 | 任一 `calibration_action.triggered_by.ledger_sample_ids` 必须全部存在 | 动作执行前校验 |
| L10 | `decision.links.verdict_id` 一旦写入不可改 | append-only |
| L11 | 跨租户查询必须带 `tenant_id`，否则拒绝 | 查询层强制 |

---

## 50. 双向查询模式

### 50.1 正向：decision → ledger

**问题：** 这条 `team_review` 决策后来被抽样了吗？盲审结论是什么？一致吗？是否触发了校准动作？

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

**返回示例：**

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

### 50.2 反向：ledger → decision

**问题：** 这个校准动作是基于哪些具体决策触发的？那些决策长什么样？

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

**返回示例：**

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

### 50.3 链路：correlation → 全量关联

**问题：** 给定 `correlation_id`，拉出全链路决策 + 哪些被抽样 + 哪些触发校准动作。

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
| 两库分离 | decision 日志和 calibration_ledger 可能在不同存储（日志库 vs 关系库） |
| append-only | 外键约束会阻止合法写入（如先写 decision 后写 sample） |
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

**不自动修复的原因：** 不一致说明写入路径有 bug，自动修复会掩盖问题。告警给运维，人工排查。

---

## 52. 典型查询用例

### 52.1 运维：这条决策为什么被重新判定？

**场景：** 运维在 2.G 看到 `team_review APPROVED`，但 3 天后 PR 出事故。

```
输入: decision_id = 01HD...
输出:
  sampled: true (incident_triggered)
  blind_review: alice, request_changes, high
  comparison: false_negative
  triggered_actions: [raise_approve_threshold (01HA...)]
  建议: 查看 alice 的 human_findings
```

**价值：** 事故复盘时，能回答“agent 当时为什么 approve、人类盲审为什么 request_changes、后续是否已调整”。

### 52.2 校准：这个动作影响了哪些历史决策？

**场景：** 月度报告显示 `raise_approve_threshold` 执行了，想知道它基于哪些样本。

```
输入: action_id = 01HA...
输出:
  affected_samples: 3 条 false_negative
  affected_decisions: 3 条 APPROVED 决策
  这些决策的 correlation_id: [...]
```

**价值：** 能回溯“调整依据是否充分”，也能评估“如果重跑，这 3 条会被重新判定为 request_changes”。

### 52.3 审计：某 reviewer 的 approve 是否都被盲审过？

**场景：** 合规审计要求“所有 auto-approve 的决策有 5% 盲审覆盖”。

```
输入: reviewer_role = security, period = 2024-12
输出:
  total_approve_decisions: 240
  sampled: 12 (5%)
  blind_reviewed: 11
  expired: 1
  覆盖率: 4.58% (略低于 5%，因 1 条过期未补抽)
  告警: 建议扩大抽样
```

**价值：** 审计可量化回答“抽样覆盖是否达标”。

### 52.4 调试：为什么这个 prompt 版本被回滚？

**场景：** `corr-v2.3` 被回滚到 `corr-v2.2`，想知道原因。

```
输入: prompt_version = corr-v2.3
输出:
  comparisons: 35
  agreement: 0.78 (低于目标 0.85)
  false_negative: 0.08 (超阈值 0.05)
  triggered_actions: [freeze_prompt_version]
  回滚依据: 8 条 false_negative 样本
```

---

## 53. 2.G 视图中的关联呈现

### 53.1 决策节点内联徽章

在 `team_review` 和 `team_patch` 的决策节点上，添加校准徽章：

```
01:22:24  team_review  APPROVED  (4/4, 13s)  [🔍 已盲审]  ▸
```

| 徽章 | 含义 | 颜色 |
|---|---|---|
| `🔍 已盲审` | 被抽样 + 人类已审 | 蓝色 |
| `🔍 待盲审` | 被抽样，人类未审 | 灰色 |
| `🔍 假阴性` | 盲审结论与 agent 不一致，agent 漏报 | 红色 |
| `🔍 假阳性` | 盲审结论与 agent 不一致，agent 误报 | 橙色 |
| `🔍 一致` | 盲审结论一致 | 绿色 |
| 无徽章 | 未被抽样 | — |

**默认显示：** 无徽章时不显示；有徽章时内联在 `(4/4, 13s)` 之后。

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

**默认折叠：** 校准关联默认折叠；有 `false_negative` 时自动展开（因为最需要关注）。

### 53.3 徽章点击行为

| 点击 | 行为 |
|---|---|
| `🔍 假阴性` | 展开到“校准关联”区 |
| `[查看人类 findings]` | 弹窗显示 `human_findings` + `human_reasoning` |
| `[查看触发动作]` | 跳转到校准动作详情 |

### 53.4 链路视图中的校准标记

在 2.G 主链路中，校准相关的节点用虚线框标记：

```
┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐
  01:22:24  team_review  APPROVED  [🔍 假阴性]  ▸
  2024-12-11  blind_review  request_changes  ▸
  2025-01-08  calibration_action  raise_threshold  ▸
└ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘
```

**虚线框含义：** 这些事件不在同一 `correlation_id` 内，但通过校准关联链在一起。用户可切换“仅看链路”和“看链路 + 校准”。

---

## 54. budget_realloc 何时发生

### 54.1 触发条件

| 条件 | 触发者 | 说明 |
|---|---|---|
| `coder` 超分配额且仍需修订 | `integrator` | 最常见；`integrator` 可申请从其他 agent 挪用 |
| `tester` CI 超时重试 | `integrator` | CI 重试消耗额外预算 |
| `reviewer` 需二次审查 | `arbiter` | 仅 team_review 内 |
| `planner` 需拆分计划 | `integrator` | 计划过大需重新规划 |
| `security_reviewer` 超预算 | **不可挪用** | 直接 `ESCALATED`（28.4 特殊规则） |

### 54.2 挪用规则

| 规则 | 说明 |
|---|---|
| **上限** | 单次挪用 ≤ 被挪用方剩余的 50% |
| **上限** | 累计挪用 ≤ `job.team_budget_cap × 0.10`（预留池） |
| **顺序** | 优先从 `integrator` → `planner` → `reviewer` → `tester` 挪用（按重要性倒序） |
| **禁止** | 不可从 `security_reviewer` 挪用 |
| **审批** | 挪用 > `0.05 USD` 或 > 总预算 10% 时需 `integrator` 写 reason |
| **审计** | 每次挪用写 `decision: budget_realloc` |
| **回滚** | 任务失败时，挪用金额退回原 agent（仅记录，不实际退钱） |

### 54.3 挪用决策流程

```
integrator 检测 coder 超支:
  1. 计算缺口 = coder.allocated − coder.used
  2. 检查预留池剩余 = reserve_pct × job.team_budget_cap − 已挪用
  3. 若缺口 ≤ 预留池:
       从预留池挪用
  4. 否则:
       按顺序检查其他 agent 剩余:
         planner.remaining > 0.5 × planner.allocated ?
         reviewer.remaining > 0.5 × reviewer.allocated ?
         tester.remaining > 0.5 × tester.allocated ?
  5. 写 decision: budget_realloc {
       from, to, amount, reason, remaining_pool_after
     }
  6. 若无法挪用:
       coder 降级模型 或 JobResult(failed, budget_exceeded)
```

---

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
  to_remaining_after    : float
  reserve_pool_before   : float
  reserve_pool_after    : float
  job_budget_cap        : float
  job_budget_consumed   : float
}
actor             : {type: integrator | arbiter, id, run_id}
policy_version    : string
```

### 55.2 示例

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

### 55.3 关联字段

`budget_realloc` decision 通过以下字段与其他记录关联：

| 关联到 | 字段 |
|---|---|
| 任务 | `job_id` |
| 链路 | `correlation_id` |
| 变更账本 | 无直接关联（预算挪用不改代码） |
| 成本账本 | `cost_ledger` 中的 `llm.routed` 记录带 `agent_role`，可汇总验证 |
| calibration_ledger | 无直接关联（预算问题不走盲审） |
| 其他 decision | 同一 `job_id` 的其他 `team_internal` 决策 |

---

## 56. 2.G 中 budget_realloc 的折叠呈现

### 56.1 Level 0：不单独显示

`budget_realloc` 是**子事件**，不占主链路一行。它聚合在 `team_patch` 的 `CODING.EDITING` 或 `budget` 视图中。

### 56.2 Level 1：子状态行内标记

```
01:20:05  team_patch   SUCCEEDED   ▾
          ├─ PLANNING               ✓  12s
          ├─ CODING.REBASING        ✓  8s
          ├─ CODING.EDITING         ↻  3 轮  💰 挪用 $0.03  ▾
          ├─ ...
```

| 标记 | 含义 |
|---|---|
| `💰 挪用 $0.03` | 有 `budget_realloc` 发生，橙色 |
| `💰 超额` | coder 超支但未成功挪用，红色 |
| `💰 预留池动用` | 从 reserve 池挪用，蓝色 |
| 无标记 | 无预算事件 |

### 56.3 Level 2：预算展开

```
CODING.EDITING  ↻ 3 轮  💰 挪用 $0.03  ▾
├─ Round 1 ...
├─ Round 2 ...
├─ Round 3 ...
├─ budget: $0.18 / $0.20  ▾
│    ├─ planner:    $0.02 / $0.03
│    ├─ coder:      $0.12 / $0.09  ⚠ 超额 $0.03
│    ├─ tester:     $0.02 / $0.04
│    ├─ reviewer:   $0.02 / $0.04
│    └─ integrator: $0.00 / $0.01  ← 被挪用 $0.03
│
└─ 预算事件  ▾
     ├─ 01:21:30  budget_realloc  integrator → coder  $0.03
     │    reason: coder_overrun (Round 2 需修订)
     │    from_remaining: $0.01 → -$0.02  (integrator 被透支)
     │    reserve_pool: $0.05 (未动用)
     │    policy: budget-policy-v2.1
     │    [查看 decision JSON]
     └─ 01:21:31  budget_realloc  reserve → integrator  $0.03
          reason: reserve_draw (补回 integrator)
          [查看 decision JSON]
```

**注意：** 上面的例子显示**两次挪用**——integrator 被透支后，从 reserve 池补回。这是真实场景：integrator 的剩余只有 $0.01，不够挪用 $0.03，所以先从 reserve 池补足。

### 56.4 Level 3：decision JSON

点击 `[查看 decision JSON]` 展开 55.2 的完整记录。

### 56.5 失败场景呈现

```
CODING.EDITING  ↻ 3 轮  💰 超额未解决  ▾
├─ budget: $0.24 / $0.20  ⚠ 超额 $0.04
│    ├─ coder: $0.14 / $0.09  ⚠ 超额 $0.05
│    └─ ...
└─ 预算事件  ▾
     ├─ 01:21:30  budget_realloc  integrator → coder  $0.03
     ├─ 01:22:00  budget_realloc  planner → coder  $0.01
     ├─ 01:22:30  budget_realloc  realloc_failed
     │    reason: 无可挪用余额（reviewer/tester 剩余 < 50%）
     │    action: coder 降级模型 local-3b
     └─ 01:22:35  coder 降级  local-7b → local-3b
          [查看降级 decision]
```

**失败场景的关键：** `realloc_failed` 不是终点，而是触发**降级**或**失败**的前置。视图必须显示后续动作。

---

## 57. budget 视图的 Level 0–3

### 57.1 独立 budget 视图

除了嵌套在 `team_patch` 中，`budget` 也可以作为独立视图（从 2.G 顶部切换）：

```
Budget 视图 (job: 01HZ...)
├─ 总预算: $0.25  |  已用: $0.22  |  剩余: $0.03
├─ 分配:
│    ├─ planner:    $0.02 / $0.0375  (53%)
│    ├─ coder:      $0.14 / $0.10    (140%)  ⚠
│    ├─ tester:     $0.02 / $0.05    (40%)
│    ├─ reviewer:   $0.02 / $0.05    (40%)
│    └─ integrator: $0.02 / $0.0125  (160%)  ⚠
├─ 预留池: $0.025 / $0.025  (100% 已动用)
└─ 挪用历史: 3 次
     ├─ 01:21:30  integrator → coder  $0.03
     ├─ 01:21:31  reserve → integrator  $0.03
     └─ 01:22:00  planner → coder  $0.01
```

**独立视图的价值：** 跨子状态看预算全貌；子状态视图只看本阶段。

### 57.2 跨 job 的预算视图

从 2.G 顶部切换到“预算”标签，按 job 聚合：

```
Budget 视图 (tenant: battlestar, 2024-12-10)
├─ 今日总预算: $50.00  |  已用: $38.20  |  剩余: $11.80
├─ 按 job:
│    ├─ 01HZ...  team_patch  $0.22 / $0.25  (88%)
│    ├─ 01H1...  team_patch  $0.18 / $0.25  (72%)
│    └─ 01H2...  team_review $0.04 / $0.05  (80%)
├─ 按 agent_role:
│    ├─ coder:     $18.50  (48%)
│    ├─ reviewer:  $12.30  (32%)
│    ├─ planner:   $4.20   (11%)
│    ├─ tester:    $2.10   (5%)
│    └─ integrator:$1.10   (3%)
└─ 超支 job: 2 个
```

**价值：** 运维一眼看出“哪个 job 在烧钱、哪个 agent 最贵”。

---

## 58. 验收标准

### 58.1 Calibration ↔ Decision 关联

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 正向查询 | 给定 `decision_id`，返回 `sampled`、`blind_review`、`comparison`、`triggered_actions` |
| 2 | 反向查询 | 给定 `action_id`，返回 `affected_samples` 和 `affected_decisions` |
| 3 | 链路查询 | 给定 `correlation_id`，返回该链路所有决策 + 校准关联 |
| 4 | 索引命中 | 正向/反向查询走索引，不扫全表 |
| 5 | 不变量校验 | 写入时校验 L7–L11，违反则拒绝 |
| 6 | 对账告警 | 每日对账不一致时写 `reconciliation_alert` |
| 7 | 跨租户隔离 | 查询不带 `tenant_id` 时拒绝 |
| 8 | 2.G 徽章 | 已抽样决策显示 `🔍` 徽章，`false_negative` 红色 |
| 9 | 自动展开 | `false_negative` 时“校准关联”区自动展开 |
| 10 | 虚线框 | 链路视图中校准相关节点用虚线框标记 |

### 58.2 budget_realloc 呈现

| # | 检查 | 通过条件 |
|---|---|---|
| 11 | Level 0 不占行 | `budget_realloc` 不单独占主链路一行 |
| 12 | Level 1 标记 | 有挪用时 `↻ N 轮 💰 挪用 $X` 内联显示 |
| 13 | Level 2 展开 | 预算明细 + 挪用历史可见 |
| 14 | 超额高亮 | `used > allocated` 时 `⚠ 超额` 红色 |
| 15 | 被挪用方标记 | 被挪用方显示 `← 被挪用 $X` |
| 16 | 两次挪用可见 | integrator 透支 + reserve 补回的场景完整显示 |
| 17 | 失败可见 | `realloc_failed` 显示原因 + 后续降级动作 |
| 18 | 独立视图 | 可切换到 budget 视图看跨 job 全貌 |
| 19 | decision JSON | 每个挪用可展开完整 decision 记录 |
| 20 | 审计链接 | 挪用记录链到 `cost_ledger` 的 `llm.routed`，可验证金额 |

---

## 附录 K：关联查询 API schema

### K.1 `decision_to_calibration`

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

### K.2 `calibration_to_decisions`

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

### K.3 `correlation_full_trace`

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

## 附录 L：budget 视图 JSON 结构

### L.1 单 job budget 视图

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

### L.2 失败场景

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

### L.3 跨 job budget 视图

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

**补充篇 IV 结束。**

> **落地建议：**
> 1. **关联查询先做正向（decision → calibration）**——这是运维最常用的方向；反向查询（action → decision）留给校准审计，可后做。
> 2. **2.G 徽章只显示 `已盲审` / `假阴性` / `假阳性` 三种**——`待盲审` 和 `一致` 价值低，显示会稀释注意力。
> 3. **`false_negative` 自动展开**——这是最高优先级的信息，用户不应多点一次。
> 4. **budget 视图先做 Level 1 标记 + Level 2 展开**——独立 budget 视图和跨 job 视图可后做。
> 5. **两次挪用的场景（integrator 透支 + reserve 补回）必须正确显示**——这是真实发生的，视图不能把它压成一条。
> 6. **`realloc_failed` 后必须显示后续动作**（降级或失败）——否则运维会以为“什么都没发生”。

需要我继续展开 **`reconciliation_alert` 的 schema 与处理流程**（每日对账不一致时如何告警和修复），或者 **2.G 的“跨 correlation 视图”**（如何把校准链和主链路合并显示）？