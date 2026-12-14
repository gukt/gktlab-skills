---
name: gktlab-replica-reskin-swap
description: 素材与文案替换落地：把已批准素材经皮肤配置替换进工程，做引用扫描、原版素材退场、结构回归与发布闸门。点名使用。
---

# 素材替换

创建目录或清理前查[公共目录规范](../main/references/artifacts.md)，跳过 `.scratch/`。

**输入**：`gktlab-replica-reskin-produce` 的已批准素材与台账；Baseline 已冻结。
**产出**：皮肤配置、更新后的台账、回归记录、仍含原版内容的清单。

## 做法

1. 经皮肤配置替换，不覆盖原件；Baseline 保留原皮肤。
2. 旧素材标 `superseded` 并写 `replaced_by`；引用扫描无引用后写 `retired_reason`，移入 `art/retired/`；原始文件仍在 `data/extracted/`。
3. 皮肤换完先把该皮肤组合下受影响路径的回归列标“待回归”；用 `gktlab-replica-compare` 做结构比对（文案用文本比对），再查包体与内存变化，通过的改标“已回归”。
4. 平台列倒退到“平台已构建”并写原因；包体、真机与合规由 `gktlab-replica-platform-polish` 重跑。
5. 按 `gktlab-replica-implement` 的 [gallery.md](../implement/references/gallery.md) 同步图鉴，过[发布闸门](../main/references/release-gate.md)，列出仍含原版内容的变体。

## 边界

- 被产品裁剪的素材按配置排除，不从共用工程直接删除。

## 完成判据

- 被替换素材有 `replaced_by`，已退场的不再被引用。
- 仍含原版内容的变体已列出并过闸门。
