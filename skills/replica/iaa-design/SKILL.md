---
name: gktlab-replica-iaa-design
description: IAA 产品设计：为某个游戏写变体产品文档，逐项说明相对原版各系统的保留、改造、移除、新增，并给出广告点位与经济数值。只写文档，不改代码。点名使用。
---

# IAA 产品设计

核验 [Baseline 冻结](../main/references/interaction-paths.md#冻结)。只写文档，即使要求立即改造也先出方案，可压成一页，保留差异表。

1. 按用户目标、路径表的原版系统和 implement 解锁清单中的广告与付费点位，依[七章模板](references/product-template.md)写 `docs/product/<产品>.md`。缺证据交 survey、playtest 或 implement。
2. 每个系统一行，含团队、收藏等非商业功能。逐项给推荐、理由和决定。移除项列入口、返回目标、奖励去向、旧存档。
3. 默认草稿，未决定标“待定”。逐章确认，用户明确“全按推荐”可整体确认。七章有内容且每项已决定才标“已确认”，记录日期，交 iaa-implement。
4. 确认后再改须标明变更项，按[组合回归](../main/references/interaction-paths.md#组合回归)标记受影响路径。
