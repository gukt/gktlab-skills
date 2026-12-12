---
name: gktlab-replica-reskin
description: 素材与文案替换流水线：盘点变体引用的原版素材，生图候选到批准、替换、引用扫描、退场与结构回归。点名使用；IAA 方案确定后再做。
---

# 素材替换

目标：发布变体不再依赖原版素材与文案，且原版素材退场后仍可查询。靠“台账 + 状态”，不靠目录搬家。

**输入**：已确认的发布范围、变体的产品配置、原版素材清单。
**产出**：`artifacts/art/`、素材台账 `assets.json`、皮肤配置、回归记录。

## 做法

1. 只处理发布范围内的页面与素材；被 IAA 移除的页面不做图。
2. 盘点：脚本扫描变体引用的素材与文案，标 `origin`，列出仍是原版的部分。
3. 生产：`gen/` 临时 → `candidates/` 筛选 → `approved/` 待入工程；提示词、种子、模型写在旁注文件。
4. 替换：经皮肤配置切换，不覆盖原件；Baseline 保留原皮肤。
5. 退场：新素材 `active`，旧素材标 `replaced` 并写 `replaced_by`；引用扫描确认无引用后标 `retired`；原件仍在 `data/extracted/`。
6. 回归：用 `gktlab-replica-compare` 做结构比对（布局、层级、状态、交互），不比像素；检查包体与内存变化（perf）。
7. 过 [发布闸门](../gktlab-replica/references/release-gate.md)，列出仍含原版内容的变体。
8. 文字类题材：文案替换同步更新术语表与引用。

## 目录

```
artifacts/art/
├── gen/         T 级
├── candidates/  T 级
├── approved/    D 级
└── retired/     已退场素材索引与缩略图
```

## 台账 `assets.json`

```yaml
id: stable-id
path: ...
origin: original | generated | derived | handmade
status: active | candidate | replaced | retired | unused
replaces: null
replaced_by: null
used_in: []            # 脚本扫描得出
retired_at: null
retired_reason: ""
license_note: ""
generation: {prompt: ..., model: ..., seed: ...}   # origin=generated 时
```

## 边界

- 参考库与替换台账分开；被产品裁剪的素材按配置排除，不从共用工程直接删除。
- 原版素材能否随包发布由用户决定，不自行放行。
- 生成素材保留提示词与参数；版权与发布边界写入 `license_note`。

## 完成判据

- 每个在用素材有来源、状态、引用。
- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 图鉴能筛选退场与未使用素材。
