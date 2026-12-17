# Unity

原版使用 Unity 时按需求选工具。目标引擎是 Unity 时见[工程验证](#工程验证)。

## 盘点与导出

| 需要 | 工具 |
|---|---|
| 对象清单、反查引用 | UnityDataTools |
| 场景、Prefab、Animator、材质、工程结构 | AssetRipper（查后端识别、脚本字段、Shader 导出模式） |
| 批量读字段或补导出 | UnityPy、AssetsTools.NET |
| 少量异常对象 | UABEA |

每个工具先用已知对象核对字段、数组长度和引用，再批量处理。

缺 TypeTree 时：先找同构建、同类型且结构哈希匹配的类型树。内置类型用匹配版本的类库。自定义组件用 UnityPy 配 TypeTreeGeneratorAPI，或 AssetsTools.NET 对应后端生成字段结构。

## 代码与类型

- **Mono**：有托管程序集时用 ILSpy 或 ilspycmd 查方法和调用关系。
- **IL2CPP**：记录 metadata 格式版本，用同一构建的原生程序和 metadata 试读。类型和地址用 Il2CppInspector Redux 或 Il2CppDumper，重点方法可用 Cpp2IL。
- 导出空类先查输入与后端，再补字段和脚本引用。类型桩只用于结构恢复，行为另查[代码证据](../../implement/references/reverse-engineering.md)。

## 工程验证

用 Unity Editor 加载代表场景或 Prefab，核对 uGUI、TMP 等实际包、缺失脚本、Animator 绑定、Canvas 模式、相机。占位 Shader 先查导出设置和原材质依赖，再在目标管线核对实际效果。
