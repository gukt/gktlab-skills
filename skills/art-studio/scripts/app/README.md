# GKT Lab Art Studio

在游戏目录运行 `just studio` 打开工作台，`just gallery` 直达图鉴。统一服务读取 ports.json 的 studio 端口，仅监听本机。图鉴可以在没有制作配置的工程中使用。依赖 Python 3.11+、Node 22.13+ 和 pnpm。

```sh
studio=~/.agents/skills/gktlab-art-studio/scripts/gktlab-art-studio
"$studio" open --project .
"$studio" open --gallery --project .
"$studio" status --project .
"$studio" check --project .
"$studio" rebuild --project .
"$studio" stop --project .
```

首次启动在临时目录构建，随后复用游戏目录下的 `.studio/app/`。更新源码后再次打开即可部署。自动化可加 `--no-open`。

- **project.json** 保存工程配置和批次，纳入版本控制。
- **annotations/** 保存收藏、标签与笔记。旧 bitlife-saved 导入会跳过已有标注和未知 ID。
- **production/** 和 **scenes/** 保存制作记录与实景。与标注一起单独备份。
- **app/** 和 **cache/** 可重建。**run/** 保存服务身份、锁和日志。清理前先停服务。

- Studio 的「工程素材」继续管理工程卡片。「图鉴」提供原版对象与试玩。设为参考在当前浏览器按工程固定一条查看链接。原版文件 SHA-256 唯一匹配有效工程卡片且家族无需复核时，可打开制作表单。建单及后续操作仍需明确授权。
- 在本目录运行 `pnpm run test:gallery` 和 `node tests/gallery-projects.mjs`。124 服务启动后用 `node tests/gallery-browser.mjs ~/projects/124-bitlife` 验证。保留旧缓存时可运行 `python3 tests/gallery-compare.py ~/projects/124-bitlife`。

## 打开

使用与关卡图鉴一致的 React、TypeScript、Vite、Tailwind CSS、shadcn/ui 和 lucide-react。本地 API 只监听 127.0.0.1。需要 Node.js 22.13+ 和 pnpm。

```sh
cd ~/projects/gktlab-skills/skills/art-studio/scripts/app
pnpm install --frozen-lockfile
pnpm dev
```

首次安装依赖后，执行 `pnpm dev`。保存前端组件和样式时，浏览器会自动更新。修改后端代码后需重启。用 `pnpm start` 构建并运行正式版。

浏览器访问 [本地工作台](http://127.0.0.1:4188)。服务仅监听本机。如需切换工程，传 `--project /absolute/path` 指向另一个已初始化项目，可以同时指定 `--port 4189`。默认使用与 gktlab-skills 同级的 108-meowdoku。关闭运行终端时服务会停止。

## 已接入的游戏

在各游戏根目录执行 `just studio`。首次启动自动安装工具依赖。通过游戏命令启动的端口来自各自的 ports.json。

| 项目 | 图鉴 | 数据范围 |
|---|---|---|
| 108 | [41081](http://127.0.0.1:41081/?page=library) | Cocos 媒体、归档对照和程序绘制示意 |
| 119 | [41191](http://127.0.0.1:41191/?page=library) | Unity 工程媒体、原包对象、关卡及试玩 |
| 120 | [41201](http://127.0.0.1:41201/gallery) | Unity 工程媒体、原包素材、关卡与试玩记录 |
| 124 | [41242](http://127.0.0.1:41242/?page=library) | Unity 工程媒体，无关卡页 |

[108](http://127.0.0.1:41081/gallery)、[119](http://127.0.0.1:41191/gallery)、[120](http://127.0.0.1:41201/gallery) 与 [124](http://127.0.0.1:41242/gallery) 共用本应用。

有审核清单的项目用 `just prepare-gallery` 生成 `.studio/cache/review/{items,gaps}.json` 和预览文件。项目配置中的 `gallery.reviewed` 可防止缓存缺失时展示未入选原件。旧浏览器标注仅在配置匹配的项目端口导入。120 的回归命令为 `node tests/gallery-reviewed.mjs`。

## 接入另一款 Cocos 游戏

从工作台目录执行以下命令。把路径换成游戏根目录。第一条只在首次接入时执行，会创建游戏自己的 `.studio/project.json`。

```sh
node studio.mjs init --project "../my-game" --adapter cocos
pnpm dev --project "../my-game" --port 4189
```

打开[第二个项目的图鉴](http://127.0.0.1:4189/?page=library)。每个服务绑定一个工程。并行使用时请分配不同端口。收藏、笔记和草稿按工程区分。默认 108 保留原来的浏览器记录，其他工程按路径区分，移动目录后需重新建立浏览器记录。

[适配器接入说明](docs/adapters.md)介绍扫描、预览、实景采集和测试。108 和 119 在启动前用 `just prepare-gallery` 生成项目媒体清单。两者启动后运行 `node tests/gallery-collections.mjs` 验证。

## 从画布开始

默认进入[素材画布](http://127.0.0.1:4188/)。点家族缩略图切组，点单件只处理该件，再点一次回到整组。画布右侧显示当前素材关联的 Web 同屏原图，窄窗口可点素材下方的场景缩略图查看。底部主操作随当前进度变化。

- **预览**　画布与图鉴里的「程序绘制示意」按游戏样式展示静态示例。落印的金叉和落点分两个阶段并排显示。示意图不参与图片替换，也不计入同屏实测。字体样张直接加载项目字体。
- **核对**　查看或编辑规范。确认文本规范会让旧单保留为历史记录，按新版本续建时沿用原范围和目标。
- **制作**　补充要求并加入队列。复制会话指令，粘贴到当前对话执行。浏览器不能自行唤醒对话。可把 PNG 拖到对应素材上直接评审。
- **评审**　按住看原图，用「同组试排」同时看相邻素材。退回时填写意见，返工只建该项。通过后可按需冻结为代表件。
- **快捷操作**　滚轮、纵向滑动或 Page Up / Page Down 在网格内翻页。浏览不会改变选择。上下键切换家族，左右键切换单件或候选，G 切换同组试排，Esc 回到整组。⌘K 或 Ctrl+K 查找素材、家族、批次或页面。

## 完整工具

右上角菜单保留批量管理和导出。原有页面链接继续可用，点左上角可回到画布。

1. 在「工作总览」检查跨家族协调性。未指定参考时显示自动选样。点「玩法道具」进入图鉴，点「同组对照」查看小尺寸、灰度和工具栏比例示意。
2. 点素材卡核对文件、来源和场景。可改中文名、所属家族和场景注记。修改只在工作台中生效。工作台的「盘点差异」跟踪磁盘与旧图鉴登记表的差异，不会替用户改旧表。
3. 进入「视觉规范」维护全局和家族规则。编辑家族时勾选同组参考。保存会升级版本。只有明确认可才勾选确认。点卡片上的勾选框选择同一家族的一部分或全部，点击「生成任务单」填写本批目标。
4. 在「批次任务」查看 B001 示例。可导出 Markdown 和 Agent JSONL。提交待评审仅修改本地标记，不发送给任何人。旧单保存文字、路径和文件指纹，原图版本由项目自身的备份或 Git 保管。旧单标记需复核时，可按当前版本另建。
5. 修改游戏资源后点「重新扫描」。同时打开多个页面时，较旧页面的写入会被拒绝以免覆盖新数据。刷新后重新编辑。规范文本的历史只有被任务引用的版本才保留快照，建议将项目记录随项目版本控制。

## P3–P5 制作与评审

[制作指令](http://127.0.0.1:4188/?page=production&batch=B001) · [美术规范](http://127.0.0.1:4188/?page=production&tab=style) · [执行队列](http://127.0.0.1:4188/?page=production&tab=queue) · [评审墙](http://127.0.0.1:4188/?page=production&tab=review)

用 `node studio.mjs brief B001` 预览逐件指令。工作台的 `.studio/production/` 保存本机版本、评审和图片快照，清理前请备份。[操作与验收](docs/p3-p5.md)

## P2 视觉规范与分批

- 在[分批计划](http://127.0.0.1:4188/?page=plan)选代表件，一次安排多个家族，图片与动画分开建单。可导出全局 JSON，或运行 `node studio.mjs plan`。
- [同屏实景](http://127.0.0.1:4188/?page=scenes)按 Web 画面反查绘制节点。需要已有 Cocos Web 构建和 Playwright Chromium。运行 `pnpm run capture ~/projects/108-meowdoku` 更新工作台本机基线，点击「重新扫描」或刷新页面。
- [验收范围、排期与复验](docs/p2.md)。运行 `node tests/dry-run.mjs ~/projects/108-meowdoku` 在副本中演练全部候选，不向项目写入任务。

## P1 盘点
- [旧图鉴未登记且引用待核对](http://127.0.0.1:4188/?page=library&pending=1)按卡片计数。打开详情可以看引用文件、行号、触发条件和关联素材，搜索支持旧路径。收藏与笔记保存在当前浏览器。手工编辑的名称和场景保存在项目数据中。
- [盘点差异](http://127.0.0.1:4188/?page=audit)保留旧表口径与新路径映射。依据分为直接核对、代码推导、推断、待验证。使用状态与证据等级分开，例如声音策略里有记录，不代表所有触发点都在使用。
- 每批增量加载 24 张。场景多选取并集，家族、类型、来源、等级、状态与搜索取交集。退场、未使用与已删除项不进入新任务。图集材料可在详情核对，尚无骨架实时播放。
- [P1 验证记录](docs/p1.md)

## 命令行

```sh
node studio.mjs scan
node studio.mjs scan --json
node studio.mjs export B001
node studio.mjs export B001 --json
# 下面会新增本地任务单
node studio.mjs task --family 玩法道具 --title "道具对照" --goal "核对三件的明暗和轮廓"
# 选择部分素材时，以 --ids 代替 --family，值为 scan 输出中的 ID，用逗号分隔
```

通用 Cocos 初始接入可用 `node studio.mjs init --project /absolute/path --adapter cocos`。传入游戏仓库根目录。工作台优先从 `game/` 下扫描 `assets/` 和 `native/engine/`，也兼容工程直接放在仓库根目录的旧布局。喵数独适配器 `meowdoku` 另读取历史图鉴、特定目录以及选定的源码映射。初始化拒绝覆盖现有项目。Unity 工程使用 `node studio.mjs init --project /absolute/path --adapter unity`，项目根目录下应有 `game/Assets/`。工作台扫描工程媒体文件并读取 .meta 中的 GUID。每个项目单独运行服务。

运行开发检查用 `pnpm install --frozen-lockfile`、`pnpm test`、`pnpm run test:ui`、`node tests/meowdoku.mjs`。界面测试需要 Playwright Chromium，使用临时工程副本。两个技能均由 gktlab-skills 集中维护。

- [实施计划与进度](docs/plan.md)
- [行业调研与本地试验](docs/industry-practices-2026-12-12.md)
