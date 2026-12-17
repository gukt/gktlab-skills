---
name: gktlab-replica
description: 游戏复刻总入口。按交互路径调度各技能，跟踪验收进度。仅在用户点名时使用。
---

# 复刻编排

把一个原版游戏复刻成可内部验证的基线，再派生出可发布的变体。并行的单位是**交互路径**，不是阶段。

## 阶段

| 阶段 | 技能 | 产出 | 停在哪 |
|---|---|---|---|
| ① 立项 | [setup](../setup/SKILL.md) | 范围 ADR、术语表、路径表 | 开工简报 |
| ② 取证 | [survey](../survey/SKILL.md) 与 [playtest](../playtest/SKILL.md) 并行 | 盘点清单、提取结果、实机证据 | 按资源类别或路径交接 |
| ③ 基线 | [implement](../implement/SKILL.md) → [ui-polish](../ui-polish/SKILL.md) | 路径"基准验收"→"已通过" | 全部通过后打标签 |
| ④ 变体 | [iaa](../iaa/SKILL.md)、[reskin](../reskin/SKILL.md)、[platform](../platform/SKILL.md) | 变体构建 | 各自的确认点 |
| ⑤ 交付 | [build](../build/SKILL.md)、[platform](../platform/SKILL.md) | 真机验证、提审材料 | 提审前，由用户提交 |

[build](../build/SKILL.md) 和 [compare](../compare/SKILL.md) 是共用工具，任何阶段可单独调用。

## 做法

- 先读 [workflow](references/workflow.md)：交接矩阵、并行规则、授权表和各技能共用的约定。
- 路径表是进度的唯一记录，格式见[交互路径表](references/interaction-paths.md)。
- 沿用项目已有的授权、范围和引擎。缺记录补写，缺决定再问，缺材料先做不依赖它的部分。
- 只做用户点名的任务，做完停下，不顺手进入下一阶段。

按需查阅：[证据](references/evidence.md) · [项目文件](references/project-files.md) · [命令行](references/cli.md) · [术语模板](templates/glossary.md)
