# 证据与媒体

原版实机和用户提供的原版参考放 `data/captures/<批次>/{screenshots,videos,clips,receipts}/`。来源、设备和采集方式写入清单，不加 playtest 层。接续先核对现有批次。旧项目未经迁移沿用原址，避免拆批。迁移前确认已停录，整批移动，核对文件哈希并同步采集脚本、图鉴和文档引用。正式工程 Demo 放 `artifacts/demo-media/`，比较图放 `artifacts/comparison/`。[独立原型](prototypes.md)的媒体、比较和回执集中到 `prototypes/<名称>/output/`，沿用本页的清单格式与验证规则，图鉴直接引用原型位置。

从外部导出后立即移入项目，核对前后 SHA-256，保留路径映射。文档和图鉴只引用项目路径。

## 采集清单

批次根 `manifest.json` 用 JSON 数组，每文件一条，按路径合并，保留原证据字段。

- 必填 `file`（批次内唯一相对路径，正斜杠）、`bytes`、`sha256`、`source`。原版真机用 `original-device`，仅此计原版真机覆盖。设备未核实的原版参考用 `original-reference`。项目用 `project-device`、`project-web` 或 `project-editor`。
- 采集方式写 `captureMethod`。用户供图按画面来源归类，保留 `limitations`。来源不明先核实。
- 已知时填 `title`、`date`（YYYY-MM-DD）、`capturedAt`（带时区）、`platform`、`device`、`build`、`level`（正整数）、`state`、`scenes`（字符串数组）。确认开局棋盘才标 `initial-board`。裁剪或转码保留 `sourceFile`、`sourceSha256` 和处理回执。

入库前运行 `python3 <playtest技能目录>/scripts/check_capture_manifest.py <实际批次目录>/manifest.json`。按报错修正来源、路径、元数据或文件并复验，已接图鉴再核对读取结果。校验后仍须视觉复核。

## 每份证据能回答

按[证据字段](evidence.md#记录字段)记录，另附方向与视口。每条注明真实设备组、状态、操作、原片时间点及限制。

## 采集

- 试玩前短录，确认落盘、可解析、时长合理。中断先查终态、原片和尾段完整性，再决定是否重玩。
- 关键事件连续覆盖操作前、输入、反馈、终态。首次出现的机制保留完整触发链。快速变化从原片选帧，后续同机制只补新增信息。
- 断线占位、冻结画面、镜像提示排除。记录失败、中断和未观察项，禁止用其他局次、设备或 Demo 补作缺失原片。

## 截图筛选

逐张过目，每个路径状态只留最清晰一张，在入库清单按路径与状态登记和计数。剔除空白、加载、近重复和过渡帧，专录过渡除外。

## 视频精简

1. 用 `gktlab-replica-playtest/scripts/suggest_trim.py` 取候选，`--crop` 排除镜像边框。抽帧核对首尾再裁。
2. 留能说明因果的最短片段，动作前和结果稳定后仅留短余量。裁后复查首尾无明显静止、关键帧完整。
3. 保留原片、起止点、输出片和跳剪映射。清单空或缺映射算未做。测量原版动作时间禁用倍速或插帧片。

## 裁剪与采样

交付和图鉴去镜像标题栏、按钮、边框及阴影。保留原件，回执关联原件与输出 SHA-256。每种源尺寸单独校准，记原点、源宽高、裁后尺寸、缩放与重采样方式。窗口或方向变化重查。

遵守[色彩规则](../../compare/references/pixel-compare.md)。压缩录像抽帧即使存成 PNG 也须注明编码损失，不能作为原生无损截图。

## Demo 媒体回执

保存时记 MIME、字节数、SHA、源文件名、采集时间、游戏状态和运行时时钟状态。录像另记起止状态。缺值写“不可得”。回执完整才原子发布，失败直报，不静默回退。

记实际服务的 index 与引用 bundle 的 SHA，外置资产另列清单。资产指纹注明采样范围和模式。浏览器缓存及已加载资源单独核对，未验写入限制。

按需用 `gktlab-replica-playtest/scripts/media_manifest.py` 将 SHA-256、大小、ffprobe 元数据写入 `receipts/media-probe.json`，禁止覆盖批次清单。可解析仍须观看关键内容。
