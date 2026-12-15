# 只读检查

`$R` 指向 [replica.py](../scripts/replica.py)，Python 3.10+。输出 JSON，退出码 0 通过、1 有差异、2 输入或读取失败。JSON 可传 `-` 读标准输入，路径相对当前目录。沿用现有数据，可临时转换输入。旧格式不兼容时按原规则核对，不迁移项目。

## 记录

`python3 "$R" records evidence records.json` 检查单条记录或数组。类型可选 [evidence](evidence.md#记录字段)、[artifact](artifacts.md#产物清单)、[gallery](../../implement/references/gallery-schema.md)、[asset](../../reskin-produce/SKILL.md)。检查字段与枚举，图鉴传完整数组以核对链接。盘点汇总和[采集清单](media.md#采集清单)各用自己的格式。

## 复用

```sh
python3 "$R" identity spec.json dist
python3 "$R" reuse spec.json dist previous.json
```

每个独立重跑单元一份 `spec.json`，路径相对该文件。可用 `python3 "$R" spec previous.json` 起草，再核对本次工具版本、路径、参数和组合。构建覆盖源码、资源和配置。

```json
{
  "kind": "build",
  "variant": {"product": "baseline", "platform": "web", "skin": "default"},
  "input_version": "v1", "inputs": ["src", "assets", "config.json"],
  "tools": {"compiler": "1.0"}, "scripts": ["build.py"],
  "parameters": {"debug": false}, "format_version": "1"
}
```

普通产物用 `"kind": "artifact"`，省略 `variant`。传文件或目录（按相对文件名和内容哈希汇总，拒绝符号链接）。成功时把 `identity` 结果随回执存到被测目录外，供下次作 `previous.json`。

输入完整稳定才用 `reusable`。只比所列输入与实际产物，设备、状态、覆盖范围和实际加载版本另验。

## 路径与冻结

```sh
python3 "$R" paths interaction-paths.csv
python3 "$R" check-freeze interaction-paths.csv review.json
```

传入 CSV 数据文件。兼容旧 Markdown 表格和分块。为兼容旧接口，`cells` 和 `progress` 中的“可一键到达”对应 CSV 的“直达”，旧表无依据的采集、精修暂按待办。加 `--draft A B` 生成范围草稿。按 ADR 和报告填写，表变更须重查并更新 `table_sha256`。

```json
{
  "table_sha256": "<本次表 SHA>", "adr": "0001-scope.md",
  "scope_complete": true, "mechanics": true, "console": true,
  "levels_playable": true, "level_counts": true,
  "paths": {
    "A": {"report": "R1", "capture_required": true, "capture_verified": "E1"},
    "B": {"skip_decision": "ADR2", "capture_required": false}
  }
}
```

- `paths` 只列本次基准验收范围，核实清单完整才填 `scope_complete`。其余布尔值分别表示机制、控制台覆盖、关卡加载与可玩性、数量对账已通过。无关卡时用 `no_levels_reason` 说明原因，省略两个关卡字段。
- 按精修状态提供报告 `report`、用户跳过决定 `skip_decision` 或无视觉表现的原因 `no_visual_reason`。有独立精修字段时引用应出现在精修字段。旧表缺控制台列、迁移后标“旧表未记录”或受限时用 `console_verified` 引用覆盖或限制复核记录。
- 需要采集时，核实来源、内容和连续性后将动态证据（旧表用证据列）对应的完整 ID 或路径填入 `capture_verified`。仍有“需补采”时，只有确认缺口属于非必过项才填 `optional_gap_basis` 并附依据。
- `ready` 列单条放行结果。`eligible` 仅判断所填事实是否满足本次范围的[冻结条件](interaction-paths.md#冻结)。报告真实性和范围由主入口复核。脚本不改表、不打标签。
