import { hash } from './scan.mjs'
// Planning records, never API requests. A changed reference invalidates its whole family.
export function jobs(model, id) {
  const task = model.tasks.find((t) => t.id === id)
  if (!task) throw Error('找不到批次')
  const { global, family, targets, checks } = task.data
  return targets.map((a) => {
    const input = {
      project: model.name,
      goal: task.goal,
      global,
      family,
      target: a,
      ...(task.data.companions ? { priorForComparison: task.data.companions } : {}),
      ...(task.data.context
        ? {
            context: {
              ...task.data.context,
              scenes: task.data.context.scenes.filter((s) => s.ids.includes(a.id)),
              peers: task.data.context.peers.filter((p) =>
                task.data.context.scenes.some((s) => s.ids.includes(a.id) && s.ids.includes(p.id)),
              ),
            },
          }
        : {}),
      checks: checks.filter((c) =>
        a.scenes.length ? a.scenes.includes(c.name) : c.name === '待核对使用场景',
      ),
    }
    const key = hash(JSON.stringify(input))
    return {
      jobId: id + '-' + key.slice(0, 20),
      inputHash: key,
      mode: 'plan-only',
      stale: task.stale,
      ...input,
    }
  })
}
export function jsonl(model, id) {
  return (
    jobs(model, id)
      .map((item) => JSON.stringify(item))
      .join('\n') + '\n'
  )
}
