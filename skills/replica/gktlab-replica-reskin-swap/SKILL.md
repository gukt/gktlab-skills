---
name: gktlab-replica-reskin-swap
description: 素材与文案替换落地：把已批准素材经皮肤配置替换进工程，做引用扫描、原版素材退场、结构回归与发布闸门。点名使用。
---

# 素材替换

**输入**：`gktlab-replica-reskin-produce` 的已批准素材与台账。
**产出**：皮肤配置、更新后的台账、回归记录、仍含原版内容的清单。

## 做法

1. 经皮肤配置替换，不覆盖原件；Baseline 保留原皮肤。
2. 旧素材标 `replaced` 并写 `replaced_by`；引用扫描无引用后标 `retired`；原件仍在 `data/extracted/`。
3. 回归：用 `gktlab-replica-compare` 做结构比对（文案用文本比对），再查包体与内存变化。
4. 皮肤换完后，该皮肤组合下受影响路径在路径表标“待回归”；目标平台的包体、真机与合规由 `gktlab-replica-platform-ship` 重跑。
5. 过[发布闸门](../gktlab-replica/references/release-gate.md)，列出仍含原版内容的变体。

## 边界

- 被产品裁剪的素材按配置排除，不从共用工程直接删除。
- 不生产素材，缺素材回到 `reskin-produce`。

## 完成判据

- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 图鉴能筛选退场与未使用素材。
- 仍含原版内容的变体已列出并过闸门。
