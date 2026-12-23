# 换皮

分两步：先把新素材做出来并让用户批准，再替换进工程。

## 一、做素材

按用户确认的范围和原版清单，用脚本盘点这个变体实际用到哪些素材和文案。有产品方案时，覆盖保留和新增的页面，不算移除的。
能被多个版本共用的素材按皮肤存放（`art/` 进 Git，`gen/` 和 `candidates/` 除外；旧项目的 `artifacts/art/` 照旧用）；只属于某个产品或平台的，在各阶段目录里按变体分开，台账里写明适用范围。

```text
art/<skin>/
├─ assets.json   这套皮肤的素材台账
├─ gen/          刚生成的，待初筛
├─ candidates/   初筛通过，待评审
├─ approved/     已批准，可以接入
└─ retired/      已被换掉、确认没人用的
```

台账每条记：`id`、`kind`（image、text、audio、font、anim）、`path`、`status`（candidate、approved、replaced）、`license_note`、`origin`（original、generated、derived、handmade、provided）、`used_in`（扫描得出，空表示没人用）。
AI 生成的素材另记 `generation`：提示词、模型、种子。

新素材要守住原素材的约束：

- 图片：尺寸、锚点、九宫格、图集怎么切。换完检查遮罩和描边。
- 文字：进台账和配置表，代码里不写死。长度变了要检查布局。
- 音频保持原来的触发点，字体保证字都有，动画保持骨骼或帧数、事件时间点和时长。

## 二、替换

1. 对着台账核对这个变体的配置和实际引用。还没接入的记“待查”，不算换完。
2. 通过皮肤配置接入批准过的素材和文案，按[变体状态](../SKILL.md#变体状态)把受影响页面退回。共用工程、基线和 `original/<version>/extracted/` 里的原件保持不动。
3. 被换掉的项标 `replaced` 并填 `replaced_by`。扫描所有变体确认没人引用后，写 `used_in: []` 和 `retired_reason`，再移进 `retired/`。
4. 构建后按[比较](../../rebuild/references/compare.md)里“换了新皮肤”的规则检查结构和文字，再查包体和内存。
5. 列出要发布的部分里还在用原版内容的条目，按[授权](../../main/references/evidence.md#授权)处理。
