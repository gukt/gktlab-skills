# Unity

原版使用 Unity 时按输入选工具。目标为 Unity 时看末节。

## 盘点与导出

| 需要 | 候选工具 | 先查什么 |
| --- | --- | --- |
| 对象清单、反查引用 | UnityDataTools | 对照输入清单查跳过的主文件和资源包 |
| 场景、Prefab、Animator、材质和工程结构 | AssetRipper | 检查后端识别、脚本字段、引用和 Shader 导出模式 |
| 批量读字段或补导出 | UnityPy、AssetsTools.NET | 用已知对象核对字段、数组长度和引用 |
| 少量异常对象 | UABEA | 核对序列化内容与批量结果的差异 |

缺 TypeTree 先找同构建、同类型且结构哈希匹配的类型树。内置类型查匹配版本的类库。自定义组件可用 UnityPy 配合 TypeTreeGeneratorAPI 或 AssetsTools.NET 的对应后端生成字段结构。核对读取边界和已知值后再批量处理。

## 代码与类型

- Mono 有托管程序集时用 ILSpy 或 ilspycmd 查方法和调用关系。
- IL2CPP 单独记录 metadata 格式版本。用同一构建的原生程序和 metadata 试读。Il2CppInspector Redux 或 Il2CppDumper 用于类型和地址，Cpp2IL 可试读重点方法。按格式版本和架构验证实际后端。
- 导出空类先查输入与后端，再补字段和脚本引用。类型桩只用于结构恢复，行为另查[实现依据](../../implement/references/reverse-engineering.md)。

## 工程验证

用 Unity Editor 加载代表场景或 Prefab。核对 uGUI、TMP 等实际包、缺失脚本、Animator 绑定、Canvas 模式和相机。占位 Shader 先查导出设置和原材质依赖，再在目标管线核对实际效果。
