# 目录

东西放哪，看下面这棵树。`replica init` 会补齐缺的部分。放得对不对靠 agent 自觉，没有脚本检查。
旧项目已有稳定布局的照旧用，不为此搬家。

`README.md` 写怎么玩、怎么出包、各平台线上是哪个版本。`GAP.md` 写这一批做什么和做到哪。

```text
<project>/
├─ README.md  AGENTS.md  GLOSSARY.md  GAP.md
├─ game/                  唯一的引擎工程，各平台都从这里出包
├─ original/              原版资料，只增加，不改不删
│  └─ <version>/
│     ├─ raw/             原版安装包和 manifest.json
│     ├─ extracted/       从包里导出的东西
│     └─ captures/<device>/  试玩时的截图和录像
├─ tools/                 用过两次以上的工具
├─ docs/
│  ├─ adr/                决定记录
│  ├─ product/            各平台版本的产品定义
│  ├─ platform/           各平台的适配记录
│  └─ replica/            scope.md、toolchain.md
├─ artifacts/             builds/<variant>/、checks/<batch>/、comparison/<batch>/
│                         只有 comparison 里的 report.md 进 Git
├─ .work/                 一次性脚本和临时文件（默认放这，不进 Git）
└─ .cache/                删了能重新生成的缓存
```

用到时再建：`art/`（美术、素材台账和图鉴，进 Git）、`levels/`（关卡工具和成果，进 Git）、`prototypes/<name>/`（带 README 的小试验）、`docs/research/`。
确实需要别的目录，在 `docs/README.md` 写一句它干什么用。

## 命名

目录名用小写加连字符（kebab-case）。

| 占位符 | 怎么填 | 例子 |
|---|---|---|
| `<variant>` | `<product>-<target>[-<skin>]` | `iaa-wechat`、`premium-steam-spring` |
| `<product>` | `baseline`、`iaa`、`premium`、`iap` | `iaa` |
| `<target>` | `web`、`wechat`、`douyin`、`taptap`、`android`、`ios`、`steam`、`desktop`、`web-<portal>` | `web-poki` |
| `<device>` | 真机写型号，模拟器写 `emu-<os>-<version>`。不用序列号 | `iphone-13` |
| `<batch>` | `YYYY-MM-DD-<topic>` | `2026-12-18-pause-flow` |

表格用 TSV，一条条往后追加的记录用 JSONL，单个对象用 JSON。长期维护的主题文档，文件名不带日期。

## 提取物

```text
original/<version>/extracted/
├─ manifest.json  文件清单和校验值，不进 Git
├─ receipt.json   这次提取的记录：版本、工具、输入、数量、缺口，进 Git
├─ objects.jsonl  原版里有哪些对象
├─ references.tsv 对象之间谁引用了谁
├─ assets/<category>/
├─ levels/        关卡数据
├─ symbols/       类、方法、字段
├─ platform/      平台程序和元数据
└─ restored-project/  从安装包还原的引擎工程
```

`<category>` 取：`images`、`atlases`、`fonts`、`audio`、`animations`、`particles`、`models`、`materials`、`shaders`、`scenes`、`prefabs`、`scripts`、`config`、`localization`。
当前用哪个版本记在 `original/baseline.json`。

## 试玩采集

```text
original/<version>/captures/<device>/
├─ manifest.json
└─ screenshots/  videos/  clips/  receipts/  archive/
```

这几个目录里直接放文件，不再分子目录。文件名是 `<scene>-<topic>[-<variant>].<ext>`。日期和批次只写在清单里，不进文件名。

## 保留与清理

- **永远不删**：原版安装包、提取结果、原始录像、真机证据、`docs/replica/scope.md`、ADR、人工标注。
- **可以清理**：`.work/`、`.cache/`、过期的构建。构建只留当前版和一个用来回退的版本。
- 删之前查清楚谁还引用它。清理原型前先停掉它的进程，只此一份的材料先归档。

## 端口

项目自己写了端口约定就照它的。没写时：

- 目录名带编号的，端口是编号 + 4000。例如 `108-xxx` 用 `4108`。
- 要同时开多个服务，在后面加一位，从 0 起：`41080`、`41081`。
- 目录名没有编号的，用工具的默认端口。
