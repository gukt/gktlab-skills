# 技能依赖图

箭头从先做的技能指向后做的技能。图里的名字都是可以直接调用的技能全名。

- 实线：通常按这个先后做。
- 虚线：两边可以同时做，缺的材料后补。
- `gktlab-replica-playtest` 与 `gktlab-replica-implement` 之间的虚线：默认开两个会话并行。交接靠交互路径表，不在同一会话里互相调用。
- 可选技能（`gktlab-replica-ui-polish`）：用虚线连到 `gktlab-replica-implement`。用户提出，或经提示后用户确认，才做，时间由用户定。
- 没有箭头的技能（`gktlab-replica-compare`、`gktlab-replica-build`）随时可以调用。

材料还没到时，继续做不依赖它的部分。

```mermaid
graph LR
  init["gktlab-replica · 初始化或接续项目"] --> survey
  survey["gktlab-replica-survey"]
  playtest["gktlab-replica-playtest"]
  implement["gktlab-replica-implement"]
  uipolish["gktlab-replica-ui-polish（可选）"]
  adapt["gktlab-replica-platform-adapt"]
  pplish["gktlab-replica-platform-polish"]
  iaad["gktlab-replica-iaa-design"]
  iaai["gktlab-replica-iaa-implement"]
  rprod["gktlab-replica-reskin-produce"]
  rswap["gktlab-replica-reskin-swap"]
  compare["gktlab-replica-compare"]
  build["gktlab-replica-build"]

  survey --> playtest
  survey --> implement
  implement --> adapt
  adapt --> pplish
  implement --> iaad
  iaad --> iaai
  iaad --> rprod
  rprod --> rswap
  implement -.-> playtest
  playtest -.-> implement
  implement -.-> uipolish
  adapt -.-> iaai
```
