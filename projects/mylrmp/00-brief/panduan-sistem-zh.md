# MyLRMP — 新人入门报告（中文）
**给 Andrew · 2026-12-15 · 依据：`andrew_dev` @ b22324af、SRS 数据、演示站实机**

---

## 0. 一页看懂

**MyLRMP**（myLRMP = *Sistem Bersepadu Racun Makhluk Perosak*，农药综合系统）是马来西亚农业部（Jabatan
Pertanian）用来管理「农药从申请到上市、再到执法」的系统。

- **三个门户**：公众（`/`）、公司（`/industri`）、官员（`/pegawai`）。旧的 `/admin`、`/console` 已废弃，
  旧地址一律跳到官员门户的「Pentadbiran Sistem」。
- **体量**：13 个菜单元模块（门户里），SRS 里 **11 个模块、55 条流程、370 个步骤**；**5 条泳道**
  （谁来做：Syarikat / Pegawai / Pengurusan / Lembaga / Sistem）；**73 张表单**（其中 70 张已挂进流程）；
  **43 个官员角色**；模块之间的交接 **119 处**（67 处已打通）。
- **一条主干流程**：公司提交农药登记申请 → 初筛 → 名称审核（KU 批准）→ Borang A → 技术评估 → 标签审核 →
  JKT 会议 → 董事会决定 → 缴费（通知后 48 小时）→ 批准，拿到证书 + 带二维码的标签。中间可发 **kuiri
  （查询）**，公司 5 个工作日内答复。状态机共 **14 个状态**（见 §3）。
- **原型进度**：阶段 1 的模块（RACUN 登记、ADMIN、e-LAB、标签、数据技术）大体可用；阶段 2 部分可用。
  370 步里 **109 步**有真实页面或表单；DOA 还有 **496 个**待答问题（已决定 211 个）。
- **你的工作**：ADMIN（Pentadbiran Sistem）模块的收尾（T1–T7），见 §6。

---

## 1. 谁在用：三个门户

| 门户 | 网址 | 谁 | 能做什么 |
|---|---|---|---|
| 公众 | `/` | 任何人 | 查已登记农药（`/produk`）、Warta（`/warta`）、扫码核验（`/semak`）、BKRPB 目录、市价、e-Info 监测、计算器、投诉 |
| 公司 | `/industri` | 农药公司（Pendaftar 等） | 新登记申请（初筛 → Borang A）、答复查询（kuiri）、看倒计时与期限、缴费/付款、自己的申请清单与状态 |
| 官员 | `/pegawai` | DOA 官员（43 个角色） | 菜单 = 13 个模块（见 §2）；首页「Tugasan Saya」是轮到你处理的事；右上角搜索、通知、Peta Aliran（流程图）… |

> 演示账号：登录页都有「**Lihat Akaun Demo**」按钮，点开是公司或官员样例账号，**不需要也不要记密码**。

---

## 2. 系统能做什么（13 个菜单模块 / 11 个 SRS 模块）

| 模块（门户代码） | 一句话：做什么 | 阶段 |
|---|---|---|
| **RACUN** — Pendaftaran Racun | 农药产品登记：申请、初筛、名称、技术评估、标签、董事会、缴费、批准、证书 | 1 |
| **RACUN** — Label Produk | 商品名审核、标签评估、换标签、加包装规格、BAJA 标签 | 1 |
| **RACUN** — Data Teknikal | 技术数据评估：药效、毒理、保质期、包装、MRL、个案 | 1 |
| **e-LAB** — Makmal | 实验室样品：登记、执法、PRM / 投诉 | 1 |
| **ADMIN** — Pentadbiran Sistem | 用户、权限、系统设置、参考资料、审计日志（**你的模块**） | 1 |
| **e-IKLAN** — Iklan Racun | 农药广告：初步询问、申请、审批、撤销与暂停 | 2 |
| **e-IMPORT** — Import & Eksport | 进口许可、出口支持信、活性成分通知 —— **在 e-Lesen LRMP 里办**（本系统只做入口） | 2 |
| **e-LESEN** — Pelesenan | 在线考试、场次、题库 —— 执照/许可/场所也在 **e-Lesen LRMP** | 2 |
| **i-MONITORING** — Pemantauan | 登记后监测：境外残留、中毒个案、容器回收、PRM 计划 | 2 |
| **i-SURVEILLANCE** — Penguatkuasaan | 执法：情报、行动队伍、突击、调查、起诉 | 2 |
| **BAJA** — Pendaftaran Baja | 化肥登记：新登记、重新登记、变更、撤销、特案（范围待 DOA 确认） | 2 |
| **i-SERVICES** — Perkhidmatan | 综合服务：目录、收费、投诉、资料库、公开查询 | 2 |
| **MOBILE** — 手机应用 | 一套手机 PWA：公众/农民、公司、外勤官员各看各的菜单 | 2 |

