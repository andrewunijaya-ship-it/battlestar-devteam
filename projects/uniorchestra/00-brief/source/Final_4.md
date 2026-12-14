# Report 补充篇 III：calibration ledger + 2.G 视图中 team_patch 折叠呈现

> 承接 `report.md`、Part II、Part III。本篇补两块：(1) **calibration_ledger 的 schema 与月度报告生成逻辑**——让盲审样本、一致性指标、阈值调整形成闭环；(2) **2.G 决策视图中 team_patch 9 子状态的折叠呈现**——与 team_review 的折叠层级对齐，让 9 子状态不淹没主链路。可直接追加为 `report.md` 的 Part IV。

---

## 目录（补充篇 III）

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
47. [验收标准](#47-验收标准)
- [附录 H：calibration_ledger schema 全文](#附录-hcalibration_ledger-schema-全文)
- [附录 I：月度报告 JSON 结构](#附录-i月度报告-json-结构)
- [附录 J：team_patch 决策视图 JSON 结构](#附录-jteam_patch-决策视图-json-结构)

---

## 36. Calibration Ledger 设计原则

| # | 原则 | 含义 |
|---|---|---|
| C1 | **样本不可变** | 一旦入 ledger，盲审样本与 agent verdict 都不可修改；更正走新记录 |
| C2 | **双向可追溯** | 从 ledger 记录可追到 `verdict_id`、`reviewer`、`prompt_version`、`model_id`、`human_id` |
| C3 | **分层抽样** | 按 `(reviewer_role, verdict, severity)` 分层，保证每个格子有样本，避免“全抽 approve” |
| C4 | **指标可复算** | 每个指标带 `formula_version` 和 `window`，任意时间点可复算历史指标 |
| C5 | **动作有据** | 每次阈值调整必须引用具体 ledger 记录，不能“凭感觉调” |
| C6 | **回滚安全** | 阈值调整可回滚；回滚不删除 ledger，只追加 `action_reverted` |
| C7 | **假阴性优先** | 假阴性（漏报）的权重是假阳性的 3 倍；指标汇总时单独高亮 |

**为什么 C3 重要：** 如果只随机抽样，`block` 的样本可能一个月只有 2 个，指标不可靠。分层抽样保证每个 `(reviewer, verdict, severity)` 组合至少有 `min_per_stratum = 5` 个样本。

---

## 37. Ledger schema

### 37.1 三种记录类型

| 类型 | 何时写 | 作用 |
|---|---|---|
| `sample` | 抽样时 | 记录“这个 verdict 被抽中了” |
| `blind_review` | 人类完成盲审 | 记录人类独立结论 + scoring |
| `comparison` | 两者都有后 | 记录一致/不一致、差异维度 |

**为什么分三条而非一条：** 盲审可能延迟（人类排期），`sample` 先落盘，`blind_review` 后补，`comparison` 最后生成。三条记录通过 `sample_id` 关联，避免“等人类审完才能记录”。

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
human_findings   : [{file, line, issue, severity}]   // ≤ 10 条
human_reasoning  : string                            // ≥ 20 字
reviewed_at      : ts
review_duration_min : int
```

**`human_reasoning` 是校准的语义输入：** 指标只告诉你“不一致”，reasoning 告诉你“为什么不一致”——是 agent 漏了，还是人类过度保守。

### 37.4 `comparison` 记录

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

**`classification` 是核心字段：**

| 分类 | 定义 |
|---|---|
| `true_positive` | agent 与人类都 `request_changes`/`block`，finding 重叠 ≥ 50% |
| `false_positive` | agent `request_changes`/`block`，人类 `approve` |
| `false_negative` | agent `approve`，人类 `request_changes`/`block` |
| `true_negative` | 都 `approve` |
| `severity_mismatch` | verdict 一致但 severity 不同 |
| `score_drift` | verdict 一致但 `|score_delta| > 0.15` |

**`false_negative` 的 finding 细节必须保留**——它是 prompt 改进的最直接输入。

---

## 38. 盲审样本生命周期

### 38.1 状态机

```
      ┌──────────┐
      │ SAMPLED  │  抽样时写入
      └────┬─────┘
           │ 人类接单
           ▼
      ┌──────────┐
      │ ASSIGNED │
      └────┬─────┘
           │ 人类提交
           ▼
      ┌──────────────┐
      │ REVIEWED     │
      └────┬─────────┘
           │ 自动比对
           ▼
      ┌──────────────┐
      │ COMPARED     │
      └────┬─────────┘
           │ 月度汇总
           ▼
      ┌──────────────┐
      │ AGGREGATED   │
      └──────────────┘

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

**参数：**

| 参数 | 默认 | 说明 |
|---|---|---|
| `rate` | 0.05 | 基础抽样率 |
| `min_per_stratum` | 5 | 每层最少样本 |
| `window` | 当日 | 按天抽样 |
| `max_per_day` | 20 | 防止人类超载 |
| `incident_triggered` | 强制 100% | 事故相关的 verdict 强制全抽 |

**`incident_triggered`：** 若某 `job_id` 在合并后 7 天内触发事故，其 `ReviewVerdict` 强制进样本，不占随机额度。

### 38.3 分配与超时

| 步骤 | 规则 |
|---|---|
| 分配 | 按 `human_role` 匹配：`security` reviewer → `security` 人类；其余 → `tech-lead` |
| 负载均衡 | 每人每日 ≤ `max_per_day / human_count` 个样本 |
| 超时 | 7 天未提交 → `EXPIRED`，重新抽样，记录 `expired_count` |
| 升级 | 同一 `verdict_id` 连续 2 次 `EXPIRED` → 升级到 `maintainer` |

---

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

**公式版本：** 每个指标带 `formula_version: "v1.0"`；公式变更时旧指标保留，新指标用新版本号。

### 39.2 分层指标

每个指标同时计算：

| 维度 | 为什么要分层 |
|---|---|
| `reviewer_role` | security 的假阴性比 correctness 更危险 |
| `agent_verdict` | `approve` 的假阴性率单独看（漏报） |
| `prompt_version` | 版本迭代效果对比 |
| `model_id` | 模型切换效果对比 |
| `stratum` | 小样本层单独告警 |

**告警规则：**

| 条件 | 动作 |
|---|---|
| `false_negative_rate > 0.05`（任一 reviewer） | `raise_approve_threshold` |
| `false_negative_rate > 0.10` | `escalate_to_maintainer` + 暂停该 reviewer 的 auto-approve |
| `false_positive_rate > 0.15` | `lower_approve_threshold` |
| `score_bias > 0.10` | `recalibrate_weights` |
| `independence > 0.60` | `rotate_model_pair` |
| 任一 stratum 样本 < 5 | 扩大抽样率 1.5× |

---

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

### 40.3 告警分级

| 级别 | 条件 | 动作 |
|---|---|---|
| `info` | 指标在目标内，趋势改善 | 仅记录 |
| `warn` | 指标接近阈值（如假阴性 0.04） | 报告高亮 |
| `critical` | 指标超阈值 | 推送 L6 + 生成建议动作 |
| `blocker` | 假阴性 > 0.10 或连续 2 月超阈值 | 暂停 auto-approve，升级 maintainer |

### 40.4 趋势分析

| 趋势 | 判定 |
|---|---|
| `improving` | 本月指标比上月改善 ≥ 5% |
| `stable` | 变化 < 5% |
| `degrading` | 恶化 ≥ 5% |
| `volatile` | 月度间波动 > 20% |

**`volatile` 的处理：** 样本量可能不足；报告标注 `low_confidence`，建议扩大抽样。

---

## 41. 自动调整动作

### 41.1 动作目录

| 动作 | 触发 | 影响范围 | 可回滚 |
|---|---|---|---|
| `raise_approve_threshold` | 假阴性超阈值 | 该 reviewer 的 approve 阈值 +0.05（上限 0.95） | 是 |
| `lower_approve_threshold` | 假阳性超阈值 | 阈值 −0.05（下限 0.75） | 是 |
| `recalibrate_weights` | 评分偏差超阈值 | 该 reviewer 的 scoring 权重按偏差方向调整 | 是 |
| `rotate_model_pair` | 独立性过低 | 轮换该 reviewer 的模型 | 是 |
| `freeze_prompt_version` | 新版本指标劣于旧版本 | 回滚到上一 prompt 版本 | 是 |
| `expand_sampling` | 某层样本不足 | 抽样率 × 1.5，持续 2 周 | 是 |
| `pause_auto_approve` | 假阴性 > 0.10 | 该 reviewer 的 `approve` 强制转 `request_changes` | 是 |
| `escalate_to_maintainer` | blocker | 推送人工决策 | 是 |

### 41.2 动作执行规则

```
1. 报告生成 recommended_actions（不自动执行）
2. 若动作标记 auto_executable: true（如 expand_sampling、rotate_model_pair）：
     → 自动执行，写 action_log
3. 若动作涉及阈值（raise/lower/pause）：
     → 需 maintainer 在 7 天内确认
     → 超时未确认 → 自动执行 + 告警
4. 每次执行写 decision: calibration_action
5. 执行后 30 天内，若指标未改善 → 自动回滚 + 升级
```

**为什么阈值调整不立即自动执行：** 阈值直接影响 agent 行为，误调会导致大量误报或漏报。给 maintainer 7 天窗口，同时用超时兜底防止“无人管”。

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
outcome          : {metric_before, metric_after, delta}  // 30 天后填
```

**`triggered_by.ledger_sample_ids` 是关键：** 每个动作必须能追溯到具体样本，不能“凭感觉调”。

### 41.4 回滚规则

| 条件 | 动作 |
|---|---|
| 30 天内指标未改善（`delta < 5%`） | 自动回滚 |
| 30 天内指标恶化 | 立即回滚 + 告警 |
| 连续 2 次回滚同一动作 | 升级 maintainer，暂停自动调整 |

---

## 42. Ledger 存储与保留

| 方面 | 建议 |
|---|---|
| 存储 | append-only，与 decision 日志同库或同分区策略 |
| 保留 | 热 90 天（可查询）；冷 ≥ 3 年（合规 + 长期校准） |
| 索引 | `sample_id`、`verdict_id`、`reviewer_role`、`stratum`、`prompt_version`、`model_id`、`compared_at` |
| 脱敏 | `human_findings` 含代码片段时走 L1 脱敏规则 |
| 量级估算 | 5% 抽样 × 1000 verdict/月 ≈ 50 samples/月；3 年 ≈ 1800 条，可忽略 |
| 备份 | 与 decision 日志同备份策略 |

---

## 43. 2.G 视图中 team_patch 折叠层级

### 43.1 设计目标

| # | 目标 | 反例 |
|---|---|---|
| T1 | **9 子状态不淹没主链路** | 默认折叠为一行，只显示“起点 → 终点 + 轮次 + 耗时” |
| T2 | **循环可见** | `coder_round` 的多次回退要能一眼看出，而不是 9 行平铺 |
| T3 | **失败点高亮** | 触发 handoff 的子状态必须高亮 |
| T4 | **工件可追溯** | 每个子状态链到对应工件哈希 |
| T5 | **与 team_review 对齐** | 折叠层级命名和交互一致（Level 0–3） |
| T6 | **CI 等待不误导** | `AWAITING_CI` 的长时间等待要单独标注，不混在“耗时”里 |

### 43.2 折叠层级

```
Level 0: 主链路一行
  team_patch  SUCCEEDED  (9 子状态, 3 轮, 18m)  ▸

Level 1: 子状态摘要（展开后）
  team_patch  SUCCEEDED
  ├─ PLANNING              ✓  12s    ▸
  ├─ CODING.REBASING       ✓  8s     ▸
  ├─ CODING.EDITING        ↻  3 轮   ▸   ← 循环高亮
  ├─ REVIEWING.PRE_REVIEW  ✓  4s     ▸
  ├─ TESTING               ✓  6m     ▸
  ├─ CODING.DOCUMENTING    ✓  15s    ▸
  ├─ REVIEWING.FINAL       ✓  3s     ▸
  ├─ INTEGRATING.COMMITTING✓  2s     ▸
  ├─ INTEGRATING.PR_OPENING✓  5s     ▸
  └─ INTEGRATING.AWAITING_CI ✓  11m  ▸   ← CI 等待单独标注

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

**默认展开 Level 0。** `SUCCEEDED` 默认折叠；`FAILED` / `HANDOFF` 默认展开到 Level 1。

---

## 44. Level 0–3 呈现细节

### 44.1 Level 0：主链路一行

```
01:20:05  team_patch   SUCCEEDED   (9 子状态, 3 轮, 18m)  ▸
```

| 字段 | 含义 | 为什么显示 |
|---|---|---|
| `9 子状态` | 走过的子状态数 | 确认没有跳过 |
| `3 轮` | `coder_round` 最大值 | 一眼看出修订次数 |
| `18m` | 总耗时（不含 `AWAITING_CI` 等待） | 区分“计算时间”和“等待时间” |
| `▸` | 可展开 | 交互一致 |

**`18m` 不含 `AWAITING_CI` 的原因：** CI 等待可能几小时，混进去会让“团队耗时”失去意义。CI 等待单独在 Level 1 标注。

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
| `⚠` | 通过但有警告（如 flaky test） |
| `…` | 进行中 |
| `⏸` | 阻塞（`blocked_on_approval` / `blocked_on_dependency`） |

**循环高亮：** `↻ 3 轮` 用橙色，展开后看到每轮详情。

**CI 等待标注：** `11m (等待中 8m)` 表示总耗时 11 分钟，其中 8 分钟在等 CI。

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

**每轮必须显示：**

| 字段 | 为什么 |
|---|---|
| `patch_hash` | 区分不同轮次 |
| `→ 失败原因` | 一眼看出为什么回退 |
| 失败点（file:line + issue） | 不用点进 JSON |
| `model` + `prompt` | 校准和复现 |
| `budget_used` | 成本透明 |

**budget 展开（Level 2.5）：**

```
budget_used: $0.18 / $0.20  ▾
├─ planner:   $0.02 / $0.03
├─ coder:     $0.12 / $0.09  ⚠ 超额（integrator 挪用 $0.03）
├─ tester:    $0.02 / $0.04
├─ reviewer:  $0.02 / $0.04
└─ integrator:$0.00 / $0.01
```

**超额高亮：** `⚠ 超额` + 挪用来源，对应 `budget_realloc` decision。

### 44.4 Level 3：原始工件

点击“查看每轮 Patch JSON”展开：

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

**每行一个事件，`→` 表示进入下游，`✗` 表示回退，`✓` 表示通过。**

### 45.3 回退原因聚合

```
回退原因:
├─ TESTING 失败: 2 次
│    ├─ null check missing (parser.rs:42)
│    └─ error swallowed (parser.rs:88)
└─ PRE_REVIEW 拒绝: 1 次
     └─ scope creep (config.rs)
```

**作用：** 人类不用读每轮详情就能看出“主要卡在测试”还是“主要卡在 scope”。

### 45.4 超轮次呈现

```
CODING.EDITING  ↻ 4 轮  ✗ 超上限
├─ Round 1–3 ...
├─ Round 4  patch=g7h8  → TESTING 失败
└─ ⚠ coder_round > max_coder_rounds (3) → HANDOFF(team_review)
```

**超上限时：**

- `↻ 4 轮` 红色高亮；
- `✗ 超上限` 标记；
- 最后一行显示触发 handoff 的原因；
- 整行链到 `handoff.requested` 事件。

---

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

**`team_patch` 和 `team_review` 的折叠层级独立：** 展开 `team_patch` 不影响 `team_review` 的折叠状态，反之亦然。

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

**`reason` 必须显示：** 人类要一眼看出为什么交接。

**`context_bundle` 摘要：** 不显示全部字段，只显示关键的 3 个；完整 bundle 在 Level 2。

---

## 47. 验收标准

### 47.1 Calibration Ledger

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 分层抽样 | 每个 `(reviewer, verdict, severity)` 层有 ≥ `min_per_stratum` 样本 |
| 2 | 样本不可变 | 尝试修改 `sample` 记录被拒；更正走新记录 |
| 3 | 双向追溯 | 从 `comparison_id` 可追到 `verdict_id` → `prompt_version` → `model_id` |
| 4 | 指标可复算 | 给定 `formula_version` 和 `window`，历史指标可重算 |
| 5 | 假阴性高亮 | 月度报告中 `false_negative` 单独高亮，权重 3× |
| 6 | 动作有据 | 每个 `action` 带 `triggered_by.ledger_sample_ids` |
| 7 | 超时兜底 | 阈值调整 7 天未确认 → 自动执行 + 告警 |
| 8 | 回滚安全 | 30 天未改善 → 自动回滚；连续 2 次回滚 → 暂停自动调整 |
| 9 | incident 强制 | 事故相关 verdict 100% 进样本，不占随机额度 |
| 10 | 过期重抽 | `EXPIRED` 样本重新抽样，记录 `expired_count` |

### 47.2 2.G team_patch 折叠

| # | 检查 | 通过条件 |
|---|---|---|
| 11 | 默认折叠 | `SUCCEEDED` 默认 Level 0；`FAILED`/`HANDOFF` 默认 Level 1 |
| 12 | 循环可见 | `↻ 3 轮` 在 Level 1 可见，展开看每轮 |
| 13 | 失败点高亮 | 每轮回退原因在 Level 2 内联显示 |
| 14 | CI 等待分离 | `AWAITING_CI` 的等待时间单独标注，不计入团队耗时 |
| 15 | 预算透明 | `budget_used` 在 Level 2 可见，超额高亮 + 挪用来源 |
| 16 | 超轮次标记 | `coder_round > max` 时 `↻ N 轮 ✗ 超上限` 红色高亮 |
| 17 | 与 team_review 对齐 | 折叠符号、状态符号、交互一致 |
| 18 | handoff 原因 | `handoff` 节点显示 `reason` + `context_bundle` 摘要 |
| 19 | 工件可追溯 | 每个子状态链到对应工件 JSON |
| 20 | 决策链完整 | 从 `firewall` 到 `merge` 全链路可见，`team_patch` 和 `team_review` 折叠独立 |

---

## 附录 H：calibration_ledger schema 全文

### H.1 `sample`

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

### H.2 `blind_review`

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

### H.3 `comparison`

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

### H.4 `calibration_report`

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

### H.5 `calibration_action`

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

## 附录 I：月度报告 JSON 结构

### I.1 完整报告示例（节选）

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

## 附录 J：team_patch 决策视图 JSON 结构

### J.1 Level 0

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

### J.2 Level 1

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

### J.3 Level 2（循环）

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

### J.4 handoff 节点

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

**补充篇 III 结束。**

> **落地建议：**
> 1. **calibration_ledger 先只记录，不自动调整**——前 3 个月只生成报告，人工判断后再执行动作；验证指标可靠性后再开启 `auto_executable`。
> 2. **`incident_triggered` 抽样从第一天启用**——事故样本是最贵的校准输入，不能等。
> 3. **team_patch Level 1 的 `↻ N 轮` 和 `AWAITING_CI` 等待分离**是最小可用；先做这两个，再做 Level 2 的预算展开和回退原因聚合。
> 4. **`handoff` 节点的 `context_bundle_summary`** 是 team_patch 与 team_review 的视觉接缝，优先级高于其他 Level 2 细节。
> 5. **回滚窗口 30 天**不要缩短——指标改善需要时间，过早回滚会让自动调整永远“看起来失败”。

需要我继续展开 **calibration_ledger 与 2.G 决策日志的关联查询**（比如“从某条 decision 反查它是否被抽样、盲审结论是什么”），或者 **team_patch 的 `budget_realloc` decision 在 2.G 中如何呈现**？