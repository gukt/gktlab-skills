# 媒体采集

## 目录与设备命名

原版实机采集和用户提供的原版参考按设备存放，每台设备一份[采集清单](#采集清单)。

```text
data/captures/<设备>/
├─ screenshots/    截图和录像关键帧
├─ videos/         原始录屏
├─ clips/          关键交互片段
├─ receipts/       采集、裁剪、转码回执
└─ manifest.json
```

- 设备目录名自定，简短易辨认，多词用连字符。同一设备跨版本、跨批次沿用原目录。设备不明在清单注明。
- 首次采集时在 `data/README.md` 链接该设备的 `manifest.json`。
- 旧项目沿用已有布局，迁移前确认已停录、无同名冲突，迁移后核对哈希并更新引用。

## 谁采集

| 内容 | 负责 |
|---|---|
| 原版实机 | playtest |
| 复刻端（本地 Web、Editor、桌面） | 执行首次验收或精修的一方 |
| 目标平台模拟器与开发者工具 | platform（适配） |
| 真机 | platform（打磨） |

均记录构建身份和同状态条件，分报实际来源。正式工程的验证媒体随回执放 `artifacts/checks/<批次>/`，对比图放 `artifacts/comparison/<批次>/`，原型的放 `prototypes/<名称>/output/`。外部导出的文件立即移入项目，核对前后 SHA-256。

## 采集清单

设备目录根的 `manifest.json`，JSON 数组，每个文件一条。

必填：

- `file`（设备目录内的相对路径，正斜杠）、`bytes`、`sha256`。
- `source`：`original-device`（原版真机，仅此计原版真机覆盖）、`original-reference`（模拟器或设备未核实的参考）、`project-device`、`project-web`、`project-editor`。
- `captureMethod`。模拟器在 `captureMethod` 和 `limitations` 注明。
- 新采集另填 `device`、`date`（YYYY-MM-DD）、`batch`。

选填：`title`、`capturedAt`（带时区）、`platform`、`build`（如 `1.26.00 (1326)`）、`level`、`state`、`scenes`、`limitations`。裁剪或转码保留 `sourceFile`、`sourceSha256` 和处理回执。确认是开局棋盘才标 `initial-board`。

来源不详的外部参考，保留已知信息和限制，不编造元数据。

## 校验清单

在 playtest 技能目录运行 [check_capture_manifest.py](../scripts/check_capture_manifest.py)，`$M` 为清单路径，`$OLD` 为采集前的独立快照。

| 用途 | 命令 |
|---|---|
| 新清单入库 | `python3 scripts/check_capture_manifest.py "$M"` |
| 续采前存快照 | `python3 scripts/check_capture_manifest.py --snapshot "$OLD" "$M"` |
| 续采后核对 | `python3 scripts/check_capture_manifest.py --previous "$OLD" "$M"` |
| 只读盘点历史资料 | `python3 scripts/check_capture_manifest.py --audit "$M"` |

脚本核对文件、大小、SHA-256 和来源冲突。`--audit` 对缺字段只警告，不能用作入库验收。设备来源、画面内容和连续性仍须人工核对。

## 采集

- 试玩前短录，确认落盘、可解析、时长合理。中断先查原片和尾段完整性再决定是否重玩。
- 关键事件连续覆盖操作前、输入、反馈、终态。首次出现的机制保留完整触发链。
- 排除断线占位、冻结画面、镜像提示。记录失败和未观察项，不用其他局次、设备或 Demo 补作缺失原片。
- 每个路径状态留一张最清晰的截图，剔除空白、加载、近重复和过渡帧（专录过渡除外）。

## 视频精简与裁剪

- 用 [suggest_trim.py](../scripts/suggest_trim.py) 取候选，`--crop` 排除镜像边框，抽帧核对首尾后再裁。
- 留能说明因果的最短片段。保留原片、起止点、输出片和跳剪映射。测量原版动作时间禁用倍速或插帧片。
- 交付和图鉴去掉镜像标题栏、按钮、边框。保留原件，回执关联原件与输出的 SHA-256。每种源尺寸单独校准，窗口或方向变化重查。
- 压缩录像抽出的帧，即使存成 PNG 也只算动态参照，不算无损截图。
- 色彩规则见[像素比较](../../compare/references/pixel-comparison.md)。

## 复刻端媒体回执

记 MIME、字节数、SHA、源文件名、采集时间、游戏状态和运行时时钟状态，录像另记起止状态。缺值写"不可得"。回执完整才发布，失败直报。用 [probe_media.py](../scripts/probe_media.py) 把 SHA-256、大小、ffprobe 元数据写入 `receipts/<批次>.json`，不覆盖设备清单。可解析仍须观看关键内容。
