> 历史设计。108、119、120、124 已接入统一工作台，当前入口和端口见 [README](../README.md)。

# 原版对象索引与通用 Gallery 实施提案

2026-12-17 · 供评审。下文新增路径、命令和接口均为设计稿。配套阅读 [Gallery 现状与旧入口退出条件](gallery-integration.md)。

## 1. 第一轮改什么

建议先统一交给 Gallery 的文件。用 119 做一份完整样本，验证新旧查询结果，再接 124 和 120。各项目继续使用自己的提取工具。第一轮不搬媒体、不重跑提取、不覆盖旧清单、不切换入口。四个项目的试玩记录可独立接入。

| 决策 | 建议 | 理由 |
|---|---|---|
| 统一到哪一层 | 先统一对象、文件和引用的读写约定 | 120 多个恢复脚本会反复改写旧目录，直接改名容易让后续步骤读到过期数据 |
| 如何分目录 | 新导出的可用素材按类型存，原始字节与解析字段单独存。存量路径原样登记 | 124 每个对象可同时产出原始字节、字段和预览。保留三者的关系即可浏览 |
| 关系怎么存 | 正向引用写 TSV，反向引用查询生成，页面用途单列 | 避免维护两份依赖。使用记录有独立证据和生命周期 |
| 何时引入数据库 | Studio 导入对象时建项目本地缓存 | 试玩、工程素材可先沿用现有读取方式，不要求所有页面先建库 |
| 哪些视图必备 | 工程素材、原版对象、试玩记录是通用能力，按数据开放 | 关号可以单独筛选。关卡图鉴需要可浏览的关卡图和索引 |

## 2. 目标文件与所有权

以下为正式发布位置。演练时将同名文件写在 `.work/gallery-v1/<运行编号>/`，里面记录的媒体路径始终以游戏仓库根为基准。

| 路径 | 写入者 | 内容与更新时机 |
|---|---|---|
| `data/manifest.json` | 项目盘点工具 | 保留原有总清单、输入和缺口。只更新与新提取结果有关的入口 |
| `data/extracted/manifest.json` | 提取发布步骤 | 当前构建、格式版本、索引入口、文件路径、字节数和 SHA-256。最后发布 |
| `data/extracted/objects.jsonl` | 对象导出器 | UTF-8，每行一个对象。无预览、解析失败的记录也保留 |
| `data/extracted/references.tsv` | 依赖导出器 | 正向引用，允许同一对对象出现多个字段。无引用时保留表头 |
| `data/extracted/receipt.json` | 提取工具 | 来源、工具版本、步骤统计、错误和缺口。保留旧回执中的专有信息 |
| `data/annotations/usage.tsv` | 人工或用途核对工具 | 可选。记录页面使用和证据，重提取时独立保留。私人笔记不写入共享表 |
| `data/captures/…/manifest.json` | 采集工具 | 继续作为试玩来源，不复制进对象表 |
| `.cache/art-studio/gallery.sqlite` | Art Studio | 可删除、可重建。禁止把唯一一份人工标注放进缓存 |

新产物建议按 `assets/images`、`audio`、`fonts`、`prefabs` 等分类，保留既有类型名称映射。`serialized/` 和 `fields/` 按需启用。关卡、符号、原生资料沿用 `levels/`、`symbols/`、`native/`。119 的历史行为样本先留原处，新产生的执行验证报告建议归入 `artifacts/`。120 启动图即使位于 native 下也能通过登记路径展示。目录名不决定是否可预览。

### 最小示例

以下是虚构的两条对象记录，分别表示一个已有预览的 Sprite 和一个只保留原始字节的纹理。例中路径均须在文件清单登记。

