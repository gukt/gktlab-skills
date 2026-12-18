# Orca 执行适配

在本机按当前版本读取 `orca skills get orchestration`，检查 `orca agent installed` 和 `orca agent models --agent <提供方> --json`。遵循现场技能的投递、唤醒、错误恢复与权限说明。不要更改用户预选的模型或账户。

- 优先由主会话直接调度目标评审者，不另起只负责传话的模型。区分交给已有聊天和启动受监督评审。确认工作区、分支、会话标题及 ID。
- 新评审目标需要与旧目标隔离时使用 run-create。把完整任务书写在允许的临时位置，使用 worker-start 的 --spec-file。只读评审可共用当前工作区，期间保护标的稳定。不要为每次复审复制工程。
- 示例仅适用于用户明确选择本机 Cursor Sonnet 5.5 Medium 且现场可用时。示例中的路径应换成本次的真实任务书。

```sh
orca orchestration worker-start --environment local --worktree current \
  --agent cursor --model claude-sonnet-5-5 --effort medium \
  --spec-file /path/to/brief.md --json
```

- 需要全新独立视角时启动新 worker。定向复测用 orchestration send 跟进原 dispatch。遵循返回的 next 及唤醒协议。不要轮询信箱、重复派发或读取工作者终端。
- 保存 Run、任务、dispatch、模型配置和结果证据。worker_done 需要检查实际证据和 outcome。配置回执只能说明所配模型，不能充当计费证明。
- 若用户指定已有聊天，用 agent send 后核对 agent wait 与会话实际响应。accepted 只确认投递。遇到 rejected_before_turn 或启动错误要报告执行失败，避免重复扣费或错派。用户取消委派时停止。
- 没有 Orca 时，使用获授权的独立会话或原生子代理，同样执行任务书、权限、范围与预算。
