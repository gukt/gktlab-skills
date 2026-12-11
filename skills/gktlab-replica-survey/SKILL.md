---
name: gktlab-replica-survey
description: 复刻前的技术栈勘察与取包：判断原版用什么引擎和工具、源码是否可读、从哪个平台拿到包、如何固化为可复用的 manifest。仅在用户明确点名（如 `$gktlab-replica-survey`、"用 gktlab-replica-survey"）时使用；不因"逆向""反编译"等关键词自动触发。
---

# 勘察与取包（survey）

里程碑 M0。目标：回答"原版是什么技术栈、拿到了哪些可读材料、下次能否直接复用"。

只在用户点名时启用。需要项目目录规则时读 `gktlab-replica` 的 `references/layout.md` 与 `lifecycle.md`。

术语：接续先读项目 `GLOSSARY.md`；发现或修订领域概念时，按 [统一维护规则](../gktlab-replica/references/glossary-seed.md) 更新词表、原版标识映射及本批受影响的说明/显示名。

## 步骤

1. **登记目标**：游戏名、平台、版本、包名或 bundle id、商店链接。
2. **指纹先行**：若 `data/manifest.json` 已有同版本、同关键文件 SHA、同工具版本的记录，直接复用，跳过后续取包和解包。
3. **判断引擎**：读 [references/engines.md](references/engines.md) 的特征表，用包内文件而不是猜测下结论。结果写进调研文档并标证据等级。
4. **判断源码可读性**：Cocos/Godot/微信 JS 往往能直接取到代码；Unity IL2CPP 只有元数据加原生代码。结论决定 `gktlab-replica-reverse` 的工作量。
5. **取包**：按平台读对应流程：
   - Mac 上运行的 iOS 版：[references/acquire-ios-on-mac.md](references/acquire-ios-on-mac.md)
   - Android：[references/acquire-android.md](references/acquire-android.md)
   - 其他（小游戏包、Web）：先在对话里与用户确认来源，再补成同格式流程。
6. **固化**：写 `data/manifest.json`，记录包版本、关键文件 SHA-256、工具及版本、产出清单。取包得到的原件放 `data/raw/`，解包产物放 `data/extracted/`，均只读。
7. **报告**：引擎、版本、取包途径、可读性、缺口（例如服务端下发内容、远程配置）。

## 边界

- 授权本机研究不等于授权对外发布；取得的资源与代码仅用于研究和复刻。
- 不修改真机或商业权益；不在没有代码依据时反复盲点真机。
- 取包和解包的失败也要记录（工具、命令、报错），不能只记成功路径。
- 与用户当前流程不符的部分，以用户口述为准，并标注"未核实"。

## 完成判据

- 引擎有包内证据；源码是否可读已判断。
- manifest 完整，关键文件 SHA 可复核。
- 下一次可用指纹命中而不是重做。
