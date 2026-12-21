# Replica 技能组重构方案(待确认)

状态：**已执行**（2026-12-17）。第一步文档、第二步脚本与测试、第三步 119 与 120 旧列清理均已完成，备份在 `~/projects/_backup-replica-20261217/`。未完成项：`survey/references` 里 unity、cocos、tool-selection 三份文档尚未精简。

## 0. 已确认的决定

| 项 | 决定 |
|---|---|
| 旧表兼容 | 不需要,整套删除 |
| 调用方式 | 保留 Codex 显式调用:`allow_implicit_invocation: false`、`agents/openai.yaml`、description 里的"仅在用户点名…" |
| 主流程 | 5 阶段:立项 → 取证 → 基线 → 变体 → 交付。`build`、`compare` 是共用工具,单独列出 |
| 基线冻结 | 极简:全部路径验收通过后打一个 Git 标签,ADR 记一行 |
| 变体回归 | 路径表里每个变体只加一列状态,不做命名编码、不要 `scope.json` |
| 回执 | 按批次或任务写一份,不再每次执行一份 |
| 原型 | 保留规则,缩成一页,设为可选 |
| `task.json` | 取消独立文件,状态和退出条件写进原型 `README.md` |
| 工具登记 `registry.tsv` | 保留 |
| 技能合并 | 轻度:14 个合并为 11 个 |
| 脚本 | 瘦身:只留真在用的 |

## 1. 目标结构

### 1.1 技能:14 → 11

```text
skills/replica/
├─ main          总入口(流程、阶段表、交接矩阵、授权表)
├─ setup         ① 立项
├─ survey        ② 取证:勘察与提取
├─ playtest      ② 取证:试玩采集(含 media-capture)
├─ implement     ③ 基线:实现
├─ ui-polish     ③ 基线:精修
├─ iaa           ④ 变体:IAA(设计 + 实现)        ← 合并
├─ reskin        ④ 变体:换皮(生产 + 替换)        ← 合并
├─ platform      ④⑤ 平台:适配 + 真机打磨与提审    ← 合并
├─ build         共用工具:构建与版本核对
└─ compare       共用工具:比较验收
```

### 1.2 三处合并的理由(通俗版)

**iaa-design + iaa-implement → iaa**

- 现状:两个技能各 13 到 15 行。设计只写一份文档,实现按文档改工程,中间只有一道门:"用户确认文档"。
- 问题:读者要同时打开两个技能才能理解"IAA 这件事怎么做"。两边还各写了一遍"先核验冻结基线"。
- 合并后:一个技能,两段。第一段写方案,**停下等用户确认**;第二段按方案改。门还在,只是不用跨技能。
- 代价:想只做设计的人要知道在哪一步停。技能里用一句"确认前不进入第二段"即可。

**reskin-produce + reskin-swap → reskin**

- 现状:生产素材和替换素材分两个技能,台账 `assets.json` 在生产里定义,在替换里被修改,`project-layout`、`validation` 还要反向链接回去。
- 合并后:台账、目录结构、状态都在一个地方。中间的门是"素材获批"。
- 代价:技能略长(预计 35 行内)。

**platform-adapt + platform-polish → platform**

- 现状:两者读写同一份 `docs/platform/<平台>.md`,执行顺序固定(适配 → 构建 → 布局复核 → 真机)。现在要在两个技能和 `workflow.md` 三处来回跳。
- 合并后:一个技能,两节:「适配」(接口、布局、模拟器验证)、「打磨」(包体、内存、真机、提审)。真机独占仍是显式停止点。
- 代价:无明显缺点。

**不合并的**

- `playtest`、`survey`:并行、不同会话、工具不同,分开更清楚。
- `implement`、`ui-polish`:前者造,后者验,且 ui-polish 可单独对指定路径调用。
- `build`、`compare`:被多个阶段共用,合并进任一阶段都会造成反向依赖。

**你来定**:接受这三处合并?

### 1.3 每个技能的固定骨架

```md
---
name / description(保留"仅在用户点名…")
---
# 标题
一句话:这个技能做什么。

## 何时用 / 前置
## 步骤(≤7 条,一条一件事)
## 产出
## 停止点(做到哪停、交给谁)
```

规则:

- 单行不超过约 80 字,一句话只讲一件事。
- 每个技能最多 3 个外链,关键规则就地写,不靠跳转。
- 不写模型已知的常识(见 §4)。

