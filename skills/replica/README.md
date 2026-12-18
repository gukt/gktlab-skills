# 游戏复刻

把一款原版游戏复刻成内部验证用的**基线**，再派生出可发布的**变体**（如 `iaa-wechat`、`premium-steam`）。所有工作从 **[gktlab-replica](./main/SKILL.md)** 开始，它负责立项、调度和冻结，其他技能按阶段被调用。

## 流程

进度按交互路径逐条推进，不等整个阶段做完：某类资源提取出来、某条路径采集完，就可以交给复建。实线是主流程，虚线是有条件的交接或回退。图鉴是各阶段共用的审阅工具，人在这里看素材、关卡、采集和对照结果。

```mermaid
flowchart TD
  subgraph S1["① 立项 · gktlab-replica"]
    direction LR
    A1["读现状<br/>README、Git、已有调研"]
    A2["补目录骨架<br/>replica init"]
    A3["拷贝术语表<br/>通用 + 品类"]
    A4["范围 ADR<br/>路径表、工具选型"]
    A5["目录检查<br/>replica layout"]
    A1 --> A2 --> A3 --> A4 --> A5
  end

  subgraph S2["② 勘察 · survey"]
    direction LR
    B1["取包<br/>记原包版本"]
    B2["识别引擎<br/>选提取工具"]
    B3["盘点<br/>资源类别与数量"]
    B4["提取<br/>素材、关卡、符号、配置"]
    B5["对象索引<br/>校验与回执"]
    B1 --> B2 --> B3 --> B4 --> B5
  end

  Q{"主技能问用户<br/>是否开启试玩？"}

  subgraph S3["② 试玩 · playtest（每台设备一个子 agent）"]
    direction LR
    C1["核对实机版本<br/>占用设备"]
    C2["遍历入口与边界"]
    C3["采集<br/>截图、录像"]
    C4["筛图、裁剪<br/>清单校验"]
    C5["路径表登记<br/>采集、动态证据"]
    C1 --> C2 --> C3 --> C4 --> C5
  end

  G[("图鉴 gallery<br/>原版素材 · 关卡 · 采集 · 对照")]

  subgraph S4["③ 复建 · rebuild"]
    direction LR
    D1["接共享依赖<br/>代表样本验证"]
    D2["按路径实现<br/>玩法、关卡、界面、调试预设"]
    D3["与原版比较<br/>基准验收"]
    D4["精修<br/>界面与动效"]
    D5["单条放行"]
    D1 --> D2 --> D3 --> D4 --> D5
  end

  subgraph S5["④ 冻结切片 · gktlab-replica"]
    direction LR
    E1{"切片内全部放行，且核完<br/>必过项、关卡可玩、<br/>数量对账、调试预设？"}
    E2["replica freeze<br/>记 ADR、提交、打标签"]
    E1 -->|是| E2
  end

  subgraph S6["⑤ 交付 · ship（每个变体一轮）"]
    F0["定变体名 product-target-skin<br/>读目标平台说明"]
    F1["产品方案<br/>IAA、买断、内购"]
    F1a{"用户确认方案？"}
    F1b["按差异表改造"]
    F2["换皮<br/>素材与文案"]
    F2a{"素材获批？"}
    F2b["替换并核对引用"]
    F3["平台适配<br/>接口、布局、安全区"]
    J{"三项都到确认点<br/>且切片已冻结？"}
    F4["构建<br/>核对设备上的版本"]
    F5["打磨<br/>包体、内存、性能"]
    F6["真机验证<br/>写变体列"]
    F7["合规与提审材料"]
    F8[/"停下，由用户提交"/]
    F0 -->|产品不是 baseline| F1 --> F1a -->|是| F1b --> J
    F0 -->|皮肤不是 default| F2 --> F2a -->|是| F2b --> J
    F0 --> F3 --> J
    J -->|是| F4 --> F5 --> F6 --> F7 --> F8
  end

  A5 --> B1
  A5 -.版本和入口确认后.-> Q
  Q -->|同意| C1
  B4 -->|按资源类别交接| D1
  C5 -->|按路径交接| D2
  B4 --> G
  C4 --> G
  D3 --> G
  D3 -.缺实机证据，写需补采.-> Q
  D2 -.缺数据或解析失败.-> B3
  D5 --> E1
  E1 -->|否，继续复建| S4
  D5 -.该路径可提前适配.-> F3
  E2 --> F0
  F1b -.改了界面或文案，写变体复核.-> F3
  F2b -.素材尺寸变化，写变体复核.-> F3
```

流程图在主技能里只保留一份简版，改动以这张为准。

## 技能

| 技能 | 做什么 |
|---|---|
| [gktlab-replica](./main/SKILL.md) | 立项（目录骨架、术语、范围、路径表），调度其他技能，冻结发布切片 |
| [gktlab-replica-survey](./survey/SKILL.md) | 勘察引擎，盘点并提取原版资源和数据 |
| [gktlab-replica-playtest](./playtest/SKILL.md) | 在真机或模拟器试玩原版，采集截图和录像。可按设备派多个子 agent 并行 |
| [gktlab-replica-rebuild](./rebuild/SKILL.md) | 按路径实现基线，与原版比较验收，再精修界面和动效 |
| [gktlab-replica-ship](./ship/SKILL.md) | 派生变体：产品方案（IAA、买断、内购）、换皮、平台适配、构建，直到可提审 |

支持的目标平台：微信与抖音小游戏、TapTap、Android 与 iOS、Steam、Web 门户（itch、CrazyGames、Poki、GameDistribution、小红书）。每个平台一页说明，在 [ship/references/targets/](./ship/references/targets/)。

## 项目长什么样

所有复刻项目用同一套目录骨架，便于同时推进多个项目时一眼看懂。骨架、命名枚举和例外登记方法见[目录契约](./main/references/layout.md)，路径表的列和状态见[路径表](./main/references/paths.md)，通用术语见[术语模板](./main/templates/glossary.md)。

检查一个项目是否符合契约：

```sh
replica layout ~/projects/<project>
```

## 代码

技能组的全部代码在 [scripts/](./scripts/)，只通过 `replica` 命令调用，`replica --help` 列出全部子命令。仓库的 `scripts/sync-skills.sh` 会把它链接到 `~/.local/bin/replica`。各技能目录下不放脚本。仓库根目录的 `scripts/` 是另一回事，放的是 lint、同步这类仓库维护脚本。

## 维护

在仓库根目录运行（Python 3.10+，只用标准库）：

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```

新规则写进技能组前要满足准入条件，见主技能的"规则准入"一节。
