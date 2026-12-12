---
name: gktlab-replica-levels
description: 关卡类游戏的专项：全量关卡数据解析与校验、候选代表关与原版访问路径、道具规则验证、推关与求解器、设计洞察与编辑器交付、关卡图鉴、关卡控制台补充。游戏有关卡时才用，点名使用。
---

# 关卡专项

**输入**：extract 导出的关卡原始数据、reverse 的代码证据、playtest 的实机证据。
**产出**：`data/extracted/levels/`、`artifacts/levels/`（original / solved / difficulty / replay / drafts）、机制清单的“候选代表关”列、道具验证记录。

游戏没有关卡就不用本技能。通用玩法对齐见 `gktlab-replica-mechanics`。

## 内容

- 关卡数据：规范化、统计、校验、AB 与难度 → [level-data.md](references/level-data.md)
- 关卡库扫描、候选代表关、原版访问路径（机制清单本身归 mechanics）→ [coverage-access.md](references/coverage-access.md)
- 道具规则验证 → [boosters.md](references/boosters.md)
- 推关、用量记录 → [level-play.md](references/level-play.md)
- 规则核、求解器、验证器、编辑器的演进 → [solver-pipeline.md](references/solver-pipeline.md)
- 设计洞察与编辑器交付 → [editor-handoff.md](references/editor-handoff.md)
- 关卡控制台补充（选关、跳关、一键准备）→ [console.md](references/console.md)
- 关卡图鉴（用户要求时）→ [level-gallery.md](references/level-gallery.md)

## 规则

- 全量关卡数据在授权范围内必须取得，不因试玩只覆盖一部分而缩小；缺口登记。
- 求解器只作规划；规则核唯一，验证器独立于求解器。
- 提取的数据只用于研究，不自动授权发布。

## 完成判据

- “关卡清点完成”即计数对账通过：源记录数、解析成功与失败数、缺号与重复已报告，每条规范化记录能映射回原始编号。
- 候选代表关已补进机制清单，`derived-from-code` 项进风险清单。
- AB 与难度曲线有产出，或缺口已登记。
