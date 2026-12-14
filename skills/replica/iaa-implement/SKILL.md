---
name: gktlab-replica-iaa-implement
description: IAA 工程改造：只按已确认的产品文档，通过产品配置裁剪、改造功能并接入广告点位，再对受影响路径回归。点名使用；文档未确认时拒绝开工。
---

# IAA 改造

创建目录或清理前查[公共目录规范](../main/references/artifacts.md)，跳过 `.scratch/`。

**输入**：状态为“已确认”的 `docs/product/<产品>.md`、路径表、平台适配层。
**产出**：产品配置（profile）、改造后的变体构建、回归记录。

## 做法

0. **前置条件**：先核验 Baseline 已冻结（见 paths.md）。文档不是“已确认”，或仍有“待定”项，停下，回到 `gktlab-replica-iaa-design`。
1. 建产品配置，用配置开关功能、资源、服务；不分叉工程，不复制 Baseline。
2. 按差异对照表逐行执行。不在文档里的裁剪一律不做。
3. 移除项按设计文档所列检查，并补查资源与代码依赖。
4. 广告点位按点位表接入，经平台适配层的接口（适配层未就绪就先接占位接口并标“待平台接入”）；验证成功、失败、取消、重复回调、断线恢复；模拟与真实环境分开标注。
5. 回归：路径表该变体的回归列更新为 `已回归` / `已移除`；用 `gktlab-replica-compare`，Baseline 与变体差异必须能对回文档。
6. 包体、启动峰值、反复进出、帧耗时回归，见 [perf.md](../main/references/perf.md)。
7. 构建用 `gktlab-replica-build`；原版内容过[发布闸门](../main/references/release-gate.md)。

## 边界

- 不改 Baseline 本身。

## 完成判据

- 文档每一行有对应改动与回归结果，或明确标未做并写原因。
- 受影响的共用流程已回归。
