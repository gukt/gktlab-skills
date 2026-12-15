# 图鉴（Gallery）

图鉴是本机 Web 应用，集中展示项目的素材、关卡、实机记录等内容。代码留在各项目。

全量提取启动后、进入 gktlab-replica-implement 前，按[图鉴选择](../../main/references/flow.md#图鉴选择)询问用户是否并行开发图鉴。沿用已有决定。用户同意后另开会话开发或更新图鉴，与提取、实现并行。

先读盘点清单，接入首批可用资源。随着提取和采集推进，逐批增量同步。尚未恢复的页面、场景和引用关系标为待验证，后续补齐。已有图鉴复用代码和稳定条目 ID。

原型产物直接读取 `prototypes/<名称>/output/` 中的[媒体清单](../../main/references/media.md#采集清单)，保留原型 ID、来源和稳定条目 ID。原型迁移时更新图鉴路径，退出时移除条目或改指已归档证据，并核对实际读取结果。

接入证据目录，遵循 [gallery-schema.md](gallery-schema.md) 和 [gallery-ui.md](gallery-ui.md)。用户要求关卡页时另附 [level-gallery.md](level-gallery.md)。

技术栈：React + Vite + Tailwind + shadcn/ui，黑白，pnpm。服务只听本机。视频海报帧用 ffmpeg 按需提取并缓存。

要能按场景、来源、类型、关卡筛选；素材能预览；整页和组成它的素材能互跳；视频是可播放条目。同名对象用“包或序列化文件 + 对象 ID”区分。预览不了的不算已查看。缺证据标“待采集”或“待验证”。入库是否齐全、采集是否覆盖，分开报告。

完成：本次应入库的截图、动效、串联片已逐批同步。`derived-from-code` 可筛选，默认隐藏 `deleted`。
