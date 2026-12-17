---
name: gktlab-replica-playtest
description: 在真机或模拟器试玩原版，采集截图与录像，按路径登记证据和缺口。默认独立会话。仅在用户点名或 Replica 流程调度时使用。
---

# 试玩与证据

按[工具链记录](../survey/references/tool-selection.md#项目记录)复用和登记工具。

默认与 implement 分会话，只通过[交互路径表](../main/references/interaction-paths.md#分工)交接关键证据。空表或新入口按[首批交接](../main/references/interaction-paths.md#批次与交接)补 ID。保留原片和来源记录。

## 开始前

核对版本、入口和参考范围，真机与模拟器分组。操作期间独占设备，优先用 `gktlab-shared-iphone` 等占用技能，否则自行协调。

按[存档与网络](references/save-data-and-network.md)保留设备配置、存档和远端状态。重置、重装、改网络须有本次授权。

## 试玩与采集

1. 短录验证落盘和解码。从首页[遍历入口和边界](references/test-coverage.md)，收到解锁清单再补条件分支。首轮按 ADR 推进，默认到第 20 关。无关卡时取等价进度或时长。达标后只补缺口。
2. 按[设备](../main/references/media-capture.md#采集目录与设备命名)写入 `data/captures/<device-name>/`。续采先确认设备和批次，更新前按[清单校验](../main/references/media-capture.md#清单校验)用 `--snapshot` 保存独立快照，更新后用 `--previous` 核对。每状态一张关键图，引导、过渡、粒子后台录制。跳关、测试存档和调试开关另标。
3. 记录玩法观察，按实测补充 [GLOSSARY.md](../main/references/glossary/README.md)。有关卡查[关卡](../implement/references/level-data.md)，加速才读[求解](../implement/references/level-solver.md)。
4. 筛图，录像用 [suggest_trim.py](scripts/suggest_trim.py) 取候选，核对后裁剪并留映射。入库前按[清单校验](../main/references/media-capture.md#清单校验)检查新增和改动记录。

## 交接

1. “待采集”和“需补采”另开批次，保留实现和精修进度。追加证据，覆盖完整才标“已采集”。回填[动态触发条件和结果](../main/references/interaction-paths.md#缺口交接)，更新设备采集清单，供[图鉴](../implement/references/gallery.md)读取。
2. 按参考范围分别核对界面、动效、引导、串联路径的证据。分报通关数、单页数、已走路径和缺口。录像须可解析，列出丢失片段。未实测项有代码依据标 `derived-from-code`，其余待查。
3. 按存档与网络规则收尾，[交接](../main/references/interaction-paths.md#批次与交接)后释放设备，通知请求方复查。
