---
name: gktlab-replica-survey
description: 勘察游戏引擎、选择工具，先全量盘点，再全量提取本地可恢复内容，交接依赖与缺口。点名使用。
---

# 游戏勘察与提取

单项勘察和完整流程都适用。确认原版版本和启动入口后，立即按[试玩选择](../main/references/workflow.md#试玩选择)提醒并询问是否现在并行试玩。沿用已有决定，不重复询问。未答复时继续盘点，待同意再启动试玩。

1. 核对游戏、平台、版本、启动入口和本次授权，补录 ADR，缺授权再问。先查工程、源文件、清单和脚本，[只重做失效项](../main/references/artifacts.md#产物复用)。仅做只读盘点时直接核对现有包的路径、版本和关键文件 SHA。需要[取包](references/package-acquisition.md)时留只读副本。
2. 以两项独立证据核实原引擎、版本和代码后端。沿用目标引擎，未定见[引擎选择](../main/references/engine-selection.md)。
3. 只读相关引擎专项。按[工具选型](references/tool-selection.md)试读已知对象，在 `docs/replica/toolchain.md` 分别记录资源、字段和方法体的可读性与证据。
4. [全量盘点](references/data-inventory.md#全量盘点)。复用有效清单，在 `data/manifest.json` 补齐范围内全部输入和已知缺口。登记广告、分析、远程配置 SDK 和配置键。商业入口进交互路径表。仅盘点时交接清单和缺口后停止。
5. [全量提取](references/data-extraction.md#全量提取)。清单和缺口齐备后再按清单提取。提取启动后立即按[图鉴选择](../main/references/workflow.md#图鉴选择)询问是否并行开发图鉴，沿用已有决定。每个资源类别核对完毕后，立即交接产物、对象与依赖索引、工具实测和[缺口](../main/references/interaction-paths.md#缺口交接)。按[阶段收尾](../main/references/workflow.md#阶段收尾)报告完成状态、剩余恢复任务和下一步建议。单独调用到此停，全流程由 gktlab-replica-implement 验证导入和实际表现。
