---
name: gktlab-replica-playtest
description: 原版试玩与证据采集：在真机或模拟器上试玩，保存关键截图与录像，沉淀玩法洞察，并按路径表登记覆盖。点名使用。
---

# 试玩与证据

目标：用尽量少而关键的证据，覆盖典型界面、动效、引导和串联路径。试玩只覆盖代表样本，其余由代码推导（`derived-from-code`），不靠硬玩。

**输入**：survey 的结论、路径表、参考范围。
**产出**：`artifacts/capture/<设备组>/{screenshots,videos,clips,receipts}/`、洞察笔记、路径表证据列。

## 做法

1. 定采集边界，设备组按真实来源命名。开始操作前读 [device-session.md](../gktlab-replica/references/device-session.md)；共享真机先用 `gktlab-shared-iphone` 取得占用。
2. 先录一小段，确认能保存和解码。
3. 按路径表采集：典型界面截图；引导、过渡、粒子用后台录制，剪辑后保留原片、起止点和跳剪映射。每条证据带来源、状态、操作、时间点。规则见 [capture-and-media.md](references/capture-and-media.md)。
4. 路径与边界覆盖：[coverage-and-flows.md](references/coverage-and-flows.md)，分别登记已走路径、单页证据、缺口。
5. 登记原版商业系统的入口与数值，只描述不取舍。
6. 洞察边玩边记；关卡类题材的推关与求解见 [level-play.md](../gktlab-replica-mechanics/references/level-based/level-play.md)。
7. 入库并按批交接给 ui，同步 atlas；交接内容见 [paths.md](../gktlab-replica/references/paths.md)。
8. 收尾：确认录制已落盘，再按本次授权恢复设备状态，未恢复项写进交接记录。

## 边界

- 默认保持设备配置、存档与远端状态；重置、重装、改网络只按 device-session 中本次授权执行；不新增真实货币购买。
- 试玩不是读代码：规则和动效参数用 reverse 追到方法体，录像只做辅助。
- 跳关、测试存档、调试开关的证据单独标注。
- 不跳过用户要求的关卡；求解结果不替代实际操作。

## 完成判据

- 参考范围内的界面、动效、引导、串联路径分别核对证据；通关数、单页数、路径覆盖分开报告，缺口列明。
- 录像可解析，丢失片段如实报告。
- 每条证据有设备组、状态、操作、时间点和限制。
