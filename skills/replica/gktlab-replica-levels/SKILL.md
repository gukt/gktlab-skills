---
name: gktlab-replica-levels
description: 复刻中的全量关卡数据工作：清点来源、提取、规范化、统计校验，以及关卡相关逻辑、AB Test 控制和难度曲线。仅在用户明确点名（如 `$gktlab-replica-levels`、"用 gktlab-replica-levels"）时使用。
---

# 关卡数据（levels）

有关卡的游戏，**全量关卡数据是必须取得的产出**，不因试玩只覆盖前 30–50 关而缩小。目标是全量，缺口要登记。

只在用户点名时启用。目录与寿命规则见 `gktlab-replica` 的 `references/layout.md`、`lifecycle.md`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 步骤

按 [references/level-data.md](references/level-data.md) 执行：清点来源 → 导出 → 统计索引 → 校验 → AB Test 与难度控制。

## 产出

- `data/extracted/levels/`：原始数据，只读。
- `artifacts/levels/original|solved|difficulty|replay|drafts/`：规范化表、求解、难度、回放基线、原创草稿。
- 每个目录一个 manifest，记录血缘与寿命等级。
- 未取得范围写入 ADR（如服务器下发的关卡、循环或重映射逻辑）。

## 关联

- 想判断已玩关卡是否覆盖全部机制、挑后期代表关：用 `gktlab-replica-mechanics`。
- 关卡图鉴：用 `gktlab-replica-atlas`（用户要求时）。
- 试玩样本之外的关卡的界面与表现，在证据等级里标 `derived-from-code`。

## 完成判据

- 计数对账：源记录数、解析成功/失败数、缺号/重复已报告。
- 每条规范化记录能映射回原始编号。
- 校验规则有代码或配置依据。
- AB 与难度曲线有产出，或缺口已登记。
- 提取的数据不自动授权发布，原创内容不冒充原版验收。
