# 技能依赖图

箭头从先做的技能指向后做的技能。实线表示通常按这个先后做。虚线表示两边可以同时做，一边的产出后补即可。材料还没到时，继续做其余部分。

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
