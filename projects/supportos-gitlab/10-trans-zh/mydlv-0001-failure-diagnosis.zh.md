# MYDLV-0001 — 为什么修复从未落地

失败诊断 · SupportOS 工单 #62 · 导出时间 2026-12-10 09:46:54 · 创建于 2026-11-26 10:07:10

> **更正（2026-12-11）。** §3 的代码核对用的是 `Downloads/mydlv_cr-main`，它**不是**部署的代码树（两份相差 1,255 个文件）。
> 以 `mydlv_cr-main_prod_ghost` 为准，方案 #87 是对的：守卫先 rollBack 再抛异常（497–499），catch 又对空事务 rollBack
> （661–663），请求以 500 结束，jQuery 显示通用弹窗。#87 的补丁通过 `git apply --check` 与 `php -l`。所以失败在证据采集与
> 评审环节，而不是补丁本身。详见 01-spec/S2 §0–§1。

## 结论

十一天、三次 Opus 调用、5.49 美元、两份修复方案、一条已推送的预览分支，最终**合并零行代码**；而且运行记录本身已经
自相矛盾：`status: awaiting_approval` 与 `failure_kind: tests_failed`、`current_step: prepare`、`finished_at: null`
同时存在。

这里其实纠缠着两个彼此独立的失败：

- **流水线在七个地方失败，而这些是 SupportOS 的代码缺陷**（不是 MyDLV 的）。最严重的一条：模型诚实地说"我无法确认
  存在缺陷"，系统把它记成*测试失败*；而"我需要人给一个事实"这种结果根本没有归宿——尽管
  `AgentRunStatus::AwaitingHuman` 早就存在。
- **MyDLV 的缺陷至今未被证实。** 唯一能决定走哪个分支的事实——报错文本——从未被采集，尽管包含它的截图在
  10:07:10 就已上传，而一线回复却又向报障人索要截图。

## 1. 记录里可以确定的事实

| 事实 | 证据 |
|---|---|
| 报障：点击 2026 年 10 月申报表的提交按钮时报错，页面 `index.php`，Chrome 158 | 工单 #62 正文 |
| 截图于 10:07:10 上传，123,047 字节 | `ticket_attachments` #35 |
| 19 秒后由客户管理员 #17 受理，`screening: forwarded` | 审计 #36748 |
| 分类：`application_bug`，严重度 **high** → 后被人为改为 **medium**，风险 medium，置信度 0.6 | 审计 #36751、#36779 |
| 运行 #72：pre_scan 干净 → screen 可处理（0.85）→ scope 已确定 → route 转调查 | `agent_run_steps` #428–431 |
| 尝试 #23（10:07:34–10:16:09）：0 个文件，结果 `gave_up`；方案 #86 的 **diff 为空** | `ai_attempts` #23、`repair_proposals` #86 |
| 方案 #86 拒绝修改是正确的：它列出四个数据/环境层面的候选原因，而不是瞎猜 | #86 摘要 |
| 但它仍被记录为**失败运行，`failure_kind: tests_failed`** | 审计 #36778 |
| 10:20:27 以备注 "repair again" 驳回 → 重试以 **ai_task #103** 运行，而非一次运行（`agent_run_id: null`） | 审批 #74、`ai_tasks` #103 |
| 尝试 #24（10:20:28–10:31:33）：方案 #87，一个文件，真实的两个 hunk 的 diff | `ai_attempts` #24 |
| 方案 #87 于 2026-12-07 **被人手工**重新挂到运行 #72 上 | 审计 #40036 |
| 审批前就推送了预览分支：`agent/run-72-mydlv-0001-error-semasa-klik-button-subm` | 步骤 #443 |
| 2026-12-07 09:22:11 以备注 **"CR uiasgdluxwgasliudxkhaw.s"** 驳回，同一串乱码又被发布为客户可见评论和 `out_of_scope_reason` | 审批 #76、备注 #112、审计 #40046 |
| 工单状态仍是 `triaged`；`change_request_decision` 为空；`assigned_to` 自始至终未设置 | `tickets` #62、`auto_assignments` #8–#9 |
| 8 个证据项有 7 个始终停留在 `required`，包括 `error_stack` 和 `page_url`（而 URL 就写在正文里） | `ticket_evidence_items` #337–#343 |
| 没有任何一行服务端日志提到这张工单、它的运行或它的方案 | 导出文件最后一节 |

## 2. 失败链条 —— SupportOS 的七个缺陷

**F1 · 证据还不存在，钱已经花了。** 系统建了八个证据项，只采集到 `description`。`error_stack`、`environment`、
`deployed_commit`、`repro`、`similar_tickets` 始终是 `required` —— 而修复照样跑了两遍，用的还是 Opus。`page_url` 也停在
`required`，尽管 widget 正文里早已有该 URL，于是连唯一可以自动采集的事实都没采。一条能区分"required"和"collected"
的流水线，不应该在决定性的证据到位之前去调用一次 1.90 美元的模型。

