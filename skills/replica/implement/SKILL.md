---
name: gktlab-replica-implement
description: 按约定范围实现 Baseline，逐条验收玩法、关卡、界面和动效。提供调试控制台，按需维护图鉴。不操作真机。点名使用。
---

# 复刻工程

按[项目工具选型](../survey/references/tool-selection.md#项目记录)复用工程接入工具，首次选用、换版或验证结果变化时更新记录。新增或调整脚本按[项目工具](../main/references/project-tools.md)分组登记。

按范围 ADR 和已定引擎在 `game/` 实现 Baseline。独立恢复验证样本放入 [prototypes](../main/references/prototypes.md)，只接入该原型需要的资源。沿用本次素材授权，补录 ADR，缺授权再问。沿用 [GLOSSARY.md](../main/references/glossary/README.md)，首次引入关卡工具只补已启用能力。

1. 复用工程和 survey 盘点、依赖索引。单项只补相关依赖。[行为与入口分析](references/reverse-engineering.md)可与提取并行，留代码证据，新入口追加到[CSV 路径表](../main/references/interaction-paths.md#分工)。
2. 先接共享项，[代表样本通过](references/asset-integration.md#恢复验证)再按路径扩展。按需读[动效](references/animation-and-vfx.md)、[道具](references/boosters.md)，沿用[图鉴选择](../main/references/workflow.md#图鉴选择)，已有图鉴随资源与证据增量更新。需要首次创建时按该选择询问，不重复询问。
3. 实机证据随到随用，先做代码和配置明确的部分。**不操作真机或模拟器**。缺实测在缺口列注明“需补采”交试玩。代码推导标 `derived-from-code`，其余标 `unverified`，记入 `docs/replica/risks.md`。

## 单条验收

可进入、操作、返回标“已实现”。首批起按项目目标验收，逐条达标即标“基准验收”，分列静态与实测范围。交 ui-polish 复核，复用有效证据。[交接缺口](../main/references/interaction-paths.md#缺口交接)，共享项变更后复查受影响路径。

- [界面](references/ui.md)核对容差和必过项，未过记 `docs/replica/gaps.md`。安全区、胶囊、控件迁移交 platform-adapt。
- [玩法](references/game-mechanics.md)维护机制清单，逐条对齐原版方法体或配置，有[关卡](references/level-data.md)验对应关。广告、内购、远程配置未接也做全页面与本地逻辑。真实广告交 iaa-implement。
- 验收前补[控制台预设](references/debug-console.md)，实操一键直达、设置前置状态、查看关键事件。复刻端限制列原因，原版缺口记缺口列。非研究包剥离控制台。

[冻结前](../main/references/interaction-paths.md#冻结)统一核对全部机制、关卡计数和控制台覆盖。
