---
name: gktlab-replica-survey
description: 勘察游戏引擎、选择工具，先全量盘点，再全量提取本地可恢复内容，交接依赖与缺口。点名使用。
---

# 游戏勘察与提取

- 只读盘点仅核对现有包路径、版本、关键文件 SHA 和清单缺口。报告后停止，不取包、不写文件、不启动并行任务。
- 仅盘点执行到第 4 步，交接清单与缺口后停止。
- 完整勘察继续提取，按类别交接。

1. 核对游戏、平台、版本、入口和授权。确认版本与入口后立即按[试玩选择](../main/references/workflow.md#并行选择)询问，单项勘察也适用。缺授权再问，决定补入 ADR。
2. 查工程、源文件、清单与脚本，[只重做失效项](../main/references/artifacts.md#产物复用)。[取包](references/package-acquisition.md)时留只读副本。
3. 用两项独立证据核实原引擎、版本和代码后端。目标引擎未定时按[引擎选型](../main/references/engine-selection.md)决定。只读相关引擎专项，按[工具选型](references/tool-selection.md)试读已知对象。在 `docs/replica/toolchain.md` 分记资源、字段和方法体的可读性与证据。
4. [全量盘点](references/data-inventory.md#全量盘点)补齐授权范围内的输入与缺口，登记广告、分析、远程配置 SDK 和配置键。商业入口进交互路径表。
5. 清单与缺口齐备后[全量提取](references/data-extraction.md#全量提取)。启动时立即按[图鉴选择](../main/references/workflow.md#并行选择)询问。每类核对完即交接产物、对象与依赖索引、工具实测和[缺口](../main/references/interaction-paths.md#缺口交接)。

完整勘察单独调用时，在[阶段收尾](../main/references/workflow.md#阶段收尾)后停止。全流程交 gktlab-replica-implement 验证导入和实际表现。
