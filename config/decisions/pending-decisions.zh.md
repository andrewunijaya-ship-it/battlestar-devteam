# 待决事项 - ECHO PRIME 重命名与技能整合

日期: 2026-12-14 · 作者: 节点 `workforce-win11` 上的构建会话 · 仓库: `battlestar-devteam`
状态: 相关工作已在这些事项周围完成；每一项都属于所有者（owner）的决定。
按编号 1 行回复，例如 `P1: 保留 · P3: 建立群组 · P7: 删除`。

## P1 - 仓库文件夹仍名为 `battlestar-devteam`

代理已更名为 ECHO PRIME，但仓库路径未变: `C:\Users\Admin\battlestar-devteam`。有 3 处硬编码
该路径: 运维看板 (`Documents/Default Project/battlestar-dashboard/core.py` 中的
`ROOT = ...battlestar-devteam`)、团队技能文本，以及启动该看板的自动启动快捷方式。

- (a) **保留该路径**（已采用的默认做法）: 身份已改，路径稳定，不会破坏任何东西。
- (b) 将文件夹改名为 `echo-prime`，并在 1 轮中更新看板 `ROOT`、自动启动脚本与团队技能。
- 建议: (b) 在下次改动看板时执行；单独执行没有任何收益。

## P2 - 旧 Hermes 配置目录目前无法删除

`profiles/echo-prime` 以一致的副本方式创建（state.db 快照、14 个会话、`integrity_check ok`、
config/.env/auth、记忆、技能、cron、插件、workspace、新的 SOUL）。
旧的 `profiles/battlestar-devteam` 仍然存在: 正在运行的 gateway 进程（1 个进程同时服务
`default` 与该配置）持有其 `logs/` 目录的打开句柄，因此 `Rename-Item` 与 `mv` 都以
*Access is denied* 失败（ACL 本身正常）。

- (a) **保持冻结**（已采用的默认做法）: 目录中已有 `RETIRED-ECHO-PRIME.md`，写明确切的删除命令。
- (b) 执行 `hermes gateway restart`，删除该目录，再用 `hermes gateway list` 确认只剩
  `default` 与 `echo-prime`。
- 建议: (b) 在计划内的 gateway 重启时执行，不要在会话中途执行。

## P3 - Hub 群组 id 已改为 `echo-prime`

`config/hub.yaml` 现在带有 `group_id: echo-prime` 与 `display_name: ECHO PRIME`；全部 12 个
代理文件都向该群组发送。Hub 目前没有 `/groups/{group_id}/messages` 路由，因此无论名称如何，
每次推送都进入队列 `projects/{slug}/log/hub/pending-*.json`。

- (a) **离线队列继续工作**（已采用的默认做法）: 行为不变，消息继续排队。
- (b) 在 Hub 上创建或重命名群组 `echo-prime`，使该路由上线时名称已经匹配。
- 建议: (b) 在下次管理 Hub 时执行；没有代码依赖它。

## P4 - 上游工具集未安装

技能包是精简后的文本。本节点未安装上游的实时工具: `npx impeccable install`（设计检测器与
hook）、`ui-ux-pro-max-cli` / 其 `search.py`（设计系统检索）、`npx skills add …/#taste-skill`、
通过 `npx shadcn@latest add` 安装的 React Bits。

- (a) **仅使用精简技能包**（已采用的默认做法）: 不做网络安装、不装全局 npm 包、不为一次设计
  轮次引入新的运行时依赖。
- (b) 在本节点安装这些工具，使设计轮次可以在本地运行 46 条确定性检测规则与设计系统检索。
- 建议: (b) 仅当设计轮次变得频繁时。

## P5 - 技能包以复制方式到达代理，而非链接

`scripts/sync-skills.ps1` 将 `config/skills/*` 复制到
`profiles/echo-prime/skills/echo-prime/*`。已验证: 全部 8 个技能包在该配置中可加载。

- (a) **复制 + 修改后重跑脚本**（已采用的默认做法）: 显式、可验证，不依赖 junction 语义。
- (b) 用目录 junction 替代复制，使仓库成为唯一副本。
- 建议: (a)。配置中的过期副本可通过重跑脚本发现；损坏的 junction 在技能发现阶段会静默失败。

## P6 - Dev/opencode 后端从角色卡加载技能包，而非 `.opencode/skills`

`launch-role.ps1` 现在把每个角色技能包的绝对路径写进角色卡，因此启动的 Dev/Design 角色会从
`config/skills/` 读取它们。未安装项目级的 `.opencode/skills` 目录树。

- (a) **基于角色卡加载**（已采用的默认做法）: 单一事实来源，卡上可见，无每项目重复。
- (b) 同时把技能包装进每个项目克隆的 `.opencode/skills/`，使脱离启动器的临时 opencode
  会话也能获得。
- 建议: (a)；若临时 opencode 会话成为常态再重新评估。

## P7 - 已解决 2026-12-14: 空文件夹 `projects/pcai` 已删除

该文件夹内有 0 个文件，在任何提交、文档、脚本或配置中都没有引用，也没有 `project.yaml`。
它是一个散落的目录，而非项目: 没有任何东西依赖它，本次重命名新增的每项检查都通过。
已删除；若它本应是一个真实项目，用 `scripts/new-project.ps1 -Slug pcai -Title "..."` 重建。
`validate.ps1` 现在报告 440 项中 440 项通过。

## P8 - 4 个项目未提交的改动压在 1 个分支上

历史是干净的 - 0 个提交同时触及 `projects/mylrmp/` 与 `projects/uniorchestra/`
(42 个 mylrmp 提交、23 个 uniorchestra 提交，已逐一配对核对)。**工作树**并不干净:
当前检出的分支 `TC-006/final-report-translations`（一个 mylrmp 任务卡分支）承载着 4 个项目的
未提交改动 - mylrmp 17 个已改 + 46 个未跟踪，uniorchestra 9 个已改 + 125 个未跟踪，
supportos 10 个，supportos-gitlab 1 个。

- (a) **保持现状**（已采用的默认做法）: 不会丢东西，但下一次 [Git] 在该分支运行会把另一个项目
  的产物扫进 mylrmp 的提交 - 正是团队规则禁止的跨项目范围蔓延。
- (b) 下次提交前拆分: mylrmp 改动提交到本任务卡分支，uniorchestra 提交到它自己的分支，
  supportos 与 supportos-gitlab 各自单独提交。
- 建议: (b)。这属于 [Git] 与 [Leader] 的工作，不是构建者的直接编辑，因此记录在此而非本轮执行。
