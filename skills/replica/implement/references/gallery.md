# 图鉴（Gallery）

图鉴在本机展示素材、关卡和实机记录。按[并行选择](../../main/references/workflow.md#并行选择)启动。复用公共组件和已有条目 ID，按盘点清单逐批同步资源与证据。未恢复的页面、场景和引用标为待验证。

## 数据来源

原版对象按[对象索引规范](../../survey/references/object-index.md)读取。工程素材、原版对象和试玩各自接入。关卡筛选可独立于关卡页启用，已有截图和关卡索引时再展示关卡页。旧项目先按[采集目录](../../main/references/media-capture.md#采集目录与设备命名)核对实际清单位置。公共 Gallery 读取设备级清单，仍用版本子目录的项目先验证适配情况。

原版采集直接读取 `data/captures/<device-name>/manifest.json`，媒体路径相对设备目录。仅开放已登记且允许展示的文件，避免把整个 data 目录作为静态资源。复刻端按[媒体规范](../../main/references/media-capture.md)读取检查回执引用的截图和录像。

原型直接读取 `prototypes/<名称>/output/` 的[媒体清单](../../main/references/media-capture.md#采集清单)，保留原型 ID、来源和条目 ID。迁移时更新路径。退出时移除条目或改指归档证据，复查实际读取结果。

## 缓存与启动

新项目复用同级 gktlab-art-studio 提供的公共 Gallery。ports.json 分配 gallery，按需分配 studio。just gallery 调用 `gktlab-gallery open --project .`。just studio 调用 `gktlab-art-studio open --project .`。游戏工程不复制前端，不安装前端依赖。两个应用各自提供查询和媒体服务。

索引位于 `.cache/gktlab-gallery/`，用 `gktlab-gallery check --project .` 核验，使用 rebuild 重建。收藏、标签和笔记位于 `data/local/gktlab-gallery/`，单独备份。存量工程先核对 ID、引用、预览集合和标注，再切换入口。

## 展示与验收

遵循[条目规范](gallery-schema.md)和[界面规范](gallery-ui.md)。按需启用[关卡页](gallery-levels.md)。

服务只监听本机。独立 Gallery 无需初始化 Studio。启用 Studio 时，分别停止其中一个服务，验证另一个仍能查询、预览和读取同一项目的标注。

整页与组成素材可互跳，视频可播放。同名对象按“包或序列化文件 + 对象 ID”区分。无法预览的素材不计已查看。缺证据标“待采集”或“待验证”。分报入库完整性与采集覆盖。

验收时分开核对截图、精简片和原片。按实际清单检查 ID、文件指纹、双向引用、恢复字段和可见集合。`derived-from-code` 可筛选，默认隐藏 `deleted`。