```jsonl
{"id":"A-1","name":"Coin","type":"Sprite","category":"images","source_file":"Data/resources.assets","object_id":"9223372036854775806","decode_status":"ok","outputs":[{"role":"preview","path":"data/extracted/assets/images/coin.png"}]}
{"id":"A-2","name":"Atlas","type":"Texture2D","category":"textures","source_file":"Data/resources.assets","object_id":"42","decode_status":"raw","outputs":[{"role":"raw","path":"data/extracted/serialized/42.bin"}]}
```

```tsv
source_id	target_id	field	occurrences	evidence
A-1	A-2	m_RD.texture	1	static
```

Gallery 打开 A-1 能看到它引用 A-2。打开 A-2 能看到谁引用它。没有使用证据时，两者的页面用途都显示待核对。

### 重要规则

- **构建和身份**。在提取清单新增 `index_version: 1` 和 `indexes`，与项目原有 schema 分开。沿用 app_version，并以输入指纹区分同版本不同包。跨项目查询键为项目标识、构建指纹、条目 ID。旧 ID 原样保留。新对象按容器、序列化文件和原始对象号确定身份，禁止用文件名、展示名或行号去重。跨构建映射需单独核对。
- **编号**。原始对象号按十进制字符串读写，允许负值。119 已经使用字符串。120 须在 Python 读取原始 JSON 后直接转字符串，避免先经浏览器或 Node 数值解析。124 的 path_id 和引用两端采用同一规则。
- **路径**。统一输出仓库相对路径，使用正斜线。原包内部位置单列，不能当本机路径。一个对象可关联多份输出，同一个文件可供多个对象使用。输出角色包括 preview、raw、fields、export。无法导出时允许空数组并记录原因。仅提供清单登记且实际路径仍位于允许目录内的文件。
- **状态**。decode_status 取 ok、partial、raw、failed、unknown。lifecycle 单独记录 active 等生命周期。另保留 asset_status 和原始错误。未知不推定成功。保留旧字段或附原记录定位，未知扩展字段不得静默丢弃。
- **引用**。保留字段路径、出现次数、来源和原始说明。旧数组未给字段或次数时留空。无法解析的目标保留原始定位和原因，单列缺口。双向查询只对已定位的边计算。统计分别列出原始行数、唯一源目标对和出现次数。
- **用途**。建议列为 build、asset_id（对应对象表的 id）、scene、evidence、confidence、source_path。保留原文，禁止把推测转成实测。换构建时旧标注先待匹配。
- **发布一致性**。先在临时目录生成并验证，再由发布步骤替换。清单记录对象表、关系表和回执的哈希，清单不哈希自身，回执不反向哈希最终清单。读取端校验失败时沿用上次完整缓存并提示过期。转换报告与历史提取回执分开。

## 3. Replica 需要改哪些文件

以下路径相对 `gktlab-skills/skills/replica/`。

| 文件 | 具体修改 |
|---|---|
| `survey/references/data-extraction.md` | 补两个索引入口、目录边界、构建规则、已有工程兼容和验收步骤 |
| 新增 `survey/references/object-index.md` | 集中定义字段、TSV 引号与空值、路径、身份、状态映射和样例。其他文档链接到此处 |
| `survey/SKILL.md` | 在逐类交接前加入发布和校验。失败时保留旧数据，报告缺口 |
| `implement/references/gallery-schema.md` | 区分原始对象和展示条目。保留现有 page、video、asset、level 格式，说明如何投影成详情及反向引用 |
| `implement/references/gallery.md`、`main/references/workflow.md` | 改为优先复用 Studio，明确试玩与关卡独立。迁移完成后取消新建项目独立前端的默认流程 |
| `main/references/media-capture.md` | 明确设备级与历史设备加版本级入口兼容。避免把 receipts 快照当成新批次 |
| 新增 `main/scripts/check_object_index.py` | 检查版本、ID、字段、路径、文件指纹、关系端点、统计和缺口。输出文件名、行号、记录 ID |
| `main/scripts/record_validation.py` | 继续校验图鉴展示记录，复用已有通用校验。原始对象允许没有预览，不套用截图必填项 |
| 新增 `tests/replica/test_object_index.py`（仓库根） | 小型固定样例覆盖大整数、重复 ID、空预览、多输出、路径越界、引用缺口、不同构建和中断发布 |

