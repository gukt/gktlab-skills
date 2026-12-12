# 产物寿命、manifest 与退场

不是所有调研产物都永久有效。每个目录有一个寿命等级，删除时看等级即知能否删、怎么重建。

| 等级 | 含义 | 典型目录 | 删除规则 |
| --- | --- | --- | --- |
| P 永久 | 无法重新获得，或代价极高 | `data/raw`、`data/extracted`、`artifacts/capture` 原片、`docs/adr` | 不删，只标 `void` 并写原因 |
| R 可重建 | 有脚本和输入可再生成 | `artifacts/levels`、`atlas`、`comparison`、`checks` | 可删；回执写重建命令；删前核对引用 |
| T 临时 | 过程产物 | `.scratch/`、`art/gen`、`art/candidates`、历史构建 | 到期直接清；保留当前版本与回滚候选 |
| D 派生交付 | 当前交付物 | `art/approved`、当前构建 | 被新版取代后降为 T |

## manifest.json

每个产物目录一个，每条记录至少：

```yaml
path: relative/path
tier: P | R | T | D
status: active | superseded | void | deleted
produced_by: tools/xxx.py --args
inputs: [{path: ..., sha256: ...}]
superseded_by: null
used_by: [docs/..., atlas:entry-id]
delete_after: null   # T 级可写条件，如"M2 通过后"
note: ""
```

状态词沿用文档已有的"现行 / 草稿 / 已作废 / 已推翻"：`active`=现行，`superseded`=被替代，`void`=已推翻，`deleted`=已删除（条目保留）。拿不到的字段写"不可得"，不编造。

## 退场流程

1. **标记**：改状态，写原因与替代项。调研结论被推翻时保留原文并标 `void`，不改写历史。
2. **扫描引用**：脚本查文档、图鉴、素材台账里谁还引用；有引用先改引用。
3. **删除**：R、T 级可删文件；文档与 manifest 里的条目保留并改为 `deleted`。P 级只标记。
4. **留痕**：写入项目清理日志（`docs/guides/` 下，沿用 scratch-cleanup 手册并模板化）：删了什么、依据、重建命令。
5. **图鉴**：默认隐藏 `deleted`，可筛选显示（灰显）。

## 缓存复用

逆向与解包产物按指纹（包版本 + 关键文件 SHA + 工具版本）命中，命中就跳过重做；源码、资源未变时复用已有检查和构建回执。
