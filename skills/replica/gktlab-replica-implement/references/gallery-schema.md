# 图鉴条目

共享字段：

```yaml
id: stable-id
kind: page | video | asset | level
title: ...
path: artifacts/...
sha256: ...
grade: observed | code-verified | derived-from-code | inferred | unverified
tier: P | R | T | D
status: active | superseded | void | deleted
links: [entry ids]
scenes: [scene-id]
source: original-device | demo-device | demo-web | demo-editor | derived
capture_receipt: null
notes: ""
```

- page 另有：`screen`、`state`、`theme`、`app_version`、`device_group`、`viewport`、`level`、`action`、`source_clip`、`components`
- video 另有：`device_group`、`event`、`source_video`、`source_time_s`、`clip_range`、`cut_map`、`related_pages`、`role`（baseline / diff）
- asset 另有：`type`、`size_or_duration`、`bundle_and_object_id`、`references`、`reference_confidence`、`origin`、`asset_status`、`used_in`
- level 另有：`level_no`、`config_sha`、`render_source`、`render_version`、`image_sha`、`image_size`、`mechanics`

`id` 在迁移和去重后不变。回执字段沿用 [media.md](../../gktlab-replica/references/media.md)。有条目不等于这条路径已经做完。缺证据写“待采集”或“待验证”。
