---
name: gktlab-replica-atlas
description: 素材图鉴 Web：整页截图、视频、素材、关卡的条目 schema、入库规则与验收，含 derived-from-code 与退场筛选。点名使用。
---

# 素材图鉴

规定图鉴条目 schema、入库规则与验收；图鉴代码留在各项目，不做共享生成器。

**输入**：`artifacts/capture/`、`data/extracted/`、`artifacts/art/assets.json`、`artifacts/levels/`。

## 内容

| 事项 | 参考 |
| --- | --- |
| 素材、整页、视频条目与验收 | [asset-atlas.md](references/asset-atlas.md) |
| 条目字段与状态 | [schema.md](references/schema.md) |
| 关卡图鉴（有关卡且用户要求时） | [level-atlas.md](../gktlab-replica-levels/references/level-atlas.md) |

## 要求

- 条目带证据等级与寿命状态；`derived-from-code` 单独标记并可筛选；默认隐藏 `deleted`，退场和未使用素材可筛选。

## 完成判据

- 本次应入库的截图、动效、串联片已逐批同步，覆盖缺口列为“待采集”或“待验证”。
