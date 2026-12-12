---
name: gktlab-replica-extract
description: 原版素材与关卡原始数据提取：在已记录授权的范围内，把本机研究副本里可读的素材（有关卡时含关卡原始数据与关卡素材）按类别导出到 data/extracted，并登记数量、失败项与缺口。survey 之后用，图鉴据此启动。点名使用。
---

# 素材提取

**输入**：survey 的取包产物与可读性结论；范围 ADR 里的素材授权记录。
**产出**：`data/extracted/<类别>/`（有关卡时含 `levels/`）、素材清单（每类数量、失败项、缺口）。

## 前提

范围 ADR 已记素材授权与用途（本机研究、内部 Baseline、不外发）。没记就先向用户确认，不替用户假定。

## 做法

1. 素材：按 [assets.md](references/assets.md) 导出并登记清单。
2. 有关卡时，同一次一并导出关卡原始数据与关卡素材，见 [levels.md](references/levels.md)；解析、校验、统计归 `gktlab-replica-levels`。
3. 写进 manifest：来源文件、工具及版本、产出清单；已有同指纹记录就复用。
4. 第一批导出完成后，按 gallery 的启动方式派后台子 agent 搭图鉴。

素材与关卡两部分共用包结构、解包与解密，默认同一上下文顺序做完；你要提速时可各派一个后台子 agent 并行，再由主 agent 合并清单。

## 边界

- 只读原件，导出物放 `data/extracted/`，不写回。
- 导出物只用于研究；进入发布变体要过[发布闸门](../gktlab-replica/references/release-gate.md)。

## 完成判据

- 每类素材有数量与失败项，缺口已登记。
- 清单可被 ui-layout 与 gallery 直接引用。
