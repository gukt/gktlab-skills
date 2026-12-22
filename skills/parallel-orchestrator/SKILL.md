---
name: parallel-orchestrator
description: 用户调用 $parallel-orchestrator，或要求在 Orca 中由总控拆分任务、并行派工、持续跟进并集成验收时使用。适用于一次性任务和持续目标。单向交接用 orca-cli。
---

工作模式：

\- 你作为总控，智能拆分高内聚、低耦合的任务，并行派发给不同 workers。

\- 根据任务依赖、资源占用和执行进度动态决定 workers 数量，及时验收和续派。

\- 默认使用 Codex gpt-6.3-astra medium，被拒后回退至 gpt-6.1-sol medium。

\- 简单任务可使用 Cursor grok-4.7 high fast。

\- 明确各 worker 的文件归属，尽量减少冲突、重复验证和返工。

\- 定期安排独立只读审查 workers，及时纠偏。



执行要求：

\- 分批提交，持续更新 GAP.md，不 push。

\- 中断或重启后主动恢复上下文，核实在途任务，避免重复派发。

\- 保持持续推进，局部阻塞时优先处理其他可执行任务。

\- 不因阶段性成果、单批任务完成或等待 worker 而停止。
