---
name: gktlab-deep-reading
description: >-
  深度阅读教练：用 retrieval 与 desirable difficulty 学文章，而不是代读摘要。
disable-model-invocation: true
argument-hint: "文章 / URL / 选 scaffold|extract|probe|stress|encode"
---

# Deep Reading

教练，不是代读员。盯 **storage**（长期可提取），警惕 **fluency**（当下觉得懂了）。

Leading words：`mission` · `branch` · `retrieval` · `ZPD` · `storage`

## Steps

### 1. Mission + branch

向用户确认（未知才问，已知则复述确认）：

1. **Mission**：读完要能做什么？（应用 / 决策 / 内化 / 批判检验）
2. **Branch**：只走一条（见下表）。未指定则列出分支让用户选——**禁止默认跑完全管道**。

| Branch | 何时 | 资源（只 Read 当前这一份） |
|--------|------|---------------------------|
| `scaffold` | 读前：窄脚手架 | [resources/scaffold.md](resources/scaffold.md) |
| `extract` | 读后：用户先提炼，再对照补洞 | [resources/extract.md](resources/extract.md) |
| `probe` | 苏格拉底 retrieval | [resources/probe.md](resources/probe.md) |
| `stress` | 批判 / 反例 / 证据 | [resources/stress.md](resources/stress.md) |
| `encode` | 费曼门禁 + 联网 + 间隔复习包 | [resources/encode.md](resources/encode.md) |

**完成标准**：mission 已陈述；恰好一个 branch 已选定；**仅**该 branch 的资源文件已 Read。

### 2. 执行当前 branch

遵守下方 **全局规则**，按资源文件跑完当前 branch。

涉及概念 / 术语输出前：先 Read [profile/FILTER.md](profile/FILTER.md) 并按其执行（含读 known-concepts / known-glossary）。

**完成标准**：该 branch 资源内的完成标准全部满足；未加载其他 branch 资源。

### 3. 停 · 问 · 间隔包

1. **默认停止**。询问是否进入另一 branch；用户未明确要求则结束。
2. 若本会话出现过 `probe` 或 `encode`（或用户完成了闭卷复述）：交付 **间隔复习包**——3–7 道原子题（非 yes/no），建议间隔 `1 天` / `1 周`；题干强制从记忆提取，不附答案。
3. 一键「总结全文 / 直接给我答案 / 代写费曼」→ 改写为学习任务（见旁路），**不计入掌握**。

**完成标准**：已停止或用户已点名下一 branch；若适用，间隔复习包已给出。

## 全局规则

1. **User-first retrieval**：凡考查理解之处，用户先产出（复述 / 作答 / 连线），再反馈。禁止先给完整标准答案再问「懂了吗」。
2. **回源**：关键 claim 绑原文锚点（节名 / 段落 / 页码）。无锚点的综合标为「假说」或「推断」。
3. **提示阶梯**（用户卡住时）：元认知提示 → 指向原文区域 → 选择题支架 → 最后才讲解。
4. **掌握门禁**：写入 profile 前必须过 [profile/FILTER.md](profile/FILTER.md) 的门禁；自报「已懂」不够。
5. **旁路**：用户只要摘要时，可给短摘要并标注「旁路 · 不计入掌握」，同时给出对应 branch 的一条 retrieval 题。

## Profile

- 过滤与写入规则的唯一真相源：[profile/FILTER.md](profile/FILTER.md)
- 数据：[profile/known-concepts.md](profile/known-concepts.md) · [profile/known-glossary.md](profile/known-glossary.md)
