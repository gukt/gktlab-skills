---
name: gktlab-replica-ui-polish
description: 检查已基准验收的 Baseline 页面和动效，修复差异并记录精修结果。全流程默认执行，也可单独指定路径。
---

# 界面精修

默认复核，只有用户可以明确跳过。

## 选取路径

读取[交互路径表](../main/references/interaction-paths.md#精修)。用户指定范围时按指定范围做。
按[旧表规则](../main/references/interaction-paths.md#接续旧表)读取进度。默认处理实现列为“基准验收”、精修列为“待精修”或“精修中”的路径。开始检查时标“精修中”。

## 先检查，再按需修复

1. 核对 `docs/replica/gaps.md` 和已有报告。按[产物复用规则](../main/references/artifacts.md#产物复用)核对证据。指纹、设备和状态均匹配，且证据满足精修判据时，直接复用。只补查未覆盖项和受影响项。
2. 用 `gktlab-replica-compare` 比较同设备、同状态的无损 PNG。按[动效验收](references/source-animation.md)核对参数与播放效果。
3. 核对入口、操作反馈、返回和异常分支。
4. 沿用项目精修容差。多页同类差异按[缺口交接](../main/references/interaction-paths.md#缺口交接)修共享项并复查。缺判据时只确认有争议的项。
5. 所有适用项达标，或用户明确接受剩余差异后，附对比报告并标“已通过”。

## 例外

- 用户明确跳过时记“已跳过”。完全没有视觉表现的路径记“不适用”。记录范围和依据。
- 缺截图或录像时保留“精修中”。在精修列注明“需补采”和缺口，交给 `gktlab-replica-playtest` 补采。不要自行操作真机。
- 无法一键到达时按[调试控制台](../implement/references/console.md)补预设。平台特有差异交给 `gktlab-replica-platform-adapt`。
- 修改已冻结版本前，按[冻结规则](../main/references/interaction-paths.md#冻结)处理。
