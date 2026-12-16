# 校验规则

命令示例、输入格式和退出码见 [CLI](cli.md)。自动校验覆盖结构、字段与一致性，证据真实性和实际覆盖范围由负责人复核。

## 记录

类型可选 [evidence](evidence.md#记录字段)、[artifact](artifacts.md#产物清单)、[gallery](../../implement/references/gallery-schema.md)、[asset](../../reskin-produce/SKILL.md)。检查字段与枚举，图鉴传完整数组以核对链接。盘点汇总和[采集清单](media-capture.md#采集清单)各用自己的格式。

## 复用

输入完整稳定、指纹一致且产物 SHA-256 匹配时才采信 `reusable`。只比较所列输入与实际产物，设备、状态、覆盖范围和实际加载版本另验。详见[产物复用](artifacts.md#产物复用)。

## 路径与冻结

按[命令示例](cli.md#路径与冻结)生成草稿。先检查路径 ID、字段、状态及缺口，再对照范围 ADR 填写复核数据。

- `outside_scope` 列出清单中未选路径。新草稿在 `excluded` 按 ID 记录排除依据，样本以 ADR 为准，变体新增路径单列排除。旧复核记录缺此字段时由主入口逐条核对。
- `paths` 只列本次基准验收范围，核实清单完整才填 `scope_complete`。其余布尔值分别表示机制、控制台覆盖、关卡加载与可玩性、数量对账已通过。无关卡时用 `no_levels_reason` 说明原因，省略两个关卡字段。
- 按精修状态提供报告 `report`、用户跳过决定 `skip_decision` 或无视觉表现的原因 `no_visual_reason`。有独立精修字段时引用应出现在精修字段。旧表缺控制台列、迁移后标“旧表未记录”或受限时用 `console_verified` 引用覆盖或限制复核记录。
- 新草稿的 `evidence_ids` 列出冻结范围内的证据引用，包含所有必采项的 `capture_verified`。旧记录未列集合时在冻结前另核对。
- 需要采集时，核实来源、内容和连续性后将动态证据（旧表用证据列）对应的完整 ID 或路径填入 `capture_verified`。仍有“需补采”时，只有确认缺口属于非必过项才填 `optional_gap_basis` 并附依据。

| 输出 | 判读 |
|---|---|
| `ready` | 路径已通过实现与精修检查。仍可能缺必需证据、补采复核或控制台覆盖 |
| `eligible` | 本次声明范围的[冻结条件](interaction-paths.md#冻结)是否全部通过校验 |
| `issues` | 未通过的条件和对应路径 |

即使所有路径都在 `ready`，只要 `eligible` 为 false 就不能冻结。校验不改表、不打标签。主入口仍须复核范围与证据。
