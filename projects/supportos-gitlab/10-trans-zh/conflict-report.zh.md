# SupportOS 冲突报告（Aliran Tiket SupportOS 与 GitLab main 对照）

- 项目：`supportos-gitlab` · 负责人 [Leader] · 日期 2026-12-09
- 制度来源：GitLab `main` @ `fb1dd7080`（2026-12-08），本地副本 `C:\Users\Admin\work\supportos-gitlab`
- 文档来源：`Aliran Tiket SupportOS.md`（负责人副本，"disemak 25 Nov 2026"）
- 说明：本次所有结论均从代码树中直接读出，未依赖摘要；英文原文登记表见 `00-brief/conflicts/01-register.md`

## 一、摘要

共 12 项冲突：**1 项阻断（blocking）**、3 项高、5 项中、3 项低。

其中 C-01、C-02、C-12 是同一事件的三面（规则、界面、日期）：**D-407（2026-11-26）在文档复核的次日取消了"风险阈值决定是否需变更申请"这一规则**。C-03 解释了为什么这次变更没有被发现。其余九项与 D-407 无关，是各自独立的偏差。

## 二、分级明细

| 编号 | 文档所述 | 代码实际 | 严重度 | 应由谁修改 |
|---|---|---|---|---|
| C-01 | "风险 ≥ 客户规则 → 需 CR"，默认 Medium，并附风险×规则矩阵 | `ChangeRequestRequirement::requiredFor` 仅当有人把 `change_request_decision` 置为 `needed` 才为真；风险等级只决定**审批人数**（1/1/2），不再决定是否需要 CR | **阻断** | 负责人决策：文档为目标（推翻 D-407）或文档过期（按 D-407 改写） |
| C-02 | 步骤 3：**Clients → client → Service rules** 设置 CR 阈值 | 该控件已不存在；页面为 `Clients → Rules`，其中只有"新范围工单类型"（New-scope ticket types）；请求类会拒绝该字段 | 高 | 文档 |
| C-03 | 文档脚注引用 D-242/D-252/D-340/D-269，未提 D-249 | D-249（`:6574`）仍以生效规则形式书写，且列出迁移与 13 个测试；D-407（`:8948`）从未点名 D-249，而该文件在另外 21 处都明确写了 Supersedes | 高 | 代码库：给 D-249 加一行"已被 D-407 取代" |
| C-04 | "Unijaya 员工必须是项目成员" | 六个角色完全绕过成员校验：SuperAdmin、UnijayaAdmin、Director、**Helpdesk**、PM、ClientAdmin（`seesAllProjects()`） | 高 | 文档，或改产品 |
| C-05 | "触及安全代码的修复会一直被扣住，直到**2 人**放行" | 只有当同一次运行同时触发 KIV-A 与 KIV-B 时才要求两个不同的人；仅触发 KIV-B（安全路径）的运行只需一人加注放行 | 高 | 文档，或给 KIV-B 增加第二审批人 |
| C-06 | 矩阵行"合并或关闭 MR"：Developer ✓、Tech Lead ✓、PM ·、Admin · | SupportOS 从不执行合并：`git:sync-merge-requests` 只同步宿主机状态；合并权限属于 GitLab 成员角色。另一方面 PM/Director/UnijayaAdmin 在 SupportOS 内拥有 `DEV.*` | 中 | 文档（注明是 GitLab 侧权限） |
| C-07 | "任何人都不能批准自己的工作" | 审批被禁止（`RepairProposalPolicy::approve`、CR 发起人不可审批），但提出者可以**自己发布**已获批准的修复为合并请求，也可撤回自己的提案 | 中 | 文档（写"审批"而非"处理"） |
| C-08 | "工单负责人 = 被指派的 Unijaya 员工"，红线圈回负责人 | 只有六个角色可成为负责人：SystemAnalyst、TechLead、SeniorDeveloper、Engineer、JuniorDeveloper、DevOps；**Helpdesk 与 PM 永远不会是负责人**，尽管两者都能操作工单 | 中 | 文档 |
| C-09 | "Developer = Engineer、Junior Developer、System Analyst" | 三者权限并不相同：SystemAnalyst 无 `AGP.view`、拥有完整 `GIT.*`；Junior 无 `AGP.view`；只有 Engineer 同时拥有 `GIT.view/create` 与 `AGP.view` | 低 | 文档 |
| C-10 | "阶段名称依照 main 最新（D-371）"，正文却使用 Triage / Override 等动作词 | D-371 规定的是**旅程阶段**名称（Received/Reviewing/Quick Check/Fixing/Approval/Final Check/Done）；Triage 与 Override 是工单卡片上的**动作**（动作归位由 D-417/D-418 规定） | 低 | 文档（双引用） |
| C-11 | （非文档，仓库对仓库）TC-001 §2.4 将 D-419–D-518 预留给 GitHub 线 | `gl/feat/delivery-steps-journey` 已使用 **D-419**（Push / Verified Staging / Production 进入阶段条）与 **D-420**（数据库/数据/API 类工单转人工派给开发者） | 中 | 负责人：先合并或先改号 |
| C-12 | "disemak 25 Nov 2026" | D-407 的日期是 2026-11-26 —— 文档的 CR 章节只正确了一天 | 低 | 仅供 C-01 参考的时间背景 |

