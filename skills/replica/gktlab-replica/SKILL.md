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

技能名都写全名，调用时直接用。

| 技能 | 前置 | 推进 |
| --- | --- | --- |
| `gktlab-replica-survey` | 目标游戏与来源 | 引擎、取包、manifest、可读内容估量 |
| `gktlab-replica-playtest` | `gktlab-replica-survey` 的取包结论。路径表里“待采集”的行，就是要采的内容。还没有这样的行，就先采已经看得到的入口。建议和 `gktlab-replica-implement` 分两个会话 | 路径“已采集” |
| `gktlab-replica-implement` | `gktlab-replica-survey` 的取包结论，以及 `docs/adr/` 里已记录的素材授权。`gktlab-replica-playtest` 的截图和录像到了，就用来核对；还没有，就先做代码和配置里已经写明的部分。不操作真机，建议和 `gktlab-replica-playtest` 分两个会话 | Baseline 工程。页面进工程标“已实现”，验收通过标“基准验收” |
| `gktlab-replica-ui-polish`（可选） | 路径已“基准验收”，并且用户提出，或经提示后用户确认。时间由用户定，Baseline 冻结前后都可以 | 路径表“精修”列标“已精修” |
| `gktlab-replica-compare`、`gktlab-replica-build` | 无 | 差异与构建回执 |
| `gktlab-replica-platform-adapt` | 已“基准验收”的路径（可在整体冻结前，对这些路径提前开始） | 变体平台列“平台已构建” |
| `gktlab-replica-platform-polish` | `gktlab-replica-platform-adapt` 已标“平台已构建”的路径 | 变体平台列“真机已验证”，提审材料 |
| `gktlab-replica-iaa-design` | Baseline 冻结 | 已确认的产品文档 |
| `gktlab-replica-iaa-implement` | 已确认的产品文档、Baseline 冻结。平台适配层没好时，先用占位接口 | 变体回归列“已回归”或“已移除” |
| `gktlab-replica-reskin-produce` | `gktlab-replica-iaa-design` 已确认；发布范围没定时，由用户指定本次范围 | 已批准素材与台账 |
| `gktlab-replica-reskin-swap` | `gktlab-replica-reskin-produce` 已完成、Baseline 冻结 | 皮肤回归、发布闸门清单 |

先后顺序见 [flow.md](references/flow.md)。材料还没到时，继续做不依赖它的部分。

## 开工（每个项目一次）

1. 读已有工程与调研，沿用已有选择，只问缺项。
2. 在 `docs/adr/` 记范围：**参考范围**（采什么，含关卡或内容是全量提取还是试玩样本；**试玩深度**默认推进到第 20 关或等价的进度节点，用户可改）、**基准范围**（实现并验收到什么程度）、**发布范围**（交付什么，可长期待定）；再加目标平台、素材授权，以及玩法验证口径（见 `gktlab-replica-implement` 的 [mechanics.md](../gktlab-replica-implement/references/mechanics.md)）。
3. 按 [artifacts.md](references/artifacts.md) 建目录，按 [glossary-template.md](references/glossary-template.md) 起 `GLOSSARY.md`（维护规则见 [glossary-seed.md](references/glossary-seed.md)）。
4. 先建空路径表，按 [paths.md](references/paths.md) 盘点。`gktlab-replica-survey` 的结论、`gktlab-replica-implement` 的解锁清单、`gktlab-replica-playtest` 的采集结果出来后，逐步回填。再把首批路径计划交给用户。

## 常用配方

- 全流程：阶段 1 先 `gktlab-replica-survey`，然后在两个会话里并行 `gktlab-replica-playtest` 和 `gktlab-replica-implement`。Baseline 冻结后，按需做阶段 2。只做 Baseline，就停在阶段 1。
- 只做复刻工程：`gktlab-replica-implement`。缺实机证据时，请用户另开会话启动 `gktlab-replica-playtest`。
- 只做试玩采集：`gktlab-replica-playtest`。
- 只做界面精修：`gktlab-replica-ui-polish`、`gktlab-replica-compare`。
- 只做平台适配：`gktlab-replica-platform-adapt`、`gktlab-replica-platform-polish`、`gktlab-replica-build`、`gktlab-replica-compare`。
- 只做 IAA：先 `gktlab-replica-iaa-design`，文档确认后再 `gktlab-replica-iaa-implement`、`gktlab-replica-compare`。
- 只做换皮：`gktlab-replica-reskin-produce`、`gktlab-replica-reskin-swap`、`gktlab-replica-compare`。

用户点名某个技能，只做它。用户点名入口，就按配方顺序调用，并先告知顺序。用户没点名、但需求明显对应某个配方时，先说明顺序，用户确认后再开始。

技能之间互相调用，不算重新拉起流程。`gktlab-replica-compare`、`gktlab-replica-build` 就是这样被调用的。

界面精修不在全流程里自动执行。阶段 1 结束时，入口向用户问一次：是否做界面精修。说明它可选，不做不影响 Baseline 冻结和后面的阶段。用户确认，就调用 `gktlab-replica-ui-polish`。用户拒绝，就把未精修路径的“精修”列标“不做”，不再重复问。用户随时主动提出，也可以直接做。

`gktlab-replica-playtest` 和 `gktlab-replica-implement` 默认在两个会话里分开做，两边通过路径表交接，不靠聊天记忆。`gktlab-replica-implement` 不操作真机。它发现路径缺实机证据时，在路径表标“待采集”，并告诉用户：在另一个会话启动 `gktlab-replica-playtest`。两边写哪几列，见 [paths.md](references/paths.md)。

路径还不能一键到达时，按 `gktlab-replica-implement` 的 [console.md](../gktlab-replica-implement/references/console.md) 补预设状态，首次建控制台也一样。

## 贯穿规则

- 结论带证据等级，每种验证只证明自己的范围：[evidence.md](references/evidence.md)。
- 产物分寿命、必有 manifest、被取代要退场：[artifacts.md](references/artifacts.md)。
- 原版素材、关卡数据或文案进入发布变体时过 [release-gate.md](references/release-gate.md)。
- 性能与内存预算从功能接入起就算：[perf.md](references/perf.md)。
- 素材、关卡数据或试玩证据产出后，按 `gktlab-replica-implement` 的 [gallery.md](../gktlab-replica-implement/references/gallery.md) 增量入库。

## 进度简报

经入口调度时，每个技能开始前和结束后各给一段不超过 8 行的简报，写在回复里，不另存文件；单独点名时只在结束时给一段：

- **已完成**：本步产出，加路径表各状态计数。
- **还差什么**：对照上表，这一步还缺的材料，以及还没覆盖的缺口。
- **下一步**：1 到 3 步，标明通常的先后和可以同时做的项。

材料还没到时，在简报里写明缺什么，并继续做不依赖这份材料的部分。数字取自路径表 `docs/replica/paths.md`，不凭印象。阶段结束的最终简报还要列：可运行入口、已通过 / 仍有差异 / 未覆盖、待定的发布范围；用户接受前，范围内的差异和验证缺口都算未完成。
