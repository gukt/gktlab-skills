---
name: gktlab-replica-atlas
description: 复刻工程的素材图鉴 Web 的条目 schema、入库规则与验收：整页截图、视频、素材、关卡图鉴、derived-from-code 标记与退场筛选。仅在用户明确点名（如 `$gktlab-replica-atlas`、"用 gktlab-replica-atlas"）时使用。
---

# 素材图鉴（atlas）

**所有复刻工程都必须有图鉴 Web**（独立的本机页面）。本技能只规定条目 schema、入库规则与验收；图鉴代码留在各项目里（如 `tools/asset-atlas/`），不做共享生成器。

只在用户点名时启用。图鉴读取 `artifacts/capture/`、`data/extracted/`、`artifacts/art/assets.json`、`artifacts/levels/`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 内容

| 事项 | 参考 |
| --- | --- |
| 素材、整页、视频条目与规则、验收 | [references/asset-atlas.md](references/asset-atlas.md) |
| 条目字段与状态 | [references/schema.md](references/schema.md) |
| 关卡图鉴（用户要求时） | [references/level-atlas.md](references/level-atlas.md) |

## 额外要求

- 条目带证据等级；`derived-from-code` 的界面与表现单独标记，并可筛选。
- 条目带寿命与状态；默认隐藏 `deleted`，可筛选显示（灰显）；退场和未使用素材可筛选。
- 按[范围闸门](../gktlab-replica/references/scope-gate.md)保留基准证据，分别标注仅采集、基准实现、产品版本取舍和平台差异。待定不标已裁剪。
- 图鉴引用项目内文件，不依赖 Downloads。

## 完成判据

- 用真实数据验证检索、筛选、详情链接、预览与持久保存。
- 本次应入库的截图、动效、串联片已逐批同步；按 asset-atlas.md 核对多场景和叠加筛选，覆盖缺口列为"待采集/待验证"，分类与实现范围分开。
