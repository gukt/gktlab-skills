# 原版对象索引 v1

适用于[提取交接](data-extraction.md#全量提取)。一个目录对应一个构建。文件归游戏仓库，消费者可以随时重建查询缓存。保留已有读者，先在项目的 `.work/gallery-v1/<批次>/` 演练。新项目使用 `data/extracted/`。索引交接只需运行 Python 3.11 及以上版本。

## 入口与发布

- `manifest.json` 保留现有项目字段。新增整数 `index_version: 1`、非空字符串 `app_version` 和 `indexes`。indexes 的三个键为同目录下的 `objects.jsonl`、`references.tsv`、`receipt.json`，每个值包含整数 size（字节）和小写 sha256。entries 为文件记录数组，每项有 path、size、sha256。保留来源证据与原有元数据。正式发布时不把清单本身或重复的索引文件加入 entries。
- entries.path 和对象输出路径均相对于游戏仓库根，以 `data/extracted/` 开头。使用正斜线，禁止空路径段、点段、反斜线、重复登记路径和符号链接。演练时 indexes 指向演练目录，entries 仍指向原仓库文件，包含已登记的旧提取回执。原包内部路径只是来源信息。
- `receipt.json` 含 app_version、inputs（输入标识到 SHA-256）、tools（工具到版本或指纹）、counts。counts 包含 objects、references（数据行数）、states（按 decode_status 统计，仅列出现过的状态）。保留历史回执、失败原因和缺口。新回执不反向引用最终清单。按原始输入、构建和项目隔离不同版本。
- 在新目录写完数据、回执，最后生成清单。执行校验并核对旧 ID、引用、失败项、可见集合和输入指纹。失败时保留旧入口。发布采用完整目录切换或停写后切换并保留可回退快照。中间文件、残缺清单和未验收结果不得供正式查询使用。

在 main 技能目录运行[校验器](../../main/scripts/check_object_index.py)。省略 --index 时读取项目正式目录。成功输出统计，失败以非零状态退出。校验器逐文件复算 entries 和 indexes，inputs 中的外部输入指纹由项目提取或转换工具复核。

```sh
python3 -B scripts/check_object_index.py /项目根目录 --index /演练目录
```

## 对象记录

UTF-8 JSONL，每行一个对象。示例为一条有预览的对象和一条未解析的文件。

```jsonl
{"id":"A-1","name":"Coin","type":"Sprite","category":"images","source_file":"Data/resources.assets","serialized_file":"resources.assets","object_id":"9223372036854775807","decode_status":"ok","outputs":[{"role":"preview","path":"data/extracted/assets/images/coin.png"}]}
{"id":"N-2","name":"Atlas","type":"NativeFile","category":"native","source_file":"Assets.car","id_kind":"file","object_id":"Assets.car","decode_status":"failed","outputs":[],"errors":["未导出，保留来源"]}
```

- id 为构建内唯一的稳定字符串，禁止制表符和换行。迁移保留旧 ID。新 ID 取自容器、序列化文件和原始对象号组成的稳定键，保留原始定位字段。不要按展示名、行号或文件哈希合并对象。
- name 为字符串，可空。type、category、source_file 为非空字符串。存在序列化文件时写 serialized_file。object_id 始终为字符串。id_kind 默认 integer，按原始十进制整数文本传递，允许负号。原生文件使用 file，其他引擎的非数字标识使用 opaque。禁止先转浮点数。
- decode_status 取 ok、partial、raw、failed、unknown。可选 lifecycle 取 active、superseded、void、deleted。asset_status、置信说明、项目扩展字段独立保留。原始记录的特殊信息可写入 extensions 下的项目键。
- outputs 为数组，每项有 role 和 path。role 取 preview、export、fields、raw，同一文件可有多种职责，贴图面可附 face 序号。文件须登记在 entries。无输出时 errors 必须包含原因。保留历史失败项，errors 为非空说明字符串组成的数组。

## 对象引用与用途

`references.tsv` 用 UTF-8，首行为固定表头。字段内含制表符或换行时用双引号包裹，双引号写两次。示例为 A-1 引用 N-2。

```tsv
source_id	target_id	field	occurrences	evidence
A-1	N-2		1	static
```

两端使用对象表 id。field 为原字段路径，occurrences 为正整数，未知均可留空。evidence 为非空来源说明。保留不同字段、恢复来源和重复边。未知目标写入回执缺口，保留原始定位与原因，禁止编造目标。反向引用由正向表生成。迁移时按对象对照原入边和出边，分列行数、唯一对象对和已知出现次数。

页面用途另存可选的 `data/annotations/usage.tsv`，列为 build、asset_id、scene、evidence、confidence、source_path。asset_id 指向本构建的 id。保留原始证据和置信说明。静态引用、页面推测和实机观察分开。人工标注独立保存，跨构建先核对身份。
