---
name: gktlab-replica-ship
description: 从冻结的基线派生可发布的变体：写产品方案并改造、换皮、适配目标平台、构建与核对部署版本、真机验证和提审准备。仅在用户点名或 Replica 流程调度时使用。
---

# 交付

技能目录可能是软链接，跨技能的相对链接按本文件的真实路径（`realpath`）解析。

一个**变体**由三项组合而成：产品（商业模式与功能）、目标平台、皮肤，命名为 `<product>-<target>[-<skin>]`，取值见[命名](../main/references/layout.md#命名)。
所有变体共用同一份工程，不另拷工程，也不改基线的默认行为：变体差异只用配置开关，开关关闭时行为与基线相同。

## 开始前

1. 在根目录 `GAP.md` 查记交付风险。确认变体名和依赖切片。无标签或冻结记录就停，仅平台适配可在单条路径放行后提前开始。
2. 读目标平台说明：[微信与抖音小游戏](references/targets/wechat-douyin.md)、[TapTap](references/targets/taptap.md)、[Android 与 iOS](references/targets/mobile-app.md)、[Steam](references/targets/steam.md)、[Web 门户](references/targets/web.md)。把该目标当前的官方限制记进 `docs/platform/<target>.md`，注明文档版本和日期。

## 四项工作

前三项互不依赖，可以并行。派子 agent 分头做时，方案、素材台账、平台记录可以同时写，改 `game/` 和写变体状态要串行。
产品是 `baseline` 时跳过产品方案，皮肤是 `default` 时跳过换皮。三项都到确认点、切片也已冻结，才构建。产品改造或换皮改了界面、文案、素材尺寸，平台适配要复核受影响的路径。

| 工作 | 何时做 | 怎么做 | 确认点 |
|---|---|---|---|
| 产品方案与改造 | 产品不是 `baseline` | [产品](references/product.md) | 方案"已确认"前不改工程 |
| 换皮 | 需要替换原版素材或文案 | [换皮](references/reskin.md) | 素材获批前不替换 |
| 平台适配与打磨 | 每个目标平台 | [平台](references/platform.md) | 打磨须等切片冻结 |
| 构建与部署 | 每次产出可运行包 | [构建](references/build.md) | 上传、提审前确认授权 |

## 路径表

变体状态记在 `docs/replica/variants.tsv`，只由本技能用 `replica variants set` 写：在模拟器或开发者工具里验过构建和布局写"已构建"，真机实测通过写"真机已验证"，并记设备和构建。
用户说"真机跑过了"也不代填，补齐设备和构建号也不行，要本技能自己在真机上验过。退回规则见[变体状态](../main/references/paths.md#状态)，缺口列里的"变体复核"也由本技能处理。

## 交付

在最终交付包上复核布局和性能，构建变化后重验。核对合规，原版内容按[授权表](../main/references/evidence.md#授权)处理，列齐提审材料。有平台上线流程技能（如微信小游戏的 `minigame-dev-helper`）就用。**提交前停下，由用户提交。**

## 常见错误

- 只知道渠道名就预设引擎工程、SDK 或包格式。先确定运行环境（小游戏、App、桌面、网页），再定导出目标。
- 通用模块直接调用渠道 SDK，导致一个平台的 SDK 或存档残留进另一个平台的包。
- 构建成功、开发者工具能打开，被当成真机通过。
- 模拟奖励和真实奖励共用一个账本，或同一有效凭证发奖两次。
