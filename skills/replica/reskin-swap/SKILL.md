---
name: gktlab-replica-reskin-swap
description: 按皮肤配置替换已批准的素材与文案，核对引用、布局和性能。仅在用户点名或 Replica 流程调度时使用。
---

# 素材替换

1. 核验[冻结基线](../main/references/interaction-paths.md#冻结)，标签、快照或证据缺失时停止本分支。对照 reskin-produce 台账核对目标产品配置与实际引用。未接入记待查，不算已替换。
2. 通过皮肤配置接入已批准素材与文案，立即[作废旧包验收](../main/references/interaction-paths.md#组合回归)。裁剪项仅按配置排除，保留共用工程、Baseline 和 `data/extracted/` 原件。
3. 被替换项标 `superseded`，填 `replaced_by`。按[生命周期](../main/references/artifacts.md#生命周期)扫描所有组合。确认零引用后写 `used_in: []` 和 `retired_reason`，核对台账再移入 `artifacts/art/<皮肤>/retired/`，同步路径。被取代的 D 级文件降为 T。
4. 用 `gktlab-replica-build` 构建。等合包可延后，检查保持待验，只报替换进度。新包用 `gktlab-replica-compare` 比结构和文本，再查包体与内存。回执记组合、构建指纹、路径和缺口。换包重验。
5. 按需更新[图鉴](../implement/references/gallery.md)。列出仍含原版内容的变体和条目，按[内容风险](../main/references/release-gate.md#内容风险)处理。

界面、素材尺寸或文案变化时，标记受影响路径及相邻流程待回归，交 platform-adapt [复核交付包布局](../main/references/workflow.md#验证交付版本)。
