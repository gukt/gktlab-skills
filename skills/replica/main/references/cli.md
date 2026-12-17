# 命令行

`$R` 为 [replica.py](../scripts/replica.py) 的绝对路径，Python 3.10+，只用标准库。输出 JSON，退出码 0 通过、1 有差异、2 输入或读取失败。

只读命令直接运行。写入命令默认只预览，核对后取 `plan_sha256`，原命令追加 `--apply "$SHA"` 才落盘。

## setup

```sh
python3 "$R" setup inspect .
python3 "$R" setup plan . --name 蓝星 --summary 种花 --acceptance '样本 A'
python3 "$R" setup apply . --name 蓝星 --summary 种花 --acceptance '样本 A' --plan "$PLAN"
```

- 在已有项目根目录运行。`inspect` 只查。`plan` 列新增和复用项。`apply` 只原子创建缺失文件，不建仓、不改旧文件、不迁移。
- `--engine unity|cocos|web` 选择 `game/` 的忽略规则，未指定按工程标记判断。已有 `.gitignore` 只给 `ignore_suggestions`。
- `--goal`、`--reference`、`--implementation`、`--acceptance`、`--release`、`--context` 写入范围 ADR。`--term 求解器` 逐项启用关卡术语。
- 文档在非标准位置时，用 `--path scope=docs/adr/03-range.md` 指定。键为 `readme`、`ignore`、`glossary`、`scope`、`paths`、`toolchain`。
- 完成后复查，预期 `create` 为空。

## paths inspect

```sh
python3 "$R" paths inspect docs/replica/interaction-paths.tsv
```

只读。检查固定列、ID 唯一、状态取值，"已采集"必须有动态证据，"不可达"必须写原因。输出每条路径、进度统计和待补采的 ID。额外列不校验。

## paths update

`$T` 为项目的 `interaction-paths.tsv`。

```sh
python3 "$R" paths update "$T" --actor implement --id A --add --set '交互路径=首页 → 开局'
python3 "$R" paths update "$T" --actor playtest --id A --set 动态证据=E1 --set 采集=已采集
python3 "$R" paths update "$T" --actor platform --id A --set 微信=已构建
```

- `--actor` 取 `main`、`implement`、`playtest`、`ui-polish`、`platform`、`build`、`iaa`、`reskin`。可写的列见[谁写哪一列](interaction-paths.md#谁写哪一列)，`main` 不受限，`缺口` 列任何角色可写。
- 状态列的值必须以合法状态开头，后面可附原因，如 `不可达（缺入口）`。
- 写入加文件锁，只改指定行，其他行逐字节保留。
- 额外列（如变体列）不存在时自动在末尾新建，其他行填"—"。
