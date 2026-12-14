# 证据

## 等级

`observed` 实机观察到 · `code-verified` 读到方法体、配置或资源 · `derived-from-code` 仅由代码或数据推导、无实机参照（要单独标记并登记待抽查）· `inferred` 推断 · `unverified` 未验证。

类名和 API 名只是线索，读到方法体才算 `code-verified`。

## 验证只证明自己的范围

- 构建通过只证明能构建，不证明画面与玩法正确。
- 规则测试或求解通关只证明该模型下可解，不证明原版或 Demo 实机可通关。
- 数据已导入只证明数据在，不证明玩法已支持。
- 截图一致只证明该状态外观一致，不证明交互、动效、过渡正确。
- Web 通过只证明 Web，不证明小游戏与真机表现、性能。
- 预设状态、跳关、模拟广告或内购只证明注入或模拟分支，不证明自然推进或真实交易，并要单独标注。

缺口留在清单里，不猜测补齐。只有明确批准保留的差异才标为“有意差异”。

## 记录字段

`source`（original / demo / derived）· `app_version` · `device_group`（按真实来源，Mac 宽屏不是 iPhone）· `capture_method` · `state` · `action` · `file` · `source_time_s` · `claim` · `grade` · `limitations`

镜像窗口采样与录屏帧率不等于手机原生分辨率或引擎时钟，不能据此声称取得了原始动效参数。
