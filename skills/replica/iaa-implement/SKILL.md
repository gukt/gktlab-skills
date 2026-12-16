---
name: gktlab-replica-iaa-implement
description: IAA 工程改造：只按已确认的产品文档，通过产品配置裁剪、改造功能并接入广告点位，再对受影响的交互路径回归。点名使用；文档未确认时拒绝开工。
---

# IAA 改造

核验 [Baseline 冻结](../main/references/interaction-paths.md#冻结)。`docs/product/<产品>.md` 未标“已确认”或仍有“待定”就停，回 iaa-design。

1. 在同一工程用产品配置（profile）开关功能、资源和服务，不复制或修改 Baseline。逐行执行差异表，只做表内裁剪。移除项按方案检查，补查代码和资源依赖。
2. 按点位表经平台适配层接入广告。验成功、失败、取消、重复回调和断线恢复，分记模拟与真实环境。平台未就绪可占位，保留“待平台接入”至真实补验。
3. 按[组合回归](../main/references/interaction-paths.md#组合回归)标记受影响路径。旧包失效用 `gktlab-replica-build` 重建。目标包用 `gktlab-replica-compare` 逐行核验改动，记路径、构建指纹、移除项、结果和缺口。未做写原因。
4. 查[包体、启动峰值、反复进出和帧耗时](../main/references/performance.md)。原版内容过[发布门禁](../main/references/release-gate.md)。报告本分支结果及受影响的共用流程。
