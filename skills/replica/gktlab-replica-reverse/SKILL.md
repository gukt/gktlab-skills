---
name: gktlab-replica-reverse
description: 复刻中的按引擎代码逆向：从包内元数据、原生代码或 JS 追踪玩法规则、动效参数和数据结构，沉淀可复用的符号索引与方法体摘录。仅在用户明确点名（如 `$gktlab-replica-reverse`、"用 gktlab-replica-reverse"）时使用。
---

# 代码逆向（reverse）

M0 取包后即可开始定位，M1 遇到新机制时逐步验证，M2–M4 按需继续；阶段安排见 [里程碑](../gktlab-replica/references/milestones.md)。

目标：把"类名线索"追到"方法体证据"，并把中间产物沉淀成可复用资产，不是分析一次就丢。

只在用户点名时启用。survey 已给出引擎和取包产物；没有就先用 `gktlab-replica-survey`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 原则

- 类名、API 名只是线索，**读到方法体才算 `code-verified`**。IL2CPP 占位 DLL 的空方法体不当实现。
- 先查"画面部件 → 预制体/节点 → 组件/脚本 → 资源 → 触发事件"的链条，再恢复参数。
- 动效和过渡**先读代码和资源里的原始参数**，最后才用真机视频抽帧辅助验证。
- 逻辑时序（判定时点、输入锁定、状态转换、完成事件）从第一阶段就按代码精确对齐，不推迟到视觉阶段。

## 按引擎

| 引擎 | 参考 |
| --- | --- |
| Unity IL2CPP | [references/unity-il2cpp.md](references/unity-il2cpp.md) |
| Unity Mono / Cocos / Godot / 微信 JS | [references/other-engines.md](references/other-engines.md) |

## 沉淀（可复用，不提交）

- 符号索引放 `data/original-symbols/`，方法体摘录与地址表放 `docs/research/<game>/` 的文本文档。
- 脚本放 `tools/`，每个脚本头部写用途、输入、输出、依赖版本。
- 每份产物进 manifest（`produced_by`、`inputs` 含 SHA、工具版本）；下次先按指纹命中。
- 每条结论写成"证据来源 + 方法体或配置位置 + 尚不确定的部分"，并标证据等级。

## 完成判据

- 关键结论读到方法体，地址与二进制 SHA 可复核。
- 符号索引与脚本可被下次复用，命中指纹时不重做。
- 未能取得的实现（引擎内部、服务端、远程配置）登记为范围缺口。
