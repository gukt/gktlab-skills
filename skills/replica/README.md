# 游戏复刻

完整流程从 **[gktlab-replica](./main/SKILL.md)** 开始。它先调用 Setup，再调度后续技能并跟踪进度。

## 初始化、勘察与试玩

- **[gktlab-replica-setup](./setup/SKILL.md)** — 初始化或接续项目，确定范围，补齐基础文件。也可以只检查差异。
- **[gktlab-replica-survey](./survey/SKILL.md)** — 识别原版引擎和工具链，整理资源清单，选择实现引擎。
- **[gktlab-replica-playtest](./playtest/SKILL.md)** — 在真机或模拟器上试玩，记录交互路径、截图和录像。

## 基准版开发与验收

- **[gktlab-replica-implement](./implement/SKILL.md)** — 用 Unity 或 Cocos 实现玩法、关卡和界面，搭建调试控制台。
- **[gktlab-replica-build](./build/SKILL.md)** — 判断已有构建能否复用，核对源码、构建产物和设备上的版本。
- **[gktlab-replica-compare](./compare/SKILL.md)** — 对齐页面状态，比较画面和交互，生成差异报告。
- **[gktlab-replica-ui-polish](./ui-polish/SKILL.md)** — 基准验收后逐条检查页面和动效，达标直接通过，有差异再修。

## 平台适配与上线准备

- **[gktlab-replica-platform-adapt](./platform-adapt/SKILL.md)** — 接入平台接口，适配布局和安全区，让游戏在目标平台跑起来。
- **[gktlab-replica-platform-polish](./platform-polish/SKILL.md)** — 优化包体、性能和内存，完成真机联调和提审准备。

## 广告变现（IAA）

- **[gktlab-replica-iaa-design](./iaa-design/SKILL.md)** — 在产品文档中写明功能取舍、广告点位和经济数值。
- **[gktlab-replica-iaa-implement](./iaa-implement/SKILL.md)** — 按已确认的方案改造功能、接入广告，回归测试受影响的交互路径。

## 换皮

- **[gktlab-replica-reskin-produce](./reskin-produce/SKILL.md)** — 盘点待替换的素材和文案，制作候选版本并记录审批结果。
- **[gktlab-replica-reskin-swap](./reskin-swap/SKILL.md)** — 将已批准的素材和文案接入工程，检查旧引用和界面结构。
