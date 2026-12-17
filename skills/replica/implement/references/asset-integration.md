# 资源集成

复用[全量提取](../../survey/references/data-extraction.md)的成果，缺输入时按[工具选型](../../survey/references/tool-selection.md)补。保留来源 ID 到工程对象的映射。可重建的中间数据放项目根 `.cache/`，见[保留规则](../../main/references/project-files.md#保留规则)。

## 恢复验证

独立验证样本按[原型规则](../../main/references/project-files.md#技术原型可选)放 `prototypes/<名称>/`。已在正式工程里的验证沿用原址，已有项目仅在用户授权时迁移。

1. 从类别清单查交接记录，按依赖索引找共享项。先接字体、公共布局、控件、相机、渲染设置、通用动效，再做页面特有部分。
2. 选一个代表页面或机制，在编辑器加载，核对层级、字段、引用、动画绑定。按[代码证据](reverse-engineering.md)接入行为。空脚本和占位材质按[交接矩阵](../../main/references/workflow.md#谁交给谁)处理。
3. 用 [build](../../build/SKILL.md) 构建到目标平台，核对字体、代表性 Shader、透明材质、动效、声音，实际操作一次。模拟器和真机验证交 [platform](../../platform/SKILL.md)。
4. 分记导出、导入、加载、显示、交互的结果。样本通过后，再批量接入同一类别的资源。只有渲染、物理或加载方式不同才补样本，已有有效结果直接复用。

多页出现同类差异，先查共享依赖，修复后按索引复查受影响的路径。发布变体遵守[授权规则](../../main/references/workflow.md#授权)。
