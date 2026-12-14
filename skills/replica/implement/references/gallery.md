# 图鉴（Gallery）

图鉴是本机 Web 应用，集中展示项目的素材、关卡、实机记录等内容。代码留在各项目。

素材第一批导出后，立刻派一个后台子 agent 搭建，主流程继续。用户已授权派生。已有图鉴就复用，之后每批素材、关卡原始数据、试玩证据都增量更新。

任务书带上证据目录、[gallery-schema.md](gallery-schema.md) 和 [gallery-ui.md](gallery-ui.md)。用户要求关卡页时另附 [level-gallery.md](level-gallery.md)。

技术栈：React + Vite + Tailwind + shadcn/ui，黑白，pnpm。服务只听本机。视频海报帧用 ffmpeg 按需提取并缓存。

要能按场景、来源、类型、关卡筛选；素材能预览；整页和组成它的素材能互跳；视频是可播放条目。同名对象用“包或序列化文件 + 对象 ID”区分。预览不了的不算已查看。缺证据标“待采集”或“待验证”。入库是否齐全、采集是否覆盖，分开报告。

完成：本次应入库的截图、动效、串联片已逐批同步。`derived-from-code` 可筛选，默认隐藏 `deleted`。
