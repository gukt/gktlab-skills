# 项目初始化与路径写入

Python 3.10+，POSIX 文件锁。`$R` 为 [replica.py](../scripts/replica.py) 绝对路径，`$T` 为项目路径表。按[路径表](interaction-paths.md)核实角色、报告、缺口与授权。仅在已确认范围内按预览参数应用，快照过期先重读、合并。

## 初始化

```sh
python3 "$R" setup inspect .
python3 "$R" setup plan . --name 蓝星 --summary 种花 --acceptance '样本 A'
python3 "$R" setup apply . --name 蓝星 --summary 种花 --acceptance '样本 A' --plan "$PLAN"
```

在已有根目录运行。只查用 `inspect`。复核 `plan` 的新增和复用项，取 `plan_sha256` 作 `$PLAN`。`apply` 只逐个原子创建缺失文件，不建仓、改旧文件或迁移旧表。中断后重查。

- 先确认现有路径。脚本在常用文档目录查找同名文件和编号范围决策。非标准位置、等价文档或自定义编号用 `--path scope=docs/adr/03-range.md` 等逐项指定。键为 `readme`、`ignore`、`glossary`、`scope`、`paths`。
- 按[初始化规则](../../setup/SKILL.md)提供 `--goal`、`--reference`、`--implementation`、`--acceptance`、`--release`、`--context`（平台、授权与技术选择）。新建词表需提供玩法简介，已启用的关卡能力逐项传 `--term 求解器` 等。
- 核对 `review` 和 `git_check_ignore`。同义词、已有文档缺项和跟踪例外按项目约定处理。完成后复查，预期 `create` 为空。

## 写入路径表

默认预览。核对后取 `table_sha256` 作 `$SHA`，原命令追加 `--apply "$SHA"`。单表串行写。多表、歧义或非标准结构保留现场，按原规则核对。

```sh
python3 "$R" paths update "$T" --actor implement --id A --add --set '交互路径=首页 → 开局'
python3 "$R" paths update "$T" --actor playtest --id A --set 动态证据=E1 --set 采集=已采集
python3 "$R" paths migrate "$T" --actor setup
python3 "$R" paths invalidate "$T" --actor build --variant Web --reason '交付包 SHA 变化'
```

- `update` 按[分工](interaction-paths.md#分工)写自己的字段。静态线索和动态证据分别追加，旧表仍用 `证据`，清除“需补采”附 `--receipt` 复查依据。精修放行把报告、决定或原因写在状态旁。变体写入附已核对的回执引用 `--receipt`。首次适配可加 `--init-variant Web --set Web·平台=平台已构建`。变体新增路径用 `--product-plan` 引用已确认方案。样本试跑不写正式验收。
- `migrate` 仅供 setup 或 main 显式将旧表转为 Markdown 分块清单。保留旧状态、原证据及变体。已核实的旧结论用 `--review` 传[复核数据](checks.md#路径与冻结)中的表哈希和对应路径依据。未核实的旧证据保留原文，采集保持待办。仅在确认全表证据都是静态线索时加 `--static-only`。
- `invalidate` 在整包失效时重置该组合的平台字段，已验路径退回待回归。局部变动时重复传 `--id` 列明受影响路径和相邻流程，只标待回归。旧结果和原因留在表后，保留原回执。
