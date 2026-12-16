# 证据

## 等级

| 等级 | 依据 |
|---|---|
| `observed` | 实机观察，单独记录实际启用分支和运行结果 |
| `code-verified` | 方法附方法体，参数附配置或资源。类名、API 名仅作线索 |
| `derived-from-code` | 仅由代码或数据推导，无实机参照。单列待抽查 |
| `inferred` / `unverified` | 推断 / 未验证 |

## 验证范围

| 已验证 | 另验 |
|---|---|
| 构建成功 | 画面、玩法 |
| 规则测试或求解通过（限该模型） | 原版与 Demo 实机通关 |
| 数据导入 | 机制支持 |
| 同态截图一致 | 交互、动效、过渡 |
| Web 通过 | 小游戏及真机表现、性能 |
| 预设、跳关、模拟广告或内购（单独标注对应分支） | 自然推进、真实交易 |

缺口留清单，不猜测补齐。仅明确批准保留的差异标“有意差异”。

## 记录字段

[records evidence](cli.md#记录) 核对 JSON。记录 `source`（original / demo / derived）、`app_version`、真实 `device_group`、`capture_method`、`state`、`action`、`file`、`source_time_s`、`claim`、`grade`、`limitations`。

`observed` 须填真实设备组、采集方式、状态和文件。时间用非负秒数。版本、操作或时间不可得或不适用时，填“不可得”或“不适用”，在 `limitations` 说明。

Mac 宽屏不作 iPhone。镜像采样和录像帧率不能代替原生分辨率、引擎时钟或原始动效参数。

## 从采集清单引用

| 采集清单 | 证据记录 |
|---|---|
| original-device、original-reference | source 为 original，仅前者计原版真机覆盖 |
| project-device、project-web、project-editor | source 为 demo，保留环境与限制 |
| captureMethod、device | capture_method、按实际来源确定的 device_group |
| file、state、limitations | file 按设备目录解析，状态和限制沿用 |

保留清单引用。capturedAt 是采集时间，source_time_s 是片内秒数。derived 表示派生证据。方法体直接显示的调用可记 code-verified，据此推测的运行结果记 derived-from-code。
