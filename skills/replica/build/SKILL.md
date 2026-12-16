---
name: gktlab-replica-build
description: 构建指定产品、平台和皮肤组合，判断能否复用，核对部署版本。仅在用户点名或 Replica 流程调度时使用。
---

# 构建与版本

按[工具链记录](../survey/references/tool-selection.md#项目记录)复用和登记工具。

1. 正式工程按[组合目录](../main/references/project-layout.md#正式工程产物)保存构建与检查回执，回执放在被测目录外。[独立原型](../main/references/prototypes.md)用自己的 `output/build/`，回执进 `output/checks/`。按实际工程路径运行构建并记录原型 ID。
2. 用 [reuse](../main/references/cli.md#复用) 核对组合、源码、资源和配置。按[产物复用规则](../main/references/artifacts.md#产物复用)，指纹和产物 SHA 均匹配才复用，免重复构建和上传。
3. 仅做基线时记录旧包失效和待重验项，不建变体列。已有变体旧包失效先[重置验收](../main/references/interaction-paths.md#组合回归)，再覆盖构建，旧 D 级交付物被取代后降为 T，另留一个回滚候选。回执保留 `identity` 输出（输入指纹、产物 SHA）、配置、平台和时间。
4. 研究包仅限明确用于内部调试的配置，回执和构建参数记用途。其他包查控制台、测试存档、模拟广告均已剥离。部署后核对设备或开发者工具实际加载的版本，与回执一致才算成功。上传、提审前核对[对外操作授权](../main/references/release-gate.md#对外操作授权)。

列出目录、回执和设备版本，未部署则注明。分别报告源码、平台构建和真机验证状态。布局与真机另验。