**F2 · 一线回复索要的东西，工单里已经有了。** 备注 #109 要求提供"确切的报错信息或截图"—— 那张截图就是附件 #35，比该备注
早两分钟上传。报障人从此没有回复，工单沉默了 11 天。助手手里有附件元数据却没用；一线回复索要已上传的证据，等于教用户
"报障没用"。

**F3 · 诚实的拒绝被记成测试失败。** 尝试 #23 的结论是：任何代码改动都只能是猜测。这个结果在状态机里没有位置，于是落到
workspace 步骤，`PatchGuard` 以 "The patch contains no file header" 拒绝了空/stub patch，随后
`AdvanceAgentRun.php:532` 给这次运行贴上标签：

```php
WorkspaceOutcome::Failed => $this->fail($run, $result->reason,
    $result->setup ? $result->setupKind() : AgentFailureReason::TestsFailed),
```

没有跑过任何测试，也没有编译任何东西。原因文本讲的是 patch 头缺失，类型却写着 `tests_failed`。这是整份记录里破坏性最大的
缺陷：它给运行安了一个假原因，让"审批后失败"的漏斗数字不可信，并且惩罚了产品最希望模型具备的行为——拒绝瞎猜。
`AgentRunStatus::AwaitingHuman` 本就是为这种情况准备的，却没有被使用。

**F4 · 重试丢了出处。** 驳回 #86 启动了 `ai_task` #103，其尝试 #24 的 `agent_run_id: null`。因此方案 #87 直到 12 月 7 日
被人手工挂上之前，不属于任何一次运行。"我们批准的那份 diff 是哪次尝试产出的"这类问题，用现在的数据模型答不出来。

**F5 · 驳回方案，把它的预览分支变成孤儿。** 分支在审批前就被推送（设计如此），驳回时把 `preview_branch` 置空
（审计 #40049），却没有记录分支是否被删除。要么主机上留着一个无人跟踪的 `agent/run-*` 引用，要么分支已删而记录无法证明。
两种都比"保留引用并记录状态"要糟。

**F6 · 这张工单的关闭方式，谁也执行不了。** `out_of_scope: with_client`，理由是 "CR uiasgdluxwgasliudxkhaw.s"；同一串乱码
作为客户可见评论发布；`change_request_decision` 为空；没有变更请求记录；没有用平实语言给客户的解释；状态仍停在
`triaged`。SLA 也在同一时间戳被暂停。读备注 #112 的客户，实际上被告知的是"CR uiasgdluxwgasliudxkhaw.s"。

**F7 · 没有人真正拥有它。** 整个生命周期里 `assigned_to` 都是空。自动分派跑了两次，都返回 `nobody_fits`，
`funnel: {team: 0, receiving: 0, under_limit: 0}` —— 该项目根本没有团队成员，于是它上面每一张 widget 工单在结构上就没有
主人。流程文档里的"工单所有者"，直到 Emysha 12 分钟后手动介入、五周后又介入一次，才第一次存在。

| MYDLV-0001 的成本 | |
|---|---|
| 模型花费 | **5.49 美元**（repair 1.898481 + impact 1.831896 + repair 1.755391 + triage/first-level/embed 0.007247） |
| 缓存读取 | 3,583,466 tokens |
| 模型实际耗时 | 846 秒（14 分钟），三次调用，77 个工具轮次 |
| 经过时间 | 11 天，0 行合并，2 份方案，2 次驳回 |

## 3. MyDLV 的缺陷本身 —— 说得通，但尚未证实

方案 #87 指出 `frontend/controllers/returnapplication/ReturnApplicationController.php`（`actionSaveFormData`）里有两处
缺陷。本机没有 MyDLV 的代码库，所以这是方案的断言，不是经过核对的代码阅读：

- **D1 —— 按期间编号的流水号可能从 0001 重来。** 计数器是 `MAX(SUBSTR(reap_registrationno,-5,4))`，只按
  `DATE_FORMAT(reap_datefrom,'%Y%m') = period` 和 3 位站点码过滤。`reap_datefrom` 是用户填写的表单字段（`tarikh_mula`），
  而 `reap_period` 才是本动作自己写入的列。该期间任何 `reap_datefrom` 为空或填错月份的记录都会掉出 `MAX`，计数器从
  `0001` 重来，拼出的编号与该站点该月已发出的编号撞车 —— 这种故障只在受影响的月份出现。同源生成器
  `generateBodReferenceno()`（`console/controllers/returns/LeviController.php`）早就用存在性循环防住了这一点，这也是这份
  修复看起来可信的原因。
