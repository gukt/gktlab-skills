# 原版对象索引 v1

适用于[提取](extraction.md#提取)。一个目录对应一个构建，文件归游戏仓库，消费者可以随时重建查询缓存。新项目用 `original/<version>/extracted/`。已有读者的项目先在 `.work/gallery-v1/<batch>/` 演练，保留旧入口。

字段类型、取值、路径格式和哈希由校验器逐项检查，这里只写它查不到的规则。省略 `--index` 时读项目的正式目录，失败以非零状态退出。

```sh
replica index check <project> --index <staging-dir>
```

## 四个文件

| 文件 | 内容 |
|---|---|
| `manifest.json` | `index_version: 1`、`app_version`，`indexes` 登记三个索引文件的大小和 sha256，`entries` 登记每个输出文件 |
| `objects.jsonl` | 每行一个对象 |
| `references.tsv` | 对象之间的引用，列为 `source_id`、`target_id`、`field`、`occurrences`、`evidence` |
| `receipt.json` | `app_version`、`inputs`（输入到 SHA-256）、`tools`（工具到版本）、`counts` |

```jsonl
{"id":"A-1","name":"Coin","type":"Sprite","category":"images","source_file":"Data/resources.assets","object_id":"9223372036854775807","decode_status":"ok","outputs":[{"role":"preview","path":"original/1/extracted/assets/images/coin.png"}]}
{"id":"N-2","name":"Atlas","type":"NativeFile","category":"native","source_file":"Assets.car","id_kind":"file","object_id":"Assets.car","decode_status":"failed","outputs":[],"errors":["未导出，保留来源"]}
```

```tsv
source_id	target_id	field	occurrences	evidence
A-1	N-2		1	static
```

## 发布

在新目录写完数据和回执，最后生成清单。校验通过后，再核对旧 ID、引用、失败项、可见集合和输入指纹，然后整目录切换，保留可回退的快照。中间文件、残缺清单和未验收的结果不供正式查询。失败就保留旧入口并登记缺口。`inputs` 里的外部输入指纹由提取工具自己复核。

## 对象与引用

- ID 在构建内唯一且稳定，迁移时保留旧 ID。新 ID 取自容器、序列化文件和原始对象号组成的键。不要按展示名、行号或文件哈希合并对象。
- `object_id` 始终按原始文本传字符串，不先转成浮点数，否则大整数会丢精度。
- 无输出的对象写明原因。历史失败项、回执里的失败原因和缺口都保留，不删。
- 引用两端用对象 ID。不同字段、不同恢复来源和重复的边都保留。目标未知时写进回执的缺口，保留原始定位和原因，不编造目标。反向引用由正向表生成。
- 迁移时按对象对照原来的入边和出边，分列行数、唯一对象对和已知出现次数。

## 页面用途

可选的 `original/annotations/usage.tsv`，列为 `build`、`asset_id`、`scene`、`evidence`、`confidence`、`source_path`。静态引用、页面推测和实机观察分开记。人工标注单独保存，跨构建使用前先核对对象身份。