## 2. main 的文档结构

现有 `main/references/` 17 个文件 → 目标 6 个。

| 目标文件 | 内容 | 吸收自 |
|---|---|---|
| `workflow.md` | 5 阶段表(入口条件/产出/停止点)、交接矩阵、并行与串行规则、授权表 | `workflow.md`、`release-gate.md`、`engine-selection.md`、各处授权规则 |
| `paths.md` | 路径表字段、状态总览、单条放行、基线冻结、变体列 | `interaction-paths.md`、`validation.md` 路径部分 |
| `evidence.md` | 证据等级、记录字段、采集清单格式 | `evidence.md`、`media-capture.md` 清单部分 |
| `project-files.md` | 目录树、创建时机、产物保留规则、工具登记、原型(含状态与退出) | `project-layout.md`、`artifacts.md`、`project-tools.md`、`prototypes.md`、`toolchain.md` |
| `cli.md` | 只写保留的命令 | `cli.md` |
| `glossary.md` | 术语(单文件)+ 项目词表模板 | `glossary/` 三个文件 |

搬走的:

- `media-capture.md` 的操作部分 → `playtest/references/`。执行方是 playtest,脚本也在那。
- `performance.md` → `platform` 技能。只保留"谁负责哪段"的归属表和 OOM 排查步骤,通用建议删除。
- `gallery*.md` 四个文件 → `art-studio`。复刻技能只留一行指向。

### 状态总览(现 9 套 → 3 套 + 证据等级)

| 对象 | 状态 |
|---|---|
| 路径·采集 | 待采集、已采集 |
| 路径·实现 | 未实现、已实现、基准验收 |
| 路径·精修 | 待精修、精修中、已通过、已跳过、不适用 |
| 变体列(每个变体一列) | —、已构建、真机已验证 |
| 素材 | candidate、approved、replaced |
| 证据等级 | observed、code-verified、derived-from-code、unverified |

删除:回归 4 态、产物生命周期 P/R/T/D、任务 7 态、产物 active/superseded/void/deleted。保留一条规则代替:**原包、提取结果、原始录像、证据不删;缓存和构建产物可重建后清理**。

## 3. 流程(5 阶段)

| 阶段 | 技能 | 入口条件 | 产出 | 停止点 |
|---|---|---|---|---|
| ① 立项 | setup | 无 | 范围 ADR、术语表、路径表、README | 简报后停 |
| ② 取证 | survey ∥ playtest | 版本与入口确认 | 盘点清单、提取结果、采集证据 | 按资源类别或路径交接 |
| ③ 基线 | implement → ui-polish | 某类资源或某条路径证据就绪 | 路径"基准验收"→"已通过" | 全部路径通过 → 打标签 |
| ④ 变体 | iaa、reskin、platform(适配) | 基线标签 | 变体构建 | 各自确认点 |
| ⑤ 交付 | build、platform(打磨) | 变体构建 | 真机验证、提审材料 | 提审前停,用户提交 |

共用:`build`(构建与版本核对)、`compare`(比较验收)。

**并行单位是路径,不是阶段**(沿用现有 ADR)。

### 基线冻结(极简版)

1. 范围内全部路径:实现为"基准验收",精修为"已通过/已跳过/不适用"。
2. 打 Git 标签,名称由项目自定。
3. 范围 ADR 记一行:标签、提交号、日期。
4. 改基线:ADR 记原因,重验受影响路径,打新标签。

删除:`review.json`、`check-freeze`、`verify-baseline`、`excluded/scope_complete/capture_verified/optional_gap_basis` 等字段。

## 4. 要删的内容

### 4.1 旧表兼容(全删)

- `interaction-paths.md#接续旧表` 整节,以及 `workflow`、`setup`、`ui-polish`、`validation`、`cli` 里所有"旧表/接续/迁移"句子。
- 脚本:`legacy_path_blocks.py`、`interaction_path_csv.py` 的旧 CSV 与 Markdown 解析。
- `paths migrate` 子命令。

### 4.2 变体回归

- 三段式列名与 URL 编码规则。
- `scope.json`、`--scope/--spec/--artifact` 参数、`paths invalidate`。
- "已回归/已移除/待回归"状态。

### 4.3 回执与指纹

