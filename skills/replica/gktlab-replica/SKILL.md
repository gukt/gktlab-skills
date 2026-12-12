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
| 1 参考与 Baseline | survey → playtest → reverse → ui / mechanics → atlas | 范围内路径全部基准验收，冻结并打标记 |
| 2 变体（冻结后；单条路径稳定即可提前） | platform-adapt ∥ iaa-design → iaa-implement；之后 reskin | 每个目标组合总回归通过 |
| 横切 | compare、build | 随时用 |

各技能名都带前缀 `gktlab-replica-`。IAA 须先有已确认的产品文档，才能 implement。

## 开工（每个项目一次）

1. 读已有工程与调研，沿用已有选择，只问缺项。
2. 在 `docs/adr/` 记范围：**参考范围**（采什么）、**基准范围**（实现并验收到什么程度）、**发布范围**（交付什么，可长期待定）；再加目标平台、素材授权、**题材卡**（见 [genres](references/genres/)）。
3. 按 [artifacts.md](references/artifacts.md) 建目录，按 [glossary-seed.md](references/glossary-seed.md) 起 `GLOSSARY.md`。
4. 建路径表并把首批计划交给用户。

## 常用配方

- 全流程：阶段 1 全部，冻结后按需接阶段 2。
- 只做界面精修：ui、compare。
- 只做玩法验证：reverse、mechanics。
- 只做平台适配：platform-adapt、build、compare。
- 只做 IAA：iaa-design，确认后 iaa-implement、compare。
- 只做换皮：reskin、compare。

点名某个技能即只执行它，不自动拉起其他技能。

## 贯穿规则

- 结论带证据等级，每种验证只证明自己的范围：[evidence.md](references/evidence.md)。
- 产物分寿命、必有 manifest、被取代要退场：[artifacts.md](references/artifacts.md)。
- 原版素材、关卡数据或文案进入发布变体时过 [release-gate.md](references/release-gate.md)。
- 性能与内存预算从功能接入起就算：[perf.md](references/perf.md)。
- 真机占用、授权与恢复：[device-session.md](references/device-session.md)。
- 源码已改、平台已构建、真机已验证分开报告。
- 用户新的修正记入项目任务记录，注明改的是哪条旧要求。
- 创建子 agent 或新聊天需用户授权。

## 完成报告

列：可运行入口、路径表各状态计数、已通过 / 仍有差异 / 未覆盖、当前阶段、待定的发布范围。用户接受前，范围内的差异和验证缺口都算未完成。
