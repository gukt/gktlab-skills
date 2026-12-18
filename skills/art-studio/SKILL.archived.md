---
name: gktlab-art-studio
description: 在游戏项目里打开图鉴或美术工作台。可以查原版对象、引用、试玩和收藏，检查或重建索引，也可以管理工程素材、视觉家族、画布、批次任务和评审。
---

## 安装

1. 在本仓库运行 `bash scripts/sync-skills.sh`，注册技能。
2. 运行仓库根目录的 `scripts/install-cli.sh`，把 `art-studio-cli` 装到 `~/.local/bin`。

项目的 justfile 只写命令名，不写路径。

下文的 `scripts/app` 指本技能目录下的 `scripts/app`。技能注册后，它在 `~/.agents/skills/gktlab-art-studio/scripts/app`。

## 打开与停止

在游戏目录运行：

- `just studio`：打开工作台。
- `just gallery`：直接进入 /gallery。项目要先接入统一图鉴才能用。
- 不用 just 时：`art-studio-cli open --project .`，要进图鉴就再加 `--gallery`。
- `art-studio-cli status`：看当前状态。
- `art-studio-cli stop`：停掉整个工作台。

工作台和图鉴用同一个端口，即 ports.json 里的 studio 端口。启动前先确认项目和端口对不对。端口被别的服务占了，不要停掉它，换个办法。

## 图鉴（只读）

- 图鉴不用先做制作配置。
- `check` 检查文件，`rebuild` 重建 `.studio/cache/` 里的索引。
- 这些东西不要动：`.studio/project.json`、annotations、production、scenes。原始输入只读。
- 汇报时分清两类信息：从代码和配置里查到的静态引用，和在真机或运行中看到的实际表现。
- 只看图鉴时，不用启动游戏，也不用采集、建单或替换素材。

## 制作命令的准备

1. 在游戏目录设 `PROJECT="$PWD"`，然后 `cd` 到 `scripts/app`。
2. 用 Node 22.13 及以上版本。
3. 第一次用制作命令前，运行 `pnpm install --frozen-lockfile`。
4. 每条命令都带上 `--project "$PROJECT"`，否则可能误操作默认的示例项目。

## 查询与规划

- 扫描项目：`node studio.mjs scan --project "$PROJECT" --json`。它会读出规范、参考图、卡片、差异和任务。
  - 找不到项目文件时，先问用户目标路径是否对、是不是要接入这个项目。
  - 只是盘点时，不要建批次。
- 旧图鉴和按路径猜出来的结果，只能当线索。要核对当前实际加载的映射、别名、状态，以及哪些东西会同屏出现。
- 先看全局参考和家族参考，再决定单件素材哪些细节可以变。参考图的草案和用户已确认的版本，要分开说。
- 规划：`node studio.mjs plan --project "$PROJECT"`。它给出家族、媒体类型、同屏关系和能规划的条目。
  - 看一眼 held、hold 和 blockers，有卡点的先处理。
  - 用途没核实过的旧参考图，不要用。
  - 代表件可以换。扩展单里作对照的前一批素材，不等于用户已认可。
- 重新采集 Web 实景：在已有的、可信的本地构建上运行 `pnpm run capture "$PROJECT"`。基线更新后，旧任务单可能要重新核对。
- 演练：`node tests/dry-run.mjs "$PROJECT"`，在临时工程里跑一遍。演练结果是模拟的，不能当正式任务单。

## 建单与导出

- 用户明确要建单时，运行 `node studio.mjs task --project "$PROJECT" --ids "$IDS" --title "$TITLE" --goal "$GOAL"`。
  - `IDS` 是同一家族的素材 ID，用逗号隔开。
  - 只有用户明确要整个家族时，才把 `--ids` 换成 `--family`。
  - 同一套共用素材只派一次任务。不用改的同组参考图保留在单里。
- 导出：`node studio.mjs export "$BATCH" --project "$PROJECT"`，得到能直接读的任务单。加 `--json` 则每个条目输出一行规划记录。
  - 想把结果和任务对上，看 jobId。想比较两次输入是否相同，看 inputHash。
  - 任务单已过期时，先列出哪里变了，再按当前版本新建一张。不要改写旧快照。
- 导出制作指令：`node studio.mjs brief "$BATCH" --project "$PROJECT"`，只读，不改任何东西。制作和评审的用法见 `scripts/app/docs/production-guide.md`。
- 会话里制作、冻结、人工通过，这三件事每件都要用户明确说要做。演练记录不能当真实候选。
- 交付时说清楚：哪些范围已确认，哪些还待核对。再标明证据来自页面示意、真实运行，还是真机。

**不在建单范围内**：生图、上传、训练、替换素材、发布授权。

## 领取画布任务

用户让你处理已经排进队列的任务时：

1. 运行 `node agent.mjs list` 看本机队列。只领这次用户点名的任务。端口按界面上给的指令用。
2. 运行 `node agent.mjs take "$ID"` 领取，然后看原图、各参考图分别起什么作用、上一版是什么样。
3. 按任务的 prompt、params、size，用当前会话自带的生图工具出图。候选图存到游戏工程之外。
4. 运行 `node agent.mjs submit "$ID" "$CLAIM" "$PNG"` 交回去。
5. 没有可用的生图工具，或者做不了，就运行 `node agent.mjs release "$ID" "$CLAIM"` 把任务放回队列。不要换别的服务硬做。

看图复核用 review 和 note 命令。你的意见只是参考，不等于人工通过。完整命令见 `scripts/app/docs/production-guide.md`。

## 图鉴文档

复刻项目的图鉴细节，见：

- [图鉴](references/gallery.md)
- [条目数据模式](references/gallery-schema.md)
- [界面规范](references/gallery-ui.md)
- [关卡页](references/gallery-levels.md)
