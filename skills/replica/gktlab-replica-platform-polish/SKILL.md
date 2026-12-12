---
name: gktlab-replica-platform-polish
description: 平台打磨：让已适配的平台构建在目标机型上达标，含包体与分包、平台性能与内存优化、真机联调、审核合规与提审准备。点名使用。
---

# 平台打磨

**输入**：`gktlab-replica-platform-adapt` 的平台构建与 `docs/platform/<平台>.md`。
**产出**：包体与性能数据、真机回执、合规检查与提审材料清单。

## 做法

1. **包体与分包**：按平台限制拆首包、分包、CDN。
2. **性能与内存**：在目标机型测启动耗时与内存峰值，反复进出场景回归；内存超预算或 OOM 闪退按 [perf.md](../gktlab-replica/references/perf.md) 处理。
3. **真机联调**：iPhone 先用同仓库的 `gktlab-shared-iphone` 取得占用（未安装就自行协调，确保同时只有一名控制者），其他设备按各自方式独占。验收用 `gktlab-replica-compare`。
4. **提审准备**：核对合规项（微信可用 `minigame-dev-helper` 技能的上线流程，若已安装），原版内容过[发布闸门](../gktlab-replica/references/release-gate.md)，整理提审材料清单。提交审核由用户操作，提交前停下确认。

## 边界

- 内存优化的修改权限见 perf.md。
- 在 `docs/platform/<平台>.md` 只追加“交付”小节，不改 adapt 写的约束与导出链路。
- 真机上的胶囊与布局验收也在此做；目标路径默认为全部“基准验收”的路径，由用户可缩小。

## 完成判据

- 目标路径在对应变体列标“真机已验证”，有设备回执与版本标识。
- 包体与内存在预算内，数据已记录；预算未定就标“预算待定”。
- 提审材料清单齐备，提交动作等你确认。
