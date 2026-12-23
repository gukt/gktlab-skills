# 引擎与工具

按原版用的引擎挑默认工具。批量处理前，先拿内容已知的对象试一下，核对字段、数组长度和引用对不对。
选了什么、实测结果如何，记在 `docs/replica/toolchain.md`，状态用模板里的五个词；“已安装”“官方声明支持”只写进限制列。没实测过的工具只列在备选表里。

通用工具读不出来时，先检查输入、版本和导出选项。还是不行，才为读不出的那种格式单独写解析器，并保留读失败的样本。

## Unity

| 要做什么 | 默认工具 |
|---|---|
| 列出所有对象、反查谁引用了谁 | UnityDataTools |
| 导出场景、Prefab、Animator、材质、整个工程 | AssetRipper，导到 `original/<version>/extracted/restored-project/` |
| 批量读字段、补导漏掉的 | UnityPy 或 AssetsTools.NET |
| 处理个别异常对象 | UABEA |
| 反编译 Mono 代码 | ILSpy 或 ilspycmd |
| 还原 IL2CPP 代码 | 见下文 |

**IL2CPP**：先记下 metadata 版本，原生程序和 metadata 必须来自同一个构建。
装了 `il2cpp-restore` 就用它生成类型、伪代码和交叉引用库。没装就用 Il2CppInspector Redux 或 Il2CppDumper 拿类型和地址，重点方法用 Cpp2IL。

其他注意点：

- **缺 TypeTree**（读字段需要的结构说明）：先找同一构建、同一类型、结构哈希能对上的类型树。
  引擎内置类型，用和原版同版本的 Unity 类库生成；自定义组件，用 UnityPy 配 TypeTreeGeneratorAPI 生成。
- **AssetRipper**：确认代码是 Mono 还是 IL2CPP、脚本字段有没有导出、Shader 用哪种导出模式。出现占位 Shader，先查导出设置和原材质依赖，不要直接重写。
- **导出的类是空的**：先查输入文件和代码编译方式。空壳只能用来还原结构，行为要另外看方法体。
- **复刻也用 Unity 时**：在编辑器里打开几个有代表性的场景或 Prefab，确认用到的包（uGUI、TMP 等）、有没有丢脚本、Animator 绑定、Canvas 模式、相机。

## Cocos Creator

- 确认 Creator 版本、构建平台和资源包配置。有原工程就用对应版本的编辑器打开。
- 靠 UUID 把场景、预制体、脚本组件、图集、动画串起来。区分本地包、远程包和动态加载，保留 `.meta` 的对应关系。
- 能读到 TypeScript 或 JavaScript 源码就先读。运行时才创建的节点，记下什么条件下加载、实际绑了什么。
- 接入时先在编辑器里预览几个场景，再用目标平台的开发者工具核对分辨率、锚点、层级、材质和触摸区域。

## Godot

本项目组还没实测过，下面的做法待验证，实测后更新这一节。

- 确认大版本（3.x 还是 4.x），`.pck` 有没有加密。
- 用 GDRE Tools（gdsdecomp）把工程还原到 `original/<version>/extracted/restored-project/`，看拿到的是源码还是字节码，资源导入设置还在不在。

## 其他引擎和原生代码

先找这个引擎对应的编辑器和格式工具。只有原生机器码时用 REA 辅助，有疑问的地方再用 Ghidra 或 IDA 核对。

## 代码结构和伪代码

代码结构和素材一样，在提取阶段整批还原好。

还原出来的**伪代码只是线索**，它常有错。数值、判定、随机、解锁条件，要再用原指令、配置或原版实际表现核对一项，核对前标“推测”。
怎么顺着代码核对行为，见开发的[代码证据](../../develop/references/code-and-assets.md#代码证据)。