> 说明：SRS 的「11 个模块」里，Label Produk 和 Data Teknikal 算在 RACUN 之下，e-IMPORT / e-LESEN 由
> e-Lesen LRMP 承接；门户菜单为了好看把它们拆成 13 个入口。

**每条流程都按「5 条泳道」写**（谁来做，流程图用颜色区分）：

- 🟢 **Syarikat** 公司 · 🔵 **Pegawai** 官员 · 🟣 **Pengurusan** 管理层（KU/主管） · 🔴 **Lembaga** 董事会 · ⚫ **Sistem** 系统
- 在官员门户每屏顶部的 **Peta Aliran** 面板能看到该屏在流程里的位置，并标出「Anda di sini（你在这里）」。

---

## 3. 主干流程：农药登记（RACUN P1）

一句话：**公司提交 → 官员审核名字 → 公司填 Borang A → 技术评估 → 标签评估 → 上会 → 董事会决定 → 缴费 → 批准。**

**14 个状态（状态机，`ApplicationStage`）**

| 顺序 | 状态 | 含义 | 谁 |
|---|---|---|---|
| 1 | `draft` | 草稿（公司还没提交） | 公司 |
| 2 | `submitted` | 已提交（Dihantar） | 公司 |
| 3 | `name_review` | 商品名审核（Semakan Nama Dagangan） | 官员（Pendaftar） |
| 4 | `name_approval` | 商品名批准（KU 盖章） | Ketua Unit |
| 5 | `name_revision` | 商品名退回修改 | 公司 |
| 6 | `tech_review` | 技术评估（四个技术单元） | 技术官员 |
| 7 | `label_review` | 标签评估 | 标签组 |
| 8 | `jkt` | JKT 会议（技术委员会） | 会议 |
| 9 | `decision` | 董事会决定 | Lembaga |
| 10 | `registration_fee` | 缴登记费（通知起 48 小时） | 公司 |
| 11 | `approved` | 已批准 → 生成电子证书 + 带 QR 的最终标签 | 系统 |
| – | `needs_revision` | **等公司答复**（收到 kuiri，5 个工作日内） | 公司 |
| – | `rejected` | 被拒 | 官员/董事会 |
| – | `cancelled` | 撤销 | 公司/官员 |

**几个你会常遇到的词**

- **Kuiri（查询）**：官员对某个章节的疑问，必须写理由、绑定到具体章节；公司看到 5 个工作日的倒计时（跳过周末），
  在 Borang A 的同一章节就地作答 → 申请回到技术/标签评估。
- **Borang A**：正式登记申请表（公司端填），官方表单措辞保留马来文。
- **JKT（Jawatankuasa Teknikal）**：技术委员会会议；**Lembaga**＝董事会，做最终决定。
- **缴费**：批准通知后 48 小时内付登记费，逾期申请作废（K-805）。
- **审批节奏**：商业部分两天、技术评估看数据、每个动作都会写进 Log Audit（审计）。

**其它流程长什么样（每条都在「Peta Aliran / 流程手册」里逐步可看）**

- **e-IKLAN 广告**：初步询问（5 个工作日答复）→ Borang A → JIRP 技术评估 → 委员会/JIRP → 董事会 → 发证 → 撤销/暂停。
- **e-LAB**：样品登记 → 分配 → 分析结果 → 报告；分「登记」「执法」「PRM/投诉」三类。
- **i-SURVEILLANCE 执法**：情报/投诉 → 立案 → 行动队伍（现场同填一屏）→ 突击/查扣 → 样品 → 调查 → 起诉。
- **i-MONITORING**：境外残留/MRL → 个案 → PRM（残留监测计划）→ 容器回收 → 处方类监测。
- **BAJA 化肥**：新登记、重新登记、变更、撤销、特案（流程与 RACUN 同构但更短）。
- **ADMIN（你的模块）**：09-01 用户管理 · 09-02 权限 · 09-03 参考资料 · 09-04 通知模板（**未建**）·
  09-05 流程时长/SLA（部分）· 09-06 备份官员与任务重分配 · 09-07 审计日志 · 09-08 费率（**未建**）。

---

## 4. 现在做到哪（截至 2026-12-15）

**已经能演示/可用**

- 公司端：初筛 → 提交 → 收 kuiri → 看期限 → Borang A 作答 → 付款清单。
- 官员端：Tugasan Saya 收件箱（按阶段列），审核名字（Kuiri/Lulus/KU 批准），技术评估样本，标签、决策、
  已批准记录（带证书号 `LRMP.R/10002` 与标签/证书下载），Log Audit，ADMIN 全套屏。
- 登录演示、双语文（BM｜EN 切换，界面上几乎全部覆盖；ADMIN 已做完 T7 双语）。

**还没做 / 等别人**

