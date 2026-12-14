---
name: gktlab-replica-implement
description: 按约定范围实现 Baseline，逐条验收玩法、关卡、界面和动效。维护图鉴和调试控制台。不操作真机。点名使用。
---

# 复刻工程

用 `docs/adr/` 里已确认的引擎，按范围决策实现 Baseline。

沿用项目 `GLOSSARY.md`。首次引入关卡工具时，只补已启用的能力。见[术语维护](../main/references/glossary/README.md)。

**输入**：`gktlab-replica-survey` 的取包与可读性结论、项目的[交互路径表](../main/references/interaction-paths.md#分工)。`docs/adr/` 里要有素材授权记录，没有就先问用户。`gktlab-replica-playtest` 的实机证据到了就用，没到就先做代码和配置里已经写明的部分。
**产出**：Baseline 工程 `game/`、`data/extracted/`、图鉴、代码证据、机制清单、调试控制台。

## 顺序

1. 提取素材，见 [extract-assets.md](references/extract-assets.md)。第一批导出后，立即建图鉴，见 [gallery.md](references/gallery.md)。
2. 游戏有关卡时，接着提取关卡原始数据，见 [extract-levels.md](references/extract-levels.md)。与素材共用同一次解包。
3. 追代码证据和解锁清单，见 [reverse.md](references/reverse.md)。可与第 1、2 步同时做。解锁清单每增加一批，就把对应交互路径写进交互路径表，只初始化新行，保留已有采集结果，并告诉用户：可以在另一个会话启动 `gktlab-replica-playtest` 采集。
4. 玩法按 [mechanics.md](references/mechanics.md) 对齐。有关卡时，按 [levels.md](references/levels.md) 接入实现范围内的关卡。
5. 实现已确认交互路径上的页面、玩法和动效。页面见 [ui.md](references/ui.md)，动效见 [effects.md](references/effects.md)。同一阶段建调试控制台，见 [console.md](references/console.md)。

## 单条验收

只检查当前路径。页面可进入、可操作、可返回后，在实现列标“已实现”。

- **界面**：逐页核对位置、尺寸、颜色、字体和动效。按 ADR 容差统计，适用项通过率至少 95%。未通过项写入 `docs/replica/gaps.md`。
- **玩法**：该路径涉及的每条规则都要与原版方法体或配置一致。涉及关卡时验证对应关卡。
- **控制台**：能一键到达。确受原版或平台限制时，记录原因并核对实际进入方式。

适用项都通过后，在实现列标“基准验收”。其他路径未完成不影响本条。
全部机制、关卡计数和控制台覆盖在[冻结前](../main/references/interaction-paths.md#冻结)统一核对。非研究构建不得包含控制台。

## 边界

- 95% 是基准验收的界面门槛。通过后交给 `gktlab-replica-ui-polish` 逐条检查。
- 安全区、胶囊、控件迁移，交给 `gktlab-replica-platform-adapt`。
- 广告、内购、远程配置还没接入时，页面和本地逻辑仍做完整。真实广告由 `gktlab-replica-iaa-implement` 接入。
- 本技能不操作真机或模拟器。交互路径缺实机证据时，在实现列附“需补采”和缺口，并告诉用户：可以在另一个会话启动 `gktlab-replica-playtest` 补采。然后继续做不依赖这份证据的部分。
- 证据补不到时，就从代码推导，标 `derived-from-code`，写进 `docs/replica/risks.md`。
