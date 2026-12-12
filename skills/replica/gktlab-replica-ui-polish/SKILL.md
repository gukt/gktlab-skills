---
name: gktlab-replica-ui-polish
description: 界面精修：在布局达标后做动效、过渡、粒子的参数还原与逐页像素级精修，直到与原版同态比较通过。只做 Baseline。点名使用。
---

# 界面精修

**输入**：`gktlab-replica-ui-layout` 的 GAP 清单与实现、reverse 的代码证据。
**产出**：精修后的 Baseline 界面与动效、差异清单、对比报告。
缺实机证据的路径向 playtest 提补采请求，不可一键到达的向 console 请求补预设状态。

## 做法

1. 动效、过渡、粒子：先查原版用了哪些引擎与工具，取代码与资源里的参数，最后才用视频抽帧核对。规则见 [source-animation.md](references/source-animation.md)。
2. 状态对齐后用 `gktlab-replica-compare` 做像素级同态比较，修复 layout 登记的 GAP 与新发现的差异，直到差异清零或你接受。
3. 入口、操作、返回与异常分支逐一验证，不只验静态画面。
4. 通过后在路径表标“基准验收”。

## 边界

- 平台差异不在此处改，见 `gktlab-replica-platform-adapt`。

## 完成判据

- 同设备同状态无损 PNG 比较通过，未过项获用户接受。
- 动效参数有代码或资源依据；仅靠视频估计的标为估计。
- 范围内路径全部“基准验收”时报告，并提示冻结（见 [paths.md](../gktlab-replica/references/paths.md)）。
