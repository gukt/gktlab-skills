---
name: gktlab-replica-platform-adapt
description: 适配目标平台的接口、导出、构建、布局与安全区。性能、真机和提审交 platform-polish。仅在用户点名或 Replica 流程调度时使用。
---

# 平台适配

只读评审只报告差异，不改工程、不构建。

[单条放行](../main/references/interaction-paths.md#精修)即可正式适配，无需整体冻结。变体新增路径按已确认方案。可提前准备 SDK、导出与接口封装。[首批目标环境试跑](../implement/references/asset-integration.md#恢复验证)只记样本，不更新平台字段。

1. 在 `docs/platform/<平台>.md` 记官方文档版本与日期、视口、安全区、系统占位、包体及分包上限、接口、审核要求和引擎导出步骤。
2. 平台配置置于引擎工程平台目录，与共用代码分开。登录、存档、分享、广告统一封装，业务不直调。不改玩法、奖励和经济，广告点位由 IAA 方案决定。
3. 仅在[布局层](references/layout-adaptation.md)适配，保留 Baseline 坐标与原图。实施适配时用 `gktlab-replica-build` 试构建。各分支汇合后对最终交付包执行第 4 步，按[交付规则](../main/references/workflow.md#验证交付版本)复用或重验。
4. 模拟器或开发者工具用 `gktlab-replica-compare` 验证包可运行、页面可进入和操作、标准布局不变、平台差异逐项有出处。通过后[更新平台字段](../main/references/interaction-paths.md#组合回归)，附路径和构建指纹。包体、性能、真机、提审交 platform-polish。
