# 游戏复刻

完整流程从 **[gktlab-replica](./main/SKILL.md)** 开始。新项目先初始化，已有项目接续有效进度。只加载当前游戏需要的技能。

## 技能

**① 立项**

- **[gktlab-replica-setup](./setup/SKILL.md)** — 初始化或接续项目，确定范围，补齐基础文件。也可以只检查差异。

**② 取证**

- **[gktlab-replica-survey](./survey/SKILL.md)** — 只读检查现有资料，或勘察引擎、盘点并提取资源。
- **[gktlab-replica-playtest](./playtest/SKILL.md)** — 在真机或模拟器试玩原版，记录交互路径、截图和录像。

**③ 基线**

- **[gktlab-replica-implement](./implement/SKILL.md)** — 先接共享依赖，用样本验证，再按路径实现玩法、关卡、界面和调试预设。
- **[gktlab-replica-ui-polish](./ui-polish/SKILL.md)** — 基准验收后逐条检查页面和动效，达标直接通过，有差异再修。

**④ 变体**

- **[gktlab-replica-iaa](./iaa/SKILL.md)** — 先写产品文档并确认，再按文档裁剪功能、接入广告。
- **[gktlab-replica-reskin](./reskin/SKILL.md)** — 盘点并制作新素材与文案，审批后替换进工程。
- **[gktlab-replica-platform](./platform/SKILL.md)** — 平台适配（接口、布局、安全区），再到包体、内存、真机和提审准备。

**⑤ 交付**

- 用 [build](./build/SKILL.md) 核对最终构建，由 [platform](./platform/SKILL.md) 完成打磨、真机验证和提审准备。提交前停止。

**共用工具**（任何阶段可单独调用）

- **[gktlab-replica-build](./build/SKILL.md)** — 构建，判断能否复用，核对设备上的版本。
- **[gktlab-replica-compare](./compare/SKILL.md)** — 对齐状态，比较画面和交互，生成差异报告。

## 参考

[工作流程](main/references/workflow.md) · [交互路径表](main/references/interaction-paths.md) · [证据](main/references/evidence.md) · [项目文件](main/references/project-files.md) · [命令行](main/references/cli.md) · [术语模板](main/templates/glossary.md)

图鉴按项目独立维护，见[项目文件](main/references/project-files.md)。

## 维护

在仓库根目录运行（Python 3.10+，仅用标准库）：

```sh
python3 -B scripts/lint-skills.py
python3 -B -m unittest discover -s tests/replica
```

## 流程图

交互路径可并行推进。虚线表示有条件的交接。产品、平台、皮肤可组合，按需选择变体工作。国内 IAA 是产品选择，微信小游戏、抖音小游戏是候选运行平台，TapTap 可作为候选分发渠道。详见 [IAA 产品文档模板](iaa/references/product-template.md)。

```mermaid
flowchart TD
    setup["① 立项 · setup"] --> survey["② 取证 · survey<br/>勘察、盘点、提取"]
    setup --> playtest["② 取证 · playtest<br/>试玩采集"]
    survey -->|只读检查或仅盘点| stop[报告后停止]
    survey -.->|按资源类别交接| implement["③ 基线 · implement<br/>按交互路径实现"]
    playtest -.->|按路径交接证据| implement
    implement -->|单条基准验收| ui["ui-polish · 精修"]
    ui -->|已通过、已跳过或不适用| path[单条放行]
    path -.->|可提前适配该路径| platform["④ platform · 平台适配"]
    path -->|范围内全部放行| freeze["基线冻结 · 标签与范围 ADR"]
    freeze --> iaa["④ iaa · IAA 产品文档"]
    iaa -->|确认后| change[按差异表改造]
    freeze --> reskin["④ reskin · 换皮"]
    freeze --> platform
    change --> build["build · 变体构建可运行"]
    reskin --> build
    platform --> build
    build --> polish["⑤ 交付 · platform<br/>冻结后打磨、真机验证、提审准备"]
    polish --> submit[提交前停止，由用户提交]
    implement -.->|缺实机证据| playtest
    ui -.->|需补采| playtest
```

[build](./build/SKILL.md) 与 [compare](./compare/SKILL.md) 可在各阶段调用。单条放行允许提前适配，进入交付仍需基线冻结并核对最终构建。
