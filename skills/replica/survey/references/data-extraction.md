# 数据提取

## 全量提取

[盘点清单](data-inventory.md)覆盖本次范围且已知缺口登记完毕后，再按清单提取全部可恢复内容，包括[关卡](level-extraction.md)。已有可用源文件直接索引。以 `data/manifest.json` 的类别为准，通过 [data/README.md](../../main/references/project-layout.md#数据目录) 或已有索引逐类指向产物、对象与依赖索引、工具实测、[缺口](../../main/references/interaction-paths.md#缺口交接)。图片、音频、配置等分别核对，每个类别核对完即可交接，不等试玩、页面实现或目标构建。

按[提取目录结构](#提取目录结构)保存原版提取结果。按来源文件和对象 ID 建索引，能从页面查依赖，也能从共享资源查受影响页面。

## 提取目录结构

```text
data/extracted/
├─ manifest.json      # 当前构建的来源、文件路径与指纹
├─ objects.jsonl      # 原版对象，每行一个
├─ references.tsv     # 正向对象引用
├─ receipt.json       # 工具、输入、数量和缺口
├─ serialized/        # 按需保留的原始对象字节
├─ fields/            # 按需保留的解析字段
├─ assets/            # 素材、预制体、配置、数值表与本地化文本
├─ levels/            # 原版关卡布局、参数与生成规则
├─ symbols/           # 类、方法、字段及程序符号索引
└─ native/            # 原生程序、元数据及核对样本
```

- 交接新对象索引遵循[对象索引 v1](object-index.md)。优先按类型组织可用资源，保留既有项目的实际路径。新执行验证结果放入 artifacts，原生包文件仍可通过对象索引预览。
- 按需创建分类目录，直接存放当前构建的结果。清单顶层用 `app_version` 记录版本和构建号，如 `1.26.00 (1326)`。版本未知时记录原包 SHA-256。已有提取回执时核对二者一致。
- 切换构建前，先将旧结果和清单一起归档到提取目录外，再从空目录生成新结果。旧项目沿用已有路径，迁移时同步更新工具、索引和文档，核对文件指纹和引用。
- 配置随资源或关卡归档。独立配置文件可放 `assets/config/`，保留原始对象引用。
- `data/manifest.json` 记录盘点、来源及缺口，`data/extracted/manifest.json` 记录当前提取产物。目录说明只列入口。

## 两阶段计数

按[产物清单](../../main/references/artifacts.md#产物清单)的要求，在 `data/manifest.json` 中分列对象索引、字段读取和资源导出。各步按资源类别核对已发现、成功、失败和跳过数量。只试读样本时写明样本数，其余按未试读计入跳过。将提取中新增的失败项和缺口回填原清单。缺口按[交接规则](../../main/references/interaction-paths.md#缺口交接)处理。
