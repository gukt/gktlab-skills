# 技能依赖图

由 scripts/check_flow.py 从 flow.yml 生成，勿手改。实线是硬前置，虚线是软前置或条件前置（箭头为“前置 → 技能”）。

```mermaid
graph LR
  survey[survey]
  survey[survey] --> extract[extract]
  survey[survey] --> playtest[playtest]
  survey[survey] --> reverse[reverse]
  reverse[reverse] --> mechanics[mechanics]
  playtest[playtest] --> mechanics[mechanics]
  extract[extract] --> levels[levels]
  reverse[reverse] --> levels[levels]
  extract[extract] --> gallery[gallery]
  console[console]
  playtest[playtest] --> ui_layout[ui-layout]
  reverse[reverse] --> ui_layout[ui-layout]
  extract[extract] --> ui_layout[ui-layout]
  console[console] --> ui_layout[ui-layout]
  ui_layout[ui-layout] --> ui_polish[ui-polish]
  reverse[reverse] --> ui_polish[ui-polish]
  compare[compare]
  build[build]
  ui_polish[ui-polish] --> platform_adapt[platform-adapt]
  platform_adapt[platform-adapt] --> platform_polish[platform-polish]
  ui_polish[ui-polish] --> iaa_design[iaa-design]
  iaa_design[iaa-design] --> iaa_implement[iaa-implement]
  iaa_design[iaa-design] --> reskin_produce[reskin-produce]
  reskin_produce[reskin-produce] --> reskin_swap[reskin-swap]
  reverse[reverse] -.-> playtest[playtest]
  playtest[playtest] -.-> levels[levels]
  console[console] -.-> mechanics[mechanics]
  platform_adapt[platform-adapt] -.-> iaa_implement[iaa-implement]
  levels[levels] -. 有关卡时 .-> ui_layout[ui-layout]
  mechanics[mechanics] -. 有关卡时 .-> ui_layout[ui-layout]
```
