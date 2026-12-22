# 游戏复刻

把一款原版游戏复刻成内部验证用的**基线**，再派生出可发布的**变体**（如 `iaa-wechat`、`premium-steam`）。所有工作从 [gktlab-replica](./main/SKILL.md) 开始。

下面先看总图，再看各阶段。图给人看，步骤以各 `SKILL.md` 为准。

## 总图

```mermaid
flowchart LR
  A[① 立项] -->|目录、术语| B[② extract]
  B -->|素材、代码线索、页面清单| C{③ 定范围}
  C -->|忽略清单| D[④ rebuild]
  D -->|通、对、像| E[⑤ 冻结]
  E -->|基线标签| F[⑥ variant]
  P[capture 随时可开] -.原版画面.-> D
  D -.缺口单.-> P
```

| 阶段 | 技能 |
|---|---|
| ①③⑤ | [gktlab-replica](./main/SKILL.md) |
| ② | [gktlab-replica-extract](./extract/SKILL.md) |
| ④ | [gktlab-replica-rebuild](./rebuild/SKILL.md) |
| ⑥ | [gktlab-replica-variant](./variant/SKILL.md) |
| 随时 | [gktlab-replica-capture](./capture/SKILL.md) |

## ① 立项

```mermaid
flowchart LR
  A[读现状] --> B[replica init 补骨架] --> C[术语表] --> D[定引擎与范围 ADR]
```

## ② extract

```mermaid
flowchart LR
  A[取包记版本] --> B[认引擎] --> C[盘点]
  C --> D[页面清单<br/>资源与代码调用点对账]
  C --> E[提取素材、关卡、配置、代码结构]
```

## ③ 定范围

```mermaid
flowchart LR
  A[按系统出提问卡片] --> B{用户选择} -->|忽略| C[记忽略清单]
  B -->|默认| D[进入分母]
```

见[范围问卷](./main/references/scope.md)。

## ④ rebuild

```mermaid
flowchart LR
  A[样板<br/>一条路径通对像] --> B[铺开<br/>全部页面通和对] --> C[精修<br/>按频率做到像]
  A & B & C -.缺原版画面.-> G[写需补采]
```

## ⑤ 冻结

```mermaid
flowchart LR
  A[关卡、数量、串联路径人工核对] --> B[replica freeze 预览] --> C{无问题} -->|--apply| D[记 ADR、提交、打标签]
```

## ⑥ variant

```mermaid
flowchart LR
  A[定变体名] --> B[产品方案]
  A --> C[换皮]
  A --> D[平台适配]
  B & C & D --> E[构建] --> F[真机验证] --> G[/停下，用户提交/]
```

## capture

```mermaid
flowchart LR
  U[用户拉起] --> F[自由试玩<br/>核心玩法 20–50 关]
  A[agent 缺口单] --> T[定向补采]
  F & T --> M[截图、录像、清单] --> L[归位到页面清单]
```

## 进度怎么看

每个页面三个状态：**通**（能进能出）、**对**（逻辑已核对）、**像**（已对照原版画面）。
`replica map status <项目> --write` 生成 `docs/replica/STATUS.md`，按系统列分子分母。见[页面清单与进度](./main/references/progress.md)。

## 参考

[目录](./main/references/layout.md) · [术语模板](./main/templates/glossary.md) · [页面结构](./schema/README.md) · [证据与授权](./main/references/evidence.md)

支持的目标平台：微信与抖音小游戏、TapTap、Android 与 iOS、Steam、Web 门户。见 [variant/references/targets/](./variant/references/targets/)。

## 代码与维护

代码全在 [scripts/](./scripts/)，只通过 `replica` 命令调用，`scripts/sync-skills.sh` 把它链接到 `~/.local/bin/replica`。

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```
