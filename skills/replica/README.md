# 游戏复刻

这组技能帮你把一款现成的游戏（**原版**）重做一遍。先做一个尽量一模一样、只在内部用的版本（**基线**），再从它改出能发布的版本（**变体**），比如带广告的微信小游戏 `iaa-wechat`、买断制的 `premium-steam`。

从 [gktlab-replica](./main/SKILL.md) 开始就行，它会告诉你下一步是什么。比如对 agent 说：

- 新项目：“用 gktlab-replica 立项，复刻 XXX。”
- 老项目：“用 gktlab-replica 看看现在到哪一步，接着做。”

本页给人看。agent 干活时以各个 `SKILL.md` 为准。

## 全流程

```mermaid
flowchart LR
  A[① 立项] --> B[② 提取 extract]
  B --> C{③ 定范围}
  C --> D[④ 重建 rebuild]
  D --> E[⑤ 冻结]
  E --> F[⑥ 派生版本 variant]
  P[试玩采集 capture<br/>随时可开] -.原版截图和录像.-> D
  D -.还缺哪些画面.-> P
```

| 阶段 | 做什么 | 做完你手里有什么 | 技能 |
|---|---|---|---|
| ① 立项 | 建目录，定引擎 | 项目骨架 | [gktlab-replica](./main/SKILL.md) |
| ② 提取 | 从安装包里拿素材和数据 | 素材、关卡、全部页面的清单 | [gktlab-replica-extract](./extract/SKILL.md) |
| ③ 定范围 | 你决定哪些不做 | 忽略清单 | [gktlab-replica](./main/SKILL.md) |
| ④ 重建 | 在引擎里把游戏做出来 | 可玩的基线 | [gktlab-replica-rebuild](./rebuild/SKILL.md) |
| ⑤ 冻结 | 给做好的基线打标记 | 一个 Git 标签 | [gktlab-replica](./main/SKILL.md) |
| ⑥ 派生版本 | 改商业模式、换皮、上平台 | 可提审的安装包 | [gktlab-replica-variant](./variant/SKILL.md) |
| 随时 | 玩原版，截图录像 | 对照用的画面 | [gktlab-replica-capture](./capture/SKILL.md) |

## 需要你亲自做的事

- **定范围**：回答几张选择题，决定哪些系统不做。
- **试玩**：想玩就随时开一个试玩会话；agent 缺画面时也会问你。
- **授权**：取安装包、用原版素材、上传和发布，都要你点头。
- **提交审核**：agent 准备好材料后停下，由你提交。

## 各阶段里面怎么走

### ① 立项

```mermaid
flowchart LR
  A[看项目现状] --> B[replica init 补目录] --> C[术语表] --> D[定引擎和范围]
```

### ② 提取

```mermaid
flowchart LR
  A[取安装包、记版本] --> B[认出引擎] --> C[清点里面有什么]
  C --> D[列出全部页面]
  C --> E[导出素材、关卡、配置、代码结构]
```

### ③ 定范围

```mermaid
flowchart LR
  A[每个系统一道选择题] --> B{你怎么选}
  B -->|忽略| C[记进忽略清单]
  B -->|没选| D[照做]
```

见[范围问卷](./main/references/scope.md)。

### ④ 重建

```mermaid
flowchart LR
  A[样板<br/>一条路线做到位] --> B[铺开<br/>所有页面能用且逻辑对] --> C[精修<br/>常见页面先做像]
  A & B & C -.缺原版画面.-> G[记下要补拍什么]
```

### ⑤ 冻结

```mermaid
flowchart LR
  A[人工走一遍关键流程] --> B[replica freeze 预览] --> C{没问题} -->|--apply 预览值| D[提交并打标签]
```

### ⑥ 派生版本

```mermaid
flowchart LR
  A[起版本名] --> B[产品方案]
  A --> C[换皮]
  A --> D[适配平台]
  B & C & D --> E[构建] --> F[真机验证] --> G[/停下，等你提交/]
```

支持微信与抖音小游戏、TapTap、Android 与 iOS、Steam、Web 门户，说明在 [variant/references/targets/](./variant/references/targets/)。

### 试玩采集

```mermaid
flowchart LR
  U[你发起] --> F[自由试玩<br/>玩 20–50 关]
  A[agent 列出缺什么] --> T[只补拍这些]
  F & T --> M[截图和录像] --> L[对应到页面清单]
```

## 进度怎么看

每个页面看三件事：

- **通**：进得去、出得来，功能能用。
- **对**：规则和原版核对过。
- **像**：画面和动效跟原版对照过。

不属于某个页面、但必须做对的规则（机关、道具、扣费、同步之类），另记在[机制清单](./main/references/mechanics-list.md)。

运行 `replica map status <项目> --write`，会生成 `docs/replica/STATUS.md`，按系统列出做完多少、一共多少。细节见[页面清单与进度](./main/references/progress.md)。

## 参考

[目录结构](./main/references/layout.md) · [术语表模板](./main/templates/glossary.md) · [页面清单的字段](./schema/README.md) · [证据与授权](./main/references/evidence.md)

## 维护这组技能

### 命令

参数看 `replica <命令> --help`。退出码 0 表示通过，1 表示有问题，2 表示输入有错。

| 命令 | 用途 |
|---|---|
| `replica init` | 补齐缺的目录和文件 |
| `replica map check`、`replica map status` | 检查页面清单，生成进度页 `STATUS.md` |
| `replica freeze` | 冻结基线 |
| `replica variants` | 记变体状态，只有派生版本阶段能写 |
| `replica map migrate` | 把旧格式的页面清单换成新格式 |
| `replica capture check`、`replica capture trim` | 检查采集清单，辅助剪辑 |
| `replica index check` | 检查对象索引 |
| `replica paths inspect`、`replica paths update` | 旧项目的路径表 |

### 往技能里加规则的门槛

两条都满足才写进来：不写这条 agent 就会做错；并且真的出过一次错、纠正过。否则写进项目自己的 `AGENTS.md`。

### 代码

代码都在 [scripts/](./scripts/)，只通过 `replica` 命令调用。仓库根目录的 `scripts/sync-skills.sh` 会把它链接到 `~/.local/bin/replica`。改完跑：

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```
