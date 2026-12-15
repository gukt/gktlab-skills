---
name: gktlab-replica-survey
description: 勘察游戏引擎、选择工具、全量盘点和提取本地可恢复内容，交接依赖与缺口。点名使用。
---

# 游戏勘察与提取

1. 核对游戏、平台、版本和本次授权，补录 ADR，缺授权再问。先查工程、源文件、清单和脚本，[只重做失效项](../main/references/artifacts.md#产物复用)。仅做只读盘点时直接核对现有包的路径、版本和关键文件 SHA。需要[取包](references/acquire.md)时留只读副本。
2. 以两项独立证据核实原引擎、版本和代码后端。沿用目标引擎，未定见[引擎选择](../main/references/engine-choice.md)。
3. 只读相关引擎专项。按[工具选择](references/tools.md)试读已知对象，分别记录资源、字段和方法体可读性。范围包含试玩时，将原版版本和入口交给[主入口](../main/references/flow.md#建立基准)调度。
4. 按[本地盘点](references/inventory.md)核对全部授权内容。默认按授权提取，仅盘点时跳过导出。登记广告、分析、远程配置 SDK 和配置键。商业入口进交互路径表，产品阶段再取舍。
5. 按类就绪即交接 `data/manifest.json`、对象与依赖索引、工具实测和[缺口](../main/references/interaction-paths.md#缺口交接)，单列失败项。单独调用到此停，全流程由 implement 验证导入和实际表现。
