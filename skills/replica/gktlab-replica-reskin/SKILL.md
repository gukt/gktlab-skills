---
name: gktlab-replica-reskin
description: 素材与文案替换流水线：盘点变体引用的原版素材与文案，生产候选到批准、替换、引用扫描、退场与结构回归。点名使用；IAA 方案确定后再做。
---

# 素材替换

**输入**：已确认的发布范围、变体的产品配置、原版素材清单。
**产出**：`artifacts/art/`、台账 `assets.json`、皮肤配置、回归记录。

## 做法

1. 只处理发布范围内的页面；被 IAA 移除的页面不做。
2. 脚本盘点变体引用的素材与文案，按下表分类，列出仍是原版的部分。
3. 生产：`gen/` 临时 → `candidates/` 筛选 → `approved/` 待入工程；提示词、种子、模型写旁注。
4. 经皮肤配置替换，不覆盖原件；Baseline 保留原皮肤。
5. 退场：新素材 `active`，旧素材 `replaced` 并写 `replaced_by`；引用扫描无引用后 `retired`；原件仍在 `data/extracted/`。
6. 回归：用 `gktlab-replica-compare` 做结构比对（文案用文本比对），再查包体与内存变化。
7. 皮肤换完后，该皮肤组合下受影响路径标“待回归”；目标平台的包体、真机与合规由 `gktlab-replica-platform-adapt` 重跑。
8. 过[发布闸门](../gktlab-replica/references/release-gate.md)，列出仍含原版内容的变体。

## 素材类型

| kind | 生产与替换要点 |
| --- | --- |
| image | 保持尺寸、锚点、九宫格、图集拆分；替换后查遮罩与描边 |
| text | 文案条目进台账；集中在配置表，不留硬编码；长度变化回查布局；同步术语表 |
| audio | 保持时长、循环点、响度；事件触发点不变 |
| font | 字库要覆盖替换后的全部字符；回查字重与行高 |
| anim | 保持骨骼或帧数、事件点、时长；驱动状态的回调不能变 |

文字类题材（如 MUD）以 text 为主，美术很少。

## 台账 `assets.json`

```yaml
id: stable-id
kind: image | text | audio | font | anim
path: ...
origin: original | generated | derived | handmade
status: active | candidate | replaced | retired | unused
replaced_by: null
used_in: []            # 脚本扫描得出
retired_reason: ""
license_note: ""
generation: {prompt: ..., model: ..., seed: ...}   # origin=generated 时
```

目录：`artifacts/art/{gen,candidates,approved,retired}/`，寿命见 [artifacts.md](../gktlab-replica/references/artifacts.md)。

## 边界

- 被产品裁剪的素材按配置排除，不从共用工程直接删除。
- 原版内容能否随包发布由用户决定。

## 完成判据

- 每个在用素材有来源、状态、引用。
- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 图鉴能筛选退场与未使用素材。
