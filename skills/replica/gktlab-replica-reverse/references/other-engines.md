# 其他引擎

状态：**尚无项目实证，以下为起步清单，首次使用时用真实项目验证并回填本文件**。

- **Unity Mono**：`Assembly-CSharp.dll` 可用 .NET 反编译器还原 C#；仍需核对代码混淆。
- **Cocos Creator**：JS 在 `assets/` 或 `src/` 下，可能是 JSC 需先解码；资源按 bundle 与 `config.json` 组织；动画常是 Spine、骨骼或序列帧，属性在 prefab/scene JSON 里。
- **Godot**：用 `.pck` 解包工具；GDScript 可能被加密，先判断是否有密钥。
- **微信小游戏**：`game.js` 与分包，通常有混淆；找入口与资源映射，先看 `game.json`。

对每个引擎都要回答：源码是否可读、数据（关卡、配置）在哪、动画与 UI 用了哪些工具。结论标证据等级。
