# 技能依赖图

由 scripts/check_flow.py 从 flow.yml 生成，勿手改。实线是硬前置，虚线是软前置或条件前置（箭头为“前置 → 技能”）。

```mermaid
graph LR
  survey[survey]
  survey[survey] --> playtest[playtest]
  survey[survey] --> implement[implement]
  compare[compare]
  build[build]
  implement[implement] --> platform_adapt[platform-adapt]
  platform_adapt[platform-adapt] --> platform_polish[platform-polish]
  implement[implement] --> iaa_design[iaa-design]
  iaa_design[iaa-design] --> iaa_implement[iaa-implement]
  iaa_design[iaa-design] --> reskin_produce[reskin-produce]
  reskin_produce[reskin-produce] --> reskin_swap[reskin-swap]
  implement[implement] -.-> playtest[playtest]
  playtest[playtest] -.-> implement[implement]
  platform_adapt[platform-adapt] -.-> iaa_implement[iaa-implement]
```
