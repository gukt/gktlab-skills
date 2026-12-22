# 页面清单的字段

项目的 `docs/replica/map/` 记录原版**有哪些页面、从哪进、什么条件下出现**，以及每页做到哪了。`replica map check <项目>` 按本目录的 JSON Schema 检查它。

**字段定义只在本目录。项目里不放副本，也不能改。**

## 文件

五张 UTF-8 的 TSV 表加一个 `conditions.yml`，另外可以放 `README.md` 和 `ext/`。表头固定，定义在 [tables.json](tables.json)。
一张表一个文件，所有系统共用。页面属于哪个系统看 ID 第一段，链接 ID 的系统要和目标页面一致。没数据的表也保留表头。

| 文件 | 列，按顺序 |
|---|---|
| pages.tsv | id、name、kind、confidence、surveyed、root、deps、note |
| page-sources.tsv | page、source |
| links.tsv | id、from、to、trigger、control、when、confidence、evidence、note |
| coverage.tsv | source、status、page、note |
| progress.tsv | page、works、logic、visual、ignore、evidence、gap、claim |

填写格式：

- 列之间用制表符，没有值就留空，行尾的空列也要保留。双引号按 CSV 规则转义。
- root 填 true 或 false，版本号当文本存。
- deps、evidence 多个值用英文分号隔开。值里本身带分号、第一个值以方括号开头，或列表为空时，整格写成 JSON 字符串数组。
- page-sources.tsv 一行一对“页面和资源”，按行的顺序拼回 source 列表，同一对不能重复。coverage.tsv 只记主要归属。
- conditions.yml 保持 `schema: replica.conditions/1` 和 items 数组。表格读出来后，仍按 /1 版的 JSON Schema 和跨表规则检查。

旧项目按系统分多个 YAML 文件的写法仍能读。`replica map migrate <项目>` 预览迁移，加 `--apply` 执行，逐项比对无误后替换文件。两种写法不能混用。迁移后改掉 README 等文档里的链接，并用原资源清单再检查一遍。

## 页面 pages

| 字段 | 必填 | 填什么 |
|---|---|---|
| id | 是 | `<系统>.<名称>`，小写加连字符，如 `shop.main` |
| name | 是 | 中文名 |
| kind | 是 | 场景、页面、弹窗、面板、浮层、常驻、提示、教学、入口、公共组件、系统框 |
| confidence | 是 | 已证实（必须有 source）、推测、待核实 |
| surveyed | 是 | 依据的是原版哪个版本 |
| deps | 否 | 要先做好的页面或公共组件 ID，不能互相依赖成环 |
| root | 否 | `true` 表示启动就有，不需要入口 |
| source | 否 | 安装包里对应的场景、Prefab、配置 |
| note | 否 | 上面放不下的信息写这里 |

## 链接 links

| 字段 | 必填 | 填什么 |
|---|---|---|
| id | 是 | `<目标系统>.<名称>` |
| from | 是 | 起点页面 ID，不知道写 `?` |
| to | 是 | 目标页面 ID |
| trigger | 是 | 点击、自动、事件、定时、返回、系统 |
| confidence | 是 | 同上，已证实必须有 evidence |
| control | 否 | 触发它的按钮或节点 |
| when | 否 | 条件 ID |
| evidence | 否 | 依据，如 `static:路径`、`capture:ID` |
| note | 否 | 补充说明 |

## 条件 conditions

| 字段 | 必填 | 填什么 |
|---|---|---|
| id | 是 | `cond.<名称>` |
| name | 是 | 中文名 |
| kind | 是 | 等级、首次、资源、时间、远程配置、付费、资格、抑制、优先级、会话、其他 |
| when | 是 | 表达式 |
| confidence | 是 | 同上 |
| evidence、note | 否 | 同上 |

表达式只有五种写法，可以嵌套：

```yaml
when:
  all:                       # 全部满足；any 表示任一满足
    - { field: player.level, op: ">=", value: 71 }
    - not: { field: event.collection_season, op: "==", value: false }
    - { field: remote.rate_prompt, op: exists }
    - { unknown: 评分弹窗的触发次数没查明 }
```

- `field` 必须以 `player.`、`resource.`、`level.`、`time.`、`remote.`、`iap.`、`session.`、`event.`、`ad.` 之一开头。
- `op` 可以是 `==`、`!=`、`>=`、`<=`、`>`、`<`、`in`、`exists`。`in` 的 value 是列表，`exists` 不带 value，其他是单个值。
- 没查清的写 `unknown`，不要猜，检查报告会把它列为缺口。
- 这只是记录和查询用，不会执行。真正的规则在游戏代码里。

## 查漏 coverage

提取时，把安装包里每个场景、Prefab、界面配置和打开页面的代码位置都记一行：`source`、`status`（已归属、非界面、待判）。已归属的要写 `page`。
`replica map check --resources <清单文件>` 会列出清单里还没记的项，用来证明没漏。

## 进度 progress

`page` 必填，`works`、`logic`、`visual`、`ignore`、`evidence`、`gap`、`claim` 选填，含义见[页面清单与进度](../main/references/progress.md)。
`logic` 或 `visual` 填“是”时，`works` 必须是“是”，且要有 evidence。没有行的页面视为还没做。

## 检查结果

- `issues`：格式不对或引用了不存在的东西，必须修，退出码 1。
- `gaps`：还没查清的事，不算错。包括：有页面没入口、链接不知道起点、条件没查明、条件没被用到、页面没写 source、资源待判。
- `--strict`：能补上的缺口也当问题报，想知道还差多少没查清时用。

## 改字段定义

- agent 不能改 `schema/`，不能在项目里自己加字段、可选值或文件类型。记不下的信息先写 `note`，再告诉用户。
- 要改只能改本目录：`schema` 版本号升一级（`/1` 到 `/2`），同时提供迁移脚本，并经用户批准。
- 项目自己的补充数据放 `ext/`，用 ID 关联，不塞进核心文件。
