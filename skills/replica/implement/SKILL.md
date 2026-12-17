---
name: gktlab-replica-implement
description: 实现复刻基线、调试控制台，逐条验收玩法、关卡和界面，按需更新图鉴。不操作真机或模拟器。仅在用户点名或 Replica 流程调度时使用。
---

# 复刻工程

按[工具链记录](../survey/references/tool-selection.md#项目记录)复用和登记工具。

按范围 ADR 和已定引擎在 `game/` 实现基线。素材授权补记 ADR，缺授权再问。[原型](../main/references/prototypes.md)只接所需资源。[术语表](../main/references/glossary/README.md)只补已启用的关卡工具。

1. 复用工程和 survey 盘点、依赖索引。单项只补相关依赖。[行为与入口分析](references/reverse-engineering.md)可与提取并行，留代码证据，新入口追加到[交互路径表](../main/references/interaction-paths.md#分工)。
2. 先接共享项，[代表样本通过](references/asset-integration.md#恢复验证)再按路径扩展。按需读[动效](references/animation-and-vfx.md)和[道具](references/boosters.md)。按需用[图鉴](references/gallery.md)复查资源与证据。共用功能缺口记入工具链记录，按任务范围在公共应用中处理。
3. 先实现代码和配置明确的部分，收到实机证据再核对。**不操作真机或模拟器**。缺原版实测按[维护规则](../main/references/interaction-paths.md#维护方式)标“需补采”，交试玩。[代码直接证实的事实](../main/references/evidence.md#等级)标 `code-verified`，代码推导标 `derived-from-code`，其余标 `unverified`，记入 `docs/replica/risks.md`。

## 单条验收

可进入、操作、返回标“已实现”。首批起按项目目标验收，逐条达标即标“基准验收”，分列静态与实测范围。交 ui-polish 复核，复用有效证据。[交接缺口](../main/references/interaction-paths.md#缺口交接)，共享项变更后复查受影响路径。

- [界面](references/ui.md)用 gktlab-replica-compare 核对范围 ADR 的容差和必过项，复刻端按[媒体归属](../main/references/media-capture.md#媒体归属)取证，未过记 `docs/replica/gaps.md`。安全区、胶囊、控件迁移交 platform-adapt。
- [性能](../main/references/performance.md)从功能接入起检查按需加载、离开释放、启动耗时与峰值。缺预算只报实测。
- [玩法](references/game-mechanics.md)维护机制清单，逐条对齐原版方法体或配置，有[关卡](references/level-data.md)验对应关。广告、内购、远程配置未接也做全页面与本地逻辑。真实广告交 iaa-implement。
- 验收前补[控制台预设](references/debug-console.md)，实操一键直达、设置前置状态、查看关键事件。复刻端受限时注明原因，原版缺口另记。非研究包剥离控制台。

[冻结前](../main/references/interaction-paths.md#冻结)统一核对全部机制、关卡计数和控制台覆盖。
