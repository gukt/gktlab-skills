# 图鉴条目数据模式

[提取对象索引](../../replica/survey/references/object-index.md)给出最原始的记录。图鉴把它们转成展示用的条目，规则如下：

- 条目由 id、name、主输出路径和文件指纹生成。
- 依赖列表和被引用列表，由正向引用表生成。
- `used_in` 只记页面用途。历史上有多少条入边，查关系时现算。
- 没有预览，也能看对象详情。
- “解析状态”和“条目生命周期”是两回事，分开记。

下面是展示层用的字段。

共享字段：

```yaml
id: stable-id
kind: page | video | asset | level
title: ...
path: data/captures/iphone13/screenshots/home.png
sha256: ...
grade: observed | code-verified | derived-from-code | inferred | unverified
tier: P | R | T | D
status: active | superseded | void | deleted
links: [entry ids]
scenes: [scene-id]
source: original-device | original-reference | project-device | project-web | project-editor | derived
capture_receipt: data/captures/iphone13/manifest.json
notes: ""
```

各类型另有的字段：

- page：`screen`、`state`、`theme`、`app_version`、`device_group`、`viewport`、`level`、`action`、`source_clip`、`components`
- video：`device_group`、`event`、`source_video`、`source_time_s`、`clip_range`、`cut_map`、`related_pages`、`role`（baseline 或 diff）
- asset：`type`、`size_or_duration`、`bundle_and_object_id`、`references`、`reference_confidence`、`origin`、`asset_status`、`used_in`
- level：`level_no`、`config_sha`、`render_source`、`render_version`、`image_sha`、`image_size`、`mechanics`

## 填写要求

- **source**：采集条目沿用[采集清单](../../replica/playtest/references/media-capture.md#采集清单)里的 `source`。`derived` 只给图鉴自己派生出来的条目用。
- **path**：图鉴读取时，把设备目录和清单里的 `file` 拼成相对项目根的路径。
- **id**：迁移和去重之后也不能变。
- **capture_receipt**：采集条目填对应的清单或回执路径。不是采集来的派生条目，填 `null`。回执字段沿用 [media-capture.md](../../replica/playtest/references/media-capture.md)。
- **缺证据**：在 notes 或界面上写“待采集”或“待验证”。没有文件就先留空缺，不要编。
- **video 的 role**：表示拿来做什么比较。原版参照用 baseline，差异用 diff。素材来自哪里，由 source 标明。
- 有条目，不代表这条交互路径已经做完。
