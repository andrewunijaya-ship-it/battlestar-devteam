# Report 补充篇 II：reviewer prompt 契约 + 2.G 决策视图呈现

> 承接 `report.md` 与 Part II。本篇补两块：(1) **四路 reviewer 的 prompt 契约与评分标准**——让审查可复现、可校准、可审计；(2) **2.G 决策视图中 team_review 的呈现**——让四路报告可折叠、冲突可定位、人类可快速裁决。可直接追加为 `report.md` 的 Part III。

---

## 目录（补充篇 II）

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
35. [验收标准](#35-验收标准)
- [附录 F：prompt 模板全文](#附录-fprompt-模板全文)
- [附录 G：决策视图 JSON 结构](#附录-g决策视图-json-结构)

---

## 25. Prompt 契约的设计原则

| # | 原则 | 含义 |
|---|---|---|
| R1 | **输入白名单** | 每个 reviewer 的 prompt 只注入自己的可见工件（16 节信息隔离表）；不可见工件用占位符 `[REDACTED]` 替代，防止 prompt 泄漏 |
| R2 | **输出结构化** | 输出必须是 JSON，字段与工件 schema（附录 D）一一对应；解析失败 → `request_changes(parse_error)`，不重试 |
| R3 | **评分可解释** | 每个 verdict 必须附带 `scoring` 对象，列出各维度分数和扣分理由；禁止“黑盒 approve” |
| R4 | **版本化** | 每个 prompt 带 `prompt_version`；`ReviewVerdict` 记录 `prompt_version`，用于校准和回滚 |
| R5 | **温度固定** | reviewer 温度固定 `0.1`（安全 reviewer `0.0`）；禁止采样导致结论漂移 |
| R6 | **禁止跨 reviewer 可见** | prompt 中不出现其他 reviewer 的结论；arbiter 是唯一聚合点 |
| R7 | **示例内嵌** | 每个 prompt 带 2–3 个 few-shot 示例，覆盖 approve / request_changes / block 三态 |
| R8 | **确定性优先** | 能规则判定的（protected path、label、密钥模式）先走规则，LLM 只做语义判断 |

**为什么需要 R3：** 如果只输出 `approve`，人类无法判断 agent 是否“看懂了”。`scoring` 对象让人能快速扫一眼“哪些维度扣分了”，比读全文快 10 倍。

---

## 26. 通用 prompt 骨架

所有 reviewer 共享以下结构，差异只在 `role_section`、`task_section`、`scoring_rubric`：

```
[SYSTEM]
You are {role_name}, an independent code reviewer on {team_review}.
You review ONE patch at a time. You do NOT modify code.
You output ONLY valid JSON matching the schema below.
Temperature is 0.1; be deterministic. If uncertain, choose request_changes, not approve.
Prompt version: {prompt_version}.

[CONTEXT]
intent: {Intent}
plan: {Plan}                     // 或 [REDACTED]
patch: {Patch}
{visible_artifacts}              // 按 reviewer 白名单注入

[ROLE_SECTION]
{reviewer 专属职责描述}

[TASK_SECTION]
{reviewer 专属检查清单}

[SCORING_RUBRIC]
{reviewer 专属评分标准}

[OUTPUT_SCHEMA]
{JSON schema，见附录 D}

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

---

## 27. correctness_reviewer prompt 与评分

### 27.1 可见工件

`Intent`、`Plan`、`Patch`、`TestReport`。**不可见：** `LintReport`、`PR`、`DocsPatch`。

### 27.2 职责

判断补丁是否**逻辑正确、覆盖验收标准、处理边界、测试充分**。

### 27.3 检查清单（task_section 摘要）

| # | 检查项 | 判定 |
|---|---|---|
| C1 | `Intent.acceptance_criteria` 每条是否被代码或测试覆盖 | 逐条映射 |
| C2 | 空值/边界/异常路径是否处理 | 看 diff |
| C3 | 错误是否被吞掉（`catch {}` 空块、忽略返回值） | 看 diff |
| C4 | 并发/重入/幂等是否被破坏 | 看 diff |
| C5 | `TestReport` 的 `coverage_delta` 是否与改动匹配 | 看 `TestReport` |
| C6 | `TestReport.failures` 是否真的与本次改动无关（flaky 判定） | 看 `failures` |
| C7 | 是否触碰 `Intent.out_of_scope` 的内容 | 看 diff + `Intent` |
| C8 | 是否有“测试通过但断言错误”的模式（如 `assert true`） | 看 diff |

### 27.4 评分标准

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

### 27.5 输出示例（JSON）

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

---

## 28. security_reviewer prompt 与评分

### 28.1 可见工件

`Intent`、`Patch`、`LintReport.sast`、依赖变更（`Cargo.toml` / `package.json` diff）。**不可见：** `TestReport` 细节、`PR`、`DocsPatch`。

### 28.2 职责

识别**安全漏洞、密钥泄漏、供应链风险、权限扩散、注入面**。

### 28.3 检查清单

| # | 检查项 | 判定 |
|---|---|---|
| S1 | 硬编码密钥/token/密码（正则 + 熵 > 4.5） | 规则 + LLM 确认 |
| S2 | 命令注入（`exec`/`spawn` 拼接用户输入） | 看 diff |
| S3 | SQL/NoSQL 注入（字符串拼接查询） | 看 diff |
| S4 | 路径遍历（`..`、绝对路径拼接） | 看 diff |
| S5 | 反序列化不安全（`pickle`、`eval`、`unsafe`） | 看 diff |
| S6 | 权限提升（`chmod 777`、`sudo`、root 容器） | 看 diff |
| S7 | 供应链（新依赖未固定版本、已知 CVE） | 看依赖 diff + CVE DB |
| S8 | SSRF（服务端请求用户可控 URL） | 看 diff |
| S9 | 日志泄漏敏感信息（token、PII 写入日志） | 看 diff |
| S10 | 加密误用（ECB、固定 IV、弱随机） | 看 diff |
| S11 | SAST 报告中的 `critical` 是否被修复或豁免 | 看 `LintReport.sast` |

### 28.4 评分标准

```
security_score = 1.0
  − 0.50 × (critical 发现数 > 0 ? 1 : 0)      // 任一 critical 直接 < 0.5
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
| `no_downgrade: true` | 预算耗尽时**不降级模型**，直接 `ESCALATED` |
| 双模型交叉 | 关键路径（认证/加密）由 `paid-pro` + 专用安全模型各跑一次，结论不一致 → `ESCALATED` |
| 规则优先 | S1/S6/S11 先走规则，规则命中直接 `block`，LLM 只做确认和补充 |
| 不可豁免 | `block` 级发现不允许 arbiter 覆盖，只能人类 break-glass |

### 28.5 输出示例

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

## 29. architecture_reviewer prompt 与评分

### 29.1 可见工件

`Intent`、`Plan`、`Patch`、`DocsPatch`。**不可见：** `TestReport`、`LintReport`。

### 29.2 职责

判断**设计合理性、耦合、模式一致性、可维护性、ADR 触发**。

### 29.3 检查清单

| # | 检查项 | 判定 |
|---|---|---|
| A1 | 是否引入循环依赖 | 看 import diff |
| A2 | 是否破坏分层（如 UI 层直接调 DB） | 看 diff |
| A3 | 是否重复造轮子（已有工具/库未用） | 看 diff + `Plan` |
| A4 | 公共 API 变更是否更新 `DocsPatch` | 看 `DocsPatch` |
| A5 | 是否触发 ADR（执行模型/安全模型/重放幂等性/存储） | 看 diff + 仓库 ADR 规则 |
| A6 | 命名/结构是否与既有代码一致 | 看 diff + 上下文 |
| A7 | 是否有“临时 hack”未标记 `TODO` | 看 diff |
| A8 | 配置/常量是否外置（无硬编码魔法值） | 看 diff |

### 29.4 评分标准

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

### 29.5 输出示例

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

---

## 30. policy_reviewer prompt 与评分

### 30.1 可见工件

`Intent`、`Plan.target_files`、`PR.checklist`、repo 配置（`.ship/`、`CODEOWNERS`、`ADR/`）。**不可见：** `Patch` 内容。

**为什么 policy 不看 diff：** policy 判断的是“这个变更是否触发了某条治理规则”，依据是**文件路径、label、checklist、目标文件**，不是代码内容。看 diff 反而会让 policy reviewer 越界做 correctness 判断。

### 30.2 职责

判断**label 合规、protected path、审批规则、ADR 触发、发布门控**。

### 30.3 检查清单（大部分走规则）

| # | 检查项 | 判定方式 |
|---|---|---|
| P1 | 关联 issue 是否有必要 label（`bug`/`feature`/`security`） | 规则 |
| P2 | 是否触碰 protected path（`.github/`、`CODEOWNERS`、`ship/`） | 规则 |
| P3 | 是否触发 ADR（路径匹配 `ADR_TRIGGER_PATHS`） | 规则 |
| P4 | 是否触发审批（`risk_level` 映射） | 规则 + 2.F |
| P5 | `PR.checklist` 是否完整 | 规则 |
| P6 | commit message 是否符合 Conventional Commits | 规则 |
| P7 | 是否涉及 release 门控（`release/*` 分支、版本文件） | 规则 |
| P8 | 是否有 `needs-human` label 但未审批 | 规则 |

**LLM 只在 P1 和 P5 的语义判断上参与**（label 是否恰当、checklist 描述是否敷衍），其余全规则。

### 30.4 评分标准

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

### 30.5 输出示例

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

## 31. arbiter prompt 与聚合

### 31.1 可见工件

四路报告**的摘要**（不是全文）：每路的 `verdict`、`severity`、`scoring` 总分、`blocking_reasons` 前 3 条。**不可见：** 原始 diff、其他 reviewer 的完整报告。

### 31.2 职责

**聚合，不重新审查。** arbiter 的判断依据是四路结论，不是代码本身。它的价值是**冲突裁决和优先级排序**。

### 31.3 聚合规则（规则优先，LLM 兜底）

```
arbiter.aggregate(reports):
  # 规则层（不调 LLM）
  if any(r.verdict == block): return BLOCKED
  if all(r.verdict == approve): return APPROVED
  if count(approve) >= 3 and no(request_changes with severity=high):
      return APPROVED
  if count(approve) == 2 and count(block) == 2:
      return ESCALATED   // 冲突
  # LLM 层（仅当规则无法判定）
  return llm_arbitrate(reports)   // 输出 request_changes 或 ESCALATED
```

**LLM 层只在以下情况调用：**

- 3 路 `request_changes` + 1 路 `approve`，且 severity 不一致；
- 2 路 `request_changes` + 2 路 `approve`（非 block）。

**LLM arbiter 的 prompt 约束：**

| 约束 | 说明 |
|---|---|
| 输入只有摘要 | 不给全文 diff，防止 arbiter 越权重审 |
| 输出只有 3 个值 | `request_changes` / `escalate` / `approve`（后者仅当四路无 block 且 ≥3 approve） |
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

---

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
| **四路独立性** | 四路结论完全相同的比例 | ≤ 60%（过高说明信息隔离失效） |

**假阴性是最高优先级：** 漏掉问题比误报更危险。假阴性率超 5% → 该 reviewer 的 `approve` 阈值上调（如 0.85 → 0.90）。

### 32.3 盲审流程

```
1. 从 APPROVED 的 verdict 中随机抽 5%（按 reviewer 分层）
2. 人类 reviewer 不看 agent 结论，独立审查
3. 记录人类 verdict + scoring
4. 比对，写入 calibration_ledger
5. 月度汇总，触发调整
```

**盲审样本量：** 每月至少 20 个/ reviewer；低于 20 时扩大抽样率。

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

---

## 33. 2.G 决策视图：team_review 呈现

### 33.1 设计目标

| # | 目标 | 反例 |
|---|---|---|
| V1 | **一眼看懂结论** | 不要让人读完四份报告才知道 approve 还是 block |
| V2 | **冲突可定位** | 2 approve / 2 block 时，高亮冲突维度，不藏 |
| V3 | **扣分可解释** | 每个 verdict 展开后能看到 `scoring` 各维度 |
| V4 | **工件可追溯** | 每个报告链到 `patch_hash`、`prompt_version`、`model_id` |
| V5 | **不淹没主链路** | team_review 默认折叠为一行；展开才看四路 |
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

Level 3: 原始工件（点击“查看完整 JSON”）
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
| `(4/4, 13s)` | 结论 + 投票数 + 耗时，一行看懂 |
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

**默认展开到 Level 1，且高亮 `request_changes` 行。** `blocking_reasons` 直接内联显示，不需要再点。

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

**BLOCKED 时 security 行红色高亮，规则命中标记。** 人类可点击“break-glass”绕过，但需填写原因。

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

**ESCALATED 是唯一默认展开到 Level 1 且显示操作按钮的状态。** 冲突原因由 arbiter 的 `arbiter_reasoning` 生成，不重新审查。

### 33.7 审批门呈现（衔接 2.F）

```
01:22:25  approval       requested  risk=high  approvers=2  ▾
          ├─ 待审批: alice (tech-lead), bob (security)
          ├─ context_hash: b7c2 (绑定 ReviewVerdict + CommitRef + PR)
          ├─ 超时: 4h 后升级, 24h 后拒绝
          └─ [查看 ReviewVerdict]
```

**审批门与 team_review 分开显示**，但 `context_hash` 链接到 `ReviewVerdict.hash`。审批人点击“查看 ReviewVerdict”直接跳到 33.4/33.6 的视图。

---

## 34. 冲突可视化与人类裁决

### 34.1 冲突矩阵

当四路结论不一致时，显示一个 4×4 矩阵：

```
              corr   sec    arch   policy
correctness    —     ✓      ✓      ✓
security       ✓     —      ✓      ✗
architecture   ✓     ✓      —      ✓
policy         ✓     ✗      ✓      —
```

- `✓` = 两路结论一致（均 approve 或均 block）
- `✗` = 两路结论冲突（一 approve 一 block）
- `—` = 对角线

**作用：** 人类一眼看出冲突集中在哪两路之间。上例中 `security ↔ policy` 冲突，说明“安全判断认为有风险，但策略判断认为触碰了受保护路径”——这两者可能相关，人类可聚焦。

### 34.2 人类裁决选项

| 选项 | 条件 | 动作 |
|---|---|---|
| **同意 block** | 任一路 block | `JobResult(failed, human_block)` |
| **break-glass** | 任一路 block | 记录 `mode: break_glass`，要求填写原因，24h 后复核 |
| **要求修改** | 任一路 request_changes | `handoff` 回 team_patch，带冲突摘要 |
| **override approve** | 仅 ESCALATED | 记录 `mode: human_override`，审计高亮，不自动合并 |
| **重新审查** | 任一路结论可疑 | 触发新 `handoff` 到 team_review，`review_round++` |

**override approve 的约束：**

- 仅 `ESCALATED` 状态可用（`BLOCKED` 不可 override，只能 break-glass）；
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

---

## 35. 验收标准

| # | 检查 | 通过条件 |
|---|---|---|
| 1 | 输入白名单 | 任一 reviewer 的 prompt 不含不可见工件；`[REDACTED]` 占位符可见 |
| 2 | 输出结构化 | 任一 reviewer 输出可解析为附录 D schema；解析失败 → `request_changes(parse_error)` |
| 3 | 评分可解释 | 任一 verdict 展开后可见 `scoring.components` 各维度分数 |
| 4 | prompt 版本化 | `ReviewVerdict` 记录 4 个 `prompt_version` + arbiter `prompt_version` |
| 5 | 温度固定 | reviewer `temperature ≤ 0.1`，security `= 0.0` |
| 6 | 规则优先 | protected path / label / 密钥模式命中时，规则先于 LLM 判定 |
| 7 | 安全不降级 | `security_reviewer` 超预算 → `ESCALATED`，不降级 |
| 8 | 四路并行 | 总耗时 ≤ max(四路) + arbiter；不串行 |
| 9 | 仲裁规则 | 2 approve / 2 block → `ESCALATED`；≥3 approve 且无 high → `APPROVED` |
| 10 | arbiter 不越权 | arbiter prompt 不含完整 diff；不新增发现 |
| 11 | 折叠层级 | APPROVED 默认 Level 0；REQUEST_CHANGES/BLOCKED/ESCALATED 默认 Level 1 |
| 12 | 冲突矩阵 | ESCALATED 时矩阵可见，冲突对高亮 |
| 13 | 裁决可达 | ESCALATED 时人类操作按钮 1 次点击可达 |
| 14 | override 约束 | `override_approve` 仅 ESCALATED 可用，原因 ≥ 50 字 |
| 15 | context_hash 链接 | 审批门 `context_hash` 可跳到 `ReviewVerdict` |
| 16 | 校准回路 | 盲审样本写入 `calibration_ledger`，月度报告生成 |
| 17 | 假阴性告警 | 假阴性率 > 5% 时该 reviewer `approve` 阈值自动上调 |
| 18 | 决策链完整 | 2.G 视图从 `handoff.requested` 到 `human_override` 全链路可见 |

---

## 附录 F：prompt 模板全文

### F.1 correctness_reviewer（完整）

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
  >= 0.85 → approve (low)
  0.60–0.85 → request_changes (medium)
  < 0.60 → request_changes (high)
  any security-relevant logic error → block (high)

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
- blocking_reasons ≤ 5.
- Output JSON only.
```

### F.2 security_reviewer（差异部分）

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
  1.0 and no findings → approve
  0.80–1.0 with medium → request_changes (medium)
  0.50–0.80 → request_changes (high)
  < 0.50 or any critical → block (high)

[SPECIAL_RULES]
- S1/S6/S11 hit by rule → immediate block, LLM confirms only.
- Critical path (auth/crypto) → dual-model cross-check.
- No downgrade on budget exhaustion → ESCALATED.
```

### F.3 architecture_reviewer（差异部分）

```
[ROLE_SECTION]
Judge design soundness, coupling, pattern consistency, maintainability,
and ADR triggering. You are NOT reviewing logic or security.

[TASK_SECTION]
A1. No new circular dependencies.
A2. Layering preserved (no UI→DB direct).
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
  >= 0.90 → approve
  0.70–0.90 → request_changes (medium)
  < 0.70 → request_changes (high)
  ADR required not triggered + affects execution model → block
```

### F.4 policy_reviewer（规则为主）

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
P4. Approval required by risk_level mapping (rule → 2.F).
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
  1.0 → approve
  0.70–1.0 → request_changes (medium)
  < 0.70 → block (high)
```

### F.5 arbiter（摘要输入）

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
if any block → BLOCKED
if all approve → APPROVED
if count(approve) >= 3 and no high request_changes → APPROVED
if count(approve) == 2 and count(block) == 2 → ESCALATED
else → LLM_DECIDE

[LLM_DECIDE]
Choose one: request_changes | escalate | approve
- If choosing request_changes: cite specific reviewer + rule.
- If choosing escalate: state which two reviewers conflict.
- If choosing approve: only allowed if no block and ≥3 approve.

[CONSTRAINTS]
- Do not mention issues not present in summaries.
- Output JSON only.
```

---

## 附录 G：决策视图 JSON 结构

### G.1 主链路节点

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

### G.2 Level 1 展开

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

### G.3 Level 2 展开（单路）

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
      "issue": "错误被 `let _ =` 吞掉",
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

### G.4 ESCALATED 冲突视图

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

**补充篇 II 结束。**

> **落地建议：**
> 1. **prompt 先落 correctness + policy**（一个 LLM 语义、一个规则为主），两周内可跑通；security / architecture 用同一骨架扩展，风险低。
> 2. **`scoring.components` 从第一天就写**——它是校准的唯一依据，后补成本高。
> 3. **2.G 的折叠层级先做 Level 0 + Level 1**，Level 2 用“查看完整 JSON”兜底；不要一开始做花哨可视化。
> 4. **冲突矩阵**是 ESCALATED 场景的最小可用视图；没有它，人类要在四份报告里找矛盾，裁决速度会慢 5–10 倍。
> 5. **`override_approve` 的 50 字原因**不是形式主义——它是审计和校准的输入，比“点了通过”有价值得多。

需要我继续展开 **calibration_ledger 的 schema 与月度报告生成逻辑**，或者 **2.G 视图里 team_patch 9 子状态的折叠呈现**（与 team_review 对齐）？