---
name: gktlab-replica-playtest
description: 原版试玩与证据采集：在真机或模拟器上按默认深度推进并遍历首页与周边入口，筛选关键截图、裁剪录像，沉淀玩法洞察，并按交互路径表登记覆盖。默认独立会话运行，与 gktlab-replica-implement 并行时通过交互路径表交接。点名使用。
---

# 试玩与证据

按[项目工具选型](../survey/references/tool-selection.md#项目记录)复用采集工具，首次选用、换版或验证结果变化时更新记录。新增或调整脚本按[项目工具](../main/references/project-tools.md)分组登记。

默认独立会话，与 implement 分开，只通过[CSV 路径表](../main/references/interaction-paths.md#分工)交接。用少量关键证据覆盖代表样本。

1. 核对原版版本、入口和参考范围，按真实来源命名设备组。先读[存档与网络](references/save-data-and-network.md)。操作期间独占设备，优先用 `gktlab-shared-iphone` 等占用技能，否则自行协调。
   默认保留设备配置、存档和远端状态，重置、重装、改网络须有本次授权。
2. 短录验证落盘和解码。从首页[遍历可见入口和边界](references/test-coverage.md)，收到解锁清单再补条件分支。按 ADR 推进，默认到第 20 关，无关卡时取等价进度或时长，达到即结束首轮深度试玩，按缺口回补。
3. 按[采集目录与设备命名](../main/references/media-capture.md#采集目录与设备命名)将原版采集写入 `data/captures/<设备>/`。续采先确认设备目录、已有批次与清单位置。每状态一张关键图，引导、过渡、粒子后台录制。跳关、测试存档和调试开关另标。
4. 边玩边记洞察，新机制按实机表现补 [GLOSSARY.md](../main/references/glossary/README.md)。有关卡查[关卡](../implement/references/level-data.md)，加速才读[求解](../implement/references/level-solver.md)。
5. 筛图，录像用 [suggest_trim.py](scripts/suggest_trim.py) 取候选，核对后裁剪并留映射。入库前用 [check_capture_manifest.py](scripts/check_capture_manifest.py) 校验设备清单。
6. “待采集”和“需补采”单独开批，只补缺项，保留实现和精修进度。追加证据，覆盖完整才标“已采集”。回填[动态触发条件和结果](../main/references/interaction-paths.md#缺口交接)，按需更新已有[图鉴](../implement/references/gallery.md)。
7. 按参考范围分别核对界面、动效、引导、串联路径的证据。分报通关数、单页数、已走路径和缺口。录像须可解析，列出丢失片段。未实测项有代码依据标 `derived-from-code`，其余待查。
8. 按存档与网络规则收尾，[交接](../main/references/interaction-paths.md#批次与交接)后释放设备，通知请求方复查。
