# 截图和录像

## 目录

按[版本和设备](../../main/references/layout.md#试玩采集)建目录和[采集清单](#采集清单)，并在 original/README.md 里链接过去。

| 目录 | 放什么 |
|---|---|
| screenshots/ | 截图和从视频里抽的关键帧 |
| videos/ | 完整录屏 |
| clips/ | 剪出来的片段 |
| receipts/ | 处理记录（回执） |
| archive/ | 处理前的原件 |

这几个目录里直接放文件。文件名用小写英文加连字符：`<scene>-<topic>[-<variant>].<ext>`，场景和主题尽量沿用页面 ID 里的词。
日期和批次只写在清单和回执的 `date`、`batch` 字段。同一主题有多个样本，用能看懂的后缀区分，如 `level-victory-hard.mp4`。存之前看有没有重名，不覆盖已有证据。

| 用途 | 设备目录内的路径示例 |
|---|---|
| 完整录屏 | `videos/level-first-run.mov` |
| 剪出的片段 | `clips/level-victory.mp4` |
| 片段里的关键帧 | `screenshots/level-victory.jpg` |
| 剪片段和抽帧的记录 | `receipts/level-victory-clip.json`、`receipts/level-victory-frame.json` |
| 截图原件、裁剪结果和记录 | `archive/home-main.png`、`screenshots/home-main.png`、`receipts/home-main-crop.json` |

改文件名时，同步改清单和回执里的 `file`、`sourceFile`，以及页面清单和文档里的引用。名字按画面实际内容起，同一段原片剪出的不同主题可以叫不同名字。

## 谁来拍

| 内容 | 负责 |
|---|---|
| 原版真机 | 试玩采集 |
| 复刻版（本地 Web、编辑器、桌面） | 重建 |
| 目标平台的模拟器、开发者工具和真机 | 派生版本 |

都要记下是哪个构建、在什么状态下拍的，并分开说明实际来源。

- 正式工程的验证画面放 `artifacts/checks/<batch>/`，和回执放一起。
- 对比图放 `artifacts/comparison/<batch>/`。
- 原型的放 `prototypes/<name>/output/`。
- 导出到项目外的文件，马上挪进项目，并核对挪之前和之后的 SHA-256。

## 采集清单

每个设备目录下一个 `manifest.json`，是一个 JSON 数组，一个文件一条。

必填：

- `file`（相对设备目录的路径，用正斜杠）、`bytes`、`sha256`。
- `source`，取下面一种：
  - `original-device`：原版真机。只有它算“原版真机见过”。
  - `original-reference`：模拟器，或没确认设备的参考资料。
  - `project-device`、`project-web`、`project-editor`：复刻版。
- `captureMethod`：怎么拍的。模拟器要在这里和 `limitations` 里注明。
- 新拍的还要填 `device`、`date`（YYYY-MM-DD）、`batch`。

选填：`pageIds`、`linkIds`（对应页面清单）、`title`、`capturedAt`（带时区）、`platform`、`build`（如 `1.26.00 (1326)`）、`level`、`state`、`scenes`、`limitations`。
裁剪或转码过的，保留 `sourceFile`、`sourceSha256` 和处理记录。确认是刚开局的盘面才标 `initial-board`。

来源不清的外部参考资料，把知道的和不确定的写下来，不编信息。

## 校验清单

用 `replica capture check` 检查。`$M` 是清单路径，`$OLD` 是开拍前另存的一份清单。

| 什么时候 | 命令 |
|---|---|
| 新清单入库 | `replica capture check "$M"` |
| 继续拍之前存一份 | `replica capture check --snapshot "$OLD" "$M"` |
| 拍完和之前比对 | `replica capture check --previous "$OLD" "$M"` |
| 只读盘点历史资料 | `replica capture check --audit "$M"` |

它检查文件在不在、大小、SHA-256、来源有没有冲突。`--audit` 遇到缺字段只提醒，不能当入库验收用。设备来源对不对、画面内容和是否连续，还得人工看。

## 拍摄要求

- 开玩前先录一小段，确认存下了、能解析、时长合理。录到一半中断，先检查原片和结尾部分是否完整，再决定要不要重玩。
- 关键事件要连续拍到：操作前、操作、反馈、最后状态。第一次出现的机制，保留完整触发过程。
- 不要掉线占位画面、卡住的画面、镜像软件的提示。失败的和没看到的要记下来，不用别的局、设备或 Demo 补原片。
- 每个页面状态留一张最清楚的截图。删掉空白、加载中、几乎重复和过渡中间的帧（专门录过渡的除外）。

## 剪辑与裁剪

- `replica capture trim <video>` 只给出建议的剪辑点，不剪视频。`--crop` 让分析时忽略镜像窗口边框。抽帧看过首尾再剪。
- 只留能说明因果的最短片段。保留原片、起止时间、剪出的文件，以及剪掉中间部分后新旧时间点怎么对应。量原版动作耗时，不能用变速或插帧过的视频。
- 给人看和进图鉴的版本，去掉镜像窗口的标题栏、按钮和边框。原件保留，回执里记原件和结果的 SHA-256。每种画面尺寸单独校准，窗口大小或方向变了要重查。
- 从压缩录像抽的帧，存成 PNG 也只能参考动态效果，不算无损截图。
- 比较颜色的规则见[像素比较](../../rebuild/references/compare.md#像素比较)。

## 复刻版的录制记录

记下：MIME 类型、字节数、SHA、源文件名、拍摄时间、游戏状态、运行时的时钟状态；录像还要记开始和结束时的状态。拿不到的写“不可得”。
记录齐了才算可用，失败就直接报告。
`replica capture probe <dir> --output <设备目录>/receipts/level-victory-probe.json` 会把 SHA-256、大小和 ffprobe 读出的信息写成单独的记录，不改设备清单。能解析不代表内容对，关键内容仍要亲眼看。