| 事项 | 状态 |
|---|---|
| T6 三个配置屏（09-04 通知模板、09-05 流程时长屏、09-08 费率屏） | ⏳ 等 Syafiq 的数据模型（12-20 前），目标 12-31 |
| DOA 未答问题 | 496 题「terbuka」；你的 T4/T5 用「最简方案」先做，并标注 `[?] menunggu S-xxx` |
| e-LESEN / e-IMPORT | 在 e-Lesen LRMP（JKT 已定方案）只做入口链接 |
| 付款 | FPX / iGFMAS 目前是模拟；MyDigital ID 未接 |
| 原型中无页面的步骤 | 370 步中约 261 步只有文字流程（部分有草稿屏） |

**你的 ADMIN 任务（T1–T7）现状（详见 02-design/admin/cross-check-andrew.md）**

| 任务 | 状态 |
|---|---|
| T1 菜单重组（B1 方案已上） | 基本完成；「Alat projek 只给 Super Admin」还缺权限过滤 |
| T2 统一命名（Log Audit/Pengguna/Hak Akses…） | 完成 |
| T3 每屏第一眼（目的/状态/下一步） | 8 屏完成；模块首页缺「待处理 Permohonan Pentadbiran」区块 |
| T4 批准后「Langkah seterusnya」链接 | 完成；「做完改动后标申请完成」未做；2 条标题没走 `__()` |
| T5 状态与确认 | 空状态/确认齐全；(i) 帮助句未做；参考值用「Padam」不是「Sorok」 |
| T6 配置屏 | 等 Syafiq |
| T7 代码整理（内联样式 0、`t()`、`__()`） | 完成（`Users/Show.vue` 两处小尾巴） |

**额外的 4 个菜单变体分支（供你挑）**：`andrew/admin-ui-a`（9 项 4 组）、`-b`（12 项 5 组，推荐）、
`-c`（6 项 + Lagi）、`-mega`（顶栏大菜单 + stepper，带流程色/步骤编号徽章）。切换：
`C:\Users\Admin\work\lrmp-demo-runner\TUKAR-UI.cmd a|b|c|m`。

---

## 5. 30 分钟上手

1. **开演示站**（本机）：`cd C:\Users\Admin\work\mylrmp2` → `php artisan serve` → http://127.0.0.1:8000
2. **看真实流程**（脚本自动走 23 步，按 `E` 看中文讲解）：
   `C:\Users\Admin\work\lrmp-demo-runner\MULA-DEMO-CINA.cmd`
3. **看流程图**：官员门户右上角 **Peta Aliran**（可切到「Semua modul」看全系统 11 模块交接）；
   或打开对比页 artifact / `11-artifacts/panduan-aliran/index.html`
4. **读两份东西**：`CLAUDE.md`（规矩：怎么改代码、双语、每屏要求）；`docs/pembangun/`（尤其第 3 章界面、第 7 章
   已否决选项）
5. **看数据源**（流程/表单/问题都在这，别去翻 PDF）：
   `resources/data/srs-proses.json`、`srs-borang.json`、`docs/data/srs-v2/soalan.json`、`config/mylrmp-peta.php`
6. **你的模块先点这几处**：`/pegawai/modul/admin` → 用户 → 权限 → 系统设置 → 参考资料 → 日志审计

---

## 6. 术语表

| 词 | 意思 |
|---|---|
| SRS | 需求规格（Software Requirement Specification）—— 系统的「法律条文」 |
| Fasa 1 / 2 | 第 1 阶段（RACUN 登记主线 + ADMIN 等）/ 第 2 阶段（广告、监测、执法、化肥…） |
| Lorong（泳道） | 流程里「谁来做」：Syarikat / Pegawai / Pengurusan / Lembaga / Sistem |
| Pelaku | 具体执行者（例：Pentadbir Bisnes、Penilai Teknikal） |
| Peranan（角色） | 门户账号的角色，共 43 个（OfficerRoles） |
| Borang A | 登记申请正式表（公司填） |
| Kuiri | 官员就某章节发的查询；公司 5 个工作日内答 |
| JKT / Lembaga | 技术委员会 / 董事会（审批层级） |
| KU | Ketua Unit（单位主管） |
| K-xxx / S-xxx | 已定决策编号 / 待答问题编号（`keputusan.json` / `soalan.json`） |
| e-Lesen LRMP | 另一个系统：执照、进口许可在里面办，本系统只链过去 |
| Tugasan Saya | 官员首页的「轮到你处理」清单 |

---

## 7. 需要谁

- **Irfan**：业务规则、审批谁做（S-069、S-071 等）、要求澄清
- **Syafiq**：T6 的数据模型与接口（流程时长、费率、通知模板）
- **DOA**：496 个待答问题；任何新业务问题进 `docs/data/srs-v2/soalan.json`，不要直接问同事
