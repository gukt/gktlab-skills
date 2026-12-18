---
name: gktlab-replica-setup
description: 初始化 Replica 项目，接续已有项目，或只读检查项目与当前规范的差异。单独调用时做到开工简报为止。仅在用户点名或 Replica 流程调度时使用。
---

# 项目初始化

## 何时用

新项目开工，接续已有项目，或检查现有项目缺什么。

## 步骤

1. 读项目说明、Git 状态和已有调研。运行 [setup inspect](../main/references/cli.md#setup) 查看术语表、范围 ADR、路径表、工具选型记录的位置。
2. **只检查时**：列出差异和建议就停，不写文件、不建仓。
3. 确定范围。沿用已有决定，只问影响开工的分歧，先给建议，其余标"待定"。记入范围 ADR：

   | 范围 | 内容 |
   |---|---|
   | 参考 | 盘点授权内全部本地内容。试玩范围由 ADR 约定（关卡类游戏常取前 20 关或等价进度），不限制提取和实现深度 |
   | 实现 | 玩法、系统、页面、交互与视听表现，含可触达的商业化流程和本地逻辑。仅完整关卡类项目默认全部关卡。样本项目列明所选路径、机制、适用的关卡和排除项 |
   | 验收 | 必过路径、机制、关卡（如有）、证据、界面必过项、容差（含精修容差，未定标"待定"，精修默认沿用首次验收标准）、[玩法验证方式](../implement/references/game-mechanics.md) |
   | 发布 | 交付内容，可待定 |

   另记平台、素材授权和技术选择。沿用已定引擎（如 Unity、Cocos、Godot），未定留到勘察。
4. 仅当项目需要独立仓库、且不在任何工作树内时 `git init`。用 `setup plan` 看要建什么，`setup apply` 只建缺项。保留原路径、编号和用户内容。
5. 补齐内容：
   - README 写项目目标，链接术语表、范围 ADR、路径说明、工具选型。已有启动入口再写命令。
   - 术语表用 [GLOSSARY 模板](../main/templates/glossary.md)，替换游戏名和玩法。引入规则核、求解、验解等能力时再补[关卡术语](../main/templates/glossary-levels.md)。项目特有概念随发现补入，不确定的标"暂定"。
   - 路径表只建表头，无依据不填行，见[路径表格式](../main/references/interaction-paths.md#格式)。
   - 工具选型记录模板见 [toolchain](../main/templates/toolchain.md)，只写有依据的结论。
6. 用 `git check-ignore -v --no-index` 抽查 `.gitignore` 对本地输入和产物的覆盖，保留跟踪例外。目录约定见[项目文件](../main/references/project-files.md)。

## 产出

新增、复用、待定项清单，以及首批路径或待勘察项。同输入重跑应无变化。

## 停止点

简报后停。全流程交回主入口，下一步是 [survey](../survey/SKILL.md)。
