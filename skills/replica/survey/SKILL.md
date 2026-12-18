---
name: gktlab-replica-survey
description: 只读检查现有资料、盘点授权范围内的资源，或完整勘察引擎并提取数据。仅在用户点名或 Replica 流程调度时使用。
---

# 勘察与提取

## 三种范围

- **只读检查**（含只读盘点）：核对现有包路径、版本、关键文件 SHA 和清单缺口，报告后停。不取包、不写文件。
- **仅盘点**：更新清单和项目记录，执行步骤 1 到 4。
- **完整勘察**：盘点后按清单提取，执行步骤 1 到 5，逐类交接。

## 步骤

1. 核对游戏、平台、入口和授权，缺授权再问，决定记入 ADR。完整勘察前按[版本一致](../main/references/workflow.md#共用约定)核对包与实机。版本和入口确认后，按[并行规则](../main/references/workflow.md#并行与串行)询问是否同时试玩。
2. 查已有工程、源文件、清单和脚本，只重做失效项。[取包](references/package-acquisition.md)时留只读副本。
3. 用两项独立证据确认原引擎、版本和代码后端。按[工具选型](references/tool-selection.md)读已知对象，在 `docs/replica/toolchain.md` 分别记资源、字段、方法体的可读性与证据。目标引擎未定时先补决策。
4. [全量盘点](references/data-inventory.md)：补齐授权范围内的输入与缺口，登记广告、分析、远程配置 SDK 和配置键。商业入口进路径表。
5. [全量提取](references/data-extraction.md)：清单和缺口齐备后，逐类提取并交接，不等试玩或实现。新增或迁移对象索引时先按[对象索引规范](references/object-index.md)校验，失败保留旧入口并登记缺口。

## 产出

`data/manifest.json`、`data/extracted/`、工具选型记录、缺口清单。

## 停止点

单独调用到[交接简报](../main/references/workflow.md#共用约定)为止。全流程交 [implement](../implement/SKILL.md)：先接共享依赖，用代表样本验证导入和实际表现。
