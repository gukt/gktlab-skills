# 图鉴条目数据模式

[提取对象索引](../../replica/survey/references/object-index.md)提供源记录。图鉴按 id、name、主输出路径和文件指纹生成展示条目。按正向引用表生成依赖和被引用列表。used_in 只接页面用途，历史入边数量由关系查询计算。无预览时仍可查对象详情。解析状态与条目生命周期分开。以下字段用于展示层。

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

- page 另有：`screen`、`state`、`theme`、`app_version`、`device_group`、`viewport`、`level`、`action`、`source_clip`、`components`
- video 另有：`device_group`、`event`、`source_video`、`source_time_s`、`clip_range`、`cut_map`、`related_pages`、`role`（baseline / diff）
- asset 另有：`type`、`size_or_duration`、`bundle_and_object_id`、`references`、`reference_confidence`、`origin`、`asset_status`、`used_in`
- level 另有：`level_no`、`config_sha`、`render_source`、`render_version`、`image_sha`、`image_size`、`mechanics`

采集条目沿用[采集清单](../../replica/playtest/references/media-capture.md#采集清单)的 `source`。图鉴读取时将设备目录与 `file` 拼成项目相对路径 `path`。`derived` 仅用于图鉴派生条目。

`id` 在迁移和去重后不变。回执字段沿用 [media-capture.md](../../replica/playtest/references/media-capture.md)。有条目不等于这条交互路径已经做完。采集条目填对应清单或回执路径，非采集的派生条目可填 `capture_receipt: null`。缺证据在 notes 或 UI 写“待采集”或“待验证”，没有文件先留缺口。视频 role 表示比较用途，原版参照用 baseline，差异用 diff，来源由 source 标明。
