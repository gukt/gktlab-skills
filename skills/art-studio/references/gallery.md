# 图鉴（Gallery）

图鉴在本机展示素材、关卡和实机记录。复刻项目里，提取交付已校验的对象索引、试玩交付设备采集清单，任一就绪即可查看，不必等待也无需另开会话。查看图鉴不授权试玩、采集、初始化制作配置或建单。保留源条目 ID，直接读取已交接的索引与清单。未恢复的页面、场景和引用标为待验证。

## 数据来源

原版对象按[对象索引规范](../../replica/survey/references/object-index.md)读取。工程素材、原版对象和试玩各自接入。关卡筛选可独立于关卡页启用，已有截图和关卡索引时再展示关卡页。旧项目先按[采集目录](../../replica/playtest/references/media-capture.md#目录与设备命名)核对实际清单位置。公共 Gallery 读取设备级清单，仍用版本子目录的项目先验证适配情况。

原版采集直接读取 `data/captures/<device-name>/manifest.json`，媒体路径相对设备目录。仅开放已登记且允许展示的文件，避免把整个 data 目录作为静态资源。复刻端按[媒体规范](../../replica/playtest/references/media-capture.md)读取检查回执引用的截图和录像。

原型直接读取 `prototypes/<名称>/output/` 的[媒体清单](../../replica/playtest/references/media-capture.md#采集清单)，保留原型 ID、来源和条目 ID。迁移时更新路径。退出时移除条目或改指归档证据，复查实际读取结果。

## 缓存与启动

新项目在 ports.json 分配 studio 端口。`just studio` 调用 `art-studio-cli open --project .`。`just gallery` 给同一命令加 `--gallery`。查看图鉴无需初始化制作配置。批次发布后再次执行 `just gallery` 检查输入变化，按需重建索引。只更新源清单，不手改 SQLite。

索引位于 `.studio/cache/`，用 `art-studio-cli check --project .` 核验，使用 rebuild 重建。收藏、标签和笔记位于 `.studio/annotations/`，单独备份。存量工程先核对 ID、引用、预览集合和标注，再切换入口。

## 展示与验收

扩展公共应用时遵循[条目规范](gallery-schema.md)和[界面规范](gallery-ui.md)。按需启用[关卡页](gallery-levels.md)。

接入验收时依次运行 `just studio` 和 `just gallery`。核对项目路径、同一端口和进程，服务只监听本机。验证 `/gallery` 深链接及工作台内的图鉴能查看相同条目和标注。在临时项目验证无制作配置也能浏览，重建缓存后标注仍在。stop 会关闭两个入口共用的服务。

整页与组成素材可互跳，视频可播放。同名对象按“包或序列化文件 + 对象 ID”区分。无法预览的素材不计已查看。缺证据标“待采集”或“待验证”。分报入库完整性与采集覆盖。

验收时分开核对截图、精简片和原片。按实际清单检查 ID、文件指纹、双向引用、恢复字段和可见集合。`derived-from-code` 可筛选，默认隐藏 `deleted`。
