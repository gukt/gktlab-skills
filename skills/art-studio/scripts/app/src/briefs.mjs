import { hash } from './scan.mjs'
import { jobs } from './jobs.mjs'
export const defaults = {
  色彩: '沿用同组主色与明暗层级，保留状态颜色的语义。',
  造型: '保留主体识别特征、剪影与原有留白。',
  描边: '以同组参考的笔画粗细和圆角为准。',
  光影: '沿用参考的光源方向和投影强度。',
  材质: '保持柔和体积感，避免新增强反光。',
  视角: '保持原有观察角度与透视。',
  角色: '同一角色保持脸型、眼距和关键花纹。',
  禁止项: '不增加文字、水印、背景、角标或程序绘制的状态层。',
}
export const roles = ['全局', '家族', '造型', '技术', '反例']
export const digest = (o) => hash(JSON.stringify(o))
export const eligible = (a) =>
  a?.type === '图片' &&
  a.path.endsWith('.png') &&
  !a.pending &&
  !['void', 'superseded', 'deleted'].includes(a.status)
export const ref = (a, role, note = '') => ({
  id: a.id,
  name: a.name,
  role,
  note,
  fingerprint: a.fingerprint,
  hash: a.files.find((f) => f.path === a.path)?.hash,
})
export function style(state, family = '') {
  return (
    state.styles.findLast((s) => s.family === family) || {
      family,
      version: 0,
      fields: family ? {} : defaults,
      refs: [],
      approved: false,
    }
  )
}
export function saveStyle(m, state, a) {
  const family = a.family
  if (family !== '' && !m.families.some((f) => f.name === family)) throw Error('家族不存在')
  const fields = {}
  for (const key of Object.keys(defaults)) {
    const value = String(a.fields?.[key] ?? '').trim()
    if (value.length > 600 || (!family && !value)) throw Error('全局规范每项填写 1 至 600 字')
    if (value) fields[key] = value
  }
  if (!Array.isArray(a.refs) || a.refs.length > 12) throw Error('最多 12 个参考')
  const refs = a.refs.map((r) => {
    const item = m.assets.find((x) => x.id === r.id)
    if (!eligible(item) || !roles.includes(r.role)) throw Error('参考图不可用')
    return ref(
      item,
      r.role,
      String(r.note || '')
        .trim()
        .slice(0, 200),
    )
  })
  if (new Set(refs.map((x) => x.id)).size !== refs.length) throw Error('同一层级每张图只分配一种职责')
  const entry = {
    family,
    version: style(state, family).version + 1,
    fields,
    refs,
    approved: a.approved === true,
    created: new Date().toISOString(),
  }
  state.styles.push(entry)
}
export function specification(m, state, family) {
  const global = style(state),
    local = style(state, family.name)
  const references = new Map()
  const assets = new Map(m.assets.map((a) => [a.id, a]))
  const blockers = []
  for (const r of family.refs) {
    const a = assets.get(r.id)
    if (eligible(a) && r.fingerprint === a.fingerprint) references.set(a.id, ref(a, '家族'))
  }
  for (const r of [...global.refs, ...local.refs]) {
    const a = assets.get(r.id)
    if (!eligible(a) || a.fingerprint !== r.fingerprint) blockers.push('参考需复核 · ' + r.name)
    else references.set(r.id, r)
  }
  const fields = { ...global.fields, ...local.fields }
  fields.禁止项 = [global.fields.禁止项, local.fields.禁止项].filter(Boolean).join(' ')
  const base = {
    global: m.global,
    family,
    globalStyle: global,
    localStyle: local,
    fields,
    refs: [...references.values()],
  }
  if (!m.global.approved || !family.approved || !global.approved || (local.version && !local.approved))
    blockers.push('规范尚未确认')
  if (family.stale) blockers.push('家族参考已变化')
  return { ...base, key: digest(base), blockers }
}
export function activeMaster(m, state, spec) {
  const master = state.masters.findLast((b) => b.family === spec.family.name)
  if (
    !master ||
    master.styleKey !== spec.key ||
    !m.assets.some((a) => eligible(a) && a.id === master.id && a.fingerprint === master.fingerprint)
  )
    return null
  const job = master.job && state.queue.find((j) => j.id === master.job)
  if (master.job && job?.decision !== '通过') return null
  return master
}
export function compile(m, state, batch) {
  const task = m.tasks.find((t) => t.id === batch)
  if (!task) throw Error('没有该任务单')
  const f = m.families.find((f) => f.name === task.data.family.name)
  if (!f) return []
  const spec = specification(m, state, f),
    master = activeMaster(m, state, spec)
  return jobs(m, batch).map((j) => {
    const a = m.assets.find((x) => x.id === j.target.id)
    const blockers = [...spec.blockers]
    const unsupported = !eligible(a) || !a.size
    if (unsupported) blockers.push('仅支持用途明确的独立 PNG')
    if (task.stale || task.status === '已归档') blockers.push('任务已过期或归档')
    if (!master && task.data.companions?.length) blockers.push('扩展前需冻结代表件')
    const refs = [...spec.refs]
    if (master)
      refs.push({
        id: master.id,
        name: master.name,
        role: '已冻结代表件',
        note: '以此为同组基准',
        hash: master.hash,
        fingerprint: master.fingerprint,
      })
    const same = m.proof.scenes.filter((s) => s.ids.includes(j.target.id))
    const peers = m.assets
      .filter((b) => b.id !== j.target.id && same.some((s) => s.ids.includes(b.id)))
      .map((b) => ({ name: b.name, id: b.id, fingerprint: b.fingerprint }))
    const target = a || j.target
    const input = {
      version: 1,
      batch,
      jobId: j.jobId,
      family: f.name,
      styleKey: spec.key,
      target: ref(target, '技术'),
      size: target.size,
      goal: j.goal,
      refs,
      scenes: same.map(({ name, hash }) => ({ name, hash })),
      peers,
      checks: j.checks,
    }
    const prompt = [
      '仅制作单件「' + target.name + '」，所属家族「' + f.name + '」。',
      j.goal,
      '全局要求　' + m.global.content,
      '家族要求　' + f.content,
      ...Object.entries(spec.fields).map(([k, v]) => k + '　' + v),
      '技术规格　' + (target.size?.join(' × ') || '待核对') + ' px PNG，保留透明通道、主体位置与边距。',
      ...refs.map(
        (r, i) =>
          '参考 ' +
          (i + 1) +
          ' · ' +
          r.role +
          ' · ' +
          r.name +
          '　' +
          (r.role === '反例' ? '避免模仿。' : '') +
          r.note,
      ),
      ...j.checks.map((c) => '验收 · ' + c.name + '　' + c.note),
      ...(same.length
        ? [
            '同屏核对　' + same.map((s) => s.name).join('、'),
            '保持不变　' + peers.map((p) => p.name).join('、'),
          ]
        : []),
      '只输出目标图。禁止修改其他文件。',
    ].join('\n')
    const data = {
      ...input,
      prompt: unsupported
        ? '仅作核对，禁止按独立图片生成。\n' +
          target.name +
          ' · ' +
          target.type +
          '\n' +
          f.content +
          '\n' +
          target.files.map((p) => p.path).join('\n')
        : prompt,
    }
    return {
      ...data,
      inputHash: digest(data),
      blockers,
      canTest: !unsupported && !task.stale && task.status !== '已归档',
    }
  })
}
