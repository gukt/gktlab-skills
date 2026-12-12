# 其他引擎

状态：**尚无项目实证，以下为起步清单，首次使用时用真实项目验证并回填本文件**。

- **Unity Mono**：`Assembly-CSharp.dll` 可用 .NET 反编译器还原 C#；仍需核对代码混淆。
- **Cocos Creator**：先分 2.x 与 3.x（看 `project.json` 或 `settings`）。JS 在 `assets/`、`src/` 下，原生包里可能是 JSC，常用 xxtea 加密，密钥需从原生库或入口脚本里找；资源按 bundle 组织，每个 bundle 有 `config.json`，其中的 uuid 映射 `import/` 与 `native/` 下的文件；场景与预制体是 JSON，动画常是 Spine、骨骼或序列帧，属性在这些 JSON 里。
- **Godot**：用 `.pck` 解包工具；GDScript 可能被加密，先判断是否有密钥。
- **微信小游戏**：`game.js` 与分包，通常有混淆；找入口与资源映射，先看 `game.json`。

对每个引擎都要回答：源码是否可读、数据（关卡、配置）在哪、动画与 UI 用了哪些工具。结论标证据等级。
