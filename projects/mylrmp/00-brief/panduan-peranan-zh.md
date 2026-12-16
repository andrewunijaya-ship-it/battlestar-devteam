# MyLRMP — 按角色梳理的正常用户需求与操作流程（中文 · 界面词保留马来文原文）

> 整理：2026-12-15 · 依据：demo 站点实测（`demo-aliran.mjs` 23 步脚本 + 各 demo 账号）、`config/mylrmp-modules.php`、SRS 规范
> 说明：界面默认马来文，右上角可切 BM | EN；所有 demo 密码均为 `Password123!`（README「Demo credentials」）；每个表单都有「Isi data contoh」可一键填示例数据。
> 「我是谁」= 假设的角色；「我需要做什么」= 该角色的典型目标；步骤 = 实际操作顺序。

---

## 0. 一张速查表：我是谁 → 我进哪个门 → 我做什么

| # | 假设我是 | 门户 / 登录 | 典型需求（目标） | 主要界面 |
|---|---|---|---|---|
| 1 | 公司/代理（Pihak Industri） | `/industri/login` · `tan.ahkow@skpsb.com.my` | 登记新农药产品，拿到证书+QR 标签 | Papan pemuka、Permohonan、Borang A、Bayaran |
| 2 | 注册官 Pendaftar | `/pegawai/login` · `ahmad.fadzillah@doa.gov.my` | 筛查新申请、发 kuiri（质疑函） | Tugasan Saya、Permohonan 收件箱 |
| 3 | 技术评估单位（4 个 Unit Teknikal） | `/pegawai/login`（单元账号） | 做技术评估、发/答 kuiri | e-Tech（etech 表单）、Permohonan 记录 |
| 4 | 管理层 / 局级审批（Ketua Unit、Ketua Bahagian、Lembaga） | `/pegawai/login` · `ketua.bahagian@doa.gov.my` | 批准/退回各阶段、Fast Track 决定 | Permohonan 记录（等我的阶段） |
| 5 | 执法（i-SURVEILLANCE） | `/pegawai/login` · `pegawai.serbuan@doa.gov.my`、`tpr@doa.gov.my` | 查扣 → 调查 → 起诉文书 | Serbuan、Siasat、Kertas siasatan、TPR |
| 6 | 实验室（e-LAB） | `/pegawai/login` | 接收/分析样品、出结果 | e-LAB 样品列表（piawai/cerakin/prm） |
| 7 | 系统管理员（ADMIN） | `/pegawai/login` · `admin@doa.gov.my`（Super Admin） | 管用户/角色/参数/参考数据/审计 | Pentadbiran Sistem（5 步 stepper） |
| 8 | 公众（农民/公众） | `/`（无需登录） | 查已登记农药、价格、投诉 | E-info / e-Price 公开查询 |

所有角色共用的找活方式：**Papan Pemuka（仪表盘）→ Tugasan Saya（只列真正等我做的工作）**；每页顶部都有说明条：这页是做什么、现在什么状态、我下一步做什么。

---

## 1. 我是公司（Syarikat / 代理）

**需求**：登记一个新农药产品，拿到 No. LRMP、证书和带 QR 的标签；之后做变更时也要走完流程。

操作步骤（实测顺序，P1 登记流程 12 步）：
1. `/industri/login` → 选 demo 公司账号（如 Agrokimia / AgroProtect）→ 进 **Papan Pemuka**：今天到期什么、哪些申请在等。
2. **Permohonan** 列表：21 条 demo 记录，各在 draf / dihantar / kelulusan nama / selesai 等阶段。
3. 新申请：Permohonan → **Mula** → 先过 **Saringan（筛查）**：选申请类型 → 「Isi data contoh」填示例 → **Semak nama**（商号筛查，系统对照 MyPesticide、Jadual Pertama Akta 149、Perintah Akta 查活性成分/商号冲突）。
4. 无冲突 → **Hantar untuk semakan nama dagangan**：记录生成，状态可跟踪。
5. （政府端审完商号后）申请回到我这里：打开 **Borang A Pendaftaran Racun** 补全 → 提交。
6. 期间被问 **kuiri（质疑函）**：在 Borang A 对应章节内直接「Jawab kuiri」，期限 5 个工作天（超期自动取消申请，KS-03）。
7. 各 Unit Teknikal 评估 → 标签评估（Unit Label）→ **Keputusan Lembaga** 批准。
8. **Bayar Fi**：批准后 48 小时内付款，发票由系统生成（`/industri/bayaran`，e-Pay 模拟网关）。
9. 完成：拿到 **No. LRMP + sijil perakuan pendaftaran（登记证书）+ 标签**（带 QR，可公开核验）。
10. 之后变更走 **e-Variasi**（换标签/加规格等）；停用走 e-Variasi 的 pembatalan。

**系统替我做的事**：每一步都写进 Log Audit；「谁在等我/我在等谁」在页面上直接标出（Tugasan Saya 只显示我的）。

---

## 2. 我是 Pendaftar（注册官）

**需求**：把新申请从公司手里接过来，完成第一道筛查和商号审，把材料推向下一阶段。

