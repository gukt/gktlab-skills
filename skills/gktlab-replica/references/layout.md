# 项目目录标准

以 colony-flow 现有布局为模板标准化。原则：**原件、派生、回执、交付**分开；文档只引用，不存放大文件；每个产物只有一个固定去处。

```
<project>/
├── AGENTS.md              规则入口，保持简短
├── GLOSSARY.md            术语，不含实现细节
├── GAP.md                 差异与待办
├── docs/
│   ├── adr/               决策：范围、引擎、取包、例外
│   ├── research/<game>/   调研文档与证据索引（只放文本与小图）
│   └── guides/            操作手册、清理日志
├── data/                  原版来源，只读，Git 忽略
│   ├── raw/               原包、安装包副本
│   ├── extracted/         解包产物（levels/ textures/ atlases/ spine/ audio/ prefabs/）
│   ├── original-symbols/  符号索引
│   └── manifest.json
├── artifacts/             可复现或过程产物，Git 忽略
│   ├── capture/           原版试玩证据（P 级）
│   │   └── <设备组>/{screenshots,videos,clips,receipts}/
│   ├── levels/            关卡库（original/ solved/ difficulty/ replay/ drafts/）
│   ├── checks/            功能检查回执与日志
│   ├── demo-media/        复刻 Demo 的截图与录屏
│   ├── comparison/        原版与 Demo 的差异比较
│   ├── art/               gen/ candidates/ approved/ retired/（见 gktlab-replica-art）
│   ├── atlas/             图鉴索引与站点数据
│   └── builds/            构建产物
├── tools/                 脚本只放这里
├── .scratch/              纯临时
└── <引擎工程>/
```

## 去处速查

| 产物 | 位置 |
| --- | --- |
| 试玩截图与录像 | `artifacts/capture/<设备组>/`，原片与精简片分子目录，元数据在 `receipts/` |
| 解包的关卡、资源、图集、动画 | `data/extracted/<类别>/`，只读，衍生物不得写回 |
| 关卡规范化表、求解结果、难度、回放基线 | `artifacts/levels/` |
| 功能检查回执 | `artifacts/checks/` |
| 生图临时图、候选、已批准、已退场素材 | `artifacts/art/` |
| 图鉴数据 | `artifacts/atlas/` |
| 构建包 | `artifacts/builds/`，默认只保留当前预览与必要的回滚候选 |

"evidence" 不再作目录名：原版证据叫 `capture`，检查回执叫 `checks`。试玩媒体不放 `docs/research/**/captures`。

## 规则

- 新脚本只放 `tools/`。临时内容放 `.scratch/`。
- 目录搬家时直接改各处引用，不留别名层，路径对照写进 `docs/migration/`。
- 每个 `artifacts/` 子目录与 `data/` 配 `manifest.json`，见 [lifecycle.md](lifecycle.md)。
- 目录结构、命名、索引与文档头部格式详细约定用 `gktlab-organizing-research-docs`。

## 文件命名

- 主题文档（调研、规则、方案、指南）：`大主题-说明.md`，不带日期，日期写在文档头部。
- 一次性事件记录（迁移记录、验收回执、清理日志）：`YYYY-MM-DD-说明.md`，写完不再大改。
- 决策：`docs/adr/` 用顺序编号 `0001-slug.md`。
- 媒体与回执：`<日期>-<说明>.ext`，路径里带来源、设备、主题。
