# 游戏复刻

完整流程从 **[gktlab-replica](./main/SKILL.md)** 开始。新项目先初始化，已有项目接续有效进度。只加载当前游戏需要的专项。

[工程术语](main/references/glossary/README.md#工程术语)统一技能组用语。项目布局见[通用目录树](main/references/project-layout.md#目录约定)。按[创建时机](main/references/project-layout.md#创建时机)补齐文件，专项细节从[对应规范](main/references/project-layout.md#专项规范)查阅。

## 初始化、勘察与试玩

- **[gktlab-replica-setup](./setup/SKILL.md)** — 初始化或接续项目，确定范围，补齐基础文件。也可以只检查差异。
- **[gktlab-replica-survey](./survey/SKILL.md)** — 按[工具选型](survey/references/tool-selection.md)勘察引擎，在 `docs/replica/toolchain.md` 记录选型和实测结果。先全量盘点，列清已知缺口，再全量提取本地可恢复内容。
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

[交互路径清单](main/references/interaction-paths.md)用 Markdown 说明规则，直接编辑 CSV。可选工具见[命令行工具](main/references/cli.md)和[校验规则](main/references/validation.md)。维护技能时在仓库根目录运行以下命令（Python 3.10+，仅用标准库）。

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```

## 流程图

下图为完整流程。单项任务在所点步骤交接后停止。
实线表示执行顺序，虚线表示有条件的依赖。菱形是检查点。

```mermaid
flowchart TD
    setup["gktlab-replica-setup"] --> survey["gktlab-replica-survey<br/>勘察与工具选型"]
    survey --> inventory[全量盘点]
    inventory -->|清单与已知缺口齐备| extract[全量提取]
    survey -->|确认原版版本与入口| choice{现在并行试玩？}
    choice -.->|用户同意| playtest["gktlab-replica-playtest"]
    extract -->|提取启动后| gallery-choice{现在并行开发图鉴？}
    gallery-choice -.->|用户同意| gallery[本机图鉴开发与增量接入]
    extract -.->|逐批同步资源| gallery
    playtest -.->|逐批同步证据| gallery
    extract -->|按资源类别交接| implement["gktlab-replica-implement<br/>共享依赖与样本验证"]
    implement -->|该类别的资源样本通过验证| expand[按路径扩展]
    playtest -.-> ui-polish["gktlab-replica-ui-polish"]
    expand --> ui-polish
    ui-polish --> freeze{基线冻结}
    ui-polish -.-> platform-adapt["gktlab-replica-platform-adapt"]
    freeze -.-> iaa-design["gktlab-replica-iaa-design"]
    iaa-design --> iaa-implement["gktlab-replica-iaa-implement"]
    freeze -.-> reskin-produce["gktlab-replica-reskin-produce"]
    iaa-design -.-> reskin-produce
    reskin-produce --> reskin-swap["gktlab-replica-reskin-swap"]
    platform-adapt --> build["gktlab-replica-build"]
    iaa-implement --> build
    reskin-swap --> build
    build --> platform-polish["gktlab-replica-platform-polish"]
    platform-polish --> regression{variant-regression}
```
