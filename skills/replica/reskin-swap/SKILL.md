---
name: gktlab-replica-reskin-swap
description: 通过皮肤配置替换已批准的素材和文案，检查引用、布局和性能，记录替换结果。点名使用。
---

# 素材替换

**输入**：`gktlab-replica-reskin-produce` 的已批准素材与台账；[已冻结的基准](../main/references/interaction-paths.md#冻结)和目标产品配置。
**产出**：皮肤配置、更新后的台账、回归记录、仍含原版内容的清单。

## 做法

1. 核对目标产品的实际引用。未接入的内容登记待查，不能算已替换。
2. 通过皮肤配置替换，保留 Baseline 原件。立即按[组合回归](../main/references/interaction-paths.md#组合回归)作废旧包的验收结果。
3. 台账标 `superseded` 并写 `replaced_by`。确认没有引用后，写 `retired_reason`，将退场素材移入 `art/retired/`。保留 `data/extracted/` 原件。
4. 用 `gktlab-replica-build` 构建新包。等待其他分支合包时可延后构建，相关检查保持待验。
5. 在新包上用 `gktlab-replica-compare` 做结构和文本比对，再查包体与内存。回执写明组合、构建指纹、路径和缺口。交付包变化后重验。
6. 按需更新[图鉴](../implement/references/gallery.md)，过[发布闸门](../main/references/release-gate.md)。列出仍含原版内容的变体。

## 边界

- 被产品裁剪的素材按配置排除，不从共用工程直接删除。

## 完成判据

- 新包检查有对应回执。未构建时只报告替换进度。
- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 仍含原版内容的变体已列出并过闸门。
