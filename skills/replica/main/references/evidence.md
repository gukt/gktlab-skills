# 证据

## 等级

| 等级 | 依据 |
|---|---|
| `observed` | 实机观察。单独记录实际启用的分支和运行结果 |
| `code-verified` | 方法附方法体，参数附配置或资源。类名、API 名仅作线索 |
| `derived-from-code` | 仅由代码或数据推导，无实机参照。单列待抽查 |
| `unverified` | 推断或未验证 |

## 已验证与另验

一项验证只证明它自己覆盖的范围。

| 已验证 | 仍需另验 |
|---|---|
| 构建成功 | 画面、玩法 |
| 规则测试或求解通过 | 原版和 Demo 的实机通关 |
| 数据导入 | 机制是否支持 |
| 同状态截图一致 | 交互、动效、过渡 |
| Web 通过 | 小游戏和真机的表现、性能 |
| 预设、跳关、模拟广告或内购 | 自然推进、真实交易 |

缺口留在清单里，不猜测补齐。只有明确批准保留的差异才标"有意差异"。

## 记录字段

每条证据写：

- `source`：original、demo 或 derived。
- `app_version`、真实 `device_group`、`capture_method`、`state`、`action`。
- `file`、`source_time_s`（片内秒数，非负）。
- `claim`、`grade`、`limitations`。

`observed` 必须有真实设备组、采集方式、状态和文件。版本、操作或时间不可得，填"不可得"并在 `limitations` 说明。

- Mac 宽屏不等于 iPhone。镜像采样和录像帧率不能代替原生分辨率、引擎时钟或原始动效参数。
- 采集清单的格式和来源取值见[媒体采集](../../playtest/references/media-capture.md#采集清单)。`original-device` 才计作原版真机覆盖。
- 方法体直接显示的调用记 `code-verified`，据此推测的运行结果记 `derived-from-code`。
