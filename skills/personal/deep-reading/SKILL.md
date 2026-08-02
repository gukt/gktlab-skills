---
name: deep-reading
description: >-
  深度阅读工作流：预读认知框架、核心提炼、认知地图、苏格拉底式追问、批判性阅读、知识网络（精细化编码）、费曼输出。
  在用户阅读文章/论文/gist 前建立 Problem Space，或读后提炼核心、认知地图与批判性检验时使用。
  自动过滤用户已掌握的核心概念与术语，减少重复讲解。
---

# Deep Reading

帮助用户在阅读高信息密度内容前后，建立认知框架并提炼价值，同时尊重用户已掌握的知识边界。

## 工作流资源

| 阶段 | 资源文件 |
|------|----------|
| 00 预读（读前） | [resources/00-pre-reading-context.md](resources/00-pre-reading-context.md) |
| 01 认知地图（读后） | [resources/01-article-map.md](resources/01-article-map.md) |
| 02 核心提炼（读后） | [resources/02-extract-core.md](resources/02-extract-core.md) |
| 03 苏格拉底追问 | [resources/03-socrates-questioning.md](resources/03-socrates-questioning.md) |
| 04 批判性阅读 | [resources/04-critical-reading.md](resources/04-critical-reading.md) |
| 05 知识网络（精细化编码） | [resources/05-knowledge-network.md](resources/05-knowledge-network.md) |
| 06 费曼输出（长期记忆） | [resources/06-feynman-output.md](resources/06-feynman-output.md) |

## 个性化：已知概念过滤（必读）

每次执行 **预读** 或涉及「核心概念 / 术语表」的输出前：

1. **必须先 Read**：
   - [profile/known-concepts.md](profile/known-concepts.md)
   - [profile/known-glossary.md](profile/known-glossary.md)
2. 只输出用户**尚未掌握**、且与当前文章**相关**的概念与术语。
3. 匹配时合并「名称」与「别名」列；同一 `concept_id` / `term_id` 视为同一项。
4. 输出末尾注明：`已过滤 N 个已知核心概念、M 个已知术语。`
5. 若用户声明「以下我已了如指掌：…」→ 去重后追加到对应 profile 文件（补 `mastered_at` 为当天日期）；术语若对应已有概念，填写 `concept_id` 并避免重复定义。

## 更新 profile 的格式

追加行时保持表格结构，字段与现有行一致。新 `concept_id` / `term_id` 使用小写英文 kebab-case。
