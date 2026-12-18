# 目录契约

所有复刻项目共用同一套骨架，打开任何一个项目都能在同一位置找到同类东西。骨架之内，引擎相关的子结构由 agent 按需决定。

`replica init` 建骨架，`replica layout` 检查骨架、命名、例外、工具登记、TSV、通用术语、版本字段和 `.gitignore`，报错会说明怎么改。本文给出建目录时要知道的取值和含义。

## 骨架

带 `*` 的必须存在，其余用到时再建，但只能建在这里列出的位置。

```text
<project>/
├─ README.md *  AGENTS.md *  GLOSSARY.md *  justfile  .gitignore
├─ docs/
│  ├─ README.md *        文档导航，含"例外"一节
│  ├─ adr/               决策：范围、引擎、授权、例外、冻结（NNNN-<topic>.md）
│  ├─ research/          原版调研与机制分析
│  ├─ replica/ *         interaction-paths.tsv 与 .md、toolchain.md、gaps.md
│  ├─ product/           产品方案，<variant>.md
│  └─ platform/          分发目标的约束与交付记录，<target>.md
├─ data/ *               原版资料，只读
│  ├─ README.md  manifest.json
│  ├─ raw/               原包只读副本
│  ├─ extracted/         提取结果，见下文
│  ├─ captures/<device>/ 实机采集，见下文
│  ├─ annotations/       人工标注（可选）
│  └─ local/             本机固定输入，不进 Git，单独备份
├─ game/ *               正式引擎工程
├─ prototypes/<name>/    技术原型（可选）
├─ tools/ *              README.md、tools.tsv、<purpose>/
├─ artifacts/
│  ├─ builds/<variant>/  可运行构建
│  ├─ checks/<batch>/    验证回执、截图、录像
│  ├─ comparison/<batch>/ 对比报告
│  ├─ levels/            关卡成果（关卡类游戏）
│  └─ art/<skin>/        换皮素材
├─ gallery/              项目图鉴（可选）。rebuild 在首次基准验收后建，只读 data/ 与 artifacts/
├─ .cache/               可重建的中间数据
└─ .work/<task>/         一次性或跨会话的临时文件
```

- 缺口只留未解决项，写问题、影响、复验条件，复验通过就删。
- 以点开头的目录不受检查，但项目自己的临时文件只放 `.cache/` 和 `.work/`。
- 不在骨架里的目录，在 `docs/README.md` 的"例外"一节登记一行再建，如 ``- `artifacts/prepared/` — 图鉴切图，由 tools/gallery 生成``。

## 命名

目录名用 kebab-case。占位符按下表取值，表外的值先登记例外。

| 占位符 | 格式 | 取值 | 例子 |
|---|---|---|---|
| `<variant>` | `<product>-<target>`，换皮时加 `-<skin>` | 见下面三行 | `baseline-web`、`iaa-wechat`、`iaa-douyin-spring` |
| `<product>` | 枚举 | `baseline`（内部基线）、`iaa`（广告变现）、`premium`（买断）、`iap`（内购） | `iaa` |
| `<target>` | 枚举。`desktop` 只用于内部研究包 | `web`、`wechat`、`douyin`、`taptap`、`android`、`ios`、`steam`、`desktop`、`web-<portal>` | `web-poki` |
| `<skin>` | 自定 | `default` 表示原皮肤，其余用主题词 | `spring` |
| `<device>` | 真机用型号；模拟器 `emu-<os>-<version>`；开发者工具 `devtools-<target>` | 不用序列号 | `iphone-13`、`emu-android-34`、`devtools-wechat` |
| `<batch>` | `YYYY-MM-DD-<topic>` | `<topic>` 用英文短词 | `2026-12-18-pause-flow` |
| `<purpose>` | 枚举词，可加 `-<sub>` 细分 | `survey`、`extract`、`reverse`、`capture`、`mechanics`、`level`、`build`、`check`、`compare`、`gallery`、`art`、`platform`、`deploy`、`shared` | `level`、`level-solver` |
| `<name>`、`<task>` | 自定 | 英文短词 | `shader-probe` |

`<portal>` 是 Web 分发门户，取 `itch`、`crazygames`、`poki`、`gamedistribution`、`xiaohongshu`。

表格用 TSV（首行是表头），逐条追加的记录用 JSONL，单个对象用 JSON。主题文档不带日期，一次性记录用 `YYYY-MM-DD-<topic>.md`。

## data/extracted/

```text
data/extracted/
├─ manifest.json   文件清单与指纹，可能很大，不进 Git
├─ receipt.json    当前构建的版本（app_version）、工具、输入、数量、缺口，进 Git
├─ objects.jsonl  references.tsv   对象索引，见 survey 的对象索引规范
├─ assets/<category>/  素材、预制体、配置、本地化文本
├─ levels/         关卡数据
├─ symbols/        类、方法、字段等程序符号
├─ native/         原生程序、元数据和核对样本
├─ project/        逆向工具恢复出的整份引擎工程（如 AssetRipper、GDRE 的导出）
└─ extra/<name>/   以上放不下的，在 manifest.json 登记用途
```

`<category>` 取：`images`、`atlases`、`fonts`、`audio`、`animations`、`particles`、`models`、`materials`、`shaders`、`scenes`、`prefabs`、`scripts`、`config`、`localization`。

一级目录和 `<category>` 只能是这些名字，再往下按引擎和工具自由组织。只存当前构建，换版前把旧结果连同清单一起归档到目录外。

## data/captures/

```text
data/captures/<device>/
├─ manifest.json   每个文件一条，字段见 playtest 的媒体采集
├─ screenshots/  videos/  clips/  receipts/
```

- 同一设备跨版本沿用同一目录。
- 四个子目录内若再分批，子目录名用 `<batch>`。

## 保留与清理

- **永不删除**：原包、提取结果、原始录像、实机证据、ADR、人工标注。
- **可清理**：`.cache/`、过期构建、已被取代的生成素材。构建保留当前和一个回滚候选，回滚候选放 `artifacts/builds/<variant>/rollback/`。清 `.cache/` 前先验证空缓存能重建，重建失败就保留并登记缺口。
- 删除前查全引用，不凭目录名、日期或 `.gitignore` 判断。

## 工具与原型

- 先查 `tools/README.md` 复用。一次性分析放 `.work/<task>/`，要复用或重建的放 `tools/<purpose>/` 并在 `tools.tsv` 登记，命令从项目根运行。退役前用相同输入验证替代结果，在 `tools/README.md` 的"已退役"记原路径和替代入口。
- `prototypes/<name>/` 自带 `README.md`、`game/`、`tools/`、`output/`，从 `data/` 只读引用。README 写用途、运行方法、结果、限制、状态和退出条件，并记所用 `data/` 的版本。源码和 README 进 Git，`output/`、`.work/` 和引擎缓存不进。正式脚本不得依赖原型。
- 清理原型前确认没有引用、已停掉它的进程和录制、唯一材料已归档，预览删除清单，并在 `docs/replica/` 留一份收尾记录。

## 端口

图鉴等本地服务沿用 `~/projects/README.md` 的分配：编号项目默认用"编号 + 4000"，如 110 号项目用 4110。有多个服务时在末尾加一位，从 0 递增：41100、41101。先查占用。
