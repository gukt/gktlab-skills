---
name: gktlab-replica-ui-polish
description: 界面精修（可选）：路径达到“基准验收”后，把页面与动效做到与原版像素级一致。只在用户提出，或经提示后用户确认，才使用。只做 Baseline。点名使用。
---

# 界面精修

创建目录或清理前查[公共目录规范](../main/references/artifacts.md)，跳过 `.scratch/`。

这是可选步骤。用户没提出、也没确认，就不做。

**输入**：路径表 `docs/replica/paths.md` 里已“基准验收”的路径、`docs/replica/gaps.md`、`gktlab-replica-implement` 留下的代码证据和动效参数。
**产出**：精修后的页面与动效、差异清单、对比报告。路径表“精修”列更新。

## 做法

1. 向用户确认本次精修的路径范围。没指定时，取“基准验收”且“精修”列为“未做”的全部路径。
2. 逐条处理 `docs/replica/gaps.md` 里这些路径的差异。修好一条，就从 `gaps.md` 划掉。
3. 状态对齐后，调用 `gktlab-replica-compare` 做像素级比较，用同设备、同状态的无损 PNG。修复差异，直到差异清零，或用户接受剩余差异。
4. 动效按 [source-animation.md](references/source-animation.md) 做两层验收。
5. 入口、操作、返回、异常分支逐一验证，不只验静态画面。
6. 做完后，把这些路径的“精修”列标“已精修”。

## 边界

- 路径缺实机证据时，不操作真机。在路径表标“待采集”，告诉用户在另一个会话启动 `gktlab-replica-playtest` 补采。路径还不能一键到达时，按 `gktlab-replica-implement` 的 [console.md](../implement/references/console.md) 补预设状态。
- 平台差异不在这里改，交给 `gktlab-replica-platform-adapt`。
- Baseline 已冻结后，精修要改 Baseline，就在 `docs/adr/` 记原因，并把受影响路径的变体回归列标“待回归”。

## 完成判据

- 范围内路径同设备同状态的无损 PNG 比较通过。没通过的项，已有用户接受的记录。
- 动效参数有代码或资源依据。只靠视频估计的，标为估计。
- 范围内路径的“精修”列已更新。
