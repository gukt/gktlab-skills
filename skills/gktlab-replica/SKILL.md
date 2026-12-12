---
name: gktlab-replica
description: 游戏 1:1 复刻家族的入口与编排：定范围、建项目目录与 GLOSSARY、排里程碑、维护证据等级和产物寿命规则、调度其余 gktlab-replica-* 技能。仅在用户明确点名（如 `$gktlab-replica`、"用 gktlab-replica"）时使用；原创游戏、换皮、普通"做个类似的游戏"都不要用。
---

# 复刻编排

**目标**：交付可运行的 Demo。玩法规则与状态转换对原版代码 100% 对齐；界面先达到关键界面清单 95%，再精修到像素级。原创样关、换皮、静态截图都不算交付。

只在用户点名时启用。本技能不做具体调研，只负责：范围、目录、里程碑、规则、调度。

## 家族

| 技能 | 负责 |
| --- | --- |
| `gktlab-replica-survey` | 技术栈勘察、取包、manifest |
| `gktlab-replica-playtest` | 真机试玩、截图、录像、洞察 |
| `gktlab-replica-levels` | 全量关卡数据、AB、难度 |
| `gktlab-replica-reverse` | 按引擎的代码逆向与符号索引 |
| `gktlab-replica-ui` | 布局与动效复刻、视觉比较 |
| `gktlab-replica-mechanics` | 玩法对齐、覆盖矩阵、调试控制台 |
| `gktlab-replica-art` | 美术管线与素材退场 |
| `gktlab-replica-atlas` | 素材图鉴 schema |

用户要求把后续修正同步进技能家族时，读 [references/maintenance.md](references/maintenance.md)。

另用 `gktlab-organizing-research-docs`（文档组织）、`gktlab-shared-iphone`（共享真机占用）。这些技能均仅点名使用。点名某个子技能即只执行它，不自动拉起其他技能。

## 阶段 0：开工（每个项目只做一次）

1. 读已有工程与调研，已有选择就沿用，只问会改变实现的缺项。
2. 登记：原版名称/版本/平台、基准设备与方向、范围（含是否有终点）、素材使用边界。
3. **范围闸门**：读 [references/scope-gate.md](references/scope-gate.md)，在 ADR 分列采集、基准实现、产品决策与平台差异。IAA 未定时先做约定范围内的完整界面与交互。
4. **目录**：按 [references/layout.md](references/layout.md) 建项目目录；`GLOSSARY.md` 用 [references/glossary-seed.md](references/glossary-seed.md) 起种子。
5. 引擎选择在 survey 之后定，规则见 [references/engine-choice.md](references/engine-choice.md)。
6. 实现前先给用户[首批计划与条件入口](references/milestones.md#首批计划与条件入口)，列出必走路径、后续批次、证据缺口和平台可并行的时点。

## 里程碑

读 [references/milestones.md](references/milestones.md)。M0 勘察 → M1 试玩 → M2 布局 → M3 玩法 → M4 精修，交付第一阶段界面与交互基准。第二阶段 M5 产品化与商业系统按用户需要启动。平台界面适配独立于商业化，由 UI 的[平台布局规则](../gktlab-replica-ui/references/platform-layout.md)管理。获授权并行时，按其中的滚动交接规则逐批推进，不将局部完成当作全阶段完成。微信构建不在默认路径，只有用户明确下达才开始。

## 贯穿规则

- **术语持续统一**：首次读到原版文案、配置或代码符号就开始逐步维护 `GLOSSARY.md`；接续、发现新概念或修正含义时读 [词表种子与维护规则](references/glossary-seed.md)。各阶段交付前检查本批术语与现行文档/工具显示名一致。

- 证据等级与"每种验证只证明自己的范围"：[references/evidence-grades.md](references/evidence-grades.md)。
- 产物寿命、manifest 与退场：[references/lifecycle.md](references/lifecycle.md)。
- 设备分组按真实来源命名（Mac 宽屏不是 iPad，不能当 iPhone 基准）。
- 状态没对齐的比较只说明差异，不能当证据。
- 跳关、调试注入、测试存档产生的证据单独标注，不能冒充自然推进。
- 模拟的广告、内购、奖励只证明模拟分支。
- 授权本机研究不等于授权对外发布；原版关卡和素材不自动成为上线内容。
- 性能预算从功能接入时就算，不留到最后；测试加速须标明倍率，正式构建关闭。
- 构建复用：源码、资源、构建配置与目标平台均匹配时复用产物，不重复构建和上传。
- 每完成 2–3 批功能闭环、同类失败连续两次、明显返工或调整架构时，做一次增量架构审查，最多 3 条可执行建议。
- 用户最新的修正和验收项记入项目任务记录，保留"修正了哪条旧要求"的关系。
- 不跳过用户要求的关卡，不用求解结果代替实际通关。解谜类可在 M1 起步试玩辅助求解器用于规划，规则见 milestones.md。

## 完成与报告

最终报告列：可运行入口与启动方式、研究索引、已通过/仍有差异/未覆盖、当前里程碑、图鉴入口与覆盖缺口。用户接受前，范围内的偏差或验证缺口都算未完成，不自行放宽阈值。每个阶段结束用 `gktlab-organizing-research-docs` 做收尾自查。
