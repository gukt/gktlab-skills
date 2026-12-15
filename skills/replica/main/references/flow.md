# 流程编排

[主入口](../SKILL.md)按路径调度。[流程图](../../README.md#流程图)与下文省略 `gktlab-replica-`。同一工程的构建与检查串行，`build`、`compare` 随时可单独调用。

## 建立基准

| 时机 | 动作 |
|---|---|
| 新项目 / 接续 | 新项目先 setup 再 survey。只要求初始化就停在 setup。接续按[旧表规则](interaction-paths.md#接续旧表)复用有效结果。 |
| [survey](../../survey/SKILL.md) | 单项勘察和完整流程都按[试玩选择](#试玩选择)调度。只做勘察时，交接清单与缺口后停止。 |
| 类别就绪 | implement 先接共享依赖。目标构建通过[样本验证](../../implement/references/extract-assets.md#恢复验证)后批量接入同类内容，按路径扩展。[缺口另交接](interaction-paths.md#缺口交接)。 |
| 单条基准验收 | 默认进入 [ui-polish](../../ui-polish/SKILL.md)。复用有效证据，补查遗漏和受影响项，缺实机证据交 playtest。 |
| 范围内全部[放行](interaction-paths.md#精修) | 核对[冻结条件](interaction-paths.md#冻结)，通过后执行 `baseline-freeze`。只做 Baseline 到此停。 |

### 试玩选择

确认原版版本和启动入口后，立即提醒并询问一次：“现在可以边盘点边试玩。要立即开始试玩吗？”已有明确决定就沿用。主入口与 survey 共用同一次询问。

用户同意后另开会话，让 playtest 与盘点并行。用户暂缓或尚未答复时，继续盘点，不启动试玩。

## 选择变体

只做目标分支。内部试跑可提前。

- platform-adapt 可先做 SDK、接口封装、导出和首批兼容验证。每条路径放行后即可单独适配。
- IAA、换皮均须基准冻结，可分别执行。iaa-design 文档经用户确认才进 iaa-implement。平台未就绪可占位，接入后补验。
- reskin-produce 按用户确认范围生产。素材批准后，reskin-swap 核对目标产品的实际引用再替换。页面尚未实现时，接入后补查。
- 同做 IAA 和换皮时，先由用户确认产品文档。之后 IAA 实现与素材生产并行，素材只覆盖保留和新增内容。

## 验证交付版本

1. 发布变体核对冻结版本、目标平台和最终产品、皮肤配置。所选分支汇合后由 [build](../../build/SKILL.md) 核对指纹和产物 SHA，均匹配才复用，否则重建。
2. platform-adapt 验该包布局，本地可做的回归先做，platform-polish 真机验收并补齐设备专属项。
3. 主入口汇总[组合回归](interaction-paths.md#组合回归)回执，执行 `variant-regression`。提审和发布遵守[发布闸门](release-gate.md)。
