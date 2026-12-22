---
name: gktlab-replica
description: 游戏复刻总入口。立项建目录、确认复刻范围，调度提取、重建和派生版本，按需安排试玩，冻结基线。仅在用户点名时使用。
---

# 游戏复刻

技能目录可能是软链接，跨技能的相对链接按本文件的真实路径（`realpath`）解析。

先做内部验证用的**基线**，再派生发布**变体**。术语见[术语模板](templates/glossary.md)。

## 主线

```mermaid
flowchart LR
  A[① 立项] --> B[② extract]
  B --> C{③ 定范围}
  C --> D[④ rebuild]
  D --> E[⑤ 冻结]
  E --> F[⑥ variant]
  P[capture 随时可开] -.原版画面.-> D
```

| 阶段 | 负责 | 完成标准 |
|---|---|---|
| ① 立项 | 本技能 | 目录、术语表、GAP.md、范围 ADR 就位 |
| ② extract | [extract](../extract/SKILL.md) | 引擎已定，素材、关卡、代码线索已提取，页面清单已对账 |
| ③ 定范围 | 本技能 | 用户确认忽略清单，见[范围问卷](references/scope.md) |
| ④ rebuild | [rebuild](../rebuild/SKILL.md) | 范围内页面通、对、像 |
| ⑤ 冻结 | 本技能 | `replica freeze` 记 ADR、提交并打标签 |
| ⑥ variant | [variant](../variant/SKILL.md) | 验证通过、提审材料齐全。**提交前停下，由用户提交** |

[capture](../capture/SKILL.md) 不是阶段。版本和入口确认后就能开，用户可随时自行拉起。

## 一本账

做什么、做到哪，只看[页面清单与进度](references/progress.md)：分母是 `docs/replica/map/pages.tsv`，状态记在 `progress.tsv`。
不另建路径表、覆盖表或进度文档。`GAP.md` 只放未解决的问题，不记流水。
仍用 `interaction-paths.tsv` 的旧项目沿用项目内说明和 `replica paths inspect|update`，不自行迁移。

## 立项

1. 读 README、AGENTS.md、GAP.md、Git 状态。沿用已有范围和引擎，只问影响开工的分歧，先给建议。
2. `replica init <project>` 预览，确认后加 `--apply`。只补缺失文件。关卡类加 `--genre levels`。目录约定见[目录](references/layout.md)。
3. 保留通用术语，专用词加到“本项目”。
4. 引擎：沿用用户指定或项目已定的。新项目优先与原版同引擎，再看目标平台导出链路。换引擎要写 ADR 并附实测数据。

## 所有技能共用的规则

- **版本一致**：取证前核对版本号，不符就停，见[证据](references/evidence.md#版本一致)。
- **授权**：缺授权就停在操作之前，见[授权表](references/evidence.md#授权)。
- **伪代码只是线索**：数值、判定、随机、解锁条件，须用原指令、配置或原版行为再核一项，核对前标“推测”。
- **一次性默认丢**：新脚本和临时材料先放 `.work/`，第二次要用才进 `tools/`。结论写进文档，脚本可以丢。
- **能让模型判断的不加脚本**：脚本只用于数数、防自我放水（版本、冻结）和不可逆操作。
- **谁验证，谁写**：进度状态只由亲手验过的一方填写。
- **证据只追加**。一项验证只证明它覆盖的范围，见[已验证与另验](references/evidence.md#已验证与另验)。
- **基线**不裁剪、不发布。变体用配置开关派生，不复制工程。
- **项目自足**：项目里的脚本和文档不引用技能目录。
- **只做点名的任务**。开始和结束各发一条简报，不超过 8 行。

## 试玩提醒

版本和入口确认后、出现“需补采”时、冻结前仍缺原版画面时，用提问卡片问用户是否开试玩。
同意就派子 agent 或新会话，每台设备一个，不改游戏代码。没答复就继续原任务。
一台设备同一时间一个控制者，用 `gktlab-shared-iphone` 协调。同一引擎工程的检查和构建串行。

## 谁交给谁

| 发现 | 交给 |
|---|---|
| 缺原版画面或动效 | capture：`progress.tsv` 的 gap 列写“需补采：拍什么” |
| 缺原版数据、解析失败 | extract |
| 占位 Shader、丢失绑定、多页同类差异 | rebuild：先修共享依赖 |
| 服务端规则看不到 | 记可观察的输入输出，风险写 `GAP.md` |
| 布局、安全区、平台控件差异 | variant |

## 冻结

1. 人工核对：关卡可加载可玩、数量对账、范围 ADR 里的串联路径连续走通。脚本不查这几项。
2. `replica freeze <project> --slice <name>`，只冻结一部分时加 `--pages shop,home.main`。待核实页面用 `--pending` 写复查条件。
3. 脚本拒绝：范围内有页面缺通、对、像，工作区不干净，标签已存在。通过后加 `--apply`。

冻结后改基线：先在 ADR 记原因，保留旧标签，重验后打新标签。

## 命令

`replica <命令> --help` 看参数。退出码 0 通过，1 有问题，2 输入错误。

| 命令 | 用途 |
|---|---|
| `replica init` | 补缺失的骨架 |
| `replica map check`、`replica map status` | 校验页面清单，生成 `STATUS.md` |
| `replica freeze` | 冻结基线 |
| `replica variants` | 变体状态，只由 variant 写 |

## 规则准入

同时满足两条才写进本技能组：不写这条 agent 就会做错，并且有一次真实纠错作依据。否则写进项目的 `AGENTS.md`。
