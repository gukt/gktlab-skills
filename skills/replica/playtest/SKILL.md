---
name: gktlab-replica-playtest
description: 原版试玩与证据采集：在真机或模拟器上按默认深度推进并遍历首页与周边入口，筛选关键截图、裁剪录像，沉淀玩法洞察，并按交互路径表登记覆盖。默认独立会话运行，与 gktlab-replica-implement 并行时通过交互路径表交接。点名使用。
---

# 试玩与证据

目标：用尽量少而关键的证据，覆盖典型界面、动效、引导和串联交互路径。试玩只覆盖代表样本，其余由代码推导（`derived-from-code`），不靠硬玩。

默认在独立会话里运行，不与 `gktlab-replica-implement` 共用会话。交接只靠交互路径表，不靠聊天记忆。真机或模拟器由本技能独占。

沿用项目 `GLOSSARY.md`。首次确认新机制时，按实机行为补项目用语。见[术语维护](../main/references/glossary/README.md)。

**输入**：`gktlab-replica-survey` 的结论、交互路径表、参考范围、`gktlab-replica-implement` 的解锁清单。按[交互路径表分工](../main/references/interaction-paths.md#分工)处理采集列的“待采集”和实现、精修列的“需补采”。
入库前按[采集清单](../main/references/media.md#采集清单)填写批次 `manifest.json`，运行 [check_capture_manifest.py](scripts/check_capture_manifest.py) 校验。

**产出**：`artifacts/captures/<批次>/{screenshots,videos,clips,receipts}/`、洞察笔记、交互路径表的采集列和证据列。

## 做法

1. 定采集边界，设备组按真实来源命名。共享真机先取得占用（有 `gktlab-shared-iphone` 之类的占用技能就用，没有就自行协调）；开始操作前读 [save-and-network.md](references/save-and-network.md)。
2. 先录一小段，确认能保存和解码。
3. 试玩分深度与广度：**深度**按 ADR 的试玩深度推进（默认第 20 关；没有关卡就取等价的进度节点或时长），达到即首轮结束，缺口出现再回补；**广度**从首页出发遍历所有可见入口，见 [coverage-and-flows.md](references/coverage-and-flows.md)。
4. 按交互路径表采集：每个状态一张关键截图；引导、过渡、粒子用后台录制。每条证据带来源、状态、操作、时间点。规则见 [media.md](../main/references/media.md)。
5. 采完做一轮筛选与精简：截图去冗余，视频裁头尾（先跑 `scripts/suggest_trim.py` 取候选再核对），精简片带起止点与映射。
6. 交互路径与边界覆盖：[coverage-and-flows.md](references/coverage-and-flows.md)，分别登记已走交互路径、单页证据、缺口。
7. 洞察边玩边记。游戏有关卡时，推关与求解见 `gktlab-replica-implement` 的 [levels.md](../implement/references/levels.md) 和 [solver.md](../implement/references/solver.md)。
8. 每批试玩证据按 `gktlab-replica-implement` 的 [gallery.md](../implement/references/gallery.md) 增量入库，自己继续试玩；按批交接给 `gktlab-replica-implement`，内容见 [interaction-paths.md](../main/references/interaction-paths.md)。
9. **补采**：对“待采集”和“需补采”单独开批。只补缺失内容，筛选入库后追加证据。覆盖完整才标“已采集”。保留实现和精修进度。按[批次与交接](../main/references/interaction-paths.md#批次与交接)通知请求方复查。
10. 收尾按 [save-and-network.md](references/save-and-network.md)。

## 边界

- 默认保持设备配置、存档与远端状态；重置、重装、改网络只按 save-and-network.md 中本次授权执行。
- 跳关、测试存档、调试开关的证据单独标注。

## 完成判据

- 参考范围内的界面、动效、引导、串联交互路径分别核对证据；通关数、单页数、交互路径覆盖分开报告，缺口列明。
- 录像可解析，丢失片段如实报告。
- 每条证据有设备组、状态、操作、时间点和限制。
- 截图已筛选，精简片有起止点与映射。
