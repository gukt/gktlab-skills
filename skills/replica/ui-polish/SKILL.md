---
name: gktlab-replica-ui-polish
description: 检查已基准验收的 Baseline 页面和动效，修复差异并记录精修结果。全流程默认执行，也可单独指定路径。
---

# 界面精修

按[旧表规则](../main/references/interaction-paths.md#接续旧表)读取进度，优先用户指定范围。默认复核已“基准验收”且“待精修”或“精修中”的路径。按[精修字段](../main/references/interaction-paths.md#精修)记录结果与依据。仅用户可明确跳过，整条无视觉表现才记“不适用”。

1. 开始标“精修中”。查 `docs/replica/gaps.md` 和报告。[指纹](../main/references/artifacts.md#产物复用)、设备、状态匹配且证据达标就复用，只补查遗漏和受影响项。
2. 用 `gktlab-replica-compare` 比同设备同状态的无损 PNG，验[动效参数与播放](references/animation-and-vfx-validation.md)、入口、操作反馈、返回和异常分支。按项目精修容差判定，只确认判据有争议的项。
3. 缺图或录像保留“精修中”，在 CSV 缺口列写“需补采”和原因交 playtest，不操作真机。无法直达补[控制台预设](../implement/references/debug-console.md)。平台差异交 platform-adapt。
4. 按需修复。改冻结版本先遵守[冻结规则](../main/references/interaction-paths.md#冻结)。多页同类差异[修共享项并复查](../main/references/interaction-paths.md#缺口交接)。全部适用项达标或用户明确接受剩余差异，附对比报告标“已通过”。
