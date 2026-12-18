---
name: gktlab-replica-implement
description: 实现复刻基线、调试控制台，逐条验收玩法、关卡和界面。不操作真机或模拟器。仅在用户点名或 Replica 流程调度时使用。
---

# 复刻工程

按范围 ADR 和已定引擎，在 `game/` 实现基线。素材授权补记 ADR，缺授权再问。**不操作真机或模拟器**，缺实机证据就在路径表"缺口"列写"需补采 + 原因"交 playtest，不改采集列。

## 步骤

1. 复用已有工程、survey 的盘点和依赖索引。[行为与入口分析](references/reverse-engineering.md)可与提取并行，留代码证据，新入口追加到路径表。
2. 首批只做一条代表性路径，确认共享项可复用，再扩展。先接共享项（字体、公共布局、控件、相机、渲染设置），[代表样本通过验证](references/asset-integration.md#恢复验证)后再按路径扩展。动效见[动效](references/animation-and-vfx.md)，道具见[道具](references/boosters.md)。
3. 先实现代码和配置明确的部分，收到实机证据再核对。代码直接证实的标 `code-verified`，代码推导的标 `derived-from-code`，其余标 `unverified` 并写入 `docs/replica/risks.md`。
4. 缺共用功能时记入工具选型记录，在公共应用里处理。

## 单条验收

可进入、操作、返回，标"已实现"。逐条达标后标"基准验收"，分列静态与实测范围，交 [ui-polish](../ui-polish/SKILL.md)。

- **界面**：按[界面](references/ui-pages.md)用 [compare](../compare/SKILL.md) 核对范围 ADR 的必过项和容差，未过记入 `docs/replica/gaps.md`。安全区、胶囊等平台控件交 [platform](../platform/SKILL.md)。
- **玩法**：维护[机制清单](references/game-mechanics.md)，逐条对齐原版方法体或配置。有[关卡](references/level-data.md)就验证对应关系。广告、内购、远程配置未接时，也要做全部页面和本地逻辑，真实广告交 [iaa](../iaa/SKILL.md)。
- **控制台**：验收前补[调试预设](references/debug-console.md)，实操一键直达、设置前置状态、查看关键事件。复刻端受限的注明原因。非研究构建须剥离控制台。
- **性能**：从功能接入起就检查。资源按模块加载、离开即释放，反复进出同一场景内存应回到基线。改资源、加载、渲染或对象生命周期时测峰值内存和启动耗时。缺预算只报实测，标"预算待定"。

## 停止点

共享项变更后复查受影响路径。冻结前统一核对全部机制、关卡计数（如有）和控制台覆盖。