通用校验器不包含三个游戏的硬编码。历史转换逻辑放各项目迁移工具中。新项目只需实现标准输出。同步检查工具登记、文档链接和现有技能导出测试。

## 4. 三个项目分别怎么改

### 119 先验证字段和反向依赖

- 读 `data/extracted/catalog.json`。保留 id、serialized_file、object_id 和源容器。title 映射为 name，path 和 fields 分别识别输出角色。status 映射到解析状态。读取 references，反算后与旧 used_by 逐条比对。
- 首先让 `tools/survey/index.py` 在演练目录导出。正式切换时再改 `extract.py`、`recover.py`、`supplement.py`、`install.py` 的读写、安装和哈希登记。避免批量替换游戏工程里的同名 catalog.json。
- 用 `gallery/scripts/extracted.py` 和 `test_extracted.py` 对照分页、分类、文本、音频和引用查询。关卡工具和关卡截图保持独立。

### 124 验证多输出与恢复字段

- 第一轮复用 `gallery/scripts/build_index.py` 的映射逻辑。保留旧 ID `source:path_id`，将 outputs 相对路径从 assets 目录换算成仓库相对路径。原始字段和后续恢复字段都保留，展示时优先可用的恢复结果。
- 同时读取 `symbols/references.tsv` 和 `symbols/recovered/references.tsv`。保留来源和字段，展示层按目标去重。旧页面的 used_in 是入边计数，不能导入页面用途。
- `tools/extraction/export_assets.py` 继续产生阶段结果。建议在 `survey.py` 汇总完成后发布标准索引，由 `verify_assets.py` 复核。检查 recover_fields 和 mechanics 下的直接读者。原型、演示和试玩通过各自入口加载。
- 允许原始对象表长期作为阶段输入留在 assets 下，正式入口由提取清单唯一指定。仅在全部读者切换后考虑去重。

### 120 最后验证大目录和多步更新

- `tools/survey/extract_assets.py`、`recover_sprites.py` 等都会读写 catalog.json。首轮在 `tools/survey/run.py` 的最终汇总和单独恢复任务结束后走同一个发布步骤。后续将需要可变数组的工作文件移到内部工作目录。
- status=active 只映射 lifecycle。asset_status、reference_confidence 原文独立保存。109 条含 used_in 的记录逐项迁入用途表，保留 demo-editor 等前缀。禁止把整条对象的置信说明自动套到每一条边上。
- 检查 `tools/survey/test_extracted_paths.py`、`tools/reverse/`、`tools/ui/` 和 `gallery/scripts/serve.py`。保留试玩入选规则、原片定位、缺口和既有测量缓存。独立 UI 对照站最后单独验收。
- 只迁移顶层对象索引。启动图下的局部 catalog.json 和 receipt.json 维持原用途。

### 108 独立接入

当前工作区的入口已经是 `gallery/scripts/serve-gallery.py`，Studio 从 `gallery/gallery-data.js` 读取历史表。先保留 Cocos 工程扫描和套件映射，接入试玩清单。历史表独有数据迁出并核对后再退役旧页面。无需为了使用 Gallery 补一套 Unity 对象字段。

## 5. Art Studio 怎么接