1. `/pegawai/login` → **Tugasan Saya**：只列等我动手的记录。
2. **Permohonan 收件箱**（/pegawai/permohonan）：每行写着当前阶段（peringkat）和等待人，一眼知道要做哪个。
3. 打开「Semakan nama dagangan」阶段的记录：读材料 → **ulasan wajib（必填意见）** → **Hantar kepada KU**（送组长）。
4. 对可疑章节发 **kuiri**（意见绑定章节，公司须 5 个工作日内答复）。
5. 状态自动变为「Menunggu jawapan syarikat」——不是我等了，是公司等答复。

---

## 3. 我是技术评估单位（Unit Teknikal：efikasi/residu、toksisiti、jangka hayat…）

**需求**：评估技术材料，有问题发 kuiri，没问题的出通过意见。

1. Tugasan Saya → 找「Penilaian Teknikal」阶段的记录。
2. 打开后看对应章节（Borang A 分章）：缺什么就 **Hantar kuiri**（必须写意见，且绑定所审章节）。
3. 材料合格 → 通过，申请流转到下一单位 → 最后到 **Unit Label（标签评估）**。
4. 4 个技术单位都过后，才到 Lembaga 做决定。

---

## 4. 我是管理层（Ketua Unit / Ketua Bahagian / Lembaga）

**需求**：在轮到我的节点上批准或退回；特殊情况（Fast Track）下令。

1. Tugasan Saya 里只显示「等我批」的记录（每行标注已耗天数 SLA 对比）。
2. 批准 = 写意见 + 点按钮（KU lulus nama dagangan / 阶段批准）；退回 = 写理由 → 记录回到对应角色。
3. 批准后系统自动把下一步交给公司（如开放 Borang A）或下一个单位。
4. 决定只做记录，不做计算：系统记「谁、何时、依据什么」（Log Audit 可查、可导 CSV）。

---

## 5. 我是执法（i-SURVEILLANCE）

**需求**：查扣（serbu）→ 立案调查（siasat）→ 把证据文书交给 TPR。

1. `pegawai.serbuan@doa.gov.my`（Pegawai Serbuan）：记录查扣案件，移交展品（ekshibit）。
2. `ku.siasatan@doa.gov.my`（Ketua Unit Siasatan）：审材料，写 **Kertas Siasatan**（调查文书）。
3. `tpr@doa.gov.my`（Timbalan Pendakwa Raya，检察署账号）：读 Kertas Siasatan，下达处理指示。
4. 案件状态在 i-SURVEILLANCE 模块内走：risikan（风险排查）→ siasat → pendakwaan。
5. 相关角色可同时挂多个身份（如 penyunting + pemerhati，ADMIN 09-02 支持）。

---

## 6. 我是实验室（e-LAB）

**需求**：接收样品、做分析、出结果并核实（cerakinan）。

1. e-LAB 样品列表按类型：`piawai`（登记样品）、`cerakin`（执法样品）、`prm`（后登记监测样品）。
2. 每种样品有自己的状态流：接收 → 分析中 → 出结果 → 核实（perakuan）。
3. 结果挂到对应申请/案件上，供技术评估或执法端引用。
4. 注意：e-LAB 属 RACUN 家族的 lab 部分（Fasa 1，5/5 已建）。

---

## 7. 我是系统管理员（Pentadbiran Sistem，ADMIN）

**需求**：管好「人、权限、参数、参考数据、审计」五件事（mega 版界面上有 5 步 stepper 引导顺序）。

1. **Pengguna（用户）**：注册/停用账号、分配角色与单位、重设密码、查 Sign-in history。
2. **Hak Akses（权限）**：角色 × 功能矩阵，改前显示影响面。
3. **Tetapan Sistem（参数）**：处理时限（SLA）、费率表（目前为 T6 未完部分，等 09-05/09-08 数据模型）。
4. **Data Rujukan（参考数据）**：下拉选项的维护（值被引用后是否「Sorok/Padam」未定，S-135）。
5. **Log Audit（审计）**：谁在何时对什么对象做了什么，可筛、可导 CSV。
- 界面变体（a/b/c/mega）只是菜单形态不同，功能相同；mega 版顶栏有「Semua menu」mega menu + 步骤徽章。

---

## 8. 我是公众（农民/普通公众，无需登录）

**需求**：查某农药是否已登记、价格多少、有问题向谁投诉。

1. 公开站 `/`：搜已登记农药（SISMARP/e-Info）、查价格（e-Price，当前价格）、扫 QR 验真。
2. 投诉走 e-Complaint（公开入口 → 分派到对应 unit 的头，再分给经办人；分类表 S-458 还在问 DOA）。
3. 不需要账号，不需要登录。

---

## 跨角色的通用规则（「正常流程」的几条底线）

- **每一步都知道下一步**：页面说明条 + Tugasan Saya；没有账号权限的菜单根本不会出现（Navigasi::boleh）。
- **状态是显式的**：每条记录有阶段名（peringkat）和等待人；「Menunggu jawapan syarikat / pegawai / KU」随时可查。
- **期限是硬约束**：kuiri 5 个工作天、费用 48 小时、SLA 参数在 ADMIN 里设（09-05 未完前用 SRS 默认值）。
- **全程可追溯**：Log Audit 记 user/action/object/time，可导 CSV；e-Pay 发票系统生成。
- **演示数据**：任何表单「Isi data contoh」一键填假数据；每月公司配额 10 条、tech_review 样例 1 条（跑一次 demo 消耗一条）。
- **语言**：界面 BM|EN 一键切换；SRS 官方表格文字保留马来文。
