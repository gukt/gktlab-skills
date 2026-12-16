# 工作流程

[gktlab-replica](../SKILL.md) 按[流程图](../../README.md#流程图)调度。同一工程的构建与检查串行，`gktlab-replica-build`、`gktlab-replica-compare` 随时可单独调用。

## 建立基线

| 时机 | 动作 |
|---|---|
| 新项目 / 接续 | 新项目先运行 gktlab-replica-setup，再运行 gktlab-replica-survey。仅要求初始化时，完成初始化即停。接续按[旧表规则](interaction-paths.md#接续旧表)复用有效结果。 |
| [gktlab-replica-survey](../../survey/SKILL.md) | 先查[项目工具选型](../../survey/references/tool-selection.md#项目记录)，试读后更新 `docs/replica/toolchain.md`。单项勘察和完整流程都按[试玩选择](#试玩选择)调度。试玩选择不影响盘点和提取的顺序。 |
| [全量盘点](../../survey/references/data-inventory.md#全量盘点) | 复用有效清单，补齐全部授权范围和已知缺口。仅盘点时交接后停止。 |
| [全量提取](../../survey/references/data-extraction.md#全量提取) | 清单与缺口齐备后，按清单提取本地可恢复内容，按资源类别交接。提取启动后立即按[图鉴选择](#图鉴选择)询问是否并行开发图鉴。图片、音频、配置等各自核对完即可交接。单独调用 gktlab-replica-survey 时交接完即停。 |
| 某一资源类别就绪 | gktlab-replica-implement 先接共享依赖。目标构建通过[样本验证](../../implement/references/asset-integration.md#恢复验证)后批量接入同一类别的资源，按路径扩展。[缺口另交接](interaction-paths.md#缺口交接)。 |
| 单条基准验收 | 默认进入 [gktlab-replica-ui-polish](../../ui-polish/SKILL.md)。复用有效证据，补查遗漏和受影响项，缺实机证据交 gktlab-replica-playtest。 |
| 范围内全部[放行](interaction-paths.md#精修) | 核对[冻结条件](interaction-paths.md#冻结)，通过后执行 `baseline-freeze`。只做 Baseline 到此停。 |

### 试玩选择

确认原版版本和启动入口后，立即提醒并询问一次：“现在可以边盘点边试玩。要立即开始试玩吗？”已有明确决定就沿用。主入口与 gktlab-replica-survey 共用同一次询问。

用户同意后另开会话，让 gktlab-replica-playtest 与盘点并行。用户暂缓或尚未答复时，按原范围继续工作，不启动试玩。

### 图鉴选择

全量提取启动后、进入 gktlab-replica-implement 前，询问一次：“现在可以并行开发本机图鉴，边提取边接入资源。要立即开始吗？”主入口与 gktlab-replica-survey 共用同一次询问，已有明确决定就沿用。用户暂缓或尚未答复时，按原范围继续提取与实现。

用户同意后另开会话，按[图鉴规范](../../implement/references/gallery.md)开发或更新项目图鉴。先读取盘点清单，逐批接入已提取的资源与证据，完成的资源类别增量同步。图鉴开发与提取、实现并行，彼此无需等待。单项勘察也适用，图鉴范围以用户选择为准。

## 选择变体

只做目标分支。内部试跑可提前。

- gktlab-replica-platform-adapt 可先做 SDK、接口封装、导出和首批兼容验证。每条路径放行后即可单独适配。
- IAA、换皮均须基线冻结，可分别执行。gktlab-replica-iaa-design 文档经用户确认才进 gktlab-replica-iaa-implement。平台未就绪可占位，接入后补验。
- gktlab-replica-reskin-produce 按用户确认范围生产。素材批准后，gktlab-replica-reskin-swap 核对目标产品的实际引用再替换。页面尚未实现时，接入后补查。
- 同做 IAA 和换皮时，先由用户确认产品文档。之后 IAA 实现与素材生产并行，素材只覆盖保留和新增内容。

## 验证交付版本

1. 发布变体核对冻结版本、目标平台和最终产品、皮肤配置。所选分支汇合后由 [gktlab-replica-build](../../build/SKILL.md) 核对指纹和产物 SHA，均匹配才复用，否则重建。
2. gktlab-replica-platform-adapt 验该包布局，本地可做的回归先做，gktlab-replica-platform-polish 真机验收并补齐设备专属项。
3. 主入口汇总[组合回归](interaction-paths.md#组合回归)回执，执行 `variant-regression`。提审和发布遵守[发布门禁](release-gate.md)。

## 阶段收尾

涉及工具变更时，按[项目工具](project-tools.md)更新两级 README，检查登记、依赖和替代方案。报告待退役项与未解除的依赖。

独立验证原型和临时任务同时按[收尾与退出](prototypes.md#收尾与退出)更新任务状态。原型完成时明确保留回归、转入正式实现或清理退出，登记外部引用及未解决的退出条件。

全量盘点、全量提取、代表样本验证、路径验收及其他关键步骤结束时，均简报以下内容。单项调用同样适用。

- 完成状态及证据入口。批量遍历完成、可用格式导出、字段或方法恢复、工程验证分别说明。
- 未完成项及影响。已保留原始数据的转换失败项仍登记为缺口。
- 推荐的下一项具体任务、对应技能全名或普通工作节点、交付物及必要前置条件。
- 授权范围内可继续的工作直接推进。范围外的建议写清停止点，沿用用户对试玩、图鉴等已作决定。

全量提取后，先按影响排定剩余恢复任务。已就绪类别可交给 gktlab-replica-implement 验证代表样本。目标引擎或平台未定时，先补技术决定。用独立状态记录各类别，避免以原始数据保存成功替代可用资源恢复完成。
