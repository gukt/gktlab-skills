---
name: gktlab-replica-build
description: 构建与版本核对：每个“产品 x 平台 x 皮肤”组合一个固定构建目录，判断能否复用、记录指纹、核对设备实际版本，并分开报告源码、构建、真机三态。点名使用，可被其他技能引用。
---

# 构建与版本

按[项目工具选型](../survey/references/tool-selection.md#项目记录)复用构建工具，首次选用、换版或验证结果变化时更新记录。

1. 每个产品 × 平台 × 皮肤组合沿用固定目录。正式工程用 `artifacts/builds/<产品>-<平台>-<皮肤>/`；[独立原型](../main/references/prototypes.md)用自己的 `output/build/`，回执进 `output/checks/`。按实际工程路径运行构建并记录原型 ID。
2. 用 [reuse](../main/references/cli.md#复用) 核对组合、源码、资源和配置。按[产物复用规则](../main/references/artifacts.md#产物复用)，指纹和产物 SHA 均匹配才复用，免重复构建和上传。
3. 旧包失效先[重置验收](../main/references/interaction-paths.md#组合回归)，再覆盖构建，另留一个回滚候选。回执保留 `identity` 输出（输入指纹、产物 SHA）、配置、平台和时间。
4. 非研究包查控制台、测试存档、模拟广告均已剥离。部署后核对设备或开发者工具实际加载的版本，与回执一致才算成功。上传、提审遵守[发布门禁](../main/references/release-gate.md)。

列目录、回执、设备实际版本或未部署。分报源码已改、平台已构建、真机已验证。布局与真机另验。
