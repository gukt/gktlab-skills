# 目录契约

`replica init` 补缺，`replica layout` 只读检查。

## 骨架

必建 README.md、AGENTS.md、GLOSSARY.md、GAP.md（唯一缺口与风险清单）、game/、original/、tools/{README.md,registry.tsv}、docs/{README.md,replica/}。replica/ 含 toolchain.md。使用 map/ 独立管理页面与跳转时，省去 interaction-paths.tsv 和 interaction-paths.md。保有路径表的项目仍检查该表。

勘察后增加 map/，记全局页面、跳转和条件，结构见 [schema](../../schema/README.md)，`replica layout` 会一并校验。

其余按需建。

- 根目录可放 justfile、.gitignore。docs/ 下 adr/ 存编号决策，research/ 存调研，product/ 和 platform/ 按产品和平台记录。
- original/<version>/ 下并列存放 raw/、extracted/ 和 captures/。raw/ 存原包及 manifest.json。original/annotations/ 存人工标注。
- levels/ 下 tools/ 按 solve、verify、evaluate、design、research、atlas 分工，workbench/ 放应用，baselines/ 放固定基线，docs/ 放方案。
- art/docs/ 放美术调研和规范。art/gallery/ 含 web/、server/、tests/ 和 README.md。
- artifacts/ 下 builds/<variant>/ 放构建，checks/<batch>/ 放回执，comparison/<batch>/ 放对比，levels/ 放关卡成果，art/<skin>/ 放换皮素材。
- .cache/ 放缓存，.work/<task>/ 放临时材料。

- 不在骨架里的目录，在 `docs/README.md` 的"例外"一节登记一行再建，如 ``- `artifacts/prepared/` — 图鉴切图，由项目工具生成``。

## 命名

目录用 kebab-case，表外值登记例外。

| 占位符 | 格式 | 取值 | 例子 |
|---|---|---|---|
| `<variant>` | `<product>-<target>`，换皮时加 `-<skin>` | 见下面三行 | `baseline-web`、`iaa-wechat`、`iaa-douyin-spring` |
| `<product>` | 枚举 | `baseline`（内部基线）、`iaa`（广告变现）、`premium`（买断）、`iap`（内购） | `iaa` |
| `<target>` | 枚举。`desktop` 只用于内部研究包 | `web`、`wechat`、`douyin`、`taptap`、`android`、`ios`、`steam`、`desktop`、`web-<portal>` | `web-poki` |
| `<skin>` | 自定 | `default` 表示原皮肤，其余用主题词 | `spring` |
| `<device>` | 真机用型号；模拟器 `emu-<os>-<version>`；开发者工具 `devtools-<target>` | 不用序列号 | `iphone-13`、`emu-android-34`、`devtools-wechat` |
| `<batch>` | `YYYY-MM-DD-<topic>` | `<topic>` 用英文短词 | `2026-12-18-pause-flow` |
| `<purpose>` | 枚举词，可加 `-<sub>` 细分 | `original`、`game`、`survey`、`extract`、`reverse`、`capture`、`mechanics`、`level`、`build`、`check`、`compare`、`gallery`、`art`、`platform`、`deploy`、`shared` | `level`、`level-solver` |
| `<name>`、`<task>` | 自定 | 英文短词 | `shader-probe` |

`<portal>` 是 Web 分发门户，取 `itch`、`crazygames`、`poki`、`gamedistribution`、`xiaohongshu`。

表格用 TSV（首行是表头），逐条追加的记录用 JSONL，单个对象用 JSON。主题文档不带日期，一次性记录用 `YYYY-MM-DD-<topic>.md`。

## 原版输入

新项目见[原版模板](../templates/original.md)。统一读取 `original/baseline.json`。仅有 data/ 的项目沿用原布局。

## 提取物

项目明确以编号关卡 JSON 为可追溯输入时，可在 `docs/README.md` 的“例外”下登记具体版本，如 ``- `original/1.2/extracted/levels/Level_*.json` — 主线关卡来源``，并同步设置项目的 Git 忽略规则。只允许该版本下以正整数编号的关卡 JSON，其他提取物仍按默认规则检查。

