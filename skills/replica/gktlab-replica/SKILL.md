---
name: gktlab-replica
description: 休闲小游戏复刻全流程的入口与编排：从原版参考建立 Baseline，再派生平台、IAA、换皮变体；负责定范围、建目录、维护路径表、调度其他 gktlab-replica-* 技能。仅在用户点名时使用；原创游戏和泛泛的“做个类似的”不要用。
---

# 复刻编排

## 模型

- **参考 → Baseline → 变体**。Baseline 是内部基准，不发布、不裁剪；发布物都是变体。
- **变体 = 产品 × 平台 × 皮肤**，三轴独立，共用一个引擎工程。
- **并行的单位是路径**，不是阶段。每条路径独立走状态梯，见 [paths.md](references/paths.md)。

## 流程

阶段 1 做出 Baseline，范围内路径全部基准验收后冻结并打标记；阶段 2 在冻结后派生变体。

| 技能 | 前置 | 推进 |
| --- | --- | --- |
| survey | 目标游戏与来源 | 引擎、取包、manifest、可读内容估量 |
| extract | survey、素材授权已记入 ADR | 素材与关卡原始数据导出、清单 |
| playtest | survey；reverse 的解锁清单（软前置，增量到达即可补采） | 路径“已采集” |
| reverse | survey | 代码证据、功能与入口解锁清单（含广告与付费点位） |
| ui-layout | playtest 的批次、reverse 的证据、extract 的素材清单、console（由它先建立并逐批补齐）；有关卡时加：关卡清点完成（levels 的计数对账通过）、机制清单已列出代表关（mechanics） | 路径“已实现” |
| ui-polish | ui-layout 清单达标、reverse 的动效证据 | 路径“基准验收” |
| mechanics | reverse、playtest | 规则核、机制清单 |
| levels（有关卡时） | extract 的关卡原始数据、reverse；用到 playtest 的实机证据，可并行 | 关卡数据解析校验、求解、验证 |
| gallery | extract 导出第一批素材或关卡原始数据 | 随批增量更新 |
| console | 路径表已有路径；ui-layout 启动前建立，随批迭代 | 调试入口、路径“可一键到达” |
| compare、build | — | 差异与构建回执 |
| platform-adapt | 已“基准验收”的路径（可在整体冻结前对这些路径提前开始） | 变体平台列“平台已构建” |
| platform-polish | platform-adapt 已标“平台已构建”的路径 | 变体平台列“真机已验证”，提审材料 |
| iaa-design | Baseline 冻结 | 已确认的产品文档 |
| iaa-implement | 已确认的产品文档、冻结；平台适配层（未就绪用占位接口） | 变体回归列“已回归”或“已移除” |
| reskin-produce | iaa-design 已确认；发布范围待定时由用户指定本次范围 | 已批准素材与台账 |
| reskin-swap | reskin-produce、冻结 | 皮肤回归、发布闸门清单 |

依赖与配方的事实来源是 [flow.yml](references/flow.yml)，依赖图见 [flow.md](references/flow.md)（按需读取）。改后运行 `python3 scripts/check_flow.py --write` 再校验；加 `--paths docs/replica/paths.md` 读路径表缺口（状态计数、未“可一键到达”的路径），供进度简报引用。

## 开工（每个项目一次）

1. 读已有工程与调研，沿用已有选择，只问缺项。
2. 在 `docs/adr/` 记范围：**参考范围**（采什么，含关卡或内容是全量提取还是试玩样本；**试玩深度**默认推进到第 20 关或等价的进度节点，用户可改）、**基准范围**（实现并验收到什么程度）、**发布范围**（交付什么，可长期待定）；再加目标平台、素材授权，以及玩法验证口径（见 mechanics）。
3. 按 [artifacts.md](references/artifacts.md) 建目录，按 [glossary-template.md](references/glossary-template.md) 起 `GLOSSARY.md`（维护规则见 [glossary-seed.md](references/glossary-seed.md)）。
4. 先建空路径表，按 [paths.md](references/paths.md) 盘点；survey、reverse 与 playtest 完成后回填，再把首批路径计划交给用户。

## 常用配方

- 全流程：阶段 1 全部，冻结后按需接阶段 2；只做 Baseline 就止于阶段 1。
- 只做界面布局：console、ui-layout。
- 只做界面精修：ui-polish、compare。
- 只做玩法验证：reverse、mechanics、console（需要 playtest 的实机证据）。
- 只做平台适配：platform-adapt、platform-polish、build、compare。
- 只做 IAA：iaa-design，确认后 iaa-implement、compare。
- 只做换皮：reskin-produce、reskin-swap、compare。

点名单个技能只做它；点名入口时按配方依序调用并先告知顺序；未点名但需求明显对应某配方时，先说明顺序，用户确认即视为点名。技能间引用（compare、build 等）不算拉起；例外：下游技能发现缺口时，可直接请求补采（路径缺实机证据，向 playtest）或补预设状态（路径还不能一键到达，含首次建立控制台，向 console）。

## 贯穿规则

- 结论带证据等级，每种验证只证明自己的范围：[evidence.md](references/evidence.md)。
- 产物分寿命、必有 manifest、被取代要退场：[artifacts.md](references/artifacts.md)。
- 原版素材、关卡数据或文案进入发布变体时过 [release-gate.md](references/release-gate.md)。
- 性能与内存预算从功能接入起就算：[perf.md](references/perf.md)。
- 产出证据、素材或关卡数据的技能，结束时通知图鉴增量入库。

## 进度简报

经入口调度时，每个技能开始前和结束后各给一段不超过 8 行的简报，写在回复里，不另存文件；单独点名时只在结束时给一段：

- **已完成**：本步产出，加路径表各状态计数。
- **还差什么**：对照上表，本步前置里未满足的，以及未覆盖的缺口。
- **下一步**：1 到 3 步，标明依赖与可并行项。

开始前发现前置缺失，先报缺口再问是否继续。数字取自路径表，不凭印象。阶段结束的最终简报还要列：可运行入口、已通过 / 仍有差异 / 未覆盖、待定的发布范围；用户接受前，范围内的差异和验证缺口都算未完成。
