# 游戏复刻

把喜欢的游戏做出一个核心版本，打磨好，发到各平台。以后想加什么，再做一批。

```mermaid
flowchart LR
  S[定这批] <--> R[开发 develop]
  E[提取 extract] -.素材和数据.-> R
  C[试玩采集 capture] -.原版画面.-> R
  R <--> V[适配平台 adapt-platform]
```

没有必须按顺序过的关卡，只有提交审核由你来做。

| 技能 | 做什么 |
|---|---|
| [gktlab-replica](./main/SKILL.md) | 总入口：定这批、看现状、验收 |
| [gktlab-replica-extract](./extract/SKILL.md) | 从安装包拿素材和数据 |
| [gktlab-replica-capture](./capture/SKILL.md) | 玩原版，截图录像 |
| [gktlab-replica-develop](./develop/SKILL.md) | 在 `game/` 里做出来，是各平台的工程基础 |
| [gktlab-replica-plan-resources](./plan-resources/SKILL.md) | 按玩家路线规划分包、预加载和释放，按需实施与验证 |
| [gktlab-replica-adapt-platform](./adapt-platform/SKILL.md) | 某个平台的产品定义和发包 |

项目里平时只看两个文件：`README.md`（怎么玩、线上是哪版）和 `TODO.md`（还有什么没做）。

参考：[目录](./main/references/layout.md) · [证据与授权](./main/references/evidence.md)

## 维护

`replica init` 补项目骨架，`replica capture check|probe|trim` 检查和处理采集，`replica index check` 检查对象索引。旧版整套流程在 Git 标签 `replica-v1`。

往技能里加规则：不写 agent 就会做错，并且真的错过一次，两条都满足才加。否则写进项目的 `AGENTS.md`。

改完跑 `python3 -B scripts/lint-skills.py` 和 `python3 -B -m unittest discover -s tests/replica`。

开发与平台适配共用[远程配置规范](main/references/remote-config.md)，统一参数、开关、实验分组与版本回滚。
