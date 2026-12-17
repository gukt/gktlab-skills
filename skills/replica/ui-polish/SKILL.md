---
name: gktlab-replica-ui-polish
description: 精修已通过单条基准验收的页面和动效，修复并记录差异。全流程默认执行，也可指定路径。仅在用户点名或 Replica 流程调度时使用。
---

# 界面精修

## 范围

用户指定的路径优先。否则处理实现为"基准验收"、精修仍为"待精修"或"精修中"的路径。结果写入路径表的[精修列](../main/references/interaction-paths.md#状态)。只有用户能明确跳过，整条无视觉表现才记"不适用"。

## 步骤

1. 标"精修中"。先查 `docs/replica/gaps.md` 和已有报告，设备、状态、构建都匹配且证据达标就复用，只补查遗漏和受影响项。
2. 用 [compare](../compare/SKILL.md) 比同设备同状态的无损 PNG。验[动效参数与播放](../implement/references/animation-and-vfx.md#精修时怎么核对)、入口、操作反馈、返回和异常分支。按范围 ADR 判定，未单列精修容差时沿用首次验收标准。
3. 复刻端缺图或录像，按[谁采集](../playtest/references/media-capture.md#谁采集)补采。原版缺证据时保持"精修中"，在缺口列写"需补采 + 原因"交 playtest。无法直达时补[控制台预设](../implement/references/debug-console.md)。平台差异交 [platform](../platform/SKILL.md)。
4. 按需修复。多页同类差异修共享项并复查。改已冻结的基线，先按[冻结规则](../main/references/interaction-paths.md#基线冻结)处理。
5. 全部适用项达标，或用户明确接受剩余差异，附对比报告标"已通过"。

不操作真机或模拟器。
