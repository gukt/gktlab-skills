---
name: gktlab-replica-setup
description: 初始化 Replica 项目，接续已有项目，或只读检查项目与当前规范的差异。单独调用时做到开工简报为止。仅在用户点名或 Replica 流程调度时使用。
---

# 项目初始化

读项目说明、Git 状态和调研。用[初始化工具](../main/references/cli.md#初始化) `setup inspect` 核实术语表、范围 ADR、交互路径表和工具选型记录的位置。**只检查时列出差异和建议即停，不写文件、不建仓。**

## 确定范围

沿用已有决定，只问影响开工的分歧，先给建议。其余标待定并注明缺项。

| 范围 | 记录到 ADR |
|---|---|
| 参考 | 完整项目默认盘点授权内全部本地内容。试玩默认第 20 关或等价进度，深度不限制提取和实现。 |
| 实现 | 玩法、页面、关卡。完整项目默认全部关卡，仅验约定子集的样本项目列路径、关卡、机制和排除项。 |
| 验收 | 必过路径、机制、关卡、证据、界面必过项、容差（精修默认继承，另有约定时分列）及[玩法验证方式](../implement/references/game-mechanics.md)。样本只验约定范围。 |
| 发布 | 交付内容，可待定。 |

另记平台、素材授权和技术选择。引擎未定留到勘察。

## 补齐与交接

1. 需要独立建仓且位于工作树外时才运行 `git init`。用 `setup plan` 核对[初始化文件](../main/references/project-layout.md#创建时机)，`setup apply` 只建缺项。保留原路径、编号、用户内容和 Git 例外，不自动搬迁。
2. README 写项目目标，链接术语表、范围 ADR、路径说明和[工具链记录](../main/references/toolchain.md)。已有启动入口再写命令。ADR 记决定和待定项，工具选型只填有依据的结论。
3. 按[术语约定](../main/references/glossary/README.md)补游戏名、玩法、通用及已启用词条。[旧表](../main/references/interaction-paths.md#接续旧表)保留格式、ID、进度和证据，不另建 TSV。新表用 Markdown 相对链接同名 TSV，无依据只建表头。
4. 首次建组才建[工具索引](../main/references/project-tools.md)，已有工具核对两级 README。首次写入数据时按[数据目录](../main/references/project-layout.md#数据目录)维护 `data/README.md`。其他目录按需建。
5. Git 项目用 `git check-ignore -v --no-index` 抽查文档、[本地输入与产物](../main/references/project-layout.md#管理规则)和跟踪例外。按已定引擎核对 `--engine` 的缓存建议，保留跟踪例外。忽略 `.studio/*` 和 `data/local/`，保留 `.studio/project.json`。新工程按[项目目录](../main/references/project-layout.md#创建时机)配置工作台与图鉴入口，制作配置按需初始化。[原型](../main/references/prototypes.md)保留源码和任务记录，按需忽略产物与缓存。
6. 同输入重跑应无变化。向各会话简报新增、复用、待定项及首批路径或待勘察项。单独调用到此停，全流程交回主入口。
