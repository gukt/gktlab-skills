---
name: gktlab-replica-survey
description: 只读检查现有资料、盘点授权范围内的资源，或完整勘察引擎并提取数据。仅在用户点名或 Replica 流程调度时使用。
---

# 游戏勘察与提取

- 只读检查（含“只读盘点”）仅核对现有包路径、版本、关键文件 SHA 和清单缺口。报告后停止，不取包、不写文件、不启动并行任务。
- 仅盘点可更新清单和项目记录。
- 完整勘察按清单提取，逐类交接。

## 盘点与提取

仅盘点执行 1–4，完整勘察执行 1–5。

1. 核对游戏、平台、版本、入口和授权。缺授权再问，决定补入 ADR。版本与入口确认后立即按[并行选择](../main/references/workflow.md#并行选择)处理试玩。
2. 查工程、源文件、清单与脚本，[只重做失效项](../main/references/artifacts.md#产物复用)。[取包](references/package-acquisition.md)时留只读副本。
3. 用两项独立证据核实原引擎、版本和代码后端。目标引擎未定时按[引擎选型](../main/references/engine-selection.md)决定。只读相关引擎专项，按[工具选型](references/tool-selection.md)试读已知对象。在 `docs/replica/toolchain.md` 分记资源、字段和方法体的可读性与证据。
4. [全量盘点](references/data-inventory.md#全量盘点)补齐授权范围内的输入与缺口，登记广告、分析、远程配置 SDK 和配置键。商业入口进交互路径表。仅盘点到此停。
5. 清单与缺口齐备后[全量提取](references/data-extraction.md#全量提取)。启动时立即按[并行选择](../main/references/workflow.md#并行选择)处理图鉴。按[类别清单](references/data-extraction.md#全量提取)逐类交接。新增或迁移对象索引时先按[对象索引规范](references/object-index.md)校验，失败保留旧入口并登记缺口。

单独勘察在[阶段收尾](../main/references/workflow.md#阶段收尾)后停止。全流程交 gktlab-replica-implement 验证导入和实际表现。
