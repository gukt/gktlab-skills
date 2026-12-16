---
name: gktlab-replica-platform-adapt
description: 平台适配：让同一产品在目标平台（微信、抖音、Web 等）正确运行，含平台约束登记、导出链路、布局与安全区、平台接口封装、构建。不含包体性能、真机联调与提审（见 `gktlab-replica-platform-polish`），也不含广告点位与经济。点名使用。
---

# 平台适配

[单条放行](../main/references/interaction-paths.md#精修)即可正式适配，无需整体冻结。变体新增路径按已确认方案。可提前准备 SDK、导出与接口封装。[首批目标环境试跑](../implement/references/asset-integration.md#恢复验证)只记样本，不更新平台字段。

1. 在 `docs/platform/<平台>.md` 记官方文档版本与日期、视口、安全区、系统占位、包体及分包上限、接口、审核要求和引擎导出步骤。
2. 平台配置置于引擎工程平台目录，与共用代码分开。登录、存档、分享、广告统一封装，业务不直调。不改玩法、奖励和经济，广告点位由 IAA 方案决定。
3. 仅在[布局层](references/layout-adaptation.md)适配，保留 Baseline 坐标与原图。点名本技能即授权用 `gktlab-replica-build` 构建。
4. 模拟器或开发者工具用 `gktlab-replica-compare` 验证包可运行、页面可进入和操作、标准布局不变、平台差异逐项有出处。通过后[更新平台字段](../main/references/interaction-paths.md#组合回归)，附路径和构建指纹。包体、性能、真机、提审交 platform-polish。
