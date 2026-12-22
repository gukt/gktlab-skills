# 换皮

分两段：先生产并审批素材，获批后再替换进工程。

## 一、生产

按用户确认的范围和原版清单，用脚本盘点目标变体实际引用的素材和文案。涉及产品方案时，覆盖保留和新增的页面，排除移除项。皮肤共用的素材按皮肤放；只属于某个产品或平台的素材，在各阶段目录里按变体分开，台账记适用范围。

```text
artifacts/art/<skin>/
├─ assets.json   本皮肤的素材台账
├─ gen/          临时生成结果，供初筛
├─ candidates/   通过初筛、待评审
├─ approved/     已批准，可接入
└─ retired/      已被替换且确认无引用
```

台账每条记：`id`、`kind`（image、text、audio、font、anim）、`path`、`status`（candidate、approved、replaced）、`license_note`、`origin`（original、generated、derived、handmade、provided）、`used_in`（扫描得出，空表示未使用）。生成的素材另记 `generation`：提示词、模型、种子。

替换时保持原素材的约束：

- 图片：尺寸、锚点、九宫格、图集拆分。替换后查遮罩与描边。
- 文字：进台账和配置表，去掉硬编码。长度变化要复查布局。
- 音频保持事件触发点，字体保持字库覆盖，动画保持骨骼或帧数、事件点和时长。

## 二、替换

1. 对照台账核对目标变体的配置与实际引用。没接入的记"待查"，不算已替换。
2. 通过皮肤配置接入已批准的素材与文案，按[变体状态](../../main/references/paths.md#状态)规则退回受影响路径。保留共用工程、基线和 `original/<version>/extracted/` 里的原件。
3. 被替换项标 `replaced` 并填 `replaced_by`。扫描所有变体确认零引用后，写 `used_in: []` 和 `retired_reason`，再移入 `retired/`。
4. 构建后按"新皮肤"的规则[比较](../../rebuild/references/compare.md)结构和文本，再查包体与内存。
5. 列出发布范围内仍在使用原版内容的条目，按[授权表](../../main/references/evidence.md#授权)处理。
