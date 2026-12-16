---
name: gktlab-replica
description: 游戏复刻总入口。按交互路径调度各技能，跟踪验收进度。仅在用户点名时使用。
---

# 复刻编排

按[工作流程](references/workflow.md)和[交互路径表](references/interaction-paths.md)选分支，说明顺序和停止点。单项只做指定任务，只读相关专项。

- 接续时查项目 `GLOSSARY.md` 和 [工具链记录](../survey/references/tool-selection.md#项目记录)。按路径说明的相对链接读写 TSV，[旧表](references/interaction-paths.md#接续旧表)原地维护。
- 沿用已定授权、范围和引擎。只读任务仅报告差异。其余任务缺记录补写，缺决定再问，缺材料先做独立项。
- 基线只供内部验证，不裁剪、不发布。产品、平台和皮肤共用工程。
- 新增、移动或退役脚本按[项目工具规范](references/project-tools.md)查重、登记并复查依赖。
- 各技能起止简报进度、缺口和下一步，每次简报最多 8 行，详细结果引用已有记录或按范围归档。单独调用也按[阶段收尾](references/workflow.md#阶段收尾)交接。

[术语](references/glossary/README.md) · [证据](references/evidence.md) · [项目目录](references/project-layout.md) · [产物管理](references/artifacts.md) · [技术原型](references/prototypes.md) · [校验规则](references/validation.md) · [CLI](references/cli.md) · [图鉴](../implement/references/gallery.md) · [性能](references/performance.md) · [发布门禁](references/release-gate.md)
