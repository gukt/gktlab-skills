# 目录

树说明东西放哪。`replica init` 补缺，没有检查脚本，放置由 agent 遵守。

```text
<project>/
├─ README.md  AGENTS.md  GLOSSARY.md  GAP.md
├─ game/                  复刻工程
├─ original/              原版资料，只读、只增
│  └─ <version>/
│     ├─ raw/             原包和 manifest.json
│     ├─ extracted/       提取物
│     └─ captures/<device>/  试玩截图和录像
├─ tools/                 用过两次以上的工具
├─ docs/
│  ├─ adr/                决定
│  └─ replica/            map/、STATUS.md、toolchain.md
├─ artifacts/             builds/<variant>/、checks/<batch>/、comparison/<batch>/
├─ .work/                 一次性脚本和临时材料（默认放这里，不进 Git）
└─ .cache/                可重建的缓存
```

按需再建：`art/`（美术与图鉴）、`levels/`（关卡工具和成果）、`prototypes/<name>/`（带 README 的试验）、`docs/research/`、`docs/product/`、`docs/platform/`。
确实需要别的目录，在 `docs/README.md` 说一句用途。

## 命名

目录用 kebab-case。

| 占位符 | 取值 | 例子 |
|---|---|---|
| `<variant>` | `<product>-<target>[-<skin>]` | `iaa-wechat`、`premium-steam-spring` |
| `<product>` | `baseline`、`iaa`、`premium`、`iap` | `iaa` |
| `<target>` | `web`、`wechat`、`douyin`、`taptap`、`android`、`ios`、`steam`、`desktop`、`web-<portal>` | `web-poki` |
| `<device>` | 真机型号；模拟器 `emu-<os>-<version>`。不用序列号 | `iphone-13` |
| `<batch>` | `YYYY-MM-DD-<topic>` | `2026-12-18-pause-flow` |

表格用 TSV，逐条追加的记录用 JSONL，单个对象用 JSON。一次性记录之外的主题文档不带日期。

## 提取物

```text
original/<version>/extracted/
├─ manifest.json  文件清单与指纹，不进 Git
├─ receipt.json   app_version、工具、输入、数量、缺口，进 Git
├─ objects.jsonl  references.tsv  对象索引
├─ assets/<category>/
├─ levels/        关卡数据
├─ symbols/       类、方法、字段
├─ platform/      平台程序和元数据
└─ project/       逆向工具恢复的整份引擎工程
```

`<category>`：`images`、`atlases`、`fonts`、`audio`、`animations`、`particles`、`models`、`materials`、`shaders`、`scenes`、`prefabs`、`scripts`、`config`、`localization`。
版本号记在 `original/baseline.json`。

## 试玩采集

```text
original/<version>/captures/<device>/
├─ manifest.json
└─ screenshots/  videos/  clips/  receipts/  archive/
```

各目录平铺一层，文件名 `<scene>-<topic>[-<variant>].<ext>`。日期和批次只写进元数据。

## 保留与清理

- **永不删除**：原包、提取结果、原始录像、实机证据、ADR、人工标注。
- **可清理**：`.work/`、`.cache/`、过期构建。构建保留当前和一个回滚候选。
- 删除前查全引用。清理原型前停掉它的进程，归档唯一材料。

## 端口

本地服务沿用 `~/projects/README.md` 的分配：编号项目默认用“编号 + 4000”，多个服务末尾加一位。先查占用。
