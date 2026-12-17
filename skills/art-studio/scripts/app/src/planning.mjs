// Scene evidence and static references stay distinct. A visible node may be covered by a popup.
import { hash } from './scan.mjs'
const unique = (list) => [...new Set(list)]
const short = (a) => ({ id: a.id, name: a.name, path: a.path, fingerprint: a.fingerprint })
const excluded = (a) => ['deleted', 'void', 'superseded'].includes(a.status)
const methods = {
  图片: '核对画布、透明边缘、缩小后的轮廓和同组比例。',
  动画套件: '按整套核对贴图页、骨架、皮肤、接缝及动作时点。',
  程序绘制: '保留绘制参数、交互区和状态逻辑，单独复核。',
  声音: '保留音频与触发顺序，按事件核对。',
  字体: '保留字库、基线与回退规则，核对语言覆盖。',
}
export function safeReferences(family, byId) {
  const refs = [],
    held = []
  for (const ref of family.refs) {
    const a = byId.get(ref.id)
    if (!a || a.pending || excluded(a) || a.fingerprint !== ref.fingerprint || a.family !== family.name)
      held.push({ id: ref.id, name: ref.name })
    else refs.push(ref)
  }
  return held.length ? { ...family, refs, held } : family
}
export function plan({ assets, families, tasks, global, proof }) {
  const byId = new Map(assets.map((a) => [a.id, a]))
  const seen = new Map()
  for (const s of proof.scenes)
    for (const id of s.ids) {
      if (!seen.has(id)) seen.set(id, [])
      seen.get(id).push(s.key)
    }
  const assigned = new Set(
    tasks
      .filter((t) => t.status !== '已归档' && !t.stale)
      .flatMap((t) => t.data.targets.map((a) => a.id)),
  )
  const groups = []
  for (const family of families) {
    const members = assets.filter((a) => a.family === family.name)
    if (!members.length) continue
    const parts = Object.groupBy(members, (a) => a.type)
    for (const [type, list] of Object.entries(parts)) {
      const refs = family.refs
        .map((r) => byId.get(r.id))
        .filter((a) => a && a.type === type && !excluded(a) && !a.pending)
      const visual = ['图片', '动画套件'].includes(type)
      const usable = list.filter(
        (a) =>
          visual &&
          !excluded(a) &&
          !a.pending &&
          (seen.has(a.id) ||
            a.status === 'active' ||
            (a.source === '手工登记' && a.evidence && a.scenes.length)),
      )
      const remaining = usable.filter((a) => !assigned.has(a.id))
      const priority = (a) =>
        (refs.some((r) => r.id === a.id) ? 100 : 0) + (seen.get(a.id)?.length || 0) * 5 + a.links.length
      remaining.sort((a, b) => priority(b) - priority(a) || a.id.localeCompare(b.id))
      const key = hash(JSON.stringify([family.name, type])).slice(0, 16)
      const base = refs[0] || remaining[0] || usable[0]
      const scenes = unique(usable.flatMap((a) => seen.get(a.id) || []))
      const also = unique(
        proof.scenes
          .filter((s) => scenes.includes(s.key))
          .flatMap((s) => s.ids.map((id) => byId.get(id)?.family)),
      ).filter((x) => x && x !== family.name)
      const blockers = []
      if (family.stale) blockers.push('参考已变化')
      if (!global.approved) blockers.push('全局草案')
      if (!family.approved) blockers.push('家族草案')
      if (visual && !refs.length) blockers.push('未指定参考')
      if (
        visual &&
        family.refs.some((r) => byId.get(r.id)?.pending || !byId.has(r.id) || excluded(byId.get(r.id)))
      )
        blockers.push('旧参考待核对')
      groups.push({
        key,
        family: family.name,
        type,
        method: methods[type] || '保留原文件，单独核对。',
        base: base?.id,
        ids: remaining.map((a) => a.id),
        known: usable.filter((a) => assigned.has(a.id)).map((a) => a.id),
        hold: list.filter((a) => !usable.includes(a)).map((a) => a.id),
        scenes,
        also,
        blockers,
      })
    }
  }
  return groups
}
export function contextFor(proof, targets, assets) {
  const targetIds = new Set(targets.map((a) => a.id))
  const scenes = proof.scenes.filter((s) => s.ids.some((id) => targetIds.has(id)))
  if (!scenes.length) return null
  const peers = new Set(scenes.flatMap((s) => s.ids).filter((id) => !targetIds.has(id)))
  return {
    build: proof.build,
    viewport: proof.viewport,
    scenes: scenes.map(({ key, name, hash, ids }) => ({ key, name, hash, ids })),
    peers: assets.filter((a) => peers.has(a.id)).map((a) => ({ ...short(a), family: a.family })),
  }
}
export function exportPlan(m) {
  const index = new Map(m.assets.map((a) => [a.id, a]))
  return {
    mode: 'plan-only',
    project: m.name,
    global: m.global,
    families: m.families.map((f) => safeReferences(f, index)),
    proof: m.proof,
    groups: m.groups,
    inventory: m.assets.map((a) => ({
      ...short(a),
      family: a.family,
      type: a.type,
      scenes: a.scenes,
      status: a.status,
      grade: a.grade,
      links: a.links,
      usage: a.usage,
      review: a.review,
      references: a.references,
    })),
  }
}
