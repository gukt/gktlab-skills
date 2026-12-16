---
name: gktlab-replica-iaa-implement
description: 按已确认的 IAA 方案改造功能、接入广告并回归受影响路径。仅在用户点名或 Replica 流程调度时使用。
---

# IAA 改造

核验[基线冻结](../main/references/interaction-paths.md#冻结)，标签、快照或证据缺失时停止本分支。`docs/product/<产品>.md` 未标“已确认”或仍有“待定”就停，回 iaa-design。

1. 在同一工程用产品配置（profile）开关功能、资源和服务，不复制或修改 Baseline。逐行执行差异表，裁剪限于表内。移除项按方案检查，补查代码和资源依赖。
2. 按点位表经平台适配层接入广告。启用真实广告位或向第三方发送数据前核对[本次授权](../main/references/release-gate.md#对外操作授权)，缺授权停在操作前。验成功、失败、取消、重复回调和断线恢复，分记模拟与真实环境。平台未就绪可占位，保留“待平台接入”至真实补验。
3. 按[组合回归](../main/references/interaction-paths.md#组合回归)标记受影响路径。旧包失效用 `gktlab-replica-build` 重建。目标包用 `gktlab-replica-compare` 逐行核验改动，记路径、构建指纹、移除项、结果和缺口。未做写原因。
4. 查[包体、启动峰值、反复进出和帧耗时](../main/references/performance.md)。原版内容按[内容风险](../main/references/release-gate.md#内容风险)处理。报告本分支结果及受影响的共用流程。

界面、素材尺寸或文案变化时，标记受影响路径及相邻流程待回归，交 platform-adapt [复核交付包布局](../main/references/workflow.md#验证交付版本)。
