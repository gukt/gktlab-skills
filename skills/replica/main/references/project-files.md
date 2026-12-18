# 项目文件

目录、创建时机、保留规则、工具登记和技术原型。已有项目沿用等价路径，不自动搬迁。

提取物按图片、字体、动画、粒子、动效、音频、配置等类别可查即可。关卡数据按需登记。引擎内部目录和恢复工具由项目决定。图库按设备清单定位截图、录像、片段和回执，避免依赖固定子目录。

## 未解决问题

发现就加，同一问题就地更新，复验通过就删。按优先级写清问题、影响和复验条件，详情链接到证据或专题文档。风险写明需要核实什么，确认后转为缺口，排除后删除。路径进度留在路径表，回执留在检查目录。已有等价清单沿用原处，不重复建账。

## 目录

```text
项目根目录/
├─ README.md  AGENTS.md  GLOSSARY.md  .gitignore  justfile
├─ GAP.md                     # 有未解决问题时创建
├─ docs/
│  ├─ adr/                    # 决策：范围、引擎、授权、例外、冻结（NNNN-主题.md）
│  ├─ research/               # 原版调研与机制分析
│  ├─ replica/
│  │  ├─ interaction-paths.md / .tsv   # 路径说明与进度表
│  │  └─ toolchain.md                  # 工具选型与实测
│  ├─ product/                # IAA 产品文档
│  └─ platform/               # 平台约束、适配与提审
├─ data/
│  ├─ manifest.json           # 来源、盘点、提取状态与缺口
│  ├─ raw/                    # 只读原包
│  ├─ extracted/              # 原版提取结果（含 manifest.json）
│  ├─ captures/<设备>/        # 实机媒体与 manifest.json
│  └─ local/                  # 本机输入与人工标注，单独备份
├─ game/                      # 正式工程，直接放 Assets 或 assets
├─ prototypes/<名称>/         # 技术原型（可选）
├─ tools/                     # 可复用项目工具：README.md、tools.tsv、<用途>/
├─ artifacts/
│  ├─ builds/<变体>/          # 可运行构建
│  ├─ checks/<批次>/          # 验证报告、截图、录像、回执
│  ├─ comparison/<批次>/      # 对比图与差异报告
│  ├─ levels/                 # 关卡成果（关卡类游戏）
│  └─ art/<皮肤>/             # 素材：assets.json、gen、candidates、approved、retired
├─ gallery/                   # 项目独立图鉴（按需）
├─ .cache/                    # 可重建的中间数据
└─ .work/                     # 临时与跨会话文件
```

`<变体>` 用项目自己的命名，例如 `baseline`、`iaa-wechat`、`reskin-a`。

## 创建时机

| 时机 | 创建 |
|---|---|
| 立项 | README、.gitignore、GLOSSARY、范围 ADR、路径说明与 TSV、`toolchain.md` |
| 首次保存原包、盘点、提取或采集 | `data/README.md`（嵌套列表，每项一句用途）、`data/manifest.json` |
| 出现协作或导航需求 | AGENTS.md、justfile、`docs/README.md` |
| 发现差异或风险 | 根目录 `GAP.md` 只留未解决项。影响决策的未知项放在可选的“风险”节 |
| 其余 | 随任务按需创建 |

需要图鉴时在项目根目录维护独立的 `gallery/`，用 `just gallery` 启动。端口沿用工作区 README 和已有分配，先查占用。编号项目默认编号加 4000，多服务再乘 10 后从末位 0 递增。

## 保留规则

用一条规则代替生命周期分级：

- **永不删除**：原包、提取结果、原始录像、实机证据、ADR、人工标注。
- **可重建后清理**：`.cache/`、过期构建、`gen/` 和 `candidates/` 中已被取代的素材。保留当前和一个回滚候选。
- 删除前查全引用，禁止仅凭目录名、日期或 Git 忽略规则判断。
- 被取代的素材标 `replaced`，确认零引用后移入 `retired/`。

可重建数据放 `.cache/`，记录输入、脚本和参数。清理前验证空缓存能重建，失败则保留并登记缺口。

## 清单与回执

- **清单**（`manifest.json`）：登记一个目录下的文件。`data/`、`data/extracted/`、每个采集设备目录各一份。
- **回执**：按批次或任务写**一份**，记录命令、输入版本、结果、证据路径和未覆盖项。不要每次执行写一份。
- **构建复用**：按 [build](../../build/SKILL.md#步骤) 核对目标、有效输入和完整产物清单。部署另验。

## Git

- 跟踪：`data/README.md`、总清单、设备清单、截图、精选片段、采集回执。
- 忽略：原包、提取目录及其清单、`data/local/`、原始录像、`artifacts/`、`.work/`、`.cache/`。
- 主题文档不带日期，一次性记录用 `YYYY-MM-DD-说明.md`。

## 项目工具

先查 `tools/README.md` 复用现有工具。

| 用途 | 位置 |
|---|---|
| 一次性分析 | `.work/<任务>/` |
| 项目复用、复查或重建 | `tools/<用途>/` |
| 原型专用 | `prototypes/<名称>/tools/` |
| 来自技能的脚本 | 复制进 `tools/<用途>/` 并登记，文件头注明来源和版本 |

`tools/README.md` 每组一行：工具组、用途、状态（在用 / 按需 / 待退役）、退出条件。每个脚本在 `tools/tools.tsv` 登记一行：

```tsv
工具	状态	用途	命令	输入	输出	使用者	退出条件
report.py	按需	汇总检查	python3 tools/validation/report.py	检查回执	验收报告	发布复核	相同输入下新旧报告一致
```

- 第一列相对 `tools/`，命令从项目根运行。
- **项目不得引用技能目录**（`~/.agents/skills`、`~/.codex/skills` 或本仓库路径）。技能可以被升级或删除，项目工具必须能独立运行。`check_tools.py` 会把这类引用报为问题。
- 迁移或退役前核对脚本、文档、构建、原型对它的引用，用相同输入验证替代结果，再移除并在 README 的"已退役"记录原路径、原因和替代入口。
- 只读检查：`python3 -B scripts/check_tools.py /项目根目录`。`issues` 有误返回 1，`review` 列待退役项。

## 技术原型（可选）

独立验证样本放 `prototypes/<名称>/`：

```text
README.md   用途、运行方法、结果、限制、状态与退出条件
game/       独立引擎工程与所需资源
tools/      原型专用脚本
output/     构建、媒体、报告和回执
```

- 原包和提取结果从项目 `data/` 只读引用，在 README 登记版本。
- 正式脚本不依赖原型的临时文件。
- Git 保留源码和 README，只忽略产物和引擎缓存，不整体忽略 `prototypes/`。

README 写明状态：进行中、暂停、完成并保留回归、已转入正式实现、已清理。

清理原型前：

1. 唯一材料和需保留的结果已归档。
2. 正式脚本、文档、图鉴不再依赖它，共享文件只移交归属。
3. 相关进程和录制已结束。
4. 预览要删除的目录、保留项和外部引用，再执行。
5. 在 `docs/replica/` 留一行收尾记录：决定、保留去向、时间。
