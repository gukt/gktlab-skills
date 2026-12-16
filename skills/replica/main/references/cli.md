# Replica 命令行工具

Python 3.10+。`$R` 为 [replica.py](../scripts/replica.py) 的绝对路径。输出 JSON，退出码 0 通过、1 有差异、2 输入或读取失败。JSON 可传 `-` 读标准输入，路径相对当前目录。沿用现有数据，可临时转换输入。旧格式不兼容时按原规则核对，不迁移项目。

只读命令可直接运行。写入命令先预览，再按计划哈希应用。命令校验范围见[校验规则](validation.md)。

- [初始化](#初始化) — setup inspect、plan、apply
- [记录](#记录) — records
- [复用](#复用) — identity、spec、reuse
- [路径与冻结](#路径与冻结) — paths inspect、check-freeze、verify-baseline
- [写入路径表](#写入路径表)与[组合回归写入](#组合回归写入) — paths update、invalidate、migrate

## 记录

`python3 "$R" records evidence records.json` 校验单条记录或数组。支持 evidence、artifact、gallery、asset，见[记录类型](validation.md#记录)。

`python3 "$R" draft-artifact dist --input src --input config.json` 输出一条带输入 SHA 的清单草稿。补齐生产者、级别、状态与依赖后合入清单。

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

复用前核对[复用条件](validation.md#复用)。

## 项目工具

工具登记和退役候选见[只读检查](project-tools.md#只读检查)。

## 路径与冻结

```sh
python3 "$R" paths inspect interaction-paths.tsv
python3 "$R" check-freeze interaction-paths.tsv review.json
```

传入 TSV 数据文件。兼容旧 CSV、Markdown 表格和分块。为兼容旧接口，`cells` 和 `progress` 中的“可一键到达”对应 TSV 的“直达”，旧表无依据的采集、精修暂按待办。加 `--draft A B` 生成范围草稿。按 ADR 和报告填写，表变更须重查并更新 `table_sha256`。

```json
{
  "table_sha256": "<本次表 SHA>", "adr": "0001-scope.md",
  "excluded": {}, "evidence_ids": ["E1"],
  "scope_complete": true, "mechanics": true, "console": true,
  "levels_playable": true, "level_counts": true,
  "paths": {
    "A": {"report": "R1", "capture_required": true, "capture_verified": "E1"},
    "B": {"skip_decision": "ADR2", "capture_required": false}
  }
}
```

按[冻结校验规则](validation.md#路径与冻结)填写复核数据。`ready` 只看实现与精修，范围校验看 `eligible`。

## 写入前提

写入使用 POSIX 文件锁。`$T` 指向项目的 `interaction-paths.tsv`。按[路径表](interaction-paths.md)核实角色、报告、缺口与授权。仅在已确认范围内按预览参数应用，快照过期先重读、合并。

## 初始化

引擎已定可传 `--engine unity|cocos|web` 选择 game 下的忽略规则。未指定按现有工程标记判断。已有 .gitignore 只列 `ignore_suggestions`，核对实际目录、现行规则与 Git 例外后再处理。

```sh
python3 "$R" setup inspect .
python3 "$R" setup plan . --name 蓝星 --summary 种花 --acceptance '样本 A'
python3 "$R" setup apply . --name 蓝星 --summary 种花 --acceptance '样本 A' --plan "$PLAN"
```

在已有根目录运行。只查用 `inspect`。复核 `plan` 的新增和复用项，取 `plan_sha256` 作 `$PLAN`。`apply` 只逐个原子创建缺失文件，不建仓、改旧文件或迁移旧表。中断后重查。

- 先确认现有路径。脚本在常用文档目录查找同名文件和编号范围决策。非标准位置、等价文档或自定义编号用 `--path scope=docs/adr/03-range.md` 等逐项指定。`paths` 指向说明文档，新建时配套生成同目录同名 TSV。键为 `readme`、`ignore`、`glossary`、`scope`、`paths`、`toolchain`。工具选型默认在 `docs/replica/toolchain.md`，已有等价记录可用 `--path toolchain=实际路径` 复用。
- 按[初始化规则](../../setup/SKILL.md)提供 `--goal`、`--reference`、`--implementation`、`--acceptance`、`--release`、`--context`（平台、授权与技术选择）。新建词表需提供玩法简介，已启用的关卡能力逐项传 `--term 求解器` 等。
- 核对 `review` 和 `git_check_ignore`。同义词、已有文档缺项和跟踪例外按项目约定处理。完成后复查，预期 `create` 为空。

## 写入路径表

单会话可直接编辑 TSV。并行按[写入分工](interaction-paths.md#分工)串行写，项目文档无需依赖全局工具。

默认预览。计划绑定文件路径、原文和结果。核对后取 `plan_sha256` 作 `$SHA`，原命令追加 `--apply "$SHA"`。单表串行写。多表、歧义或非标准结构保留现场，按原规则核对。

```sh
python3 "$R" paths update "$T" --actor implement --id A --add --set '交互路径=首页 → 开局'
python3 "$R" paths update "$T" --actor playtest --id A --set 动态证据=E1 --set 采集=已采集
python3 "$R" paths invalidate "$T" --actor build --variant baseline-web-default --reason '交付包 SHA 变化'
```

### update

按[分工](interaction-paths.md#分工)更新字段，样本试跑不写正式验收。

| 场景 | 写入要求 |
|---|---|
| 证据 | 分别追加静态线索和动态证据，旧表沿用 `证据` |
| 补采 | TSV 首次自动建列。用 `--set "缺口=需补采 录像；需补采 截图"` 列全自己的请求，`--set 缺口=—` 清自己的项。保留其他人和未署名的旧项。旧表在实现或精修状态后[逐项标注](interaction-paths.md#接续旧表)。替换或清除缺口附 `--receipt` |
| 精修放行 | 状态旁附报告、决定或原因 |
| 预建组合 | 主入口可先用 `python3 "$R" paths update "$T" --actor main --id A --init-variant baseline-web-default` 为全表加列。A 为已有路径，保留平台和回归初值 |
| 平台适配 | 用 `--receipt` 引用已核对的回执。单条放行且布局验过后，已建列时只去掉 `--init-variant baseline-web-default`。未建列时用 `python3 "$R" paths update "$T" --actor platform-adapt --id A --init-variant baseline-web-default --set baseline-web-default·平台=平台已构建 --receipt layout.json` |
| 变体新增路径 | 用 `--product-plan` 引用已确认方案 |

### migrate

仅将旧 Markdown 表格转为分块。转 TSV 按[接续旧表](interaction-paths.md#接续旧表)逐项处理。

保留原状态、证据和变体。已核实的结论用 `--review` 传入[表哈希和路径依据](#路径与冻结)。未核实的证据保留原文，采集保持待办。全表确实只有静态线索时才加 `--static-only`。

### invalidate

整包失效时重置该组合的平台字段，已验路径退回“待回归”。局部变动重复传 `--id`，只将受影响路径和相邻流程标“待回归”。保留原回执，旧结果和原因写入 TSV 维护记录列或旧表末尾。

## 验证已冻结基线

在项目根目录运行 `python3 "$R" verify-baseline docs/adr/0001-scope.md "$TAG" "$COMMIT" docs/replica/interaction-paths.tsv docs/replica/review.json`。末两项为标签内的项目相对路径。命令核对 ADR 同行的标签与完整提交号，读取标签中的快照和复核记录，重跑冻结检查，核对必采引用是否在 `evidence_ids` 数组中。核实证据内容及本次目标范围后才能使用。旧项目用原有等价记录逐项复核。

## 组合回归范围

从已定交付范围整理 `scope.json`，与实测回执分开。每个组合一份，列全目标路径和必查项。

```json
{
  "variant": {"product":"baseline", "platform":"web", "skin":"default"},
  "paths": {"A":{"checks":["布局","玩法"], "platform":"平台已构建", "ads":false}}
}
```

平台按目标填“平台已构建”“真机已验证”或“不适用”。真实广告适用时 `ads` 为 true，回执须有 `"ads":"real"`。移除项以 `decision` 取代 platform 和 ads。非必过缺口逐条复核后附 `optional_gap_basis`。旧列简写仅在有明确映射时在顶层加 `legacy_column`，如 Web。三段式列名须与组合匹配。

## 组合回归写入

主入口按[组合回归](interaction-paths.md#组合回归)核实适用项和原始回执。每条路径传一份汇总 JSON，可从已有记录临时转换。

```sh
python3 "$R" paths update "$T" --actor main --id A --set baseline-web-default·回归=已回归 --scope scope.json --receipt result.json --spec spec.json --artifact dist
```

```json
{
  "column": "baseline-web-default", "gaps": [], "id": "A", "result": "已回归",
  "build": {"kind": "build", "variant": {"product": "baseline", "platform": "web", "skin": "default"},
            "fingerprint": "<实测构建指纹>", "artifact_sha256": "<实测产物 SHA>"},
  "platform": "平台已构建", "checks": {"布局": true, "玩法": true}
}
```

- `build` 取实测时保存的 [identity](#复用) 结果。脚本按当前输入和交付包重算，核对组合、指纹、产物 SHA、字段名、路径和结论。
- `gaps` 列阻塞项，清空才能通过。维护记录保存范围与回执的联合摘要。
- `checks` 列全适用检查，逐项为 true。平台状态与清单一致，免验时填“不适用”并附 `reason`。主入口核对免验依据和覆盖完整性。
- “已移除”用 `decision` 引用确认决定，`checks` 至少含入口、返回、奖励、存档，可省略 `platform`。