## 三、三项需要优先处理

### C-01（阻断）：CR 的触发条件

文档说：风险等级 ≥ 客户规则时需 CR，默认 Medium。
代码说：

```php
public function requiredFor(Ticket $ticket): bool
{
    return $ticket->change_request_decision === ChangeRequestDecision::Needed;
}
```

`app/Domain/Changes/ChangeRequestRequirement.php:19` 的原话是"`clients.change_request_required_from` is no longer read"（该字段不再被读取）；`UpdateClientRequest.php:47` 同样写明该阈值"不再接受、不再读取"。字段仍保留在数据库中，只是为了不做破坏性迁移。

**影响**：若按文档开卡，会把负责人在 11 月 26 日主动取消的治理重新装回去 —— 而取消的原因正是"一个普通的 Medium 缺陷（TKT-QYM7CBOZIJ）被要求提交 CR"。风险并未失去作用，它现在只决定审批人数。

### C-04（高）：成员制并非绝对

`app/Enums/Role.php:80` 的 `seesAllProjects()` 对六个角色返回 true，其中 `RepairProposalPolicy` 直接把它当作"无需成员身份"的旁路。**Helpdesk 拥有一切工单读/写权限，且无需是项目成员** —— 这可能是有意（服务台跨客户），但与文档的绝对表述相反，且是矩阵中权限面最宽的一行。

### C-05（高）：安全代码的"两人放行"并不总是两人

`ReleaseAgentHold.php:70` 与 `AgentRunHoldPolicy.php:67` 的规则是"同一人不得在同一次运行上放行两个扣留"，而不是"每次放行都要两个人"。一次仅因安全路径被 KIV-B 扣住的运行，一名内部用户加注即可放行。文档对客户承诺的"两人"，目前并不成立。

## 四、已核实一致的部分

以下文档陈述已逐项在代码中确认，登记表因此只是差异清单，而非对文档的全盘否定：

- 提交工单：Developer 无权（Engineer/Junior/SystemAnalyst 只有 `HDM.view/update`，无 `HDM.create`）
- 新工单筛选：仅 Client Admin（`TicketPolicy::screen`，且限本客户）
- 分诊/覆盖/回复：客户侧角色无 `HDM.update`，与矩阵一致
- CR 权力拆分：TechLead/SeniorDev 只能提出（`$crmRaise`），ClientAdmin/PM 可审批（`$crmApprove`）
- 客户试用："It works / Not yet" 由该客户的客户侧用户回答
- "Propose a repair" / "Handle manually"：`ProposeRepair`、`TakeOverFromAgent` 及对应组件均存在
- 新修复仍需审批、新范围需先过 CR、设置不全则无 AI 修复、安全路径会被扣留
- "Override → Risk tier → Save & pin"：界面按钮即为 "Save & pin"，保存后以 `triage_locked` 锁定标签
- 风险等级默认 Medium 来自 `TicketCategory`

## 五、待决事项

1. **C-01 的方向**：文档是目标状态（需恢复客户级风险阈值、推翻 D-407），还是过期文档（按 D-407 重写）？此问题决定后续所有卡片。
2. **C-04**：是否要把 Helpdesk 纳入成员制？这是产品变更，影响所有服务台人员的可见范围，需要独立的决策记录。
3. **C-05**：安全路径是否要真的两人放行？若要，需改表结构（放行人变为列表或增加 `approved_by`）。
4. **C-11**：`gl/feat/delivery-steps-journey` 先合并还是先改号？D-419 还会再次让文档的阶段词汇落后一版。

## 六、核验方式

```bash
cd C:/Users/Admin/work/supportos-gitlab
git log -1 --format='%h %s'                                                                # fb1dd7080
grep -n "no longer read" app/Domain/Changes/ChangeRequestRequirement.php app/Models/Client.php
grep -n "no longer accepted or read" app/Http/Requests/UpdateClientRequest.php             # :47
ls resources/js/Components/Clients/                                                        # ClientRules.vue / NewScopeTypes.vue
grep -n "function seesAllProjects" -A12 app/Enums/Role.php                                 # C-04
grep -n "hasReleasedAnotherHold" -A8 app/Domain/Agent/ReleaseAgentHold.php                 # C-05
grep -n "^### D-249" docs/DECISIONS.md && grep -n "^### D-407" docs/DECISIONS.md
git log --oneline gl/main..gl/feat/delivery-steps-journey                                  # C-11
```
