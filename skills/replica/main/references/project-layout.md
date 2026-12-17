# 项目目录规范

## 目录约定

按用途查找位置，按[创建时机](#创建时机)补缺项。已有项目沿用等价路径。原件、派生文件、回执和交付物各存一处，文档用链接引用大文件。

```text
项目根目录/
├─ README.md                    # 项目目标、运行方式、常用命令与文档入口
├─ AGENTS.md                    # 项目专属协作约定、操作限制与规范例外
├─ GLOSSARY.md                  # 游戏术语、领域概念及统一命名
├─ .gitignore                   # 本地数据、生成产物与临时文件的忽略规则
├─ justfile                     # 常用开发、构建、验证与发布命令入口
│
├─ docs/                        # 项目知识、决策与实施记录
│  ├─ README.md                 # 文档分类、阅读顺序与主题导航
│  ├─ adr/                      # 重要决策、选择依据与适用范围
│  │  └─ NNNN-<主题>.md         # 每份记录一项决策，如范围、引擎、取包、例外或冻结
│  ├─ research/                 # 原版调研、机制分析、研究结论与证据索引
│  ├─ replica/                  # 复刻实施进度与验收记录
│  │  ├─ toolchain.md           # 工具选型、版本、实测范围与替代方案
│  │  ├─ interaction-paths.md   # 交互路径定义、维护规则与清单入口
│  │  ├─ interaction-paths.tsv  # 路径、前置条件、证据与各阶段进度
│  │  ├─ gaps.md                # 已确认的复刻差异、影响及修复状态
│  │  └─ risks.md               # 未验证假设、未知行为及潜在影响
│  ├─ product/                  # 产品需求、功能取舍与商业化方案
│  ├─ platform/                 # 平台适配、合规要求与提审方案
│  └─ migration/                # 结构迁移、路径对照与兼容性说明
│
├─ data/                        # 原版资料及项目依赖的基础数据
│  ├─ README.md                 # 数据导航，按层级列出重要目录、文件与清单入口
│  ├─ manifest.json             # 原版资料来源、盘点结果、提取状态与缺口
│  ├─ raw/                      # 当前构建的只读原包和其他原始输入
│  ├─ extracted/                # 从原版提取的素材、配置、关卡与程序结构
│  │  └─ manifest.json          # 当前构建的产物路径、大小和文件指纹
│  ├─ captures/                 # 原版实机截图、录屏及关键片段
│  │  └─ <device-name>/manifest.json   # 该设备的采集文件、版本、来源、时间与批次索引
│  └─ local/                    # 本机固定输入与人工标注，单独备份
│
├─ .studio/                     # 图鉴和美术工作台
│  ├─ project.json              # 按需初始化，纳入 Git
│  ├─ annotations/              # 本机收藏、标签、笔记
│  ├─ production/、scenes/      # 本机制作记录与实景，单独备份
│  └─ app/、cache/、run/        # 部署产物、索引、进程状态与日志
├─ game/                        # 正式工程根目录，直接放 Assets 或 assets，不再嵌套项目名
├─ prototypes/                  # 独立运行的技术原型与可行性验证工程
├─ tools/                       # 按用途分组的可复用项目工具
│  ├─ README.md                 # 工具分组、用途、入口与维护状态
│  ├─ tools.tsv                 # 项目工具登记表
│  └─ <用途>/README.md          # 组内工具、调用方式、依赖与退出条件
│
├─ artifacts/                   # 工程实施产生的阶段成果与验证证据
│  ├─ builds/                   # 按产品、平台与皮肤区分的可运行构建
│  ├─ checks/                   # 功能、性能、兼容性与回归验证的报告、截图、录像和回执
│  ├─ comparison/               # 原版与当前实现的对比图及差异测量结果
│  ├─ levels/                   # 关卡成果（仅关卡类游戏）
│  └─ art/                      # 美术生成、筛选与确认过程中的阶段成果
│
├─ .cache/                      # 可由保留的输入和脚本重建的中间数据
├─ .work/                       # 跨会话任务、临时文件与未完成工作
│  └─ <任务>/task.json          # 任务状态、文件归属、引用与退出条件
└─ .locks/                      # 进程锁、设备占用与并发协调状态
```

目录细节见 [`extracted/` 提取分类与版本](../../survey/references/data-extraction.md#提取目录结构)、[`captures/` 采集目录与设备命名](media-capture.md#采集目录与设备命名) 和 [`art/` 美术专项通用目录结构](../../reskin-produce/SKILL.md#通用目录结构)。

## 创建时机

| 时机 | 创建或复用 |
|---|---|
| [项目初始化](../../setup/SKILL.md) | 根目录的 README、.gitignore、GLOSSARY，范围 ADR、交互路径说明与 TSV、工具选型记录。旧表按[接续规则](interaction-paths.md#接续旧表)处理。 |
| 用户同意首次接入[图鉴](workflow.md#并行选择) | 用 `just gallery` 调用Art Studio 的 /gallery，工程只提供数据和端口。 |
| 出现协作或导航需求 | 项目有专属约定时补 AGENTS.md，需统一命令时补 justfile，文档需分组导航时补 docs/README.md。首次建工具组时补[两级索引](project-tools.md#两级登记)。 |
| 发现差异或风险 | 已确认的偏差记入 gaps.md，尚待验证的行为记入 risks.md。验证后更新结论，确认有偏差时链接对应差异。 |
| 执行任务 | 随盘点、采集、产出或跨会话工作创建相应记录。其余目录按需建立，技术栈配置随工程维护。 |

## 数据目录

首次保存原包、盘点、提取或采集数据时，维护一份 `data/README.md`。用嵌套列表按实际目录层级写，每项一句用途。链接总清单、设备清单和相关工具。只在本机存在的文件写相对路径。子目录无需重复写说明，已有独立文档可直接链接。

- `raw/` 和 `extracted/` 默认直接放当前构建，版本和指纹记在清单中。换版前核对并归档旧输入、产物和清单，避免混写。已有多版本工程沿用项目约定。
- `captures/` 按设备归档，跨版本复用设备目录。详见[采集目录与设备命名](media-capture.md#采集目录与设备命名)。
- 迁移时检查脚本、原型输入、清单、文档和缓存。保留历史回执，记录路径对照。按原始指纹核对文件，按稳定 ID 核对对象、引用和标注。

## 正式工程产物

新项目复用[组合名](interaction-paths.md#组合回归)。执行 ID 在本组合内唯一，重验新建目录。旧项目沿用原址，回执记录实际路径。

| 内容 | 默认路径 |
|---|---|
| 当前构建 | `artifacts/builds/<组合>/` |
| 构建、检查、真机回执 | `artifacts/checks/<组合>/<执行ID>/receipt.json`，证据和构建身份同目录 |
| 比较报告与差异图 | `artifacts/comparison/<组合>/<执行ID>/report.md`，按路径 ID 分节 |
| 皮肤台账 | `artifacts/art/<皮肤>/assets.json`，阶段目录与台账同级 |

共用素材按皮肤保存。产品或平台专属素材在各阶段目录内按组合分开，台账记适用范围。原型继续使用自身 output。

## 跨目录通用文件

| 文件 | 记录对象 |
|---|---|
| README.md | 当前目录的用途、内容组织和使用入口 |
| [manifest.json](artifacts.md#产物清单) | 一组文件的清单。来源、依赖和状态按所属专项记录 |
| [receipt.json](artifacts.md#执行回执) | 一次执行的输入、参数、结果、证据和复现方式 |
| [task.json](prototypes.md#任务登记) | 一个跨会话任务的状态、工作文件与退出条件 |

## 管理规则

- **接续**　先查项目指令和读写路径。冲突先报告。禁止自动搬迁、改 Git 策略或照搬旧实验目录。禁止写入或清理项目自管工单目录。
- **Git**　保留 `data/README.md`、总清单、盘点索引、设备清单、截图、精选片段和采集回执。默认忽略原包、提取目录及其本机清单、`data/local/`、原始录像、裁剪前归档、`artifacts/`、`.work/`、`.cache/`、`.locks/`。跟踪例外须允许 Git 遍历父目录。
- **文档**　主题文件不带日期，一次性记录用 `YYYY-MM-DD-说明.md`。迁移时改引用、记路径对照，不留别名。
- **决策**　工程与[项目工具](project-tools.md)决策记入 ADR，[工具选型](../../survey/references/tool-selection.md#项目记录)记入 toolchain.md。[原型](prototypes.md)产物归自身 `output/`，沿用清单与指纹规则。

### 本地工作目录

- 一次性文件放系统临时目录，退出只清本次创建项。锁由持有进程释放，先核实进程和任务。
- 跨会话文件归任务目录，不散放根目录。保留 [task.json](prototypes.md#任务登记)，记状态、归属、引用和退出条件。
- 完成、暂停、取消或中断接续时按[收尾规则](prototypes.md#收尾与退出)保留并登记唯一输入和未合并改动。交付时移交成果，解除正式脚本对临时目录的依赖。

## 游戏项目入口

- 编号项目在 AGENTS.md 用一行指向 `~/projects/README.md` 的「本地端口」和项目 `ports.json`。统一提供 `just dev`、`just build`、`just preview`、`just gallery`、`just check`、`just test` 和 `just ports`。
- 新工程复用公共 Gallery，无需复制前端或安装依赖。按需启用 Art Studio，用 init 按实际引擎初始化，已有配置保留，再提供 `just studio`。仅关卡类游戏按需接入关卡图鉴。

## 专项规范

- **规划与实施**　[交互路径与进度](interaction-paths.md) · [工具选型](toolchain.md) · [项目工具管理](project-tools.md) · [原型与任务收尾](prototypes.md)
- **数据与证据**　[数据盘点](../../survey/references/data-inventory.md) · [数据提取](../../survey/references/data-extraction.md) · [采集与媒体](media-capture.md) · [图鉴](../../implement/references/gallery.md) · [关卡产物](../../implement/references/level-data.md)
- **验证与交付**　[产物管理](artifacts.md) · [校验规则](validation.md) · [构建与回滚](../../build/SKILL.md) · [美术生产](../../reskin-produce/SKILL.md#通用目录结构) · [替换与退场](../../reskin-swap/SKILL.md)
