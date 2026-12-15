# 流程编排

从 [gktlab-replica](../SKILL.md) 进入。图中技能名省略 `gktlab-replica-` 前缀。
实线表示执行顺序，虚线表示有条件的依赖。菱形是检查点。

```mermaid
flowchart TD
    setup --> survey
    survey[勘察与工具选型] --> inventory[全量盘点与提取]
    survey --> playtest
    inventory -->|按类交接| implement[implement 共享依赖与样本验证]
    implement -->|同类样本通过| expand[按路径扩展]
    playtest -.-> ui-polish
    expand --> ui-polish
    ui-polish --> freeze{baseline-freeze}
    ui-polish -.-> platform-adapt
    freeze -.-> iaa-design
    iaa-design --> iaa-implement
    freeze -.-> reskin-produce
    iaa-design -.-> reskin-produce
    reskin-produce --> reskin-swap
    platform-adapt --> build
    iaa-implement --> build
    reskin-swap --> build
    build --> platform-polish
    platform-polish --> regression{variant-regression}
```

## 建立基准

1. 新项目先初始化，再勘察。已有项目按[旧表规则](interaction-paths.md#接续旧表)接续，复用有效结果。只要求初始化时停在 `setup`。
2. [勘察](../../survey/SKILL.md)先选工具，按类别全量提取本地可恢复内容。版本和入口明确后，试玩另开会话并行采集。
   已就绪的类别先交给实现。先接共享依赖，按[恢复验证](../../implement/references/extract-assets.md#恢复验证)试跑目标构建，通过后批量接入同类内容。缺项按[分工](interaction-paths.md#缺口交接)补齐。
3. 每条路径达到“基准验收”后，默认进入 [ui-polish](../../ui-polish/SKILL.md)。复用有效证据，补查未覆盖项和受影响项；缺实机证据就交给试玩补采。
4. 按[精修结果](interaction-paths.md#精修)逐条放行。单条放行就能做该路径的平台适配。
   验收范围内全部放行后，核对[整体验收条件](interaction-paths.md#冻结)。通过后执行 `baseline-freeze`。只做 Baseline 到此结束。

## 选择变体

按交付目标选分支。IAA 和换皮都依赖已冻结的版本，两者可以单独做。

- **平台**：SDK、接口封装、导出链路和首批兼容性验证提前做。正式页面适配等该路径放行。
- **IAA**：产品文档经用户确认后再实现。平台层未就绪时可用占位接口，真实接入后补验。
- **换皮**：只换皮时按用户确认的范围生产。素材批准后再替换。
- **IAA 和换皮都做**：先确认产品文档，再并行做 IAA 实现和素材生产。按保留和新增的内容制作。
  替换前核对目标产品的实际引用。尚未实现的页面等接入后补查。

## 验证交付版本

图中的 `build` 汇合本次选中的分支。只做平台适配时，无需等 IAA 或换皮。
内部试跑可以提前做。发布变体要核对冻结版本、目标平台和最终的产品与皮肤配置。

1. 用 `build` 按[产物复用规则](artifacts.md#产物复用)核对构建指纹和产物 SHA。两者均与上次回执一致才复用，否则重新构建。
2. 用 `platform-adapt` 的布局检查验收该包。先做能在本地完成的回归，再用 `platform-polish` 做真机验收。只能在设备验证的项在此补齐。
3. 主入口执行 `variant-regression`，按[组合回归](interaction-paths.md#组合回归)汇总回执。提审和发布遵守[发布闸门](release-gate.md)。

`compare` 和 `build` 在任一阶段都可单独调用。同一工程的构建与检查串行。
