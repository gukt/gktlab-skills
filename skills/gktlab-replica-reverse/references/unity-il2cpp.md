# Unity IL2CPP 逆向

内容来自 colony-flow 与 marble-sort 的实际做法。不同 Unity 或元数据版本需先核对格式，不要直接套用偏移。

## 链路

1. **元数据结构**：解析 `global-metadata.dat`（colony-flow 为 v39.1），导出类、方法、字段。工具：`dump_api.py`；或 Cpp2IL 生成占位 DLL。占位 DLL 只提供类型、方法名和定位。
2. **方法原生地址**：method token → rid → `codegenModule.methodPointers[rid-1]`。`codegenModule` 由二进制中唯一的 `Assembly-CSharp.dll` 字符串反查。iOS 上 `UnityFramework` 使用 dyld chained fixups，指针需解码（低 36 位为镜像内偏移）；Android 的 `libil2cpp.so` 用 ELF `PT_LOAD` 把虚拟地址映射到文件偏移。
3. **反汇编**：对目标方法取 ARM64 指令（Capstone 等），追分支、调用点和字段访问。导出的元数据 `dump.cs` 可能有参数数目显示异常，以原生指令为准。
4. **资源与序列化对象**：用 UnityPy 读 bundle、`resources.assets`、`level0`。注意 UnityPy 对大量 MonoBehaviour 不能正确按类型树解码；失败时改用原始 header 的 `m_Script` PPtr 解析脚本身份，如实报告解析成功/失败数，不能只报成功部分。
5. **字符串与密钥**：关卡加密常见做法是密钥与 IV 来自元数据字符串字面量或原生常量；还原时必须按反汇编的真实流程（colony-flow 关卡为 base64 → 位移交换 → AES-128-CBC → gzip）。流程先用已知样本验证再下结论，修正过的错误要保留记录。
6. **引擎 C++ 实现**：IL2CPP 对 Unity 引擎方法通常只有 icall 跳转，如需追引擎内部行为（粒子、烘焙），沿 libunity 的 icall 注册表回溯；追不到就登记范围缺口。

## 注意

- UnityPy 的 OBJ 导出会镜像 X 并反转三角序；核对 mesh 时记录这一点。
- 材质、Shader 要追运行时实际使用的材质实例，而不是只看同名资源（见 `gktlab-replica-ui` 的 source-animation.md）。
- 把源码文件路径、符号索引放 `data/original-symbols/`，只读。

## 参考脚本（colony-flow `tools/reverse/`）

`dump_api.py`、`resolve_address.py`、`inspect_bin.py`、`probe_bundles.py`、`extract_textassets.py`、`dump_behaviours.py`、`harvest_keys.py`、`decrypt_level.py`。新项目参考其思路，不假设同一算法或偏移。
