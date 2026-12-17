---
name: gktlab-art-studio
description: 在游戏项目中打开图鉴或美术工作台。查询原版对象、引用、试玩与收藏，核验或重建索引，管理工程素材、视觉家族、画布、批次任务和评审。
---

在游戏目录运行 `just studio` 打开工作台。接入统一图鉴的项目用 `just gallery` 直达 /gallery。共用 ports.json 的 studio 端口。命令为 `art-studio-cli open --project .`，图鉴加 `--gallery`。命令由 `scripts/install-cli.sh` 安装到 `~/.local/bin`，项目的 justfile 只调用命令名。用 status 查询，stop 停止整个工作台。核对项目和端口，遇到冲突保留其他服务。

图鉴无需初始化制作配置。用 check 核验文件，rebuild 重建 .studio/cache/ 索引。保留 .studio/project.json、annotations、production 和 scenes。原始输入只读。区分静态引用与实机观察。打开图鉴无需启动游戏、采集、建单或替换。

先在游戏目录设置 `PROJECT="$PWD"`，再执行 `cd ~/.agents/skills/gktlab-art-studio/scripts/app`。使用 Node 22.13+。初次使用生产 CLI 前可运行 `pnpm install --frozen-lockfile`。每次显式传递 PROJECT，避免误操作默认示例。

- 用 `node studio.mjs scan --project "$PROJECT" --json` 读取规范、参考、卡片、差异和任务。找不到项目文件时先确认目标路径与接入意图。只盘点时不要创建批次。
- legacy 图鉴和路径推断只作线索。检查当前加载映射、别名、状态和同屏关系。先看全局和家族参考，再确定单件允许变化的细节。参考草案与用户确认的版本分开说明。
- 用 `node studio.mjs plan --project "$PROJECT"` 获取家族、媒体类型、同屏关系和可规划项。检查 held、hold 与 blockers，排除用途未核实的旧参考。代表件可以调整，扩展单里的前序对照不代表已获认可。
- 需要重采 Web 实景时在已有受信任的本地构建上运行 `pnpm run capture "$PROJECT"`。更新基线可能使旧单需复核。用 `node tests/dry-run.mjs "$PROJECT"` 在临时工程演练，模拟结果不作真实工单。
- 用户要求建单时运行 `node studio.mjs task --project "$PROJECT" --ids "$IDS" --title "$TITLE" --goal "$GOAL"`。IDS 为同家族 ID 逗号分隔。只有明确需要整组时才将 --ids 换成 --family。一个共用套件只派一次，保留无需改动的同组参考。
- 用 `node studio.mjs export "$BATCH" --project "$PROJECT"` 取得可读任务单，附加 --json 得到每项一行的规划记录。关联结果看 jobId，比较输入看 inputHash。过期单先列变化，再按当前版本另建。不要重写旧快照。
- 用 `node studio.mjs brief "$BATCH" --project "$PROJECT"` 只读导出制作指令。P3–P5 使用说明见 docs/p3-p5.md。会话制作、冻结与人工通过各自需要明确意图，演练记录不可用作真实候选。交付时列出已确认与待核对范围，区分页面示意、真实运行和真机证据。建单不包含生图、上传、训练、替换或发布许可。

## 领取画布任务

用户请求处理已入队任务时，用 `node agent.mjs list` 查看本机队列，只领取本次指定的任务。按界面指令使用当前端口。运行 `node agent.mjs take "$ID"` 后检查原图、参考职责及上一版。根据 prompt、params、size 用当前会话自带的生图工具制作，候选保存到游戏工程外。用 `node agent.mjs submit "$ID" "$CLAIM" "$PNG"` 回传。没有可用工具或无法完成时用 `node agent.mjs release "$ID" "$CLAIM"` 释放，不切换服务。视觉复核使用 review 和 note 命令，意见不代替人工通过。完整命令见 docs/p3-p5.md。

## 图鉴文档

复刻项目的图鉴细节见[图鉴](references/gallery.md)、[条目数据模式](references/gallery-schema.md)、[界面规范](references/gallery-ui.md)、[关卡页](references/gallery-levels.md)。