```text
original/<version>/extracted/
├─ manifest.json  文件清单与指纹，可能很大，不进 Git
├─ receipt.json  当前构建的版本（app_version）、工具、输入、数量、缺口，进 Git
├─ objects.jsonl  references.tsv  对象索引，见 survey 的对象索引规范
├─ assets/<category>/  素材、预制体、配置、本地化文本
├─ levels/  关卡数据
├─ symbols/  类、方法、字段等程序符号
├─ platform/  平台程序、元数据和核对样本
├─ catalog.json  原版对象查询索引（可选）
├─ project/  逆向工具恢复出的整份引擎工程（如 AssetRipper、GDRE 的导出）
└─ extra/<name>/  以上放不下的，在 manifest.json 登记用途
```

`<category>` 取：`images`、`atlases`、`fonts`、`audio`、`animations`、`particles`、`models`、`materials`、`shaders`、`scenes`、`prefabs`、`scripts`、`config`、`localization`。

类别内按引擎组织。

## 试玩采集

```text
original/<version>/captures/<device>/
├─ manifest.json  每个文件一条，字段见 playtest 的媒体采集
├─ screenshots/  videos/  clips/  receipts/  archive/
```

- 跨版本沿用设备名。
- 以上五个目录各自只放一层文件，统一用 `<scene>-<topic>[-<variant>].<ext>`。例如 `clips/level-victory.mp4`、`screenshots/level-victory.jpg`、`receipts/level-victory-frame.json`。
- 采集日期和批次只记入清单和回执的 `date`、`batch` 字段，不写进文件名或子目录。命名与来源关系见[媒体采集](../../playtest/references/media-capture.md#目录)。

## 保留与清理

- **永不删除**：原包、提取结果、原始录像、实机证据、ADR、人工标注。
- **可清理**：`.cache/`、过期构建、已被取代的生成素材。构建保留当前和一个回滚候选，回滚候选放 `artifacts/builds/<variant>/rollback/`。清 `.cache/` 前先验证空缓存能重建，重建失败就保留并登记缺口。
- 删除前查全引用，不凭目录名、日期或 `.gitignore` 判断。

## 关卡与美术

关卡工具依赖游戏规则核。验解独立于求解策略。图集由 `levels/tools/atlas/` 生成，图鉴只读图集清单、图片、工程素材和原版输入。只共享机制词表。场景分类归采集工具。美术工作界面和批处理分别预留 `art/studio/`、`art/pipeline/`。

## 工具与原型

游戏工程工具放 `tools/game/`，按 assets、editor、build、preview、checks、measure、benchmarks 分组。资源按功能细分。原版工具放 `tools/original/{survey,capture,reverse}/`。登记表第一列相对 `tools/`。关卡工具和工作台使用 `../levels/`，图鉴服务与测试使用 `../art/gallery/`。网页不逐文件登记。

- 先查 `tools/README.md` 复用。通用脚本放 `tools/<purpose>/` 并在 `registry.tsv` 登记，命令从项目根运行。退役前用相同输入验证替代结果，在 `tools/README.md` 的"已退役"记原路径和替代入口。
- `prototypes/<name>/` 自带 `README.md`，按需建 `game/`、`tools/`、`output/`，从 `original/` 只读引用。README 写用途、运行方法、结果、限制、状态和退出条件，并记所用 `original/` 的版本。源码和 README 进 Git，`output/`、`.work/` 和引擎缓存不进。原型不登记，正式脚本不得依赖原型。
- 清理原型前确认没有引用、已停掉它的进程和录制、唯一材料已归档，预览删除清单，并在 `docs/replica/` 留一份收尾记录。

## 端口

图鉴等本地服务沿用 `~/projects/README.md` 的分配：编号项目默认用"编号 + 4000"，如 110 号项目用 4110。有多个服务时在末尾加一位，从 0 递增：41100、41101。先查占用。
