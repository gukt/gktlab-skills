---
name: gktlab-replica-atlas
description: 素材图鉴 Web：整页截图、视频、素材、关卡的条目 schema、入库规则与验收，含 derived-from-code 与退场筛选。点名使用。
---

# 素材图鉴

规定图鉴条目 schema、入库规则与验收；图鉴代码留在各项目，不做共享生成器。

**输入**：`data/extracted/`（最早可用）、`artifacts/capture/`、`artifacts/art/assets.json`、`artifacts/levels/`。

## 内容

| 事项 | 参考 |
| --- | --- |
| 素材、整页、视频条目与验收 | [asset-atlas.md](references/asset-atlas.md) |
| 条目字段与状态 | [schema.md](references/schema.md) |
| 界面规则（设计系统、排版、交互） | [ui-system.md](references/ui-system.md) |
| 关卡图鉴（有关卡且用户要求时） | [level-atlas.md](../gktlab-replica-levels/references/level-atlas.md) |

## 启动方式

survey 提取出第一批素材或关卡数据后，由主 agent 立即派一个后台子 agent 搭图鉴，主 agent 继续勘察；之后试玩证据、关卡数据、新素材每批入库时都增量更新。这是你对本技能组的常驻授权，不需要每次再问。子 agent 的任务书要带上：证据目录、条目 schema、下面的技术栈与界面规则。

## 技术栈与界面

- React + Vite + Tailwind + shadcn/ui，黑白风格，pnpm 构建；本地服务只监听本机。
- 界面与交互按 [ui-system.md](references/ui-system.md)；视频海报帧用 ffmpeg 按需提取并缓存。

## 要求

- 条目带证据等级与寿命状态；`derived-from-code` 单独标记并可筛选；默认隐藏 `deleted`，退场和未使用素材可筛选。

## 完成判据

- 本次应入库的截图、动效、串联片已逐批同步，覆盖缺口列为“待采集”或“待验证”。
