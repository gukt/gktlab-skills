---
name: gktlab-replica-build
description: 构建指定产品、平台和皮肤组合，判断能否复用，核对部署版本。点名或由其他技能调用。
---

# 构建与版本

复用[已验证工具](../survey/references/tool-selection.md#项目记录)，首次选用、换版或结果变化时更新记录。

1. 正式工程按组合固定在 `artifacts/builds/<产品>-<平台>-<皮肤>/`。[独立原型](../main/references/prototypes.md)用自己的 `output/build/`，回执进 `output/checks/`。按实际工程路径运行构建并记录原型 ID。
2. 用 [reuse](../main/references/cli.md#复用) 核对组合、源码、资源和配置。按[产物复用规则](../main/references/artifacts.md#产物复用)，指纹和产物 SHA 均匹配才复用，免重复构建和上传。
3. 旧包失效先[重置验收](../main/references/interaction-paths.md#组合回归)，再覆盖构建，另留一个回滚候选。回执保留 `identity` 输出（输入指纹、产物 SHA）、配置、平台和时间。
4. 非研究包查控制台、测试存档、模拟广告均已剥离。部署后核对设备或开发者工具实际加载的版本，与回执一致才算成功。上传、提审遵守[发布门禁](../main/references/release-gate.md)。

列出目录、回执和设备版本，未部署则注明。分别报告源码、平台构建和真机验证状态。布局与真机另验。
