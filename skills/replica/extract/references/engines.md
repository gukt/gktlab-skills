# 引擎与工具

按原版引擎选默认工具。每个工具先用已知对象核对字段、数组长度和引用，再批量处理。选型和实测结果记在 `docs/replica/toolchain.md`，状态用模板里的五个词。"已安装""官方声明支持"只写进限制列，没实测的留在候选表。

通用工具失败时，先查输入、版本和导出选项。仍有缺口，才为失败的格式写专用解析器，并保留失败样本。

## Unity

| 需要 | 默认工具 |
|---|---|
| 对象清单、反查引用 | UnityDataTools |
| 场景、Prefab、Animator、材质、整份工程 | AssetRipper，导出到 `original/<version>/extracted/project/` |
| 批量读字段、补导出 | UnityPy 或 AssetsTools.NET |
| 少量异常对象 | UABEA |
| Mono 托管代码 | ILSpy 或 ilspycmd |
| IL2CPP | 记 metadata 版本，用同一构建的原生程序和 metadata。装了 `il2cpp-restore` 就用它出类型、伪代码和交叉引用库，否则类型和地址用 Il2CppInspector Redux 或 Il2CppDumper，重点方法用 Cpp2IL |

- 缺 TypeTree：先找同构建、同类型、结构哈希匹配的类型树。内置类型用与原版 Unity 版本一致的类库生成，自定义组件用 UnityPy 配 TypeTreeGeneratorAPI 生成字段结构。
- AssetRipper：核对脚本后端（Mono 或 IL2CPP）、脚本字段是否导出、Shader 导出模式。出现占位 Shader 时，先查导出设置和原材质依赖，不要直接重写 Shader。
- 导出的空类先查输入与后端。类型桩只用于恢复结构，行为另查方法体。
- 目标也是 Unity 时，在 Editor 加载代表场景或 Prefab，核对实际用到的包（uGUI、TMP 等）、缺失脚本、Animator 绑定、Canvas 模式、相机。

## Cocos Creator

- 核对 Creator 版本、构建平台和资源包配置。有原工程时用对应版本的编辑器。
- 按 UUID 串联场景、预制体、脚本组件、图集和动画。区分本地包、远程包和动态加载，保留 `.meta` 映射。
- 先读可用的 TypeScript 或 JavaScript 源码。运行时创建的节点，记加载条件和实际绑定。
- 接入时先在编辑器预览代表场景，再用目标平台的开发者工具核对分辨率、锚点、层级、材质和触摸区域。

## Godot

尚未在项目中实测，以下是候选，实测后再更新本节。

- 确认引擎大版本（3.x 或 4.x）和 `.pck` 是否加密。
- 用 GDRE Tools（gdsdecomp）恢复工程到 `original/<version>/extracted/project/`，核对脚本是源码还是字节码，以及资源导入设置是否保留。

## 其他引擎和原生代码

先查对应编辑器和格式工具。只有原生代码时用 REA 辅助，疑点再用 Ghidra 或 IDA 核对。

代码结构在提取阶段整批还原，和素材一样先备好。
还原出的伪代码只是线索，有已知错误类型。数值、判定、随机、解锁条件须用原指令、配置或原版行为再核一项，核对前标“推测”。

行为核对的追踪方法见 rebuild 的[代码证据](../../rebuild/references/code-and-assets.md#代码证据)。
