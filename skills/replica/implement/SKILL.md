---
name: gktlab-replica-implement
description: 复刻工程：gktlab-replica-survey 之后用 Unity 或 Cocos 做完整 Baseline，含素材与关卡提取、图鉴、代码与玩法对齐、全量关卡、界面与动效、调试控制台。不操作真机；缺实机证据时在交互路径表标待采集，请用户另开会话启动 gktlab-replica-playtest。点名使用。只做 Baseline。
---

# 复刻工程

用 `docs/adr/` 里已确认的引擎，做完整 Baseline 工程。

沿用项目 `GLOSSARY.md`。首次引入关卡工具时，只补已启用的能力。见[术语维护](../main/references/glossary/README.md)。

**输入**：`gktlab-replica-survey` 的取包与可读性结论、交互路径表 `docs/replica/interaction-paths.md`。`docs/adr/` 里要有素材授权记录，没有就先问用户。`gktlab-replica-playtest` 的实机证据到了就用，没到就先做代码和配置里已经写明的部分。
**产出**：Baseline 工程 `game/`、`data/extracted/`、图鉴、代码证据、机制清单、调试控制台。

## 顺序

1. 提取素材，见 [extract-assets.md](references/extract-assets.md)。第一批导出后，立即建图鉴，见 [gallery.md](references/gallery.md)。
2. 游戏有关卡时，接着提取关卡原始数据，见 [extract-levels.md](references/extract-levels.md)。与素材共用同一次解包。
3. 追代码证据和解锁清单，见 [reverse.md](references/reverse.md)。可与第 1、2 步同时做。解锁清单每增加一批，就把对应交互路径写进交互路径表，状态标“待采集”，并告诉用户：可以在另一个会话启动 `gktlab-replica-playtest` 采集。
4. 玩法按 [mechanics.md](references/mechanics.md) 对齐。有关卡时，按 [levels.md](references/levels.md) 接入全量关卡。
5. 实现已确认交互路径上的页面、玩法和动效。页面见 [ui.md](references/ui.md)，动效见 [effects.md](references/effects.md)。同一阶段建调试控制台，见 [console.md](references/console.md)。

## 验收

每条验收都有数得清的分母。

- **页面齐全**：交互路径表里已确认的交互路径，经过的每个页面都在工程里，可进入、可操作、可返回。满足后，该交互路径标“已实现”。
- **界面与效果对齐 95%**：分母是已确认交互路径经过的每个页面的清单项，每页的清单项包括位置、尺寸、颜色、字体、动效。在 `docs/adr/` 记录的容差内与原版一致，才算通过。通过项占比达到 95%，才算达标。没达标的项，逐条写进 `docs/replica/gaps.md`。
- **玩法 100% 对齐**：分母是机制清单里的每条规则。每条规则都要读到原版方法体或配置，工程里的实现与它逐条一致。没有遗漏的规则，没有未解释的规则。
- **关卡全量**：有关卡时，原版全部关卡能加载、能玩，计数对账通过。
- **控制台**：范围内交互路径都能一键到达。非研究构建里没有控制台。

以上全部通过后，交互路径标“基准验收”。

## 边界

- 95% 之外的像素级精修是可选的，由用户决定做不做，见 `gktlab-replica-ui-polish`。这里不做。
- 安全区、胶囊、控件迁移，交给 `gktlab-replica-platform-adapt`。
- 广告、内购、远程配置还没接入时，页面和本地逻辑仍做完整。真实广告由 `gktlab-replica-iaa-implement` 接入。
- 本技能不操作真机或模拟器。交互路径缺实机证据时，在交互路径表对应行标“待采集”，“证据”列写明缺什么，并告诉用户：可以在另一个会话启动 `gktlab-replica-playtest` 补采。然后继续做不依赖这份证据的部分。
- 证据补不到时，就从代码推导，标 `derived-from-code`，写进 `docs/replica/risks.md`。
