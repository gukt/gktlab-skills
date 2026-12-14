---
name: gktlab-replica-reskin-produce
description: 素材与文案生产：盘点发布变体仍引用的原版素材与文案，按类型生产候选、筛选、批准，并维护素材台账。工程替换见 `gktlab-replica-reskin-swap`。点名使用。
---

# 素材生产

**输入**：[已冻结的基准](../main/references/interaction-paths.md#冻结)、用户确认的换皮范围和原版素材清单。涉及 IAA 改造时还要有已确认的产品文档。
**产出**：`artifacts/art/`（`gen/` → `candidates/` → `approved/`）、素材台账 `assets.json`。下一步是 `gktlab-replica-reskin-swap`。

## 做法

1. 按本次范围盘点。涉及 IAA 时覆盖保留和新增的页面，排除移除项。尚未接入的内容按方案登记，接入后补查引用。
2. 脚本盘点变体引用的素材与文案，按下表分类，登记进台账并列出仍是原版的部分。
3. 生产：`gen/` 临时 → `candidates/` 筛选 → `approved/` 待入工程；提示词、种子、模型写在旁注文件。
4. 批准的素材带来源、`license_note`，并满足对应类型的约束。

## 素材类型

- **image**：保持尺寸、锚点、九宫格、图集拆分；替换后查遮罩与描边。
- **text**：文案条目进台账；集中在配置表，不留硬编码；长度变化回查布局；同步术语表。
- **audio**、**font**：事件触发点与字库覆盖不变。
- **anim**：保持骨骼或帧数、事件点、时长；驱动状态的回调不能变。

## 台账 `assets.json`

```yaml
id: stable-id
kind: image | text | audio | font | anim
path: ...
origin: original | generated | derived | handmade | provided   # provided = 用户提供
status: candidate | active | superseded | deleted   # 同 artifacts.md；被替换用 replaced_by 表达
replaced_by: null
used_in: []            # 脚本扫描得出，未被引用即“未使用”
retired_reason: ""
license_note: ""
generation: {prompt: ..., model: ..., seed: ...}   # origin=generated 时
```

寿命见 [artifacts.md](../main/references/artifacts.md)。本技能建条目并写 `candidate` / `active`；`gktlab-replica-reskin-swap` 在替换与退场时写 `superseded`、`replaced_by`、`retired_reason` 并移入 `art/retired/`。

## 边界

- 生成素材保留提示词与参数，版权与发布边界写入 `license_note`。

## 完成判据

- 发布范围内每个仍是原版的素材或文案，都有对应的已批准替代，或明确标“暂不替换”。
- 每个批准素材有来源、状态、`license_note`。
