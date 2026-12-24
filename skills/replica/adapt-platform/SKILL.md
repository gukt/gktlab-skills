---
name: gktlab-replica-adapt-platform
description: 把 game/ 做成某个平台的可发布版本：定产品、换皮、适配、构建、真机验证、准备提审材料。仅在用户点名或 Replica 流程调度时使用。
---

# 适配平台

把同一个 `game/` 做成某个平台能发布的产品。随时可以开始，不要求开发先做完。

版本名是 `<product>-<target>[-<skin>]`，取值见[命名](../main/references/layout.md#命名)。
不复制工程。每个平台装哪些功能、开哪些关卡，用一份配置清单决定。
技能目录可能是软链接，跨技能的相对链接按本文件的真实路径（`realpath`）解析。开工先读[通用规则](../main/references/common-rules.md)。

## 开始前

读平台说明：[微信与抖音小游戏](references/targets/wechat-douyin.md)、[TapTap](references/targets/taptap.md)、[Android 与 iOS](references/targets/mobile-app.md)、[Steam](references/targets/steam.md)、[Web 门户](references/targets/web.md)。
现行官方限制记进 `docs/platform/<target>.md`，注明文档版本和日期。

## 四项工作

| 工作 | 什么时候做 | 做法 |
|---|---|---|
| 产品定义 | 和复刻版不同时 | [产品](references/product.md)，用户确认后再改工程 |
| 换皮 | 公开发布前 | [换皮](references/reskin.md)，素材批准前不替换 |
| 平台适配与打磨 | 每个平台 | [平台](references/platform.md) |
| 构建与部署 | 每次出包 | [构建](references/build.md)，上传、提审要授权 |

## 以后加东西

加签到、移植原版新玩法、补当初没做的：按[定这批](../main/SKILL.md#定这批)开一批，直接改 `game/`。
只验受影响的路径和要发包的平台。改了共用规则的，其他平台下次出包时再验。
动了存档结构的，用上一个线上版本的存档试一次升级。
按[工程回归](../main/references/reliability.md)检查异常恢复和重复操作。

## 提审

把[最终包复核](../main/references/reliability.md#最终包复核)并入项目现有发布清单，按平台保留验证结果。

在最终要交的包上验：玩家能进到的内容全部走一遍，不只这一批。开发者工具通过不算，要真机。
检查素材授权（见[授权](../main/references/evidence.md#授权)），备齐材料。
有对应平台的上线技能（如 `minigame-dev-helper`）就用。**提交审核前停下，由用户提交。**

## 记版本

只记实际发出去的包，写在项目 `README.md`：

| 平台版本 | 版本号 | 提交 | 日期 | 存档格式 |
|---|---|---|---|---|

同一提交打标签，如 `iaa-wechat-1.0.0`。要修旧版时从标签开分支。

## 常见错误

- 只知道渠道名就预设引擎、SDK 或包格式。
- 通用模块直接调渠道 SDK，串进别的平台的包。
- 构建成功就当真机通过了。
- 模拟奖励和真实奖励记在同一个账本，或同一凭证发两次奖。

涉及包体、加载时机或内存时，按需调用[资源规划](../plan-resources/SKILL.md)。

涉及运行参数、功能开关或 A/B 分组时，按[远程配置](../main/references/remote-config.md)核对生效时机与存档兼容。
