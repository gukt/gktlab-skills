---
name: gktlab-replica-ui-polish
description: 精修已通过单条基准验收的页面和动效，修复并记录差异。全流程默认执行，也可指定路径。仅在用户点名或 Replica 流程调度时使用。
---

# 界面精修

按[旧表规则](../main/references/interaction-paths.md#接续旧表)读取进度，用户指定范围优先。默认复核“基准验收”后仍为“待精修”或“精修中”的路径。按[精修字段](../main/references/interaction-paths.md#精修)记录结果与依据。仅用户可明确跳过，整条无视觉表现才记“不适用”。

1. 开始标“精修中”。查 `docs/replica/gaps.md` 和报告。[指纹](../main/references/artifacts.md#产物复用)、设备、状态匹配且证据达标就复用，只补查遗漏和受影响项。
2. 用 `gktlab-replica-compare` 比同设备同状态的无损 PNG，验[动效参数与播放](references/animation-and-vfx-validation.md)、入口、操作反馈、返回和异常分支。按范围 ADR 判定，未单列精修容差时沿用首次验收标准，只确认判据有争议的项。
3. 复刻端缺图或录像按[媒体归属](../main/references/media-capture.md#媒体归属)补采，不操作真机或模拟器。原版缺证据保留“精修中”，在路径表记录“需补采”和原因交 playtest，不操作真机。无法直达补[控制台预设](../implement/references/debug-console.md)。平台差异交 platform-adapt。
4. 按需修复。改冻结版本先遵守[冻结规则](../main/references/interaction-paths.md#冻结)。多页同类差异[修共享项并复查](../main/references/interaction-paths.md#缺口交接)。全部适用项达标或用户明确接受剩余差异，附对比报告标“已通过”。
