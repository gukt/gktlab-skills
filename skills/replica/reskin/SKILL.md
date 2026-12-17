---
name: gktlab-replica-reskin
description: 盘点发布变体的素材与文案，生产并审批候选，再按皮肤配置替换并核对引用、布局和性能。仅在用户点名或 Replica 流程调度时使用。
---

# 换皮

前置：基线已冻结。没有标签、快照或证据，停止本分支。分两段，**素材获批前不进入替换**。

## 一、生产

按用户确认的范围和原版清单，用脚本盘点变体引用。涉及 IAA 时，按已确认的产品文档覆盖保留和新增页面，排除移除项。未接入的先登记，接入后补查。

```text
artifacts/art/<皮肤>/
├─ assets.json   本皮肤台账
├─ gen/          临时生成结果，供初筛
├─ candidates/   通过初筛、待评审
├─ approved/     已批准，可接入
└─ retired/      已被替换且确认无引用
```

共用素材按皮肤放。产品或平台专属素材在各阶段目录内按变体分开，台账记适用范围。旁注保留提示词、种子、模型。批准后才可接入。

**素材类型注意点**

- image：保持尺寸、锚点、九宫格和图集拆分，替换后查遮罩与描边。
- text：进台账和配置表，去硬编码，长度变化复查布局。
- audio 保持事件触发点；font 保持字库覆盖；anim 保持骨骼或帧数、事件点、时长。

**台账 `assets.json`**，每条记：

- `id`、`kind`、`path`、`status`、`license_note`。
- `origin`：original / generated / derived / handmade / provided。
- `used_in`：来自扫描，空为未使用。
- 生成项附 `generation`（prompt、model、seed）。

`status` 取 `candidate`、`approved`、`replaced`。发布范围内仍用原版的素材和文案，逐项列已批准替代或"暂不替换"。

## 二、替换

1. 对照台账核对目标变体的配置与实际引用。未接入记"待查"，不算已替换。
2. 通过皮肤配置接入已批准的素材与文案，立即把受影响路径的变体列退回"—"。裁剪只按配置排除，保留共用工程、基线和 `data/extracted/` 原件。
3. 被替换项标 `replaced` 并填 `replaced_by`。扫描所有变体，确认零引用后写 `used_in: []` 和 `retired_reason`，再移入 `retired/`。
4. 用 [build](../build/SKILL.md) 构建，用 [compare](../compare/SKILL.md) 比结构和文本，再查包体与内存。记变体、构建、路径、缺口。
5. 列出仍含原版内容的变体和条目，按[内容风险](../main/references/workflow.md#授权)处理。按需更新图鉴。
6. 界面、素材尺寸或文案变化时，交 [platform](../platform/SKILL.md) 复核布局。
