---
name: gktlab-replica-survey
description: 勘察游戏引擎、选择工具、全量盘点和提取本地可恢复内容，交接依赖与缺口。点名使用。
---

# 游戏勘察与提取

1. 核对游戏、平台、版本和授权范围。沿用本次授权并补录 ADR，缺授权再问。先查已有工程、源文件、清单和脚本。按[产物复用规则](../main/references/artifacts.md#产物复用)核对已有结果，只重做失效部分。需要取包时按[取包约束](references/acquire.md)保留只读副本。
2. 用两项独立证据核对原引擎、版本和代码后端。沿用已定的目标引擎，未定时按[引擎选择](../main/references/engine-choice.md)处理。
3. 按[工具选择](references/tools.md)试读已知对象，分开记录资源、字段和方法体的可读性。只读本项目涉及的引擎专项。
4. 按[本地盘点](references/inventory.md)全量提取。原版版本和可用入口确认后，试玩可并行开始。登记广告、分析、远程配置 SDK 和配置键。原版商业入口写入交互路径表，取舍留给产品阶段。
5. 交接 `data/manifest.json`、对象与依赖索引、工具实测结果和[缺口](../main/references/interaction-paths.md#缺口交接)。已完成的类别先交给实现，失败项单列。

单独调用到此结束。全流程由 implement 验证导入和实际表现。
