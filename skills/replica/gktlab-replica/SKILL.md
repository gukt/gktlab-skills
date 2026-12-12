---
name: gktlab-replica
description: 休闲小游戏复刻全流程的入口与编排：从原版参考建立 Baseline，再派生平台、IAA、换皮变体；负责定范围、建目录、维护路径表、调度其他 gktlab-replica-* 技能。仅在用户点名时使用；原创游戏和泛泛的“做个类似的”不要用。
---

# 复刻编排

## 模型

- **参考 → Baseline → 变体**。Baseline 是内部基准，不发布、不裁剪；发布物都是变体。
- **变体 = 产品 × 平台 × 皮肤**，三轴独立，共用一个引擎工程，每个组合一个固定构建目录。
- **并行的单位是路径**，不是阶段。每条路径独立走状态梯，见 [paths.md](references/paths.md)。
- Baseline 阶段不做产品决策；产品化阶段不改 Baseline。

## 流程

| 阶段 | 技能 | 退出条件 |
| --- | --- | --- |
| 1 参考与 Baseline | survey → playtest → reverse → ui-layout → ui-polish；mechanics 并行；atlas 持续 | 范围内路径全部基准验收，冻结并打标记 |
| 2 变体（冻结后；单条路径稳定即可提前） | platform-adapt → platform-ship ∥ iaa-design → iaa-implement；之后 reskin-produce → reskin-swap | 每个目标组合总回归通过 |
| 横切 | console、compare、build | 随时用 |

各技能名都带前缀 `gktlab-replica-`。IAA 须先有已确认的产品文档，才能 implement。

## 开工（每个项目一次）

1. 读已有工程与调研，沿用已有选择，只问缺项。
2. 在 `docs/adr/` 记范围：**参考范围**（采什么，含关卡或内容是全量提取还是试玩样本）、**基准范围**（实现并验收到什么程度）、**发布范围**（交付什么，可长期待定）；再加目标平台、素材授权，以及玩法验证口径（见 mechanics）。
3. 按 [artifacts.md](references/artifacts.md) 建目录，按 [glossary-seed.md](references/glossary-seed.md) 起 `GLOSSARY.md`。
4. 先建空路径表，写入已知入口；survey 与 playtest 完成后回填，再把首批路径计划（主流程加中断、失败、返回）交给用户。阶段 1 对原版商业系统只描述，不取舍。

## 常用配方

- 全流程：阶段 1 全部，冻结后按需接阶段 2；只做 Baseline 就止于阶段 1。
- 只做界面布局：ui-layout、console。
- 只做界面精修：ui-polish、compare。
- 只做玩法验证：reverse、mechanics、console。
- 只做平台适配：platform-adapt、platform-ship、build、compare。
- 只做 IAA：iaa-design，确认后 iaa-implement、compare。
- 只做换皮：reskin-produce、reskin-swap、compare。

点名入口 = 授权入口按配方依序调用其中的技能，开始前先告知顺序；点名单个技能就只做它，技能间引用 compare、build 等不算拉起。需求明显对应某配方但没点名时，先说明顺序，用户确认即视为点名。

## 贯穿规则

- 结论带证据等级，每种验证只证明自己的范围：[evidence.md](references/evidence.md)。
- 产物分寿命、必有 manifest、被取代要退场：[artifacts.md](references/artifacts.md)。
- 原版素材、关卡数据或文案进入发布变体时过 [release-gate.md](references/release-gate.md)。
- 性能与内存预算从功能接入起就算：[perf.md](references/perf.md)。
- 用户新的修正记入项目任务记录，注明改的是哪条旧要求。

## 完成报告

列：可运行入口、路径表各状态计数、已通过 / 仍有差异 / 未覆盖、当前阶段、待定的发布范围。用户接受前，范围内的差异和验证缺口都算未完成。