- 逐次执行 `receipt.json`。
- `identity/reuse/spec` 指纹复用机制。
- 复用判断改为:`build` 记录"提交号 + 产物 SHA-256",一致就复用。

### 4.4 模型已知的内容

TSV/CSV 引号规则、ICC/sRGB 常识、ffmpeg/ffprobe 用法、`git init/check-ignore`、对象池/按需加载等通用性能建议、`shadcn/lucide/吸顶` 等前端细节、Unity/Cocos 工具的"先查什么"逐项说明(只留首选工具名)。

### 4.5 重复套话

收进 `main/workflow.md` 一次,各技能删除:

- "按工具链记录复用和登记工具"
- "核验冻结基线,缺失则停止本分支"
- "界面/素材尺寸/文案变化时,标记待回归,交 platform 复核布局"
- "单独调用到此停"、简报格式(统一为"≤8 行:进度、缺口、下一步")

### 4.6 证据范围的重复表述

"一次成功只证明这一次""Demo 通关不等于原版通关"等同义句,只在 `evidence.md` 留一张"已验证 / 另验"表。

## 5. 脚本与测试

| 保留 | 说明 |
|---|---|
| `paths inspect`、`paths update`(基础字段读写、文件锁) | 四个项目都在用路径表 |
| `setup inspect/plan/apply` | 立项 |
| `check_object_index.py` | 对象索引校验,`art-studio` 依赖(**待核实**) |
| `check_tools.py` | 配合保留的 `registry.tsv` |
| `check_capture_manifest.py`、`probe_media.py`、`suggest_trim.py` | playtest 脚本 |
| `records`(evidence/gallery/asset) | **待核实 art-studio 是否调用**,再定去留 |

| 删除 | 说明 |
|---|---|
| `artifact_fingerprint.py`、`baseline.py` | 指纹复用与冻结校验 |
| `legacy_path_blocks.py`、`interaction_path_csv.py` | 旧表兼容 |
| `path_updates.py` 中 invalidate、migrate、regression、scope | 预计 469 行缩到约 150 行 |
| 对应测试 | `test_identity.py`、`test_write.py` 大部分、`test_paths.py` 旧格式部分 |

目标:脚本约 97 KB → 约 40 KB,测试约 2100 行 → 约 900 行。

另外:

- `lint-skills.py` 新增可读性检查:单行长度、SKILL.md 外链数上限、禁用词("按需""视情况"需附触发条件)。
- `export-replica.py` 改为读 frontmatter 后写入,不再用字符串替换。

## 6. 四个在跑项目的影响

| 项目 | 现状 | 动作 |
|---|---|---|
| 108-meowdoku | 路径表干净 | 无需清理 |
| 119-colony-flow | 路径表带 `旧状态/旧采集/旧证据`,有 4029 个 receipt | 清理旧列(**一次性,你逐项确认**);已有 receipt 原地保留,不删除 |
| 120-marble-sort | 带 `旧采集/旧证据`,有 4 个 `task.json` | 清理旧列;`task.json` 内容并入原型 README(可选) |
| 124-bitlife | 路径表干净,有 4 个 `task.json` | 同上 |

原则:技能改完后,先用只读 `paths inspect` 对四个项目各跑一遍,确认能读;**任何项目文件的改动单独确认**。

## 7. 执行顺序

1. **A 文档**:重写 11 个 SKILL.md、合并 main/references、搬移 media-capture 与 gallery、更新 README 与流程图、更新 ADR 0001。
2. **B 脚本与测试**:按 §5 删减。lint 与测试全通过。
3. **C 项目迁移**:四个项目只读检查,再按项目确认清理。
4. **D 回顾**:跑 lint、测试、四个项目的 `paths inspect`,统计体量(目标 md 145 KB → 约 60 KB)。

每一步完成后给你汇报,不连续往下做。

## 8. 需要你批注的点

1. §1.2 三处合并是否接受?
2. §2 把 `gallery*.md` 搬到 `art-studio`,是否可以(涉及另一个技能)?
3. §4.3 用"提交号 + 产物 SHA"代替指纹复用,是否够用?
4. §5 `records` 子命令和 `check_object_index.py` 是否被 `art-studio` 使用,我执行 A 之前会先核实。
5. §6 清理 119、120 的旧列时,是否要先备份?
6. 素材状态改为 candidate/approved/replaced,是否接受?
