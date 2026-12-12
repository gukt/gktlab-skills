---
name: gktlab-replica-playtest
description: 复刻中的原版试玩与证据采集：在真机（iPhone 镜像等）或模拟器上试玩，保留关键截图、后台录制并剪辑关键视频、沉淀玩法洞察。仅在用户明确点名（如 `$gktlab-replica-playtest`、"用 gktlab-replica-playtest"）时使用。
---

# 试玩与证据（playtest）

里程碑 M1。目标：用尽量少而关键的证据，覆盖典型界面、动效、引导和玩法洞察。试玩通常只覆盖前 30–50 关，目标是覆盖大部分玩法；其余关卡由代码推导（`derived-from-code`），不靠硬玩。

只在用户点名时启用。需要共享真机时先用 `gktlab-shared-iphone` 取得占用。证据等级见 `gktlab-replica` 的 `references/evidence-grades.md`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 步骤

1. **定采集边界与起点**：按 [范围闸门](../gktlab-replica/references/scope-gate.md#分阶段定范围) 记录采集边界，产品待定不缩减已授权采集。区分基准、产品版本和平台布局；iPhone 镜像、Mac 运行的 App、宽屏、模拟器按实际来源归档。开始操作前读 [references/session-state.md](references/session-state.md)，辨认云/本机进度及本次授权。
2. **验证录制**：先录一小段，确认能保存和解码，再开始试玩。
3. **试玩并采集**（见 [references/capture-and-media.md](references/capture-and-media.md)）：
   - 典型界面截图：保留，不求多。
   - 引导、过渡、粒子、动画：后台录制，剪掉不需要的部分，保留原片、起止点和跳剪映射。
   - 每条证据带来源、状态、操作、时间点。
   - 页面之外按 [references/coverage-and-flows.md](references/coverage-and-flows.md) 采完整路径与道具/失败边界，分别登记已走路径、单页证据和缺口。
4. **推进方式**：规则已验证、只是布局数量不同的关，走快速模式；遇到新机制才深查（[references/level-play.md](references/level-play.md)）。解谜类优先用试玩辅助求解器出候选解再执行，避免手推和靠广告、道具试错。
5. **沉淀洞察**：边玩边记，格式见 `gktlab-replica-mechanics` 的 editor-handoff.md。
6. **入库与交接**：产物沿用项目证据目录（默认 `artifacts/capture/<设备组>/{screenshots,videos,clips,receipts}/`），增量同步图鉴。获授权并行时按 [滚动交接](../gktlab-replica/references/milestones.md#滚动交接与并行) 交付首批可用基准。
7. **收尾**：核查录制终态与落盘媒体，按 session-state.md 完成本次获授权的恢复并记录未恢复项。

## 边界

- 默认保持设备配置、存档与远端状态；本机重置、重装和临时网络变更仅按 session-state.md 中的本次授权执行；不新增真实货币购买。
- 试玩不是读代码：玩法规则和动效参数的结论用 `gktlab-replica-reverse` 追到方法体；录像只做辅助验证。
- 跳关、测试存档、调试开关产生的证据单独标注，不冒充自然推进。
- 不跳过用户要求的关卡。求解结果只用于规划步骤，不替代实际操作，也不当证据；每步仍须在真机执行并核对状态。
- 工具只能下载到外部目录时，导出后立即移入项目并核对 SHA-256。

## 完成判据

- 参考范围内的关键界面、动效、引导与串联路径分别核对证据；通关数、单页数和路径覆盖分开报告，缺口明确列出。
- 录像存盘、可解析、时长合理，丢失的片段如实报告。
- 每条证据有设备组、状态、操作、时间点和限制说明。
- 未覆盖的关卡与机制进入覆盖矩阵（`gktlab-replica-mechanics`）。
