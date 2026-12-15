# 产物管理规范

## 目录约定

开工只建[基础文件](../../setup/SKILL.md)，其余按需。原件、派生、回执、交付各有唯一位置，文档只引用大文件。默认忽略 `/data/`、`/artifacts/`、`/.work/`、`/.cache/`、`/.locks/`。跟踪例外须让 Git 能遍历父目录。

| 位置 | 内容 |
|---|---|
| `GLOSSARY.md` | 项目术语 |
| `docs/adr/0001-slug.md` | 范围、引擎、取包、例外、冻结决策 |
| `docs/replica/toolchain.md` | [项目工具选型](../../survey/references/tools.md#项目记录)、版本、实测范围与替代方案 |
| `docs/replica/` | `interaction-paths.md` 规则与入口，`interaction-paths.csv` 交互路径和进度，`gaps.md` 界面与效果差异，`risks.md` 未实测规则与未知服务端行为 |
| `docs/` | `product/<产品>.md` IAA，`platform/<平台>.md` 平台约束、合规和提审，`research/<game>/` 调研与证据索引 |
| `data/` 原版资料 | `raw/` 原包副本，`local/` 固定输入，`manifest.json` 盘点清单与提取结果 |
| `data/extracted/` | `assets/` 素材与资源配置，`levels/` 关卡，`native/` 原生核对样本，`symbols/` 符号索引 |
| `data/captures/<设备>/` | [原版采集](media.md)，按设备归档，日期和批次写入清单 |
| `gallery/` | 图鉴源码及专属脚本。可重建索引、关系、封面放 `.cache/gallery/` |
| `artifacts/` | [复刻端 Demo 媒体](media.md)、`comparison/`、`checks/`，有关卡建 `levels/` |
| `artifacts/art/` | `gen/`、`candidates/`、`approved/`、`retired/` |
| `artifacts/builds/<产品>-<平台>-<皮肤>/` | 按组合覆盖，另留一个回滚候选 |
| `tools/`、`game/` | 正式工程的脚本与引擎工程，细节进 ADR |
| `prototypes/<名称>/` | [独立技术原型](prototypes.md)，内聚自己的 `game/`、`tools/`、`output/` 和 `.work/` |

主题文档不带日期，一次性记录用 `YYYY-MM-DD-说明.md`。迁移时直接改引用，路径对照进 `docs/migration/`，不留别名。

## 本地工作目录

先查项目指令和实际读写路径。已有等价目录沿用，冲突先报告。禁止自动搬迁、改 Git 策略、照抄旧实验目录或写入、清理项目自管工单目录。

- 一次性文件放系统临时目录，退出清理本次创建项。
- 跨会话复用 `.work/<任务>/`，目录内用 [task.json](prototypes.md#任务登记) 登记状态、归属、引用和退出条件。临时文件放进所属任务目录，不散放根目录。
- 任务完成、暂停、取消或中断接续时，按[收尾规则](prototypes.md#收尾与退出)处理。交付时将必要成果转入正式位置，解除正式脚本对临时目录的依赖。唯一输入和未合并改动须保留并登记。
- 可重建的中间数据按[缓存规则](#可重建中间数据)存放。
- `.locks/` 放锁和会话状态，先核实进程与任务，由持有进程释放。
- `data/local/` 保留来源、授权和恢复方式。

`.cache/`、`.locks/` 免逐文件产物清单，仍须核对使用者。`.work/` 的任务登记必须保留。复刻端正式证据、回执和构建进 `artifacts/`；独立原型的产物统一进其 `output/`，按同样的清单与指纹要求登记。禁止仅凭目录名、日期或 Git 忽略规则删除。

## 可重建中间数据

正式工程中可从保留的输入和脚本重新生成、供后续步骤使用的中间数据，必须放在项目根目录 `.cache/` 下。图鉴专用缓存放在 `.cache/gallery/`，独立原型按[原型目录](prototypes.md)管理。

缓存目录只放可重建内容。原版提取结果、唯一输入、人工标注、原始录屏、正式工程资源和验收回执按各自的[目录约定](#目录约定)保留。记录重建所需的输入、脚本和参数。清理前核对引用，用空缓存验证能重建。无法重建时保留现有文件并登记缺口。

## 生命周期

| 级别 | 内容与退场 |
|---|---|
| P 永久 | `data/raw`、`data/extracted`、`data/captures` 原片及来源记录、`docs/adr`。只标 `void` 并记原因 |
| R 可重建 | `levels`、`.cache/gallery`、`comparison`、`checks`。回执附重建命令 |
| T 临时 | `art/gen`、`art/candidates`、过期构建。保留当前回滚候选 |
| D 派生交付 | `art/approved`、当前构建。被取代降为 T |

## 产物清单

survey 用 `data/manifest.json` 记录[全量盘点](../../survey/references/inventory.md#全量盘点)的清单和缺口，引用分类清单。全量提取时按类回填结果。[采集清单](media.md#采集清单)每批一个 JSON 数组，图鉴直接读取，子目录免清单。

其他正式产物每目录一份[生命周期清单](checks.md#记录)。至少记 `path`、`tier`、`status`、`produced_by`、`inputs`（含 sha256）、`superseded_by`、`used_by`，拿不到的字段写“不可得”。

## 产物复用

### 指纹

输入版本与关键文件 SHA、工具版本、脚本内容哈希、参数、输出格式版本。

### 复用条件

逆向、解包、检查和构建用 [reuse](checks.md#复用) 比对上次记录。指纹匹配且产物完整才复用，只重跑失效部分。

## 产物退场

有效项标 `active`。被取代标 `superseded`，被推翻保留原文标 `void`，P 级按上表。记原因与替代项，查全并更新引用后才可删 R、T 文件。条目保留标 `deleted`，清理日志列删除项、依据和重建命令。
