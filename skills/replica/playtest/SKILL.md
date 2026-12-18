---
name: gktlab-replica-playtest
description: 在真机或模拟器试玩原版，采集截图与录像，按路径登记证据和缺口。默认独立会话。仅在用户点名或 Replica 流程调度时使用。
---

# 试玩与证据

默认与 implement 分会话，只通过[路径表](../main/references/interaction-paths.md#批次与交接)交接。空表或新入口先补 ID。保留原片和来源记录。

## 开始前

- 按[版本一致](../main/references/workflow.md#共用约定)核对包与实机，补采和单独调用同样适用。再核对入口和参考范围，真机与模拟器分组。
- 操作期间独占设备，优先用 `gktlab-shared-iphone`。
- 按[存档与网络](references/save-data-and-network.md)保留设备配置、存档和远端状态。重置、重装、改网络须有本次授权。

## 步骤

1. 短录验证落盘和解码。从首页[遍历入口和边界](references/exploration.md)，收到解锁清单后补条件分支。首轮按 ADR 约定的参考范围推进，达标后只补缺口。
2. 按[媒体采集](references/media-capture.md)写入 `data/captures/<设备>/`。续采前先存清单快照，更新后核对。每个状态一张关键图，引导、过渡、粒子后台录制。跳关、测试存档、调试开关另标。
3. 记录玩法观察，按实测补 `GLOSSARY.md`。有关卡的游戏参考[关卡数据](../implement/references/level-data.md)，需要加速才读[求解](../implement/references/level-solver.md)。
4. 筛图，裁剪录像并留映射，入库前校验新增和改动的清单记录。

## 交接

1. "待采集"和"需补采"另开批次，保留实现和精修进度。追加证据，覆盖完整才标"已采集"，回填触发条件和结果。
2. 分别核对界面、动效、引导、串联路径。分报通关数、单页数、已走路径和缺口。录像须可解析，列出丢失片段。未实测但有代码依据的标 `derived-from-code`。
3. 按存档与网络规则收尾，释放设备，通知请求方复查。
