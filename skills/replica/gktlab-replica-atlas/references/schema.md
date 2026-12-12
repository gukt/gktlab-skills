# 图鉴条目 schema

各类条目共享的头部：

```yaml
id: stable-id                  # 迁移与去重后不变
kind: page | video | asset | level
title: ...
path: artifacts/...            # 项目内路径
sha256: ...
grade: observed | code-verified | derived-from-code | inferred | unverified
tier: P | R | T | D
status: active | superseded | void | deleted
notes: ""
links: [entry ids]             # 双向多对多
scenes: [scene-id]             # 多场景；与关卡、来源和媒体类型独立
source: original-device | demo-device | demo-web | demo-editor | derived
capture_receipt: null         # 媒体采样、裁剪与来源收据；非采集条目可空
```

`source` 可映射到项目已有来源枚举，保留其真实含义，不为统一字段改写历史来源。`scenes` 表示实际画面内容，可同时包含首页、奖励、页面过渡等；`level` 可空，无关卡的媒体同样入库。媒体类型仍由 `kind` 表达，场景不借用关号或证据等级。

采集收据字段由 playtest 的 [capture-and-media.md](../../gktlab-replica-playtest/references/capture-and-media.md) 维护，图鉴引用收据，不另定义一套裁剪/色彩标准。路径覆盖另关联项目覆盖记录；存在条目或分类不等于路径已完整观察或功能已实现。

## page（整页）

`screen`、`state`、`theme`、`app_version`、`device_group`、`viewport`、`level`、`action`、`source_clip`、`components`（组成它的素材/预制体/配置）。

## video

`device_group`、`event`、`source_video`、`source_time_s`、`clip_range`、`cut_map`、`related_pages`、`role`（baseline / diff）。

## asset

`type`、`size_or_duration`、`bundle_and_object_id`、`references`（预制体/节点/字段）、`reference_confidence`（包内引用确认 / 名称推断 / 用途待确认）、`origin`、`asset_status`（见 gktlab-replica-reskin 的台账）、`used_in`。

## level

`level_no`、`config_sha`、`render_source`（editor / web / device）、`render_version`、`image_sha`、`image_size`、`mechanics`。

## 规则

- 同名对象用"包或序列化文件 + 对象 ID"区分。
- 缺证据的条目写"待采集/待验证"，不用合成图补缺。
- 条目迁移或去重时保留稳定 ID/重定向和原路径映射。
