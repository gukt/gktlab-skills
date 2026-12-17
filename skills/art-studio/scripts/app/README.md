# GKT Lab Art Studio

在游戏目录运行 `just studio` 打开工作台，运行 `just gallery` 直接进入图鉴。两者是同一个服务，用 ports.json 里的 studio 端口，只监听本机。没有制作配置的工程也能用图鉴。

依赖：Python 3.11+、Node 22.13+、pnpm。

```sh
studio=art-studio-cli
"$studio" open --project .
"$studio" open --gallery --project .
"$studio" status --project .
"$studio" check --project .
"$studio" rebuild --project .
"$studio" stop --project .
```

首次启动会先在临时目录构建，之后复用游戏目录下的 `.studio/app/`。更新源码后再打开一次，就会重新部署。脚本里调用时可加 `--no-open`，不自动打开浏览器。

`.studio/` 下各目录的用途：

- **project.json**：工程配置和批次，要纳入版本控制。
- **annotations/**：收藏、标签和笔记。从旧图鉴的浏览器数据导入时，已有标注和未知 ID 会被跳过。
- **production/** 和 **scenes/**：制作记录和实景。和 annotations 一样，需要单独备份。
- **app/** 和 **cache/**：可以重建。
- **run/**：服务的身份信息、锁和日志。清理前先停服务。

使用上要知道：

- Studio 的“工程素材”继续管理工程卡片。“图鉴”提供原版对象和试玩记录。
- “设为参考”会在当前浏览器里，按工程固定一条查看链接。
- 原版文件的 SHA-256 只匹配到一张有效的工程卡片，并且该家族不需要复核时，可以直接打开制作表单。建单和之后的操作，仍然要用户明确授权。
- 在本目录运行 `pnpm run test:gallery` 和 `node tests/gallery-projects.mjs`。
- 项目的服务启动后，用 `node tests/gallery-browser.mjs "$PROJECT"` 验证。保留了旧缓存时，可以运行 `python3 tests/gallery-compare.py "$PROJECT"`。

## 开发时怎么打开

技术栈和关卡图鉴一致：React、TypeScript、Vite、Tailwind CSS、shadcn/ui、lucide-react。本地 API 只监听 127.0.0.1。

```sh
cd ~/projects/gktlab-skills/skills/art-studio/scripts/app
pnpm install --frozen-lockfile
pnpm dev
```

- 改前端组件和样式，浏览器会自动刷新。改了后端代码要重启。
- 要构建并运行正式版，用 `pnpm start`。
- 浏览器访问 [本地工作台](http://127.0.0.1:4188)。
- 要换工程，用 `--project /absolute/path` 指向另一个已经初始化的项目，可以同时用 `--port 4189` 指定端口。
- 不指定项目时，会用代码里内置的默认示例工程。所以每次都要显式传 `--project`。
- 关掉运行服务的终端，服务就停了。

## 接入游戏

在游戏根目录运行 `just studio`，首次启动会自动安装依赖。端口取自该游戏的 ports.json，图鉴地址是 `http://127.0.0.1:<端口>/gallery`。所有游戏共用同一个应用。

有人工审核清单的项目，用 `just prepare-gallery` 生成 `.studio/cache/review/{items,gaps}.json` 和预览文件。项目配置里的 `gallery.reviewed` 能保证：缓存缺失时，不会把没入选的原件展示出来。旧的浏览器标注，只会在配置匹配的项目端口上导入。回归命令是 `node tests/gallery-reviewed.mjs`。

## 接入另一款 Cocos 游戏

在工作台目录运行下面的命令，把路径换成游戏根目录。第一条只在首次接入时运行，它会在游戏里创建 `.studio/project.json`。

```sh
node studio.mjs init --project "../my-game" --adapter cocos
pnpm dev --project "../my-game" --port 4189
```

然后打开[第二个项目的图鉴](http://127.0.0.1:4189/?page=library)。

- 一个服务只对应一个工程。同时开几个，要分配不同端口。
- 收藏、笔记、草稿按工程分开保存。
- 浏览器里的记录按工程路径区分，目录移动后要重新建立。

[适配器接入说明](docs/adapters.md)讲了扫描、预览、实景采集和测试。需要媒体清单的项目，启动前先用 `just prepare-gallery` 生成，启动后运行 `node tests/gallery-collections.mjs` 验证。

## 从画布开始

默认进入[素材画布](http://127.0.0.1:4188/)。

- 点家族缩略图切换家族，点单件就只处理这一件，再点一次回到整个家族。
- 画布右侧显示当前素材对应的 Web 同屏原图。窄窗口里，点素材下方的场景缩略图来看。
- 底部的主按钮，随当前进度变化。

四个环节：

- **预览**：画布和图鉴里的“程序绘制示意”，按游戏样式画一个静态例子，有多个阶段的会并排显示。示意图不参与图片替换，也不算同屏实测。字体样张直接加载项目字体。
- **核对**：查看或编辑规范。确认文字规范后，旧单会保留为历史记录。按新版本续建时，沿用原来的范围和目标。
- **制作**：补充要求，加入队列，复制会话指令，粘贴到当前对话里执行。浏览器没法自己唤醒对话。也可以把 PNG 直接拖到对应素材上评审。
- **评审**：按住看原图，用“同组试排”同时看相邻素材。退回时写明意见，返工只建这一项。通过后，可以按需冻结为代表件。

快捷操作：

- 滚轮、纵向滑动或 Page Up / Page Down：在网格里翻页，不改变选择。
- 上下键：切换家族。左右键：切换单件或候选。
- G：切换同组试排。Esc：回到整个家族。
- ⌘K 或 Ctrl+K：查找素材、家族、批次或页面。

## 完整工具

右上角菜单里有批量管理和导出。原有的页面链接还能用，点左上角可回到画布。

1. 在“工作总览”检查各家族之间是否协调。没指定参考时，会自动选样。点家族名进入图鉴，点“同组对照”看小尺寸、灰度和工具栏比例的示意。
2. 点素材卡，核对文件、来源和场景。可以改中文名、所属家族和场景注记，这些修改只在工作台里生效。工作台的“盘点差异”会跟踪磁盘上的文件和旧图鉴登记表有哪些出入，不会替用户改旧表。
3. 进“视觉规范”，维护全局和家族的规则。
   - 编辑家族时，勾选同组参考。
   - 保存会升级版本。明确认可了才勾“确认”。
   - 点卡片上的勾选框，选同一家族的一部分或全部，再点“生成任务单”，填本批目标。
4. 在“批次任务”看各批次，可以导出 Markdown 和 Agent JSONL。
   - “提交待评审”只改本地标记，不会发给任何人。
   - 旧单保存的是文字、路径和文件指纹。原图的版本，由项目自己的备份或 Git 保管。
   - 旧单被标记为需要复核时，可以按当前版本另建一张。
5. 改了游戏资源，点“重新扫描”。
   - 同时开着多个页面时，旧页面的写入会被拒绝，免得覆盖新数据。刷新后再编辑。
   - 规范文本的历史，只有被任务引用过的版本才留快照。建议把项目记录纳入项目的版本控制。

## 制作与评审

[制作指令](http://127.0.0.1:4188/?page=production&batch=<批次编号>) · [美术规范](http://127.0.0.1:4188/?page=production&tab=style) · [执行队列](http://127.0.0.1:4188/?page=production&tab=queue) · [评审墙](http://127.0.0.1:4188/?page=production&tab=review)

运行 `node studio.mjs brief <批次编号>`，预览逐件指令。工作台的 `.studio/production/` 保存本机的版本、评审和图片快照，清理前先备份。详见[操作与验收](docs/production-guide.md)。

## 视觉规范与分批

- 在[分批计划](http://127.0.0.1:4188/?page=plan)里选代表件，可以一次安排多个家族。图片和动画分开建单。可以导出全局 JSON，也可以运行 `node studio.mjs plan`。
- [同屏实景](http://127.0.0.1:4188/?page=scenes)按 Web 画面反查是哪些绘制节点。前提是已有 Cocos Web 构建，并装了 Playwright Chromium。运行 `pnpm run capture "$PROJECT"` 更新工作台的本机基线，再点“重新扫描”或刷新页面。
- 想先试跑一遍：`node tests/dry-run.mjs "$PROJECT"`。它在副本里把所有候选演练一遍，不往项目里写任何任务。

## 素材盘点

- [旧图鉴没登记、引用待核对的素材](http://127.0.0.1:4188/?page=library&pending=1)，按卡片计数。打开详情，能看到引用它的文件、行号、触发条件和关联素材。搜索也支持旧路径。收藏和笔记存在当前浏览器里。手工改过的名称和场景，存在项目数据里。
- [盘点差异](http://127.0.0.1:4188/?page=audit)同时保留旧表的口径和新路径的对应关系。依据分四档：直接核对、代码推导、推断、待验证。“使用状态”和“证据等级”是分开的：比如声音策略里有记录，不代表所有触发点都在用。
- 每批增量加载 24 张。场景多选时取并集，家族、类型、来源、等级、状态和搜索之间取交集。已退场、未使用和已删除的素材，不进入新任务。图集材料可以在详情里核对，但还不能用骨架实时播放。

## 命令行

```sh
node studio.mjs scan
node studio.mjs scan --json
node studio.mjs export <批次编号>
node studio.mjs export <批次编号> --json
# 下面这条会新增一张本地任务单
node studio.mjs task --family <家族名> --title "<标题>" --goal "<本批目标>"
# 只选一部分素材时，用 --ids 代替 --family。值是 scan 输出里的 ID，用逗号隔开
```

初始化：

- **通用 Cocos**：`node studio.mjs init --project /absolute/path --adapter cocos`，传游戏仓库根目录。工作台优先从 `game/` 下扫描 `assets/` 和 `native/engine/`，也兼容工程直接放在仓库根目录的老布局。
- **项目专属适配器**：可以在通用适配器之外，额外读历史图鉴、特定目录和源码映射。写法见 [适配器接入说明](docs/adapters.md)。
- **Unity**：`node studio.mjs init --project /absolute/path --adapter unity`。项目根目录下要有 `game/Assets/`。工作台会扫描工程媒体文件，并读 .meta 里的 GUID。
- 初始化不会覆盖已有的项目。每个项目单独运行一个服务。

开发检查：`pnpm install --frozen-lockfile`、`pnpm test`、`pnpm run test:ui`。界面测试需要 Playwright Chromium，用的是临时工程副本。本技能由 gktlab-skills 仓库统一维护。
