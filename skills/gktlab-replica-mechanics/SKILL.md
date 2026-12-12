---
name: gktlab-replica-mechanics
description: 复刻中的玩法逻辑对齐：规则与状态转换对原版代码 100% 对齐、机制覆盖矩阵、道具规则验证、设计洞察，以及每个复刻工程必交付的调试控制台（跳关、选关、加道具等）。仅在用户明确点名（如 `$gktlab-replica-mechanics`、"用 gktlab-replica-mechanics"）时使用。
---

# 玩法对齐与调试控制台（mechanics）

里程碑 M3。玩法规则从第一天起就要精确，不分阶段放宽。验证用原版代码、配置、预制体与实机行为互相印证，追踪"输入 → 状态变化 → 事件"。

只在用户点名时启用。逆向用 `gktlab-replica-reverse`；证据等级见 `gktlab-replica`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

按[分阶段范围](../gktlab-replica/references/scope-gate.md#分阶段定范围)将本地状态转换和真实服务接入分别验证。共用玩法保持单一实现，平台控件位置留给布局层。

## 内容

| 事项 | 参考 |
| --- | --- |
| 机制覆盖矩阵、后期代表关、原版访问路径 | [references/coverage-access.md](references/coverage-access.md) |
| 道具规则验证 | [references/boosters.md](references/boosters.md) |
| 设计洞察与编辑器交付 | [references/editor-handoff.md](references/editor-handoff.md) |
| **调试控制台（必交付）** | [references/debug-console.md](references/debug-console.md) |

## 规则

- 求解器通关只证明模型内可解；Demo 与原版通关各自需要实机回放。
- **规则核唯一**：规则只有一份实现，求解器、验证器与 Demo 共用，不允许分叉。M1 的试玩辅助求解器就建在这个模块上，M3 在原地对齐。
- 试玩中模型预测与实机不一致的差异登记，是规则修订的输入，逐条查清并关闭。
- "求解器可解则游戏必可解"的保证，须待规则核对齐并通过全量回放后才可声明；此前只是建议。
- 判定时点、输入锁定、出队资格、完成回调属于逻辑，不可推迟。
- 数据导入或静态构造不代表玩法已支持。
- 跳关、fixture 产生的验证只证明注入状态下的行为。
- 模拟的广告、购买、奖励只证明模拟分支。
- 测试加速须标明倍率，正式构建关闭。

## 完成判据

- 每条规则有代码证据（方法体、配置或预制体）并与实机交叉验证。
- 覆盖矩阵每项有状态（未扫描 / 静态发现 / 分支已定位 / 实机已验证）；`derived-from-code` 项进入风险清单。
- 调试控制台通过 debug-console.md 的验收，并可从正式构建中剥离。
- 规则核唯一且被求解器、验证器、Demo 共用；试玩期登记的模型差异已全部关闭或列为风险。
