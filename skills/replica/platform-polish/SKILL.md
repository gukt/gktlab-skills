---
name: gktlab-replica-platform-polish
description: 优化平台包体、性能与内存，负责真机联调、合规检查和提审准备。仅在用户点名或 Replica 流程调度时使用。
---

# 平台打磨

取目标组合布局通过的包、指纹回执和 `docs/platform/<平台>.md`。仅在该文档追加“交付”，保留约束与导出链路。[首批恢复验证](../implement/references/asset-integration.md#恢复验证)可凭样本包和回执提前真机测指定项，不计正式验收。

1. 按平台限制拆首包、分包和 CDN。真机先取得独占，有占用技能就用，否则自行协调。先核对设备版本与回执，换包重验。占位接口另待真实接入验证。
2. 目标机型测启动耗时、内存峰值和反复进出场景。记录包体与内存实测值，按预算判定，无预算标“预算待定”。超预算、OOM 和修改权限见[性能规则](../main/references/performance.md)。
3. 用 `gktlab-replica-compare` 验收，含胶囊与布局。默认覆盖保留和新增路径，局部只报实测范围。通过路径标“真机已验证”，回执附设备、路径 ID、构建指纹。主入口汇总[组合回归](../main/references/interaction-paths.md#组合回归)。
4. 有平台上线流程技能就用。核对合规，原版内容按[内容风险](../main/references/release-gate.md#内容风险)处理，列齐提审材料。提交前停下确认，由用户提交。
