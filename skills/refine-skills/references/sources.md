# 资料清单

运行前逐项抓取。链接可能更新，以抓取到的内容为准。

## Anthropic

- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：精简、自由度、结构、描述、工作流、评测、反模式。
- [Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)：渐进披露的设计原理。

## 开放标准

- [规范](https://agentskills.io/specification)：frontmatter 字段、`name` 必须与目录名一致、体积建议。
- [创作者最佳实践](https://agentskills.io/skill-creation/best-practices)：只写 agent 不会的内容、适度详细、gotchas、读执行轨迹。
- [评测技能输出](https://agentskills.io/skill-creation/evaluating-skills)：用例、带与不带技能各跑一次、断言、评分。
- [优化 description](https://agentskills.io/skill-creation/optimizing-descriptions)：触发准确率。

## 工具侧

- [Claude Code Skills](https://code.claude.com/docs/en/skills)：加载位置、`disable-model-invocation`。
- [Codex Build skills](https://learn.chatgpt.com/docs/build-skills)：读取位置、`agents/openai.yaml` 的 `allow_implicit_invocation`。Codex 忽略 `disable-model-invocation`，也不读 `~/.claude/skills`。
