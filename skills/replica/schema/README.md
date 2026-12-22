# 界面地图 schema

项目的 `docs/replica/map/` 记录原版"有哪些页面、从哪进入、什么条件下出现"，由 `replica map check <项目>` 对照本目录的 JSON Schema 校验。**本目录是唯一的结构定义，项目不得放副本，也不得改。**

## 文件

表头固定在 [tables.json](tables.json)。项目按下列五张 UTF-8 TSV 表和一个 conditions.yml 保存，另可放 README.md 和 ext/。每张表一个文件，跨系统共用。系统从 ID 首段推导，链接 ID 与目标页同系统。无数据的表也保留表头。

| 文件 | 列名，按顺序 |
|---|---|
| pages.tsv | id、name、kind、confidence、surveyed、root、deps、note |
| page-sources.tsv | page、source |
| links.tsv | id、from、to、trigger、control、when、confidence、evidence、note |
| coverage.tsv | source、status、page、note |
| progress.tsv | page、capture、impl、direct、polish、evidence、reason、gap、claim |

- 用制表符分列，空格子表示没有该字段，保留末尾空列。双引号按 CSV 规则转义。root 使用 true 或 false，版本按文本保存。
- deps、evidence 用英文分号分隔。元素中含分号、首项以方括号开头或列表为空时，整格用 JSON 字符串数组表示。
- page-sources.tsv 每行一对页面与资源，按行序还原 source 列表，同一对不得重复。coverage.tsv 只记录主归属。
- conditions.yml 保持 `schema: replica.conditions/1` 和 items 数组。表格解码后沿用逻辑模型 /1 的 JSON Schema 和跨表检查。
- 分系统 YAML 项目可继续读取。`replica map migrate <项目>` 预演，追加 `--apply` 执行。逐项比对后替换文件。两种布局不得混用。迁移后同步 README 等文档的链接并用原资源清单复核。

## 页面 pages

| 键 | 必填 | 取值 |
|---|---|---|
| id | 是 | `<系统>.<名称>`，小写 kebab-case，如 `shop.main` |
| name | 是 | 中文名 |
| kind | 是 | 场景、页面、弹窗、面板、浮层、常驻、提示、教学、入口、公共组件、系统框 |
| confidence | 是 | 已证实（须有 source）、推测、待核实 |
| surveyed | 是 | 盘点所依据的原版版本 |
| deps | 否 | 必须先存在的页面或公共组件 ID 列表，不得成环 |
| root | 否 | `true` 表示启动即存在，不要求入口 |
| source | 否 | 原包里的 Scene、Prefab、配置引用列表 |
| note | 否 | 自由文字，放不进上面各键的信息写这里 |

## 链接 links

| 键 | 必填 | 取值 |
|---|---|---|
| id | 是 | `<目标系统>.<名称>` |
| from | 是 | 起点页面 ID，不知道写 `?` |
| to | 是 | 目标页面 ID |
| trigger | 是 | 点击、自动、事件、定时、返回、系统 |
| confidence | 是 | 同上，已证实须有 evidence |
| control | 否 | 触发的按钮或节点 |
| when | 否 | 条件 ID |
| evidence | 否 | 依据列表，如 `static:路径`、`capture:ID` |
| note | 否 | 自由文字 |

## 条件 conditions

| 键 | 必填 | 取值 |
|---|---|---|
| id | 是 | `cond.<名称>` |
| name | 是 | 中文名 |
| kind | 是 | 等级、首次、资源、时间、远程配置、付费、资格、抑制、优先级、会话、其他 |
| when | 是 | 表达式 |
| confidence | 是 | 同上 |
| evidence、note | 否 | 同上 |

表达式只有五种形态，可以嵌套：

```yaml
when:
  all:                       # 全部满足；any 为任一满足
    - { field: player.level, op: ">=", value: 71 }
    - not: { field: event.collection_season, op: "==", value: false }
    - { field: remote.rate_prompt, op: exists }
    - { unknown: 评分弹窗的触发次数没查明 }
```

- `field` 以 `player.`、`resource.`、`level.`、`time.`、`remote.`、`iap.`、`session.`、`event.`、`ad.` 之一开头。
- `op` 为 `==`、`!=`、`>=`、`<=`、`>`、`<`、`in`、`exists`。`in` 的 value 是列表，`exists` 不带 value，其余是单个值。
- 没查明的写 `unknown`，不要猜。它会出现在检查报告的缺口里。
- 这只是记录和查询用的数据，不执行。真正的规则在游戏代码里。

## 对账 coverage

提取把原包里每个 Scene、Prefab、界面配置和页面调用点登记一行：`source`、`status`（已归属、非界面、待判）。已归属须写 `page`。`replica map check --resources <清单文件>` 会列出清单里没登记的项，用来证明盘点没漏资源。

## 进度 progress

键：`page`，可选 `works`、`logic`、`visual`、`ignore`、`evidence`、`gap`、`claim`。含义见[页面清单与进度](../main/references/progress.md)。
`logic`、`visual` 为“是”时要求 `works` 为“是”且有 evidence。没有行的页面视为未做。

## 校验结果

- `issues`：违反 schema 或引用不成立，必须修，退出码为 1。
- `gaps`：还不知道的事，不算错误。孤儿页面（有页面没入口）、起点未知的链接、未查明的条件、未用的条件、没有 source 的页面、待判资源。
- `--strict`：把可以关闭的缺口也当作问题，用于冻结前。

## 修改规则

- agent 不得修改 `schema/`、不得在项目里新增键、枚举值或文件类型。表达不了的信息，先写进 `note`，再向用户报告。
- 改结构只能改本目录：升级 `schema` 版本号（`/1` 到 `/2`），同时提供迁移脚本，由用户批准。
- 项目的补充数据放 `ext/`，用 ID 关联，不进核心文件。
