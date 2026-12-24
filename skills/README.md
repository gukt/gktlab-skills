# 技能目录

## 开发与测试

- **[parallel-orchestrator](./parallel-orchestrator/SKILL.md)** — 由总控拆分任务、并行派给多个 worker，持续跟进和集成验收。
- **[gktlab-codebase-deep-clean](./codebase-deep-clean/SKILL.md)** — 删除死代码、旧兼容层、过期文档和历史产物，并堵住生成源头。
- **[gktlab-shared-iphone](./shared-iphone/SKILL.md)** — 协调多个会话轮流使用同一台 iPhone，记录占用和交接情况。

## 阅读与写作

- **[gktlab-deep-reading](./deep-reading/SKILL.md)** — 通过提问和回忆练习，检验自己能否解释和运用文章里的观点。

## pstack

来源、对照表和许可见 [pstack 说明](./pstack/README.md)。

- **[arena](./pstack/arena/SKILL.md)** — 多个 subagent 并行做同一任务，选一份基底，再合入其他几份的长处。用于 `/arena`。
- **[correct](./pstack/correct/SKILL.md)** — 找出仓库里 Agent 反复犯的错误，按架构、类型、lint、测试、文档的顺序修到无法再发生。用于 `/correct`。
- **[reframe](./pstack/reframe/SKILL.md)** — 讲解本领域和相邻领域的专业术语，用核实过的术语重写用户的描述。
- **[restate](./pstack/restate/SKILL.md)** — 用自己的话复述用户的目标和想解决的问题，等用户确认后再继续。
- **[sharpen](./pstack/sharpen/SKILL.md)** — 保持任务范围不变，深化任务要求并重写提示词。
- **[show-me-your-work](./pstack/show-me-your-work/SKILL.md)** — 记录长任务的关键决策和证据，交付前核对实际结果和遗漏。
- **[statechart](./pstack/statechart/SKILL.md)** — 检查 TLA+ 模型或 Lean 4 证明，画出用户能看懂的状态图，并标出被打破的底线。
- **[unslop](./pstack/unslop/SKILL.md)** — 精简中文回复、文档、工作日志和界面文案，去掉套话，保留原意和语气。

## 游戏开发

- **[gktlab-game-naming](./game-naming/SKILL.md)** — 给游戏起名，比较候选名，检查重名风险和平台限制。
- **[游戏复刻](./replica/README.md)** — 从 [gktlab-replica](./replica/main/SKILL.md) 开始定这一批做什么，按需调用提取、试玩、开发和适配平台技能。

## 草稿（未启用）

- **[gktlab-review](./review/SKILL.draft.md)** — 独立评审、反例验证与限次复验。尚未经过深度验证，暂不投入使用。
- **[gktlab-refine-skills](./refine-skills/SKILL.draft.md)** — 审查并重构已有技能或技能组：先读官方资料，再瘦身、合并、去重、防漂移。仅限 Claude，启用后只链接到 `~/.claude/skills`。尚未经过深度验证，暂不投入使用。
