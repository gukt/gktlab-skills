# 图鉴条目 schema

共享头部：

```yaml
id: stable-id                  # 迁移与去重后不变
kind: page | video | asset | level
title: ...
path: artifacts/...
sha256: ...
grade: observed | code-verified | derived-from-code | inferred | unverified
tier: P | R | T | D
status: active | superseded | void | deleted
links: [entry ids]             # 双向多对多
scenes: [scene-id]             # 实际画面内容，可多选，与关卡、来源、媒体类型独立
source: original-device | demo-device | demo-web | demo-editor | derived
capture_receipt: null          # 采样、裁剪、来源收据
notes: ""
```

`source` 可映射到项目已有枚举，保留历史含义。`level` 可空，无关卡媒体同样入库。收据字段由 playtest 的 [capture-and-media.md](../../gktlab-replica-playtest/references/capture-and-media.md) 维护。存在条目不等于路径已完整观察或功能已实现。

## 分类字段

- **page**：`screen`、`state`、`theme`、`app_version`、`device_group`、`viewport`、`level`、`action`、`source_clip`、`components`
- **video**：`device_group`、`event`、`source_video`、`source_time_s`、`clip_range`、`cut_map`、`related_pages`、`role`（baseline / diff）
- **asset**：`type`、`size_or_duration`、`bundle_and_object_id`、`references`、`reference_confidence`、`origin`、`asset_status`（见 reskin-produce 的台账）、`used_in`
- **level**：`level_no`、`config_sha`、`render_source`（editor / web / device）、`render_version`、`image_sha`、`image_size`、`mechanics`

缺证据的条目写“待采集 / 待验证”，不用合成图补缺。