| 文件 | 建议变更 |
|---|---|
| 新增 `src/gallery/catalog.mjs` | 读取清单、按版本选择读取器。检查源指纹和索引版本，在临时库构建，成功后替换。按项目隔离 |
| 新增 `src/gallery/query.mjs` | SQLite 表 objects、outputs、refs、usage、meta。按 ID、类别、类型、状态和引用两端建索引。先测中文子串及路径查询，再决定是否增加全文索引 |
| 新增 `src/gallery/captures.mjs` | 识别两种采集布局，按项目已登记规则筛选。播放精简片并返回原片时间、回执和场景。原片仅按权限和已有规则访问 |
| `src/server.mjs` | 增加 capabilities、objects、object detail、captures、media 等只读路由。分页请求不返回全量记录。媒体按 ID 和输出角色解析，支持视频范围请求 |
| `src/adapters/index.mjs`、`src/scan.mjs` | 保留工程扫描与家族规划。通用对象库按清单加载，禁止把几十万条原版对象塞进现有工程素材列表 |
| `web/Library.tsx`、`web/AssetDetail.tsx`、`web/types.ts` | 拆出共用筛选、卡片、详情及链接状态。原版对象展示来源、预览、字段和双向关系。缺少工程映射时不直接进入制作批次 |
| 新增 `web/gallery/`、`tests/gallery*.mjs` | 独立对象与试玩视图、按需关卡视图。测试深链接、移动端、键盘前后切换、缺失文件、旧标注导入和缓存重建 |

建议首版仅增加一组导航，保留现有工程素材页面。示例为同一个项目的不同入口。

```text
?page=library&view=assets
?page=library&view=objects&id=A-1
?page=library&view=captures&level=11
?page=library&view=levels&level=47
```

119 可显示关卡和冻结版本。120 提供试玩关号筛选，无关卡截图时隐藏关卡页。124 隐藏关号控件。108 按实际清单开放试玩。单个数据源损坏时只在相应视图提示原因。

## 6. 验收数字与回退

本次只读统计如下。正式演练前重新记录构建、输入 SHA-256、行数和旧版可见结果。数据变更时对同一批输入比较。

| 项目 | 原始基线 | 要比对的结果 |
|---|---|---|
| 119 | 81,988 对象，81,964 ok、23 partial、1 raw。274,711 个正向引用数组元素 | ID 集合、每个对象的入边与出边、状态分布、预览和文本 |
| 120 | 211,458 对象。134,790 个原始数字编号超出 JS 安全整数范围。3,058 个引用数组元素 | 每个编号逐字相同，109 条非空用途记录逐条核对。按旧站规则另比对可见集合 |
| 124 | 55,700 行。两张引用表分别有 149,440 和 36,843 个数据行，按文件行数扣表头 | 原始记录和恢复记录分开统计。核对去重后的入边数、字段来源和多输出预览 |
| 全部 | 浏览器数据与磁盘文件分开 | 对照旧链接、收藏、笔记、标签、替换清单。重复导入无新增，未匹配可导出 |

### 按可独立回退的改动交付

1. **规范和样例**。只改 Skills 文档、校验器和测试。旧项目默认继续运行。验收有效样例通过、错误样例定位到行。
2. **119 演练**。只生成临时索引和差异报告。比较全部 ID、引用、路径和状态。出现异常先修转换器。撤回时只需弃用临时目录。
3. **124、120 演练**。沿用同一校验器。重点测恢复关系、64 位编号和部分失败。旧项目数据与脚本保持可用。
4. **Studio 只读试用**。用显式选项指定已验证的演练索引，现有 just gallery 保持不变。记录建库时间、峰值内存、缓存大小和同机查询延时。删除缓存后可恢复，模拟中断后仍能读旧库。
5. **逐仓发布**。先备份原清单与回执，保留旧工具的输入。只有校验一致才让新清单指向正式索引。任一仓失败就切回该仓旧入口和原清单，其他仓独立推进。
6. **退出旧前端**。在临时副本中移除旧页面并清空缓存，验证生成、查询、测量和检查命令。完成标注迁移、旧链接兼容以及 justfile、ports.json、工具登记和项目说明更新后再删除旧代码。

首个可评审成果建议限定为一份规范、一套通过正反样例的校验器、一份 119 全量演练差异报告。未验证前保留所有旧格式和入口。
