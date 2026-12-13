# 产物

原件、派生、回执、交付分开；文档只引用，不存大文件；每个产物只有一个固定去处。

```
<project>/
├── GLOSSARY.md
├── docs/
│   ├── adr/               范围、引擎、取包、例外、冻结
│   ├── replica/paths.md   路径表
│   ├── replica/gaps.md    界面与效果与原版的差异清单（GAP）
│   ├── replica/risks.md   风险清单：实机没验证的规则、无法确认的服务端行为
│   ├── product/<产品>.md  IAA 产品文档
│   ├── platform/<平台>.md 平台约束、合规、提审材料
│   └── research/<game>/   调研文本与证据索引
├── data/                  原版来源，只读，Git 忽略
│   ├── raw/  original-symbols/  manifest.json
│   └── extracted/<类别>/  图片、图集、字体、音频、动画、预制体、配置、关卡
├── artifacts/             过程产物，Git 忽略
│   ├── capture/<设备组>/{screenshots,videos,clips,receipts}/
│   ├── demo-media/  comparison/  checks/  gallery/
│   ├── levels/            有关卡时
│   ├── art/{gen,candidates,approved,retired}/
│   └── builds/<产品>-<平台>-<皮肤>/
├── tools/                 脚本只放这里
├── .scratch/              纯临时
└── game/                  引擎工程
```

- 引擎工程固定叫 `game/`，不随引擎改名；引擎相关细节写进 ADR。
- 构建目录按组合固定，新构建覆盖旧构建，另留一个回滚候选。
- 目录搬家直接改引用，路径对照写进 `docs/migration/`，不留别名层。
- 主题文档不带日期；一次性记录 `YYYY-MM-DD-说明.md`；决策 `docs/adr/0001-slug.md`。

## 寿命

- **P 永久**：`data/raw`、`data/extracted`、`capture` 原片、`docs/adr`。不删，只标 `void` 并写原因。
- **R 可重建**：`levels`、`gallery`、`comparison`、`checks`。回执写重建命令，删前核对引用。
- **T 临时**：`.scratch`、`art/gen`、`art/candidates`、旧构建。到期直接清。
- **D 派生交付**：`art/approved`、当前构建。被取代后降为 T。

## manifest.json

每个产物目录一个，每条至少：`path`、`tier`、`status`（active / superseded / void / deleted）、`produced_by`、`inputs`（含 sha256）、`superseded_by`、`used_by`。拿不到的字段写“不可得”。

## 退场与复用

被取代或推翻时：改状态并写原因与替代项（被推翻的结论保留原文标 `void`）→ 扫描引用并先改引用 → R、T 级可删文件而条目保留标 `deleted`，P 级只标记 → 清理日志记录删了什么、依据、重建命令。

逆向、解包、检查、构建按指纹（版本 + 关键文件 SHA + 工具版本）命中即复用。
