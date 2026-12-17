# 图鉴（Gallery）

图鉴在本机展示素材、关卡和实机记录。按[并行选择](../../main/references/workflow.md#并行选择)启动。复用项目代码和条目 ID，按盘点清单逐批同步资源与证据。未恢复的页面、场景和引用标为待验证。

## 数据来源

原版对象按[对象索引规范](../../survey/references/object-index.md)读取。工程素材、原版对象和试玩各自接入。关卡筛选可独立于关卡页启用，已有截图和关卡索引时再展示关卡页。按[采集目录](../../main/references/media-capture.md#采集目录与设备命名)识别旧版本子目录。

原版采集直接读取 `data/captures/<设备>/manifest.json`，媒体路径相对设备目录。仅开放已登记且允许展示的文件，避免把整个 data 目录作为静态资源。复刻端按[媒体规范](../../main/references/media-capture.md)读取检查回执引用的截图和录像。

原型直接读取 `prototypes/<名称>/output/` 的[媒体清单](../../main/references/media-capture.md#采集清单)，保留原型 ID、来源和条目 ID。迁移时更新路径。退出时移除条目或改指归档证据，复查实际读取结果。

## 缓存与启动

优先复用已支持相应数据的 Art Studio 和项目入口。逐项核对 ID、关系、链接和标注，再切换。Studio 缓存放 `.cache/art-studio/`。当前未接入的视图沿用旧图鉴。

旧图鉴专属脚本放 `gallery/scripts/`。索引、关系、生成清单和封面存入 Git 忽略的 `.cache/gallery/`。原件、人工标注、收藏和笔记独立保存。

`pnpm dev` 检查输入指纹与缓存完整性，缺失或过期自动重建。手动重建用 `pnpm run rebuild`。验收时从空缓存启动，核对条目 ID、关系、预览和用户数据。

## 展示与验收

遵循[条目规范](gallery-schema.md)和[界面规范](gallery-ui.md)。按需启用[关卡页](gallery-levels.md)。

技术栈：React + Vite + Tailwind + shadcn/ui，黑白，pnpm。服务只听本机。视频海报帧用 ffmpeg 按需提取并缓存。

整页与组成素材可互跳，视频可播放。同名对象按“包或序列化文件 + 对象 ID”区分。无法预览的素材不计已查看。缺证据标“待采集”或“待验证”。分报入库完整性与采集覆盖。

验收时核对本批截图、动效和串联片。`derived-from-code` 可筛选，默认隐藏 `deleted`。
