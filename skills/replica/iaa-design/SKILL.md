---
name: gktlab-replica-iaa-design
description: IAA 产品设计：为某个游戏写变体产品文档，逐项说明相对原版各系统的保留、改造、移除、新增，并给出广告点位与经济数值。只写文档，不改代码。点名使用。
---

# IAA 产品设计

**输入**：Baseline 已冻结（核验见[冻结条件](../main/references/interaction-paths.md#冻结)）、交互路径表里登记的原版系统、`gktlab-replica-implement` 解锁清单里的原版广告与付费点位、用户目标。
**产出**：`docs/product/<产品>.md`，章节见 [product-doc.md](references/product-doc.md)。

## 做法

1. 读交互路径表里登记的原版系统清单与 `gktlab-replica-implement` 的解锁清单。补不全的，调用 `gktlab-replica-survey`、`gktlab-replica-playtest` 或 `gktlab-replica-implement` 补证据。
2. 按模板起草。每一项给推荐和理由；用户没拍板的一律标“待定”，不当已决定。
3. 差异对照表覆盖原版每个系统（含团队、收藏等非商业功能）；移除项写明入口、返回目标、奖励去向、旧存档。
4. 与用户逐章确认。全部章节都有内容且每项有明确决定，才把文档状态改为“已确认”，并记录日期。
5. 已确认后修改要标出改了哪一项，按[组合回归](../main/references/interaction-paths.md#组合回归)标记受影响的路径。

## 规则

- 用户要求“现在就改”也先出文档；可压缩成一页，但差异对照表不能省。
- 回复“全按推荐”需明确说出，记录为整体确认并写日期。

## 边界

- 不改代码；改造由 `gktlab-replica-iaa-implement` 在文档已确认后执行。

## 完成判据

- 七章齐全，原版每个系统都有对应行与决定。
- 文档状态为“已确认”并有日期，或明确保持“草稿”。
