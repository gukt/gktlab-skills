# 游戏复刻

完整流程从 **[gktlab-replica](./main/SKILL.md)** 开始。新项目先初始化，已有项目接续有效进度。只加载当前游戏需要的专项。

[工程术语](main/references/glossary/README.md#工程术语) · [通用目录树](main/references/project-layout.md#目录约定) · [创建时机](main/references/project-layout.md#创建时机) · [专项规范](main/references/project-layout.md#专项规范)

## 初始化、勘察与试玩

- **[gktlab-replica-setup](./setup/SKILL.md)** — 初始化或接续项目，确定范围，补齐基础文件。也可以只检查差异。
- **[gktlab-replica-survey](./survey/SKILL.md)** — 只读检查现有资料，或勘察引擎并[选型](survey/references/tool-selection.md)。可止于盘点，完整勘察再按清单提取。
- **[gktlab-replica-playtest](./playtest/SKILL.md)** — 在真机或模拟器上试玩，记录交互路径、截图和录像。

## 基线版开发与验收

- **[gktlab-replica-implement](./implement/SKILL.md)** — 先接共享依赖，在目标平台验证样本，再按路径接入玩法、关卡、界面和调试预设。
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

## 技术原型

独立验证样本集中在 `prototypes/<名称>/`，包含自身工程、脚本、产物和任务登记。完成后按[原型收尾规则](main/references/prototypes.md)保留回归、转入正式实现或清理退出。

## 检查

[项目工具](main/references/project-tools.md)按用途分组，按阶段复核退出条件。

[交互路径清单](main/references/interaction-paths.md)默认编辑 TSV，旧表原地维护。按需查阅 [CLI](main/references/cli.md) 和[校验规则](main/references/validation.md)。

维护技能时在仓库根目录运行以下命令（Python 3.10+，仅用标准库）。

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```

## 流程图

按[工作流程](main/references/workflow.md)选择分支，单项交接后停。虚线表示条件依赖。最终构建仅汇合选中的分支。

```mermaid
flowchart TD
    setup["gktlab-replica-setup"] --> survey["gktlab-replica-survey<br/>勘察与工具选型"]
    survey -->|只读检查| stop[报告后停止]
    survey -->|仅盘点或完整勘察| inventory[全量盘点]
    inventory -->|仅盘点| stop
    inventory -->|完整勘察且清单与缺口齐备| extract[全量提取]
    survey -->|非只读且版本与入口已确认| choice{现在并行试玩？}
    choice -.->|用户同意| playtest["gktlab-replica-playtest"]
    extract -->|提取启动后| gallery-choice{现在并行开发图鉴？}
    gallery-choice -.->|用户同意| gallery[本机图鉴开发与增量接入]
    extract -.->|逐批同步资源| gallery
    playtest -.->|逐批同步证据| gallery
    extract -->|按资源类别交接| implement["gktlab-replica-implement<br/>共享依赖与样本验证"]
    implement -->|该类别的资源样本通过验证| expand[按路径扩展]
    playtest -.->|仅交接证据| expand
    expand -->|单条基准验收| ui-polish["gktlab-replica-ui-polish"]
    ui-polish -->|全范围放行并复核| freeze{基线冻结}
    ui-polish -.->|单条放行| platform-adapt["gktlab-replica-platform-adapt"]
    freeze -.-> iaa-design["gktlab-replica-iaa-design"]
    iaa-design -->|用户确认方案| iaa-implement["gktlab-replica-iaa-implement"]
    freeze -.-> reskin-produce["gktlab-replica-reskin-produce"]
    iaa-design -.->|同时换皮时先确认方案| reskin-produce
    reskin-produce -->|素材获批| reskin-swap["gktlab-replica-reskin-swap"]
    platform-adapt --> trial[适配构建与布局验证]
    trial --> build["gktlab-replica-build<br/>交付构建或复用"]
    iaa-implement --> build
    reskin-swap --> build
    build --> layout["gktlab-replica-platform-adapt<br/>交付包布局复核"]
    layout --> platform-polish["gktlab-replica-platform-polish"]
    platform-polish --> regression{组合回归}
```

## 调用方式

共享源码保留 Codex 的显式调用策略。Cursor 需要强制手动触发时，在仓库根目录运行 `python3 scripts/export-replica.py <新目录>`。将生成的 replica 目录作为一组安装到目标技能目录，保留内部相对路径，避免重复加载共享源。导出不改现有安装。
