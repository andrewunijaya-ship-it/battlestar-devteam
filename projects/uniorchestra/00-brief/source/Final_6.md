# Report 补充篇 V：reconciliation_alert + 跨 correlation 视图

> 承接 `report.md`、Part II、III、IV、V。本篇补最后两块：(1) **`reconciliation_alert` 的 schema 与处理流程**——每日对账发现不一致时，如何分类、分级、告警、修复、关闭；(2) **2.G 的“跨 correlation 视图”**——把主链路和校准链合并显示，让“决策 → 盲审 → 校准动作”在同一视图里可读。可直接追加为 `report.md` 的 Part VI。

---

## 目录（补充篇 V）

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
71. [验收标准](#71-验收标准)
- [附录 M：reconciliation_alert schema 全文](#附录-mreconciliation_alert-schema-全文)
- [附录 N：跨 correlation 视图 JSON 结构](#附录-n跨-correlation-视图-json-结构)

---

## 59. 对账的范围与不变量

### 59.1 对账目标

| # | 目标 | 含义 |
|---|---|---|
| R1 | **发现断链** | 引用不存在的记录、孤立记录 |
| R2 | **发现漂移** | 同一事实在两库中不一致（金额、哈希、状态） |
| R3 | **发现重复** | 同一逻辑记录被写入两次 |
| R4 | **发现违反** | 违反 L7–L11 或 I1–I18 的记录 |
| R5 | **不自动修复** | 告警给运维，人工排查根因 |
| R6 | **可量化** | 每次对账产出覆盖率、不一致率、趋势 |

### 59.2 对账范围（跨库不变量）

| # | 不变量 | 检查对象 | 严重度 |
|---|---|---|---|
| L7 | `sample.verdict_id` 必须存在于 decision 库 | ledger ↔ decision | critical |
| L8 | `comparison` 必须有对应的 `sample` 和 `blind_review` | ledger 内部 | critical |
| L9 | `action.triggered_by.ledger_sample_ids` 必须全部存在 | ledger 内部 | high |
| L10 | `decision.links.verdict_id` 写入后不可改 | decision 库 | high |
| L11 | 跨租户查询必须带 `tenant_id` | 查询层 | critical |
| I2 | 事件去重（A-2）与效果去重（L4 action_key）都有记录 | decision 库 | high |
| I3 | `audit` 重放不产生新 decision | decision 库 | medium |
| I4 | 不可逆变更必须有有效审批 | decision ↔ approval | critical |
| I5 | blocked 任务不占 worker、不参与排序 | queue ↔ decision | medium |
| I9 | 一个任务同时最多一个有效租约 | queue ↔ decision | high |
| I14 | 工件哈希绑定一致 | decision ↔ trace_log | critical |
| I17 | `SuggestedPatch` 不被采纳为 `Patch` | decision 库 | high |

### 59.3 跨系统对账（可选扩展）

| 对账项 | 数据源 A | 数据源 B | 频率 |
|---|---|---|---|
| 成本账本 vs budget decision | `cost_ledger.llm.routed` | `decision.budget_realloc` | 每日 |
| 变更账本 vs trace_log | `mutation_ledger` | `trace_log` | 每日 |
| 审批 vs mutation | `approval_events` | `mutation_ledger` | 每日 |
| 工件哈希 vs Git | `patch_hash` | Git commit tree | 每周 |

**MVP 范围：** 先做 59.2 的 12 条不变量；59.3 作为后续扩展。

---

## 60. 不一致类型分类

### 60.1 六类不一致

| 类型 | 定义 | 示例 | 根因方向 |
|---|---|---|---|
| `missing_reference` | A 引用 B，但 B 不存在 | `sample.verdict_id` 指向的 decision 不存在 | 写入顺序错误 / 事务未提交 |
| `orphaned_record` | B 存在，但无 A 引用它 | `blind_review` 存在但无对应 `sample` | 删除未级联 / 写入孤立 |
| `hash_mismatch` | 两库同一事实的哈希不同 | `patch_hash` 在 decision 和 trace_log 中不一致 | 篡改 / 序列化 bug |
| `amount_mismatch` | 两库金额不一致 | `budget_realloc` 金额 vs cost_ledger 汇总 | 浮点精度 / 并发写入 |
| `duplicate` | 同一逻辑记录被写入多次 | 同一 `sample_id` 出现两次 | 重试未幂等 |
| `state_violation` | 状态机非法转换 | `comparison` 先于 `blind_review` | 状态机 bug / 并发 |

### 60.2 严重度映射

| 类型 | 默认严重度 | 可升级条件 |
|---|---|---|
| `missing_reference` | critical | — |
| `orphaned_record` | medium | 涉及 `blind_review`/`comparison` 时升级 high |
| `hash_mismatch` | critical | — |
| `amount_mismatch` | high | 金额 > $1 时升级 critical |
| `duplicate` | medium | 涉及 decision 时升级 high |
| `state_violation` | high | 涉及审批/变更时升级 critical |

### 60.3 分类判定

```
classify(inconsistency):
  if ref_not_found: return missing_reference
  if no_referrer: return orphaned_record
  if hash_a != hash_b: return hash_mismatch
  if |amount_a − amount_b| > epsilon: return amount_mismatch
  if count(same_logical_key) > 1: return duplicate
  if transition not in allowed_transitions: return state_violation
```

**`epsilon`：** 金额比较用 `0.001 USD`；浮点精度问题不应触发告警。

---

## 61. reconciliation_alert schema

### 61.1 记录字段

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
linked_alerts     : [ULID]      // 同一根因的告警
```

### 61.2 示例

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
  "diff_summary": "sample 01HS... 引用 verdict 01HX...，但 decision 库无此记录",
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

## 62. 对账流程

### 62.1 每日对账流程

```
每日 03:00 UTC（cron-sweep，P2 tier）
  1. 创建 reconciliation_run {run_id, started_at, invariants_to_check}
  2. 对每条不变量:
       a. 拉取 A 库相关记录（带 tenant_id + 时间窗口）
       b. 拉取 B 库对应记录
       c. 逐条比对
       d. 不一致 → classify → 创建 alert
  3. 汇总: {total_checked, total_inconsistencies, by_category, by_severity}
  4. 写 reconciliation_report
  5. 推送告警（按 63 节分级路由）
  6. 更新 reconciliation_run.status = completed
```

**时间窗口：** 默认检查过去 7 天写入的记录；`full_scan` 每周日跑一次全量。

### 62.2 对账运行记录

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

### 62.3 幂等与重入

| 场景 | 处理 |
|---|---|
| 对账中途崩溃 | 下次运行从上次 `completed_at` 继续；不重复告警（按 `alert_id` 去重） |
| 同一不一致连续多日 | 不重复创建 alert；更新 `last_seen_at` 和 `occurrence_count` |
| 不一致消失 | 自动将 alert 标为 `auto_resolved`（仅当 `auto_fixable=true` 且修复成功） |
| 人工标记 `false_positive` | 后续对账跳过同类模式 |

---

## 63. 告警分级与路由

### 63.1 分级规则

| 级别 | 条件 | 路由 |
|---|---|---|
| `critical` | 涉及 L7/L8/L11/I4/I14 或 `hash_mismatch` | 立即推送 on-call + 暂停相关自动化（如暂停 auto-approve） |
| `high` | L9/L10/I2/I9/I17 或 `amount_mismatch > $1` | 推送 on-call（非紧急）+ 创建工单 |
| `medium` | `orphaned_record` / `duplicate` / I3/I5 | 推送日报 + 工单 |
| `low` | 单条 `false_positive` 候选 | 仅日报 |

### 63.2 路由通道

| 级别 | 通道 | SLA |
|---|---|---|
| `critical` | PagerDuty / on-call 电话 | 15 分钟响应 |
| `high` | Slack #alerts + 工单 | 4 小时响应 |
| `medium` | 日报 + 工单 | 24 小时响应 |
| `low` | 日报 | 72 小时响应 |

### 63.3 暂停自动化的触发

| 告警 | 自动动作 |
|---|---|
| `hash_mismatch` on `patch_hash` | 暂停该 job 的 auto-merge |
| `missing_reference` on `verdict_id` | 暂停该 reviewer 的 auto-approve |
| `state_violation` on `approval` | 暂停该 tenant 的 break-glass |
| `amount_mismatch > $5` | 暂停该 tenant 的 budget_realloc |

**恢复条件：** 告警 `fixed` 且连续 2 次对账无同类不一致 → 自动恢复。

---

## 64. 自动修复 vs 人工修复

### 64.1 自动修复白名单

| 类型 | 可自动修复 | 修复动作 | 前提 |
|---|---|---|---|
| `orphaned_record`（无引用） | ✅ | 标记为 `orphaned`，不删除 | 保留 ≥ 30 天供审计 |
| `duplicate`（相同 `sample_id`） | ✅ | 保留最早一条，其余标 `duplicate_of` | 内容完全一致 |
| `amount_mismatch`（< $0.01） | ✅ | 以 cost_ledger 为准，更新 decision | 差值在浮点误差内 |
| `state_violation`（可逆） | ⚠️ | 仅标记 `needs_review`，不自动回滚 | 需人工确认 |
| `missing_reference` | ❌ | — | 必须人工排查 |
| `hash_mismatch` | ❌ | — | 必须人工排查（可能篡改） |

**为什么 `missing_reference` 不自动修复：** 引用缺失说明写入路径有 bug；自动补记录会掩盖问题，导致下次同类问题继续发生。

### 64.2 人工修复流程

```
1. 运维接单 → status: investigating
2. 排查根因（查日志、查写入路径、查并发）
3. 选择修复方式:
   a. 补记录（若确认是写入遗漏）
   b. 删除孤立记录（若确认是冗余）
   c. 标记 false_positive（若确认是对账 bug）
   d. 升级为 incident（若涉及数据丢失/篡改）
4. 写 resolution_note（≥ 20 字，说明根因和修复）
5. status: fixed | wontfix | false_positive
6. 触发验证对账（仅检查该条不变量）
7. 验证通过 → 关闭
```

### 64.3 `false_positive` 的约束

| 约束 | 说明 |
|---|---|
| 需 ≥ 2 人确认 | 防止单人误判 |
| 写 `fp_reason` | 说明为什么不是真问题 |
| 加入 `fp_patterns` | 后续对账跳过同类模式 |
| 月度复核 | 每月抽查 10% 的 `false_positive`，防止滥用 |

---

## 65. 处理状态机

```
      ┌────────┐
      │  OPEN  │  对账创建
      └───┬────┘
          │ 运维接单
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

### 65.1 状态转换表

| 从 | 到 | 触发 | 记录 |
|---|---|---|---|
| `OPEN` | `INVESTIGATING` | 运维接单 | `assigned_to` |
| `INVESTIGATING` | `FIXED` | 修复完成 | `resolution_note` |
| `INVESTIGATING` | `WONTFIX` | 决定不修 | `resolution_note` |
| `INVESTIGATING` | `FALSE_POSITIVE` | 确认对账 bug | `fp_reason` + 2 人确认 |
| `INVESTIGATING` | `ESCALATED` | 涉及数据丢失/篡改 | `incident_id` |
| `FIXED` | `CLOSED` | 验证对账通过 | — |
| `FALSE_POSITIVE` | `CLOSED` | 加入 `fp_patterns` | — |
| `WONTFIX` | `CLOSED` | 记录原因 | — |
| `ESCALATED` | `INCIDENT` | 创建事故工单 | — |

### 65.2 SLA

| 状态 | SLA |
|---|---|
| `OPEN` → `INVESTIGATING` | critical 15 min；high 4h；medium 24h |
| `INVESTIGATING` → 终态 | critical 4h；high 24h；medium 72h |
| 超时 | 升级到上级 + 日报高亮 |

---

## 66. 对账报告与趋势

### 66.1 每日报告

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

### 66.2 月度趋势

| 指标 | 定义 | 目标 |
|---|---|---|
| **不一致率** | `total_alerts / records_checked` | ≤ 0.1% |
| **平均修复时间** | `resolved_at − ts` 的中位数 | ≤ SLA 的 50% |
| **false_positive 率** | `false_positive / total_alerts` | ≤ 10% |
| **重复告警率** | 同一 `(invariant, record_a.id)` 出现 ≥ 2 次的比例 | ≤ 5% |
| **自动修复成功率** | `auto_fixed / auto_fixable` | ≥ 90% |

### 66.3 根因分析

| 根因 | 判定 |
|---|---|
| `write_order_bug` | `missing_reference` 集中在同一写入路径 |
| `cascade_delete_missing` | `orphaned_record` 集中在同一删除路径 |
| `hash_serialization` | `hash_mismatch` 集中在同一字段 |
| `float_precision` | `amount_mismatch` 差值 < $0.01 |
| `retry_not_idempotent` | `duplicate` 集中在同一 job |
| `concurrency_race` | `state_violation` 集中在同一时间段 |

**根因分析输出到月度报告，驱动后续修复优先级。**

---

## 67. 为什么需要跨 correlation 视图

### 67.1 问题

当前 2.G 视图按 `correlation_id` 组织，每条链路独立。但校准链路**跨越多个 correlation**：

```
correlation_1: firewall → route → team_patch → team_review APPROVED → merge
                                                                      │
                                                                      ▼ (被抽样)
sample_1 ──► blind_review ──► comparison(false_negative) ──► action
                                                                      │
correlation_2: (未来 job 的 team_review) ◄─────────────────────────────┘
                (受 action 影响，但 correlation_id 不同)
```

**问题：**

- 运维在 `correlation_1` 中看到 `APPROVED`，但看不到“它后来被盲审为假阴性”；
- 运维在 `action` 中看到“调整了阈值”，但看不到“它影响哪些历史决策”；
- 校准效果评估需要同时看多个 correlation，但当前视图不支持。

### 67.2 设计目标

| # | 目标 | 含义 |
|---|---|---|
| X1 | **主链路优先** | 默认只显示当前 correlation，不干扰 |
| X2 | **校准链可见** | 一键展开校准关联，虚线显示 |
| X3 | **全局可切换** | 可切换到“所有 correlation + 校准”时间线 |
| X4 | **不重复数据** | 校准链复用 decision / ledger 的引用，不复制内容 |
| X5 | **可过滤** | 按 `reviewer` / `prompt_version` / `false_negative` 过滤 |

---

## 68. 三种视图模式

### 68.1 模式 A：单链路（默认）

```
01:20:05  team_patch   SUCCEEDED   ▸
01:22:24  team_review  APPROVED    [🔍 假阴性]  ▸
01:22:25  approval     requested   ▸
01:22:40  approval     granted     ▸
01:23:15  merge        committed   ▸
```

**特点：** 只显示当前 `correlation_id` 的决策；校准徽章内联显示，但不展开校准链。

### 68.2 模式 B：链路 + 校准

```
01:20:05  team_patch   SUCCEEDED   ▸
01:22:24  team_review  APPROVED    [🔍 假阴性]  ▾
          └─ 校准关联  ▾
               ├─ 2024-12-10  sample           stratum_fill
               ├─ 2024-12-11  blind_review     request_changes (high)
               ├─ 2024-12-11  comparison       false_negative, Δ=-0.15
               └─ 2025-01-08  calibration_action raise_approve_threshold
01:22:25  approval     requested   ▸
01:22:40  approval     granted     ▸
01:23:15  merge        committed   ▸
```

**特点：** 主链路不变；`team_review` 节点下虚线展开校准链；校准事件来自其他 correlation，用缩进表示。

### 68.3 模式 C：全局时间线

```
2024-12-10 01:22:24  corr_1  team_review  APPROVED  [🔍 假阴性]
2024-12-10 01:23:15  corr_1  merge        committed
2024-12-11 10:00:00  —       blind_review request_changes (by alice)
2024-12-11 10:00:01  —       comparison   false_negative
2024-12-15 09:00:00  corr_2  team_review  REQUEST_CHANGES  [🔍 一致]
2024-12-20 14:00:00  corr_3  team_review  BLOCKED  [🔍 一致]
2025-01-08 02:00:00  —       calibration_action raise_approve_threshold
2025-01-10 11:00:00  corr_4  team_review  REQUEST_CHANGES  [🔍 一致]
```

**特点：** 所有 correlation + 校准事件按时间排序；`—` 表示校准事件（不属于任何 correlation）；可按 `reviewer` / `prompt_version` / 时间窗口过滤。

### 68.4 模式切换

| 切换方式 | 位置 |
|---|---|
| 模式 A ↔ B | 点击 `team_review` 节点的 `[🔍]` 徽章 |
| 模式 B ↔ C | 顶部“视图模式”下拉 |
| 模式 C 过滤 | 顶部过滤器（reviewer / prompt_version / classification / 时间窗口） |

---

## 69. 跨 correlation 数据结构

### 69.1 主链路节点（模式 A/B）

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

**`in_other_correlation: true`** 是关键字段：告诉视图“这个节点不属于当前 correlation，用虚线或缩进显示”。

### 69.2 全局时间线节点（模式 C）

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

### 69.3 关联查询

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

## 70. 交互设计

### 70.1 模式 A → B 的交互

| 操作 | 效果 |
|---|---|
| 点击 `[🔍]` 徽章 | 展开校准关联（模式 B） |
| 点击 `[收起]` | 回到模式 A |
| `false_negative` 时自动展开 | 模式 B 默认；用户可手动收起 |

### 70.2 模式 B → C 的交互

| 操作 | 效果 |
|---|---|
| 顶部下拉选“全局时间线” | 切换到模式 C，保留当前 `correlation_id` 作为高亮 |
| 在模式 C 点击某事件 | 跳转到对应 decision 或校准记录 |
| 过滤器输入 `reviewer=correctness` | 只显示 correctness 相关事件 |
| 时间窗口选择器 | 默认最近 30 天；可选 7d / 30d / 90d / 自定义 |

### 70.3 模式 C 的视觉编码

| 类型 | 颜色 | 前缀 |
|---|---|---|
| decision 事件 | 黑色 | `corr_xxx` |
| calibration 事件 | 灰色 | `—` |
| 当前 correlation 高亮 | 蓝色背景 | — |
| `false_negative` | 红色徽章 | — |
| `false_positive` | 橙色徽章 | — |

### 70.4 跳转链

| 从 | 到 | 方式 |
|---|---|---|
| 模式 B 的 `sample` | decision 节点 | 点击 `sample_id` |
| 模式 B 的 `blind_review` | 人类 findings 弹窗 | 点击 `human_verdict` |
| 模式 B 的 `action` | 校准动作详情 | 点击 `action_type` |
| 模式 C 的 `corr_xxx` | 对应 correlation 的单链路视图 | 点击 `corr_xxx` |
| 模式 C 的 `—` | 对应校准记录 | 点击事件 |

---

## 71. 验收标准

### 71.1 reconciliation_alert

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 对账覆盖 | 12 条不变量全部检查，覆盖率 100% |
| 2 | 分类准确 | 每条不一致被正确分类为 6 类之一 |
| 3 | 严重度映射 | 按 60.2 映射，critical 路由 on-call |
| 4 | 告警幂等 | 同一不一致连续多日不重复创建 alert |
| 5 | 自动修复白名单 | 仅白名单类型自动修复，`missing_reference`/`hash_mismatch` 不自动修 |
| 6 | 状态机 | 状态转换合法，非法转换被拒 |
| 7 | SLA 跟踪 | 超时告警升级 + 日报高亮 |
| 8 | false_positive 约束 | 需 ≥ 2 人确认 + `fp_reason` + 加入 `fp_patterns` |
| 9 | 自动暂停 | critical 告警触发对应自动化暂停，`fixed` + 2 次对账无同类后恢复 |
| 10 | 根因分析 | 月度报告输出根因分布 |

### 71.2 跨 correlation 视图

| # | 检查 | 通过条件 |
|---|---|---|
| 11 | 默认模式 A | 打开 2.G 默认单链路，不显示校准链 |
| 12 | 徽章内联 | `🔍` 徽章内联在 decision 后，不占额外行 |
| 13 | 模式 B 展开 | 点击徽章展开校准链，虚线/缩进显示 |
| 14 | `false_negative` 自动展开 | 模式 B 默认展开，用户可收起 |
| 15 | 模式 C 全局 | 切换到全局时间线，所有 correlation + 校准按时间排序 |
| 16 | 当前 correlation 高亮 | 模式 C 中当前 correlation 蓝色背景 |
| 17 | 过滤 | 按 reviewer / prompt_version / classification / 时间窗口过滤 |
| 18 | 跳转 | 从校准链可跳转到 decision / blind_review / action |
| 19 | 数据不重复 | 校准链只引用 ID，不复制内容 |
| 20 | 性能 | 模式 C 在 90 天窗口、1000 条事件下加载 < 2s |

---

## 附录 M：reconciliation_alert schema 全文

### M.1 `reconciliation_run`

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

### M.2 `reconciliation_alert`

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

### M.3 `reconciliation_report`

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

## 附录 N：跨 correlation 视图 JSON 结构

### N.1 模式 A：单链路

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

### N.2 模式 B：链路 + 校准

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

### N.3 模式 C：全局时间线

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

**补充篇 V 结束。**

> **落地建议：**
> 1. **对账先做 L7/L8/I14 三条**——它们覆盖最常见的断链和哈希漂移；其余不变量按故障频率逐步加。
> 2. **`missing_reference` 和 `hash_mismatch` 永不自动修复**——这是纪律，不是技术限制。
> 3. **模式 A → B 的触发是徽章点击**，不要做“自动全展开”——会淹没主链路。
> 4. **`false_negative` 在模式 B 默认展开**，但保留“收起”按钮；用户应能回到模式 A。
> 5. **模式 C 的默认时间窗口 30 天**，不要 90 天——加载性能和可读性都会下降。
> 6. **模式 C 中 `—` 前缀是校准事件的视觉锚点**，不要用其他符号；它明确告诉用户“这不属于任何 correlation”。

---

## 全系列完成

至此，`report.md` 的完整结构为：

| Part | 内容 | 章节 |
|---|---|---|
| 主报告 | ship-it → team_patch 9 步映射 | 1–12 + 附录 A–C |
| Part II | 端到端时序 + team_review 契约 | 13–24 + 附录 D–E |
| Part III | reviewer prompt 契约 + 2.G team_review 呈现 | 25–35 + 附录 F–G |
| Part IV | calibration ledger + 2.G team_patch 折叠 | 36–47 + 附录 H–J |
| Part V | calibration ↔ decision 关联 + budget_realloc 呈现 | 48–58 + 附录 K–L |
| Part VI | reconciliation_alert + 跨 correlation 视图 | 59–71 + 附录 M–N |

**建议合并方式：** 把 Part II–VI 按章节号顺序追加到主报告后，附录按字母顺序排列；在 `report.md` 顶部加一个“完整目录”链接到各 Part。

需要我把 **六个 Part 合并成一份单一 `report.md` 的完整文本**（含统一目录和交叉引用），还是继续展开某个具体实现细节（如对账的 SQL/查询伪代码，或模式 C 的前端渲染逻辑）？