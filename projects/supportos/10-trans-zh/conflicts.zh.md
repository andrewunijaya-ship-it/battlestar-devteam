# 决策冲突清单 —— SupportOS 在 GitHub 上

日期：2026-12-08 · 源提交：a322f66 · 13 项冲突

解决规则（取自最新开发日志）：先看 STATUS 的 "Right now" 面板，再看最大决策
编号，再看 README，再看指南与归档（D-123）。标记 OPEN 的冲突需要所有者裁定；
SETTLED 只需执行。

C1. 测试全绿 vs 11 个失败 — STATUS 写 1,781 / 1,781，CLAUDE.md 相同；CI 运行
48047870601 显示 5 个类中 11 个失败。以实测为准，所以这 5 个类被隔离，任务卡
TC-001.6 负责解除隔离。OPEN：接受隔离，或在套件变绿前停止功能开发。

C2. 文档规模 vs 实测规模 — STATUS 的形态表写 31 个领域、63 个模型、95 个迁移；
代码树是 52、93、206。面板是最新的，形态表不是。SETTLED：任务卡 TC-001.1
按实测输出重写该表。

C3. CLAUDE.md vs 决策日志 — CLAUDE.md 写 D-001…D-143，并列出 10 个领域；日志
已到 D-418，代码树有 52 个。CLAUDE.md 由所有者冻结，所以这些数字按约定保留错误。
OPEN：维持冻结，或允许 1 处窄改。

C4. PHP 8.3 vs PHP 8.4.1 — composer.json 要求 ^8.3，D-002 写 8.3；composer.lock
要求 ≥8.4.1，服务器运行 php8.4。以 lock 和服务器为准；演示运行 8.4。SETTLED：
任务卡 TC-001.1 提高 composer 约束。

C5. npm vs pnpm — package.json 锁定 pnpm 11.17.0；composer.json 的 setup 与 dev
调用 npm。以 pnpm 为准，因为 CI 和 README 都用它。SETTLED：任务卡 TC-001.1
对齐脚本。

C6. 两套部署说法 — docs/guides/deployment.md 与 hostinger-deploy-checklist.md
描述 Hostinger 和 staging 分支；CONTEXT.md 与生产描述服务器 1 和 GitLab main。
以 CONTEXT 为准；那些指南属于历史。SETTLED：任务卡 TC-001.1 标注。

C7. Postgres vs MySQL — docker-compose.yml 启动带 pgvector 的 Postgres；生产是
MySQL 8，且没有向量数据库。compose 文件不是现网配置。OPEN：保留并加警示，
或删除。

C8. public/build 被忽略 vs 已提交 — .gitignore 忽略 /public/build/*；D-117
要求构建产物进 git。.gitignore 里的否定规则才是规则：产物提交并重建，绝不手工
合并。SETTLED：写入新开发者说明。

C9. 构建门槛 vs 跳过构建 — D-415 拒绝无 Firebase 密钥的构建；密钥缺失时 CI 的
构建任务被跳过，所以绿色运行可能意味着产物没构建。两者都诚实，合起来是漏洞。
OPEN：把 3 个密钥加进 CI，或每次 UI 改动手工核对 manifest。

C10. 分支保护 — 计划要求保护 main；私有仓库没有 Pro 时，保护与规则集接口返回
403。在此之前 main 由 CI 与制度守护。OPEN：购买 GitHub Pro，或出具书面豁免。

C11. CI 绿 vs 可部署 — GitHub CI 只跑测试；部署从 GitLab 走，其流水线引用了
0.4.0 的私有模板。部署留在 GitLab，由合并回计划管辖。SETTLED：规则，无需动作。

C12. 两条线的决策编号 — 日志只增不改，且曾冲突（D-325 被复用，第二条记为
D-345）；本线预留 D-419…D-518。以预留为准；合并回时对冲突重新编号并注明。
OPEN：接受预留，或改用 G- 前缀。

C13. 调度器用户 — 调度器从 root 的 crontab 运行；部署规则要求 artisan 与 git
以 devops 运行。这是已知缺陷，任务卡 2.4。OPEN：安排迁移到 devops 的 crontab。

## 需要所有者决定的事

13 项中有 8 项 OPEN。其中改变工作形态的 3 项：

1. C1：现在隔离，还是先修 11 个测试。
2. C10：购买 GitHub Pro，还是接受书面豁免。
3. C9：把 Firebase 密钥加进 CI，还是让构建任务继续跳过。

其余较小：C3（冻结）、C7（compose 文件）、C12（编号）、C13（crontab）。