- **D2 —— 错误路径崩溃，而不是报告。** 处理器是 `catch (\Exception)`，并无条件调用
  `Yii::$app->db->transaction->rollBack()`。在某个分支已经回滚并重新抛出之后，这里会解引用一个已关闭/为 null 的事务，
  请求以 PHP 致命错误结束：AJAX 收到 500，jQuery 的 `success` 回调永不执行，用户看到的按钮毫无反应。同样的形状在上一行
  就有：`$statcode = $app->aiap_primarydepaturecode` 在用于拦截它的 `empty($app->aiap_primarydepaturecode)` 守卫**之前**
  就被读取了。

两者都与症状吻合，而 D2 比任何守卫消息都更能解释"什么都没发生"。但记录无法证明到底走了哪个分支，而且在有人去看系统里
已有的证据之前，永远无法证明。

### 任何写代码之前，最便宜的一步

1. **打开附件 #35**（`tickets/1/62/VaThNLMXnVm3DJtSU7MxAT8GzBKk3Im0RdwwUI0f.png`，123 KB）。红色弹窗的文字就在那张图里。
   一分钟就能定分支。
2. 读报障人 Network 面板里 `r=returnapplication/return-application/save-form-data&stat=1` 返回的 JSON `MESSAGE`，或该次
   提交对应的 `Yii::error` 日志行。
3. 然后：`No Station Code…` / `Permohonan Sudah Pun Telah Dihantar` / `Pembayaran telah pun dibuat` / `SESSION TIMEOUT…`
   → 数据或会话问题，在 MyDLV 后台处理，不改代码。空响应或 HTTP 500 且没有弹窗 → D2 成立，方案 #87 就是修复。
   202610 上 `reap_registrationno` 重复 → D1 成立。

## 4. 该修什么，按顺序

| # | 修复 | 位置 | 为什么重要 |
|---|---|---|---|
| 1 | 打开附件，把报错文本写到工单上 | 支持流程 | 把 11 天的猜测变成 1 分钟的判定 |
| 2 | 无改动方案以 `awaiting_human` 结束，并把它的问题作为待办 —— 不进入 workspace 步骤，不记失败类型 | `ProposeRepair`、`AdvanceAgentRun.php:532` | 模型的诚实拒绝必须是一等结果 |
| 3 | workspace 失败不再默认 `TestsFailed`；新增携带原因的 `patch_refused` 类型 | `AdvanceAgentRun.php:532`、`AgentFailureReason` | 假原因会污染漏斗和界面 |
| 4 | 证据闸门：`error_stack` 或 `page_url` 仍为 `required` 时不得发起修复调用；URL 从 widget 正文自动采集 | `RepairGate`、证据采集器 | 停止 1.90 美元的猜测；这些事实本来免费 |
| 5 | 一线必须先读已有附件，再决定是否索要 | 一线提示词/上下文 | 报障人被两次索要同一个东西 |
| 6 | 驳回备注必须有实质内容；`out_of_scope: with_client` 必须关联 CR 记录、写上平实语言的客户说明，并把工单移到终态 | `RejectRepairProposal`、`out_of_scope` 动作 | "CR uiasgdluxwgasliudxkhaw.s" 流到了客户面前 |
| 7 | 驳回时保留 `preview_branch`，或删除分支并记录删除 | 预览/驳回流程 | 不留孤儿 `agent/run-*` 引用 |
| 8 | 从被驳回方案发起的重试，必须带上 `agent_run_id` | `ai_tasks` 创建处 | 出处必须在重试后存活 |
| 9 | 没有任何团队成员的项目不得静默 `nobody_fits`；转给有具名负责人的 helpdesk 队列 | `AutoAssign` | 没有主人的工单，SLA 毫无意义 |

## 5. 验收测试

1. `affected_files: []` 的方案以 `awaiting_human` 结束，列出它的问题，不记录 `workspace` 步骤，也不写 `failure_kind`。
2. 被 `PatchGuard` 拒绝的 patch 记为 `patch_refused`，永远不记 `tests_failed`。
3. `error_stack` 处于 `required` 时不得发起修复调用，界面要说明缺哪项证据、由谁提供。
4. 正文含 URL 的 widget 工单，`page_url` 自动采集。
5. 驳回备注少于 12 个字符，或在 `out_of_scope: with_client` 决定下没有变更请求 id 的，校验必须拒绝。
6. `out_of_scope: with_client` 必须要求 CR id、写入客户可见的马来语说明，并把工单移出 `triaged`。
7. 驳回之后，要么 `preview_branch` 在主机上仍可解析，要么分支已删**且**删除有记录。
8. 从被驳回方案发起的重试，其 `ai_attempt` 上的 `agent_run_id` 不为空。

## 6. 本报告未能核实

- 本机没有 MyDLV 源码；D1/D2 是方案的断言，只做了合理性检查。
- 截图未包含在导出文件中，弹窗文本未知。
- 导出中没有这张工单的服务端日志，因此无法确认走了哪个分支。
- 预览分支在主机上是否仍然存在。
- 备注 #109 之后，报障人是否收到过任何回复。
