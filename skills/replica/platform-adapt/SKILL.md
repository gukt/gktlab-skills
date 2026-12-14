---
name: gktlab-replica-platform-adapt
description: 平台适配：让同一产品在目标平台（微信、抖音、Web 等）正确运行，含平台约束登记、导出链路、布局与安全区、平台接口封装、构建。不含包体性能、真机联调与提审（见 `gktlab-replica-platform-polish`），也不含广告点位与经济。点名使用。
---

# 平台适配

**输入**：目标平台和已[单条放行](../main/references/interaction-paths.md#精修)的路径。无需等整体冻结。变体新增的路径按已确认的产品方案核对。
放行前可准备 SDK、导出链路和接口封装。首批按[恢复验证](../implement/references/extract-assets.md#恢复验证)在目标环境试跑，只记录样本结果，不更新平台列。
**产出**：平台配置层（在引擎工程的平台目录，与共用代码分开）、平台构建、`docs/platform/<平台>.md`（约束与导出链路）。

## 做法

1. **登记平台约束**到 `docs/platform/<平台>.md`：视口、安全区、系统占位、包体与分包上限、接口、审核要求。记官方文档的版本与日期。
2. **导出链路**：确认引擎到目标平台的构建步骤，写进同一文档。
3. **布局适配**：只在布局层处理，Baseline 保留原坐标。见 [layout.md](references/layout.md)。
4. **接口封装**：登录、存档、分享、广告等平台接口封到统一适配层，业务代码不直调。广告放在哪由 IAA 产品文档决定，这里只提供能力。
5. **构建**：用 `gktlab-replica-build`。点名本技能即授权构建。
6. 在模拟器或开发者工具里用 `gktlab-replica-compare` 验收布局；包体、性能、真机、提审交给 `gktlab-replica-platform-polish`。通过后按[组合回归](../main/references/interaction-paths.md#组合回归)更新平台列，附路径和构建指纹。

## 边界

- 不改玩法规则，不决定广告点位、奖励、经济。
- 平台改动不覆盖原图。

## 完成判据

- 平台构建可运行，交互路径对应页面在平台布局下可进入、可操作。
- 标准布局未被平台规则污染；平台布局差异逐项有出处。
