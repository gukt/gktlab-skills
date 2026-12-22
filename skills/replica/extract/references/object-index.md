# 原版对象索引 v1

对象索引是一份“原版里有哪些对象、谁引用了谁”的清单，在[提取](extraction.md#提取)时生成。一个目录对应一个版本的构建，文件放在游戏仓库里，读它的工具可以随时重建自己的缓存。

新项目放 `original/<version>/extracted/`。已经有工具在读旧索引的项目，先生成到 `.work/gallery-v1/<batch>/` 试一遍，旧的继续用。

字段类型、取值、路径格式和哈希由校验命令逐项检查，下面只写它查不出来的规则。不带 `--index` 时检查项目的正式目录，失败时退出码非 0。

```sh
replica index check <project> --index <staging-dir>
```

## 四个文件

| 文件 | 内容 |
|---|---|
| `manifest.json` | `index_version: 1`、`app_version`；`indexes` 记另外三个文件的大小和 sha256；`entries` 记每个导出文件 |
| `objects.jsonl` | 每行一个对象 |
| `references.tsv` | 对象之间的引用，列为 `source_id`、`target_id`、`field`、`occurrences`、`evidence` |
| `receipt.json` | `app_version`、`inputs`（输入文件及其 SHA-256）、`tools`（工具及版本）、`counts` |

```jsonl
{"id":"A-1","name":"Coin","type":"Sprite","category":"images","source_file":"Data/resources.assets","object_id":"9223372036854775807","decode_status":"ok","outputs":[{"role":"preview","path":"original/1/extracted/assets/images/coin.png"}]}
{"id":"N-2","name":"Atlas","type":"NativeFile","category":"native","source_file":"Assets.car","id_kind":"file","object_id":"Assets.car","decode_status":"failed","outputs":[],"errors":["未导出，保留来源"]}
```

```tsv
source_id	target_id	field	occurrences	evidence
A-1	N-2		1	static
```

## 发布新索引

1. 在新目录里写好数据和回执，**最后**写清单。
2. 跑校验。
3. 通过后核对：旧 ID、引用、失败项、查得到的对象范围、输入文件的哈希。
4. 整个目录换过去，旧目录留着备回退。

半成品、残缺清单、没验收的结果不给正式查询用。失败就继续用旧的，并记下缺口。`inputs` 里那些仓库外的输入文件，哈希由提取工具自己复核。

## 对象与引用

- ID 在一个构建内唯一且固定，迁移时沿用旧 ID。新 ID 由“容器 + 序列化文件 + 原始对象号”组成。不要按显示名、行号或文件哈希把对象合并。
- `object_id` 一律当字符串传，不要先转成数字，否则大整数会丢精度。
- 没有导出结果的对象写明原因。以前的失败项、失败原因和缺口都保留。
- 引用两端用对象 ID。字段不同、恢复来源不同、重复出现的引用都保留。目标不知道是谁时，在回执里记缺口，写下原始位置和原因，不要编一个目标。反向引用从这张表推出来，不单独存。
- 迁移时逐个对象核对原来的引入和引出关系，分别列出行数、不重复的对象对、已知出现次数。

## 页面用途

可选文件 `original/annotations/usage.tsv`，列为 `build`、`asset_id`、`scene`、`evidence`、`confidence`、`source_path`。记某个资源用在哪。
静态引用查到的、根据页面推测的、真机看到的分开记。人工标注单独保存，拿到别的构建上用之前先确认是同一个对象。
