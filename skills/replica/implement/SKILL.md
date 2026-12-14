---
name: gktlab-replica-implement
description: 按约定范围实现 Baseline，逐条验收玩法、关卡、界面和动效。提供调试控制台，按需维护图鉴。不操作真机。点名使用。
---

# 复刻工程

用 `docs/adr/` 里已确认的引擎，按范围决策实现 Baseline。

沿用项目 `GLOSSARY.md`。首次引入关卡工具时，只补已启用的能力。见[术语维护](../main/references/glossary/README.md)。

**输入**：`gktlab-replica-survey` 的盘点清单、依赖索引和缺口、项目的[交互路径表](../main/references/interaction-paths.md#分工)。沿用本次素材授权并补录 `docs/adr/`，缺授权再问。实机证据到了就用，没到先做代码和配置已写明的部分。
**产出**：Baseline 工程 `game/`、代码证据、机制清单、调试控制台；按需更新图鉴。

## 顺序

1. 复用已有工程和勘察成果。缺项按[缺口交接](../main/references/interaction-paths.md#缺口交接)处理，单项任务只补相关依赖。
2. 按[恢复验证](references/extract-assets.md#恢复验证)先接共享项，验证代表样本，再按路径扩展。[行为与入口分析](references/reverse.md)可与勘察提取并行。新入口增量写入交互路径表。
3. 按当前路径选读[玩法](references/mechanics.md)、[界面](references/ui.md)和[动效](references/effects.md)。验收前补齐本路径的[调试预设](references/console.md)。
4. 有关卡才读[关卡](references/levels.md)，有道具才读[道具](references/boosters.md)。需要检索时更新[图鉴](references/gallery.md)。

## 单条验收

按路径验收。共享项改动后复查受影响路径。页面可进入、可操作、可返回后，在实现列标“已实现”。

- **界面**：按[界面规则](references/ui.md)核对项目容差和必过项。未通过项写入 `docs/replica/gaps.md`。
- **玩法**：该路径涉及的每条规则都要与原版方法体或配置一致。涉及关卡时验证对应关卡。
- **控制台**：当前路径能一键到达、设置前置状态、查看关键事件。复刻端限制单列原因；原版触达缺口记在采集列。

该路径达到约定判据后，在实现列标“基准验收”。静态对齐与实测范围分列，其他路径未完成不影响本条。
全部机制、关卡计数和控制台覆盖在[冻结前](../main/references/interaction-paths.md#冻结)统一核对。非研究构建不得包含控制台。

## 边界

- 首批实现就按项目目标容差对齐；通过后交给 `gktlab-replica-ui-polish` 复核，复用有效证据。
- 安全区、胶囊、控件迁移，交给 `gktlab-replica-platform-adapt`。
- 广告、内购、远程配置还没接入时，页面和本地逻辑仍做完整。真实广告由 `gktlab-replica-iaa-implement` 接入。
- 本技能不操作真机或模拟器。实机证据缺失时，在实现列标“需补采”，交给试玩会话。
- 缺实测时，有代码依据的推导标 `derived-from-code`，其余标 `unverified`，记入 `docs/replica/risks.md`。
