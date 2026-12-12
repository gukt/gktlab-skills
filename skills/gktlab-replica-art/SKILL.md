---
name: gktlab-replica-art
description: 复刻工程的美术管线与素材退场：生图临时图、候选、已批准素材的存放与流转，用新素材替换原版素材后原版素材的退场标记、引用扫描与图鉴筛选。仅在用户明确点名（如 `$gktlab-replica-art`、"用 gktlab-replica-art"）时使用。
---

# 美术管线与素材退场（art）

目标：不同阶段的美术产物有固定去处；原版素材被替换后能退场，同时仍可查询。靠"台账 + 状态"，不靠目录搬家。

只在用户点名时启用。目录与寿命规则见 `gktlab-replica`。最终上线内容需用原创素材替换原版素材时使用本技能。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 目录

```
artifacts/art/
├── gen/        生图临时输出（T 级）：提示词、种子、模型、时间写在 sidecar
├── candidates/ 筛选中的候选（T 级）
├── approved/   已批准、待入工程（D 级）
└── retired/    已退场素材的索引与缩略图（不重复存大文件）
```

原版原件永远留在 `data/extracted/`（P 级，只读），不因工程清理而丢失。

## 素材台账 `assets.json`

图鉴读取。每条素材：

```yaml
id: stable-id
path: ...
origin: original | generated | derived | handmade
status: active | candidate | replaced | retired | unused
replaces: null
replaced_by: null
used_in: [scene/prefab/ui refs]   # 脚本扫描得出
retired_at: null
retired_reason: ""
license_note: ""                    # 是否可随包发布
generation:                         # origin=generated 时
  prompt: ...
  model: ...
  seed: ...
```

## 退场流程

1. 新素材入库，`status=active`；旧素材标 `replaced` 并写 `replaced_by`。
2. 引用扫描确认旧素材不再被工程引用，再标 `retired`，写时间与原因。
3. 引擎工程里删除旧素材；原件仍在 `data/extracted/`。
4. 图鉴提供筛选：按 `status`、`origin`，以及"提取了但没用上"（`unused`）。
5. `gen/`、`candidates/` 里已无用的临时图按 lifecycle 到期清理，台账条目改 `deleted`。

## 边界

- 生成素材须保留提示词与参数，便于复盘；版权与发布边界记入 `license_note`。
- 参考库与替换素材台账分开：仅采集的页面保留参考证据。基准已实现但某产品裁剪的素材保留基准依赖，按产品配置排除，不能直接从共用工程删除；范围判定沿用 `gktlab-replica` 的 [scope-gate.md](../gktlab-replica/references/scope-gate.md#分阶段定范围)，场景归属沿用 atlas 的 [schema.md](../gktlab-replica-atlas/references/schema.md)。
- 原版素材是否可用于最终发布由用户决定，不自行放行。
- 替换后须做受影响界面的视觉回归（`gktlab-replica-ui`）。

## 完成判据

- 每个在用素材在台账里有来源、状态、引用。
- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 图鉴能筛选退场与未使用素材。
