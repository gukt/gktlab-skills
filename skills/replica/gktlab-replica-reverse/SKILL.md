---
name: gktlab-replica-reverse
description: 按引擎的代码逆向：从包内元数据、原生代码或 JS 追踪玩法规则、动效参数、界面布局与数据结构，沉淀符号索引与方法体摘录。点名使用。
---

# 代码逆向

**输入**：survey 的引擎结论与取包产物（没有就先用 survey）。
**产出**：`data/original-symbols/`、`docs/research/<game>/` 的方法体摘录与地址表、`tools/` 脚本。

## 原则

- 取包后即可开始，贯穿整个研究，不推迟。
- 读到方法体才算 `code-verified`；IL2CPP 占位 DLL 的空方法体不当实现。
- 先查“画面部件 → 预制体或节点 → 组件或脚本 → 资源 → 触发事件”，再恢复参数。
- 动效先读代码和资源里的原始参数，最后才用视频抽帧验证。
- 逻辑时序（判定时点、输入锁定、状态转换、完成事件）一开始就按代码精确对齐。
- 读到符号、读到实现、实际启用，三者分别记录。

## 按引擎

| 引擎 | 参考 |
| --- | --- |
| Unity IL2CPP | [unity-il2cpp.md](references/unity-il2cpp.md) |
| Unity Mono、Cocos、Godot、微信 JS | [other-engines.md](references/other-engines.md) |

## 沉淀

- 脚本头部写用途、输入、输出、依赖版本。
- 每份产物进 manifest，下次按指纹命中。
- 每条结论写“证据来源 + 方法体或配置位置 + 尚不确定的部分”，并标证据等级。
- 发现的领域概念登记到项目 `GLOSSARY.md`。

## 完成判据

- 关键结论读到方法体，地址与二进制 SHA 可复核。
- 符号索引与脚本可复用。
- 取不到的实现（引擎内部、服务端、远程配置）登记为范围缺口。
