# 产物管理规范

## 目录约定

下图列出各类文件的去处。开工只建[项目初始化](../../setup/SKILL.md)列出的基础文件。

默认忽略 `/data/`、`/artifacts/`、`/.work/`、`/.cache/`、`/.locks/`。需要跟踪其中的文件时，确保 Git 能遍历它的父目录。

原件、派生、回执、交付分开；文档只引用，不存大文件；每个产物只有一个固定去处。

```
<project>/
├── GLOSSARY.md
├── docs/
│   ├── adr/               范围、引擎、取包、例外、冻结
│   ├── replica/interaction-paths.md   交互路径表
│   ├── replica/gaps.md    界面与效果与原版的差异清单（GAP）
│   ├── replica/risks.md   风险清单：实机没验证的规则、无法确认的服务端行为
│   ├── product/<产品>.md  IAA 产品文档
│   ├── platform/<平台>.md 平台约束、合规、提审材料
│   └── research/<game>/   调研文本与证据索引
├── data/                  原版来源与本地输入，只读，默认 Git 忽略
│   ├── manifest.json      本地盘点与提取汇总
│   ├── raw/               原包只读副本
│   ├── extracted/         按需建立分类目录
│   │   ├── assets/        素材与资源配置
│   │   ├── levels/        关卡数据
│   │   ├── native/        原生代码核对样本
│   │   └── symbols/       符号索引
│   └── local/             项目本地固定输入
├── artifacts/             过程产物，Git 忽略
│   ├── captures/<批次>/{screenshots,videos,clips,receipts}/
│   ├── demo-media/  comparison/  checks/  gallery/
│   ├── levels/            有关卡时
│   ├── art/{gen,candidates,approved,retired}/
│   └── builds/<产品>-<平台>-<皮肤>/
├── tools/                 脚本只放这里
└── game/                  引擎工程
```

- 引擎工程固定叫 `game/`，不随引擎改名；引擎相关细节写进 ADR。
- 构建目录按组合固定，新构建覆盖旧构建，另留一个回滚候选。
- 目录搬家直接改引用，路径对照写进 `docs/migration/`，不留别名层。
- 主题文档不带日期；一次性记录 `YYYY-MM-DD-说明.md`；决策 `docs/adr/0001-slug.md`。

## 本地工作目录

先查项目指令和实际读写路径。项目自管的工单目录不写入、不清理。已有项目沿用等价目录，遇到冲突先指出，别自动搬迁、改 Git 策略或照抄旧实验目录。新目录按需创建。

| 内容 | 去处与处理 |
|---|---|
| 一次性中间文件 | 用系统临时目录，退出时清理本次创建的文件。 |
| 跨会话工作 | 复用 `.work/<任务>/`。收尾时交付成果，保留唯一输入和未合并改动，已结束的历史材料按需移到仓库外归档。 |
| 可重建缓存 | `.cache/`。确认重建输入、方法和引用，停用后再清。唯一的创作草稿和原始录屏不得按缓存清理。 |
| 运行锁与会话状态 | `.locks/`。由持有进程释放，先核实进程和任务状态。 |
| 固定本地输入 | `data/local/`。保留来源、授权和恢复方式，按输入保护。 |

本地工作目录不要求产物清单。正式证据、回执和构建放在 `artifacts/`。目录名、日期和 Git 忽略规则都不能证明文件可以删除。

## 生命周期

- **P 永久**：`data/raw`、`data/extracted`、`captures` 原片、`docs/adr`。不删，只标 `void` 并写原因。
- **R 可重建**：`levels`、`gallery`、`comparison`、`checks`。回执写重建命令，删前核对引用。
- **T 临时**包括 `art/gen`、`art/candidates` 和过期构建。保留当前回滚候选，其他按退场流程核对。
- **D 派生交付**：`art/approved`、当前构建。被取代后降为 T。

## 产物清单

- `data/manifest.json` 由 survey 维护，汇总[本地盘点](../../survey/references/inventory.md)，引用各类产物清单。
- 采集批次用 [媒体清单](media.md#采集清单)。每批一个 JSON 数组，图鉴直接读取。采集子目录无需另写清单。
- 其他正式产物沿用生命周期清单。每个产物目录一个，每条至少包含 `path`、`tier`、`status`（active / superseded / void / deleted）、`produced_by`、`inputs`（含 sha256）、`superseded_by`、`used_by`。拿不到的字段写“不可得”。

## 产物复用

逆向、解包、检查和构建都按以下规则判断能否复用已有结果。

### 指纹

指纹记录生成产物时的关键条件，包括输入版本、关键文件 SHA、工具版本、脚本内容哈希、运行参数和输出格式版本。

### 复用条件

将当前指纹与上次记录逐项比对。指纹匹配且产物完整时，直接复用。只重跑失效的部分。

## 产物退场

1. 产物被取代或结论被推翻时，更新状态，写明原因和替代项。保留被推翻的结论原文，标为 `void`。
2. 查找并更新所有引用，再处理旧文件。
3. P 级只标记，保留文件。R、T 级可删除文件，保留清单条目并标为 `deleted`。
4. 在清理日志中记录删除的文件、删除依据和重建命令。
