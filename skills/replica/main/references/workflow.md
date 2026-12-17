# 工作流程

[gktlab-replica](../SKILL.md) 按本页调度，[流程图](../../README.md#流程图)供导航。同一工程的构建与检查串行，`gktlab-replica-build`、`gktlab-replica-compare` 随时可单独调用。

## 建立基线

| 时机 | 动作 |
|---|---|
| 新项目 / 接续 | 新项目先 setup，再 survey。只做初始化时在 setup 后停止。接续按[旧表规则](interaction-paths.md#接续旧表)复用有效结果。 |
| [gktlab-replica-survey](../../survey/SKILL.md) | 只读检查报告后停止。其余按[并行选择](#并行选择)安排试玩。 |
| [全量盘点](../../survey/references/data-inventory.md#全量盘点) | 复用有效清单，补齐全部授权范围和已知缺口。仅盘点时交接后停止。 |
| [全量提取](../../survey/references/data-extraction.md#全量提取) | 清单和缺口齐备后提取。逐类核对并交接，按需[查看图鉴](#图鉴)，单独勘察到此停。 |
| 某一资源类别就绪 | gktlab-replica-implement 先接共享依赖。目标构建通过[样本验证](../../implement/references/asset-integration.md#恢复验证)后批量接入同一类别的资源，按路径扩展。[缺口另交接](interaction-paths.md#缺口交接)。 |
| 单条基准验收 | 默认进入 [gktlab-replica-ui-polish](../../ui-polish/SKILL.md)。复用有效证据，补查遗漏和受影响项，缺实机证据交 gktlab-replica-playtest。 |
| 范围内全部[放行](interaction-paths.md#精修) | 主入口按[冻结规则](interaction-paths.md#冻结)复核，全部通过才打标签。`check-freeze` 只校验。仅做基线时到此停。 |

## 并行选择

只读检查跳过本节。仅盘点可询问试玩，交接清单后停止，不进入提取。主入口和单项勘察沿用同一份试玩决定，只问一次。同意后另开试玩会话，暂缓或未答复时只推进原任务。

| 时机 | 询问 | 同意后 |
|---|---|---|
| 刚确认原版版本和启动入口 | 现在可以边盘点边试玩。要立即开始试玩吗？ | gktlab-replica-playtest 与盘点并行 |

## 图鉴

新项目复用 $gktlab-art-studio 的[内置图鉴](../../implement/references/gallery.md)。提取交付已校验的对象索引，试玩交付设备采集清单。任一来源就绪即可按需查看，无需询问是否开发图鉴或另开会话。提取、实现和路径验收均无需等待图鉴。

只读检查和仅盘点沿用原停止点。查看图鉴不授权试玩、采集、初始化制作配置或建单。存量项目沿用现有入口，另有迁移要求时再切换。

## 选择变体

只做目标分支。内部试跑可提前。

- gktlab-replica-platform-adapt 可先做 SDK、接口封装、导出和首批兼容验证。每条路径放行后即可单独适配。
- IAA、换皮均须基线冻结，可分别执行。gktlab-replica-iaa-design 文档经用户确认才进 gktlab-replica-iaa-implement。平台未就绪可占位，接入后补验。
- gktlab-replica-reskin-produce 按用户确认范围生产。素材批准后，gktlab-replica-reskin-swap 核对目标产品的实际引用再替换。页面尚未实现时，接入后补查。
- 同做 IAA 和换皮时，先由用户确认产品文档。之后 IAA 实现与素材生产并行，素材只覆盖保留和新增内容。

## 验证交付版本

1. 发布变体核对冻结版本、目标平台和最终产品、皮肤配置。所选分支汇合后由 [gktlab-replica-build](../../build/SKILL.md) 核对指纹和产物 SHA，均匹配才复用，否则重建。
2. gktlab-replica-platform-adapt 复核交付包布局。组合、指纹、产物 SHA、环境与覆盖一致才复用已有结论。变化后重验。本地可做的回归先做，gktlab-replica-platform-polish 真机验收并补齐设备专属项。
3. 主入口按[组合回归](interaction-paths.md#组合回归)核对各分支回执，逐条更新路径表。按[发布门禁](release-gate.md)分别核对内容风险和对外操作授权。

## 阶段收尾

涉及工具变更时，按[项目工具](project-tools.md)更新两级 README，检查登记、依赖和替代方案。报告待退役项与未解除的依赖。

独立验证原型和临时任务同时按[收尾与退出](prototypes.md#收尾与退出)更新任务状态。原型完成时明确保留回归、转入正式实现或清理退出，登记外部引用及未解决的退出条件。

盘点、提取、样本验证和路径验收等关键步骤结束时，单项调用也要简报。

- 给出运行入口、验收结果和证据。按类别分报遍历、导出、字段或方法恢复、工程验证。
- 列明未覆盖项、影响和待定发布范围。原件已保存但转换失败的仍记缺口。
- 推荐下一项任务，写明技能全名或工作步骤、交付物与前置条件。授权内直接继续，范围外注明停止点。

提取后按影响安排恢复任务。全流程中，目标引擎或平台未定时先补决策，再交 implement 验证代表样本。
