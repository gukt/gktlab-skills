---
name: gktlab-replica-reskin-produce
description: 盘点发布变体的素材与文案，生产、筛选候选并维护批准记录。替换交 reskin-swap。仅在用户点名或 Replica 流程调度时使用。
---

# 素材生产

核验[冻结基线](../main/references/interaction-paths.md#冻结)，标签、快照或证据缺失时停止本分支。按用户确认范围和原版清单用脚本盘点变体引用。涉及 IAA 时按已确认产品文档覆盖保留和新增页，排除移除项。未接入项先登记，接入后补查。

## 通用目录结构

```text
artifacts/art/<皮肤>/
├─ assets.json   # 本皮肤台账
├─ gen/          # 临时生成的原始结果，供初筛
├─ candidates/   # 已通过初筛、待评审的候选素材
├─ approved/     # 已获批准、可接入工程的素材
└─ retired/      # 已被替换且确认无引用的退役素材
```

按[适用范围](../main/references/project-layout.md#正式工程产物)隔离，按阶段建目录。旁注保留生成参数、提示词、种子和模型。按素材类型和台账要求审核，批准后才可接入。

## 素材类型

- image 保持尺寸、锚点、九宫格和图集拆分，替换后查遮罩与描边。
- text 进台账和配置表，去硬编码，同步术语，长度变化复查布局。
- audio 保持事件触发点，font 保持字库覆盖。
- anim 保持骨骼或帧数、事件点、时长和驱动状态的回调。

## 台账 `assets.json`

用 [records asset](../main/references/cli.md#记录) 核对条目。记录稳定 `id`、`kind`、`path`、`origin`（original / generated / derived / handmade / provided，末项为用户提供）。生成项附 `generation`（prompt、model、seed）。`used_in` 来自扫描，空为未使用。批准项写清来源、状态和 `license_note` 中的版权与发布边界。

按[生命周期](../main/references/artifacts.md#生命周期)写 `status`（candidate / active）。替换和删除状态分别为 `superseded`、`deleted`。初始 `replaced_by` 为 null、`retired_reason` 为空。发布范围内仍用原版的素材、文案逐项列已批准替代或“暂不替换”。替换和退场交 [reskin-swap](../reskin-swap/SKILL.md)。
