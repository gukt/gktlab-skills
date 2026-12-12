---
name: gktlab-replica-implement
description: 复刻工程：survey 之后用 Unity 或 Cocos 做完整 Baseline，含素材与关卡提取、图鉴、代码与玩法对齐、全量关卡、界面与动效、调试控制台。点名使用。只做 Baseline。
---

# 复刻工程

用范围 ADR 里已确认的引擎，做完整 Baseline 工程。

**输入**：survey 的取包与可读性结论、路径表。素材授权已写入 ADR；没有就先问用户。playtest 的实机证据随到随用。
**产出**：Baseline 工程、`data/extracted/`、图鉴、代码证据、机制清单、调试控制台。

## 顺序

1. 提取素材，见 [extract-assets.md](references/extract-assets.md)。第一批导出后立即建图鉴，见 [gallery.md](references/gallery.md)。
2. 游戏有关卡时，接着提取关卡原始数据，见 [extract-levels.md](references/extract-levels.md)。与素材共用同一次解包。
3. 追代码证据和解锁清单，见 [reverse.md](references/reverse.md)。可与第 1、2 步并行。清单增量交给 playtest。
4. 玩法按 [mechanics.md](references/mechanics.md) 对齐。有关卡时按 [levels.md](references/levels.md) 接入全量关卡。
5. 实现已确认路径上的页面、玩法和动效。页面见 [ui.md](references/ui.md)，动效见 [effects.md](references/effects.md)。本阶段建调试控制台，见 [console.md](references/console.md)。

## 验收

- 已确认路径经过的页面都在，可进入、可操作、可返回。页面进工程后，路径标“已实现”。
- 界面布局与效果对齐原版，约 95%。未过项登记 GAP。
- 玩法机制 100% 对齐原版：清单里每条规则都追到方法体或配置。
- 有关卡时，原版全量关卡能加载、能玩，计数对账通过。
- 范围内路径可一键到达。非研究构建中没有控制台。
- 上列都通过后，路径标“基准验收”。

## 边界

- 安全区、胶囊、控件迁移交给 platform-adapt。
- 广告、内购、远程配置未接入时，页面和本地逻辑仍做完整。
- 缺实机证据向 playtest 补采。补不到的标 `derived-from-code`，写入风险清单。
