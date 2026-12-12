# 证据等级

每条结论标注等级，不越级下结论。

| 等级 | 含义 |
| --- | --- |
| `observed` | 实机观察到 |
| `code-verified` | 读到方法体、配置或资源，已证实 |
| `derived-from-code` | 仅由代码或数据推导，没有实机参照（例如未试玩的后期关卡界面） |
| `inferred` | 推断 |
| `unverified` | 未验证 |

类名和 API 名只是线索，读到方法体才算 `code-verified`。`derived-from-code` 的界面和表现必须进图鉴并单独标记，登记到风险清单，等待后续实机抽查。

## 每种验证只证明自己的范围

| 做过的事 | 只能证明 | 不能证明 |
| --- | --- | --- |
| 构建或编译通过 | 能构建 | 画面和玩法正确 |
| 规则测试、求解器通关 | 该规则模型下可解 | 原版或 Demo 实机可通关 |
| 数据导入、静态配置存在 | 数据在 | 玩法已支持、原版可进入 |
| 截图一致 | 该状态外观一致 | 交互、动效、过渡正确 |
| Web 通过 | Web 范围 | 小游戏、真机表现与性能 |
| 注入的 fixture、模拟的广告或购买 | 模拟分支 | 原版自然达到同状态、真实交易 |
| 跳关或调试开关下的观察 | 该注入状态下的行为 | 前序关卡自然通关 |

缺口留在清单里，不用猜测补齐。

## 证据记录字段

```yaml
source: original | demo | derived
app_version: ...
device_group: iphone | mac-wide | android-emulator | web
capture_method: ...
level: ...
state: ...
action: ...
file: artifacts/capture/...
source_time_s: 12.4
claim: ...
grade: observed | code-verified | derived-from-code | inferred | unverified
limitations: ...
```

镜像窗口采样像素、录屏帧率不等于手机原生分辨率或引擎内部时钟，不能据此声称取得了原始 tween 参数。
