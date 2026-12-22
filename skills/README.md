# 技能目录

## 开发与测试

- **[parallel-orchestrator](./parallel-orchestrator/SKILL.md)** — 在 Orca 中按文件和依赖并行派工，由总控跟进、恢复和集成验收。
- **[gktlab-codebase-hygiene](./codebase-hygiene/SKILL.md)** — 审查过期代码、文档和堆积的产物，支持[反向引用和索引检查](./codebase-hygiene/references/audit.md#专项检查)。
- **[gktlab-shared-iphone](./shared-iphone/SKILL.md)** — 协调多个会话轮流使用同一台 iPhone，记录占用和交接情况。

## 阅读与写作

- **[gktlab-reframe](./reframe/SKILL.md)** — 讲解本领域和相邻领域的专业术语，用核实过的术语重写用户的描述。
- **[gktlab-deep-reading](./deep-reading/SKILL.md)** — 通过提问和回忆练习，检验自己能否解释和运用文章里的观点。

## pstack

来源、对照表和许可见 [pstack 说明](./pstack/README.md)。

- **[correct](./pstack/correct/SKILL.md)** — 找出仓库里 Agent 反复犯的错误，按架构、类型、lint、测试、文档的顺序修到无法再发生。用于 `/correct`。
- **[restate](./pstack/restate/SKILL.md)** — 用自己的话复述用户的目标和想解决的问题，等用户确认后再继续。
- **[sharpen](./pstack/sharpen/SKILL.md)** — 保持任务范围不变，深化任务要求并重写提示词。
- **[show-me-your-work](./pstack/show-me-your-work/SKILL.md)** — 记录长任务的关键决策和证据，交付前核对实际结果和遗漏。
- **[statechart](./pstack/statechart/SKILL.md)** — 检查 TLA+ 模型或 Lean 4 证明，画出用户能看懂的状态图，并标出被打破的底线。
- **[unslop](./pstack/unslop/SKILL.md)** — 精简中文回复、文档、工作日志和界面文案，去掉套话，保留原意和语气。

## 游戏开发

- **[gktlab-game-naming](./game-naming/SKILL.md)** — 给游戏起名，比较候选名，检查重名风险和平台限制。
- **[游戏复刻](./replica/README.md)** — 从 [gktlab-replica](./replica/main/SKILL.md) 开始规划项目，按阶段调用提取、试玩、重建和派生版本四个技能。

## 草稿（未启用）

- **[gktlab-review](./review/SKILL.draft.md)** — 独立评审、反例验证与限次复验。尚未经过深度验证，暂不投入使用。
- **[gktlab-refine-skills](./refine-skills/SKILL.draft.md)** — 审查并重构已有技能或技能组：先读官方资料，再瘦身、合并、去重、防漂移。仅限 Claude，启用后只链接到 `~/.claude/skills`。尚未经过深度验证，暂不投入使用。
