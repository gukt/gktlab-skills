---
name: gktlab-replica
description: 游戏复刻总入口。按交互路径调度各技能，跟踪验收进度。仅在用户点名时使用。
---

# 复刻编排

先读[流程](references/workflow.md)，接续先查项目 `GLOSSARY.md` 和 `docs/replica/toolchain.md`，沿用[已验证的工具](../survey/references/tool-selection.md#项目记录)。按目标和[交互路径表](references/interaction-paths.md)选分支，按项目 Markdown 中的相对链接读写 CSV，说明顺序与停止点。单项只做所点任务，专项只读当前游戏、引擎和交付所需部分。

- 新增、移动、退役项目脚本时，按[项目工具](references/project-tools.md)查重、分组、登记并复查依赖。
- 沿用本次授权、范围和引擎。缺记录补写，缺决定再问，缺材料先做独立项。
- Baseline 仅供内部验证，不裁剪、不发布。产品、平台、皮肤自由组合，共用工程。
- 各技能起止时简报进度、缺口、下一步。单独调用也须附下一步任务建议。勘察时另按[试玩选择](references/workflow.md#试玩选择)及时询问是否并行试玩。全量提取启动后按[图鉴选择](references/workflow.md#图鉴选择)询问是否并行开发图鉴。每次最多 8 行。阶段结束附运行入口、验收结果、未覆盖项和待定发布范围，按[阶段收尾](references/workflow.md#阶段收尾)给出下一步。

按需查阅：[术语](references/glossary/README.md) · [证据](references/evidence.md) · [项目目录](references/project-layout.md) · [产物管理](references/artifacts.md) · [技术原型](references/prototypes.md) · [校验规则](references/validation.md) · [CLI](references/cli.md) · [图鉴](../implement/references/gallery.md) · [性能](references/performance.md) · [发布门禁](references/release-gate.md)
