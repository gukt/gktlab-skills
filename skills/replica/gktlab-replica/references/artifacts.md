# 产物：目录、寿命、退场

原则：**原件、派生、回执、交付**分开；文档只引用，不存大文件；每个产物只有一个固定去处。

```
<project>/
├── AGENTS.md  GLOSSARY.md  GAP.md
├── docs/
│   ├── adr/               范围、引擎、取包、例外
│   ├── replica/paths.md   路径表
│   ├── product/<变体>.md  IAA 产品文档
│   ├── research/<game>/   调研文本与证据索引
│   └── guides/
├── data/                  原版来源，只读，Git 忽略
│   ├── raw/  extracted/  original-symbols/  manifest.json
├── artifacts/             可复现或过程产物，Git 忽略
│   ├── capture/<设备组>/{screenshots,videos,clips,receipts}/   原版证据
│   ├── levels/  checks/  demo-media/  comparison/  atlas/
│   ├── art/{gen,candidates,approved,retired}/
│   └── builds/<产品>-<平台>-<皮肤>/                            每个组合一个固定目录
├── tools/                 脚本只放这里
├── .scratch/              纯临时
└── <引擎工程>/
```

- `levels/` 仅在游戏有关卡时使用。
- 构建目录按组合固定，新构建覆盖旧构建，只额外保留一个回滚候选。
- 目录搬家时直接改引用，路径对照写进 `docs/migration/`，不留别名层。
- 文档命名：主题文档不带日期，一次性记录 `YYYY-MM-DD-说明.md`，决策 `docs/adr/0001-slug.md`。文档组织细则见同仓库的 `gktlab-organizing-research-docs` 技能（若存在）。

## 寿命

| 等级 | 含义 | 典型 | 删除规则 |
| --- | --- | --- | --- |
| P 永久 | 无法重得或代价极高 | `data/raw`、`data/extracted`、`capture` 原片、`docs/adr` | 不删，只标 `void` 并写原因 |
| R 可重建 | 有脚本和输入可再生 | `levels`、`atlas`、`comparison`、`checks` | 可删；回执写重建命令；删前核对引用 |
| T 临时 | 过程产物 | `.scratch`、`art/gen`、`art/candidates`、旧构建 | 到期直接清 |
| D 派生交付 | 当前交付物 | `art/approved`、当前构建 | 被取代后降为 T |

## manifest.json

每个产物目录一个，每条至少：`path`、`tier`、`status`（active / superseded / void / deleted）、`produced_by`、`inputs`（含 sha256）、`superseded_by`、`used_by`、`note`。拿不到的字段写“不可得”。

## 退场与复用

1. 改状态，写原因与替代项；被推翻的结论保留原文并标 `void`。
2. 扫描谁还引用，先改引用。
3. R、T 级可删文件，条目保留并标 `deleted`；P 级只标记。
4. 记清理日志：删了什么、依据、重建命令。
5. 逆向、解包、检查、构建按指纹（版本 + 关键文件 SHA + 工具版本）命中即复用，不重做。
