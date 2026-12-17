# 媒体采集与处理

## 采集目录与设备命名

原版实机采集和用户提供的原版参考按设备存放，不加 playtest 层。每台设备使用一份[采集清单](#采集清单)，按需创建子目录。

```text
data/captures/
├─ README.md           # 目录用途、设备命名与采集清单入口
└─ <设备>/
   ├─ screenshots/     # 独立截图及从录像提取的关键帧
   ├─ videos/          # 原始录屏
   ├─ clips/           # 从原片截取的关键交互片段
   ├─ receipts/        # 采集、裁剪、转码及校验回执
   └─ manifest.json    # 媒体文件、来源、采集方式、时间与批次
```

读取历史项目时兼容已登记的 `<设备>/<版本>/manifest.json`，file 相对相应清单所在目录解析。优先采用项目声明的入口。设备主清单存在时不同时汇总版本子目录。排除 receipts 下的历史快照。新采集仍采用设备级清单。

首次写入时创建或补充 `data/captures/README.md`，简述用途、设备命名和各类媒体的位置，指向 `<设备>/manifest.json`。原版版本和构建信息随采集记录保存，每条媒体用 `build` 记录版本和构建号，例如 `1.26.00 (1326)`。跨版本使用唯一的媒体 ID 和批次 ID。

新设备目录用小写字母和数字，品牌或系列、型号、版本之间用连字符分隔。示例可扩展。

| 设备 | 目录示例 |
|---|---|
| iPhone | `iphone-13`、`iphone-16-pro` |
| iPad | `ipad-10`、`ipad-pro-m4` |
| Mac | `mac-pro-m4`、`mac-mini-m2` |
| Android | `pixel-9`、`xiaomi-15` |

同一设备跨版本、日期和批次复用原目录。同型号多台设备用稳定后缀区分，如 `iphone-13-01`、`iphone-13-02`。设备不明的参考放 `unknown/`，在清单注明来源限制。

旧项目沿用原址，避免拆批。迁移前确认已停录，排查同名文件，禁止覆盖。按设备合并清单，保留批次和回执。核对迁移前后哈希并同步采集脚本、图鉴和文档引用。

## 媒体归属

原版交 playtest。复刻端由执行首次验收或精修的一方在本地 Web、Editor 或桌面构建采集无损截图和录像。目标平台模拟器与开发者工具交 platform-adapt，真机交 platform-polish。均记录构建身份和同状态条件，按实际来源分报。

按[组合和执行 ID](project-layout.md#正式工程产物)归档。正式工程的验证截图和录像随回执进 checks，比较图随报告进 comparison。[独立原型](prototypes.md)的媒体、比较和回执集中到 `prototypes/<名称>/output/`，沿用本页的清单格式与验证规则，图鉴直接引用原型位置。

从外部导出后立即移入项目，核对前后 SHA-256，保留路径映射。文档和图鉴只引用项目路径。

## 采集清单

设备目录根 `manifest.json` 用 JSON 数组，每文件一条，按路径合并，保留原证据字段。

- 必填 `file`（设备目录内唯一相对路径，正斜杠）、`bytes`、`sha256`、`source`。原版真机用 `original-device`，仅此计原版真机覆盖。模拟器和设备未核实的原版参考用 `original-reference`。模拟器在 `captureMethod` 和 `limitations` 中注明。项目用 `project-device`、`project-web` 或 `project-editor`。
- 采集方式写 `captureMethod`。用户供图按画面来源归类，保留 `limitations`。来源不明先核实。
- 新采集逐条记录 `device`、`date`（YYYY-MM-DD）和 `batch`（稳定的批次 ID）。切片沿用原片的设备、日期和批次。旧记录或外部参考缺信息时保留已知字段并注明限制。
- 已知时填 `title`、`capturedAt`（带时区）、`platform`、`build`、`level`（正整数）、`state`、`scenes`（字符串数组）。确认开局棋盘才标 `initial-board`。裁剪或转码保留 `sourceFile`、`sourceSha256` 和处理回执。

## 清单校验

在 playtest 技能目录运行 [check_capture_manifest.py](../../playtest/scripts/check_capture_manifest.py)。`$M` 为设备清单绝对路径，`$OLD` 为采集前保存的独立清单快照。

| 用途 | 命令 |
|---|---|
| 新清单入库 | `python3 scripts/check_capture_manifest.py "$M"` |
| 续采前 | `python3 scripts/check_capture_manifest.py --snapshot "$OLD" "$M"`，新建项目 `.work/captures/<设备>/<批次>/manifest.previous.json`，已有快照不覆盖 |
| 含旧记录的续采 | `python3 scripts/check_capture_manifest.py --previous "$OLD" "$M"` |
| 只读盘点历史资料 | `python3 scripts/check_capture_manifest.py --audit "$M"` |

新建或改动的记录须有 `device`、`date`、`batch` 和 `captureMethod`。续采按文件路径匹配快照，仅内容未变的旧记录缺字段时警告。没有快照时可从采集前的版本恢复，禁止用当前清单冒充旧快照。来源不详的外部参考保留已知信息和限制，不编造元数据。

`--audit` 对缺字段只警告，不能用作入库验收。所有模式都核对文件、大小、SHA-256 和来源冲突。脚本可识别常见模拟器标记，仍须人工核对设备来源、画面和连续性。修正后复验，已接图鉴再核对读取结果。

## 证据范围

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

遵守[色彩规则](../../compare/references/pixel-comparison.md)。压缩录像抽帧即使存成 PNG 也须注明编码损失，不能作为原生无损截图。

## Demo 媒体回执

保存时记 MIME、字节数、SHA、源文件名、采集时间、游戏状态和运行时时钟状态。录像另记起止状态。缺值写“不可得”。回执完整才原子发布，失败直报，不静默回退。

记实际服务的 index 与引用 bundle 的 SHA，外置资产另列清单。资产指纹注明采样范围和模式。浏览器缓存及已加载资源单独核对，未验写入限制。

按需用 `gktlab-replica-playtest/scripts/probe_media.py` 将 SHA-256、大小、ffprobe 元数据写入 `receipts/<批次>.json`，禁止覆盖设备清单。可解析仍须观看关键内容。
