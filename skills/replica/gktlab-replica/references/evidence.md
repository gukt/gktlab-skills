# 证据

## 等级

| 等级 | 含义 |
| --- | --- |
| `observed` | 实机观察到 |
| `code-verified` | 读到方法体、配置或资源 |
| `derived-from-code` | 仅由代码或数据推导，没有实机参照 |
| `inferred` | 推断 |
| `unverified` | 未验证 |

类名和 API 名只是线索，读到方法体才算 `code-verified`。`derived-from-code` 要单独标记并登记为待实机抽查。

## 验证只证明自己的范围

| 做过的事 | 只证明 | 不证明 |
| --- | --- | --- |
| 构建通过 | 能构建 | 画面与玩法正确 |
| 规则测试、求解通关 | 该模型下可解 | 原版或 Demo 实机可通关 |
| 数据已导入 | 数据在 | 玩法已支持、原版可进入 |
| 截图一致 | 该状态外观一致 | 交互、动效、过渡正确 |
| Web 通过 | Web 范围 | 小游戏与真机表现、性能 |
| 注入 fixture、跳关、模拟广告或内购 | 注入或模拟分支 | 自然推进、真实交易 |

缺口留在清单里，不猜测补齐。跳关、调试注入、测试存档的证据单独标注。

## 记录字段

```yaml
source: original | demo | derived
app_version:
device_group: iphone | mac-wide | android-emulator | web   # 按真实来源，Mac 宽屏不是 iPhone
capture_method:
state:
action:
file:
source_time_s:
claim:
grade:
limitations:
```

镜像窗口采样和录屏帧率不等于手机原生分辨率或引擎时钟，不能据此声称取得了原始动效参数。
