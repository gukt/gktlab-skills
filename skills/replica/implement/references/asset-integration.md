# 资源集成

复用[全量提取](../../survey/references/data-extraction.md#全量提取)的成果。缺输入时按[工具选型](../../survey/references/tool-selection.md)补相关项。保留来源 ID 到工程对象的映射。工程接入时，可重建的中间数据必须按[缓存规则](../../main/references/artifacts.md#可重建中间数据)放在项目根目录 `.cache/` 下。

## 恢复验证

独立验证样本按[技术原型规范](../../main/references/prototypes.md)建在 `prototypes/<名称>/`，自身工程、脚本、构建、媒体和回执集中管理。已在正式工程内的验证沿用原址；已有项目仅在用户授权整理时迁移。

1. 从[类别清单](../../survey/references/data-extraction.md#全量提取)查交接记录，按依赖索引找共享项。优先接入字体、公共布局、控件、相机、渲染设置和通用动效，再做页面特有部分。
2. 选一个代表页面或机制，按[目标引擎专项](../../survey/references/tool-selection.md)在编辑器加载，核对层级、字段、引用和动画绑定。按[代码证据](reverse-engineering.md)接入行为。空脚本和占位材质按[缺口交接](../../main/references/interaction-paths.md#缺口交接)处理。
3. 用 [build](../../build/SKILL.md) 构建到目标平台。核对字体、代表性 Shader、透明材质、动效和声音，实际操作一次。模拟器交给 [platform-adapt](../../platform-adapt/SKILL.md)，真机交给 [platform-polish](../../platform-polish/SKILL.md)。
4. 分记导出、导入、加载、显示和交互结果。独立原型完成后记录保留回归、转入正式实现或清理退出的决定及未满足的退出条件。样本通过再批量接入同一类别的资源。仅当渲染、物理或加载方式不同才补样本。复用已有有效结果。

多页出现同类差异，先查共享依赖。修复后按索引复查受影响的路径。发布变体遵守[发布门禁](../../main/references/release-gate.md)。
