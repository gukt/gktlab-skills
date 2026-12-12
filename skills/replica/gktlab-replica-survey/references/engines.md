# 引擎特征表

用包内文件判断，不靠游戏介绍。命中多条才下结论，并写明依据文件。

| 引擎 | iOS | Android | 小游戏/Web | 源码可读性 |
| --- | --- | --- | --- | --- |
| Unity IL2CPP | `UnityFramework`、`Data/Raw/`、`global-metadata.dat`（路径常在 `Data/Managed/Metadata/`） | `libil2cpp.so`、`libunity.so`、`global-metadata.dat`、`assets/bin/Data/` | WebGL 包含 `.data`、`.wasm`、`framework.js` | 只有元数据与原生代码，需逆向（`gktlab-replica-reverse`） |
| Unity Mono | `Managed/Assembly-CSharp.dll` | `assets/bin/Data/Managed/` | 同上 | 可用 .NET 反编译，通常能还原 C# |
| Cocos Creator | JS/JSC 在 `assets/` 下，`main.js`、`project.json`、`settings` | 同左，`assets/` 内 | `application.js`、`src/` | JS 可读；JSC 需解码；资源按 bundle 组织 |
| Godot | `.pck` | `.pck` + `libgodot*.so` | `.pck` + `.wasm` | `.pck` 可用工具解开，GDScript 常可读（可能加密） |
| 微信小游戏 | — | — | `game.js`、`game.json`、分包 | JS 可读，常有混淆 |
| 其他 | 需另判 | | | 在文档里写明依据 |

## 同时记录

- 引擎与版本（如 Unity 版本号、IL2CPP 元数据版本）。
- 渲染管线、物理、动画与 UI 工具（Spine、DOTween、Addressables、TextMeshPro、粒子工具等）。这些决定 `gktlab-replica-ui` 优先读哪段代码。
- 广告、分析、远程配置 SDK 与其配置键。这些决定 `gktlab-replica-mechanics` 关卡数据里的 AB Test 与难度控制的取证范围。
- 关卡数据的存放形式：内置资源、Addressables、远程下发、加密方式。

每条结论标证据等级：读到包内文件为 `code-verified`，仅凭商店描述为 `unverified`。
