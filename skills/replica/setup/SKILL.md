---
name: gktlab-replica-setup
description: 初始化 Replica 项目，接续已有项目，或只读检查项目与当前规范的差异。单独调用时做到开工简报为止。
---

# 项目初始化

读项目说明、Git 状态和调研。用[初始化工具](../main/references/cli.md#初始化) `setup inspect` 核实术语表、范围 ADR、交互路径表和工具选型记录的位置。**只检查时列出差异和建议即停，不写文件、不建仓。**

## 确定范围

沿用已有决定，只问影响开工的分歧，先给建议。其余标待定并注明缺项。

| 范围 | 记录到 ADR |
|---|---|
| 参考 | 完整项目默认盘点授权内全部本地内容。试玩默认第 20 关或等价进度，深度不限制提取和实现。 |
| 实现 | 玩法、页面、关卡。完整项目默认全部关卡，样本项目列关卡和机制。 |
| 验收 | 必过路径、机制、关卡、证据、界面必过项、容差及[玩法验证方式](../implement/references/game-mechanics.md)。样本只验约定范围。 |
| 发布 | 交付内容，可待定。 |

另记平台、素材授权和技术选择。引擎未定留到勘察。

## 补齐与交接

1. 需独立建仓且不在已有工作树内才 `git init`。按[创建时机](../main/references/project-layout.md#创建时机)区分基础文件和按需项。用 `setup plan` 核对 `README.md`、`.gitignore`、`GLOSSARY.md`、范围决策 `docs/adr/0001-scope.md`、路径说明 `docs/replica/interaction-paths.md`、清单 `docs/replica/interaction-paths.csv` 和[工具选型记录](../main/references/toolchain.md) `docs/replica/toolchain.md`。
2. `setup apply` 只建缺项。沿用旧路径、编号、Git 规则和例外，保留用户内容，禁止自动搬迁。
3. 确认 Git 忽略 `.cache/gallery/` 并保留图鉴源码。核对 README 的项目目标和指向术语表、范围决策、路径表、工具选型的链接，有入口再补启动命令。范围 ADR 记决定与待定项。工具选型只填已有依据的决定，余项留待勘察。
4. 有项目工具时核对[工具目录](../main/references/project-tools.md)和各组 README。首次建组再创建索引。
5. 按[术语约定](../main/references/glossary/README.md)补游戏名、玩法简介、通用及已启用词条。核对[表列](../main/references/interaction-paths.md#接续旧表)，保留 ID、进度和证据，新建时在 Markdown 中相对链接同名 CSV，无依据只建 CSV 表头。已有旧表时保留原格式，不另建空清单。
6. Git 项目用 `git check-ignore -v --no-index` 抽查文档、[本地输入和产物](../main/references/project-layout.md#目录约定)及跟踪例外。独立原型按[原型目录](../main/references/prototypes.md)建立，源码和任务记录保留跟踪入口，产物与缓存按需忽略。已有 Git 例外先复核，保留用户规则。其他目录按需建，有专属协作约定才补 `AGENTS.md`。
7. 复查改动，同输入重跑应无变化。简报新增、复用、待定项和首批路径计划或待勘察项。多会话共用。单独调用到此停，全流程交回主入口。
