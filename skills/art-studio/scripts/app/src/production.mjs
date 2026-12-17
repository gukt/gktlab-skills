import { atlasChecks } from './atlas-check.mjs'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { randomUUID } from 'node:crypto'
import { hash, inside, engineRoot } from './scan.mjs'
import { inspect, pixels } from './quality.mjs'
import { load, view } from './project.mjs'
import {
  eligible,
  digest,
  style,
  saveStyle,
  specification,
  activeMaster,
  compile,
  roles,
  defaults,
} from './briefs.mjs'

const now = () => new Date().toISOString()
export const productionFolder = (root) => path.join(root, '.studio/production')
const initial = () => ({
  version: 1,
  revision: 0,
  styles: [],
  masters: [],
  queue: [],
  paused: false,
})
const ensure = (v, msg) => {
  if (!v) throw Error(msg)
}
const limit = 8 * 1024 ** 2
const decode = (s) => {
  ensure(typeof s === 'string' && s.length < limit * 1.4, '缺少 PNG 或文件过大')
  const b = Buffer.from(s, 'base64')
  pixels(b)
  return b
}
export function readBriefs(root, m, batch) {
  const dir = productionFolder(root)
  const state = fs.existsSync(path.join(dir, 'state.json'))
    ? JSON.parse(fs.readFileSync(inside(dir, 'state.json')))
    : initial()
  return compile(m, state, batch).map((b) => ({ ...b, mode: 'preview' }))
}
export function production(root, { parallel = 2, schedule = true } = {}) {
  const dir = productionFolder(root),
    file = path.join(dir, 'state.json')
  const read = () =>
    fs.existsSync(file) ? JSON.parse(fs.readFileSync(inside(dir, 'state.json'))) : initial()
  let state = read(),
    active = 0,
    closed = false
  const fresh = () => view(load(root))
  function edit(fn) {
    const next = structuredClone(state)
    fn(next)
    fs.mkdirSync(dir, { recursive: true, mode: 0o700 })
    const lock = path.join(dir, '.writing')
    const fd = fs.openSync(lock, 'wx')
    try {
      ensure(read().revision === state.revision, '工作台状态已变化，请重新打开服务')
      next.revision++
      const tmp = file + '.' + randomUUID()
      fs.writeFileSync(tmp, JSON.stringify(next), { mode: 0o600 })
      fs.renameSync(tmp, file)
      state = next
    } finally {
      fs.closeSync(fd)
      fs.rmSync(lock, { force: true })
    }
  }
  function put(bytes) {
    const id = hash(bytes)
    fs.mkdirSync(dir, { recursive: true, mode: 0o700 })
    const file = path.join(dir, id + '.png')
    if (!fs.existsSync(file)) fs.writeFileSync(file, bytes, { flag: 'wx', mode: 0o600 })
    return id
  }
  function blob(id) {
    ensure(/^[a-f0-9]{64}$/.test(id), '无效文件标识')
    const data = fs.readFileSync(inside(dir, id + '.png'))
    ensure(hash(data) === id, '存档摘要不符')
    return data
  }
  function snapshot(m, r) {
    const a = m.assets.find((a) => a.id === r.id)
    if (r.role === '已冻结代表件') return blob(r.hash)
    ensure(eligible(a) && r.fingerprint === a.fingerprint, '素材已变化')
    const data = fs.readFileSync(inside(engineRoot(root, m.adapter), a.path))
    ensure(hash(data) === r.hash, '源文件已变化')
    pixels(data)
    put(data)
    return data
  }
  function current(m, j, s = state) {
    const task = m.tasks.find((t) => t.id === j.brief.batch)
    if (!task || task.stale || task.status === '已归档') return false
    return compile(m, s, task.id).some((b) => b.inputHash === j.brief.inputHash && b.canTest)
  }
  let last
  function overview(m) {
    if (last?.token === m.token && last.revision === state.revision) return last
    const batches = m.tasks.map((t) => {
      const items = compile(m, state, t.id)
      const valid = new Set(items.filter((b) => b.canTest).map((b) => b.inputHash))
      const work = state.queue.filter((j) => j.mode !== 'baseline' && valid.has(j.brief.inputHash))
      const pending = work.filter((j) => j.qa && !j.decision)
      const active = work.filter((j) =>
        ['claimed', 'running', 'pending', 'waiting'].includes(j.status),
      )
      return {
        id: t.id,
        blockers: [...new Set(items.flatMap((b) => b.blockers))],
        review: pending.length,
        active: active.length,
        waiting: active.filter((j) => j.status === 'waiting').length,
        passed: new Set(work.filter((j) => j.decision === '通过').map((j) => j.brief.target.id))
          .size,
        issues: work.filter(
          (j) =>
            j.status === 'failed' ||
            (j.decision === '退回' &&
              !work.some((k) => k.parentId === j.id && k.status !== 'cancelled')),
        ).length,
      }
    })
    last = { token: m.token, revision: state.revision, paused: state.paused, batches }
    return last
  }
  function details(m, batch) {
    const briefs = m.tasks.flatMap((t) => compile(m, state, t.id))
    const valid = new Set(briefs.filter((b) => b.canTest).map((b) => b.inputHash))
    return {
      ...state,
      queue: state.queue.map((j) => ({ ...j, stale: !valid.has(j.brief.inputHash) })),
      token: m.token,
      atlases: atlasChecks(engineRoot(root, m.adapter), m),
      roles,
      defaults,
      agentPath: fileURLToPath(new URL('../agent.mjs', import.meta.url)),
      briefs: batch === '@canvas' ? briefs : briefs.filter((b) => b.batch === batch),
      baselines: m.families
        .map((f) => activeMaster(m, state, specification(m, state, f)))
        .filter(Boolean),
    }
  }
  function event(j, status, note = '') {
    j.status = status
    j.events.push({ at: now(), status, note })
  }
  function enqueue(m, s, a) {
    const all = compile(m, s, a.batch)
    const subset = all.filter((b) => a.ids?.includes(b.target.id))
    ensure(
      Array.isArray(a.ids) && subset.length && subset.length === a.ids.length,
      '请选择有效任务项',
    )
    ensure(['baseline', 'import', 'session'].includes(a.mode), '只支持当前会话、原图演练和导入')
    const real = a.mode === 'session'
    const count = real ? a.count : 1
    ensure(Number.isInteger(count) && count >= 1 && count <= 4, '每件限 1 至 4 个候选')
    if (a.mode === 'import') ensure(subset.length === 1, '每次导入一张 PNG')
    const imported = a.mode === 'import' ? put(decode(a.image)) : null
    const model = real ? '当前会话' : a.mode === 'import' ? '导入 PNG' : '原图自检'
    for (const brief of subset) {
      ensure(brief.canTest, '不可处理过期、归档或非独立 PNG 项')
      if (real) ensure(!brief.blockers.length, brief.blockers.join('、'))
      snapshot(m, brief.target)
      for (const r of brief.refs) snapshot(m, r)
      for (let i = 1; i <= count; i++) {
        const params = {
          variant: i,
          instruction: String(a.instruction || '')
            .trim()
            .slice(0, 1000),
        }
        const key = digest([
          brief.inputHash,
          a.mode,
          model,
          params,
          imported,
          real ? a.parentId || null : null,
        ])
        if (s.queue.some((j) => j.key === key)) continue
        const j = {
          id: randomUUID(),
          key,
          brief,
          mode: a.mode,
          model,
          params,
          imported,
          ...(a.parentId ? { parentId: a.parentId } : {}),
          attempts: 0,
          events: [],
          created: now(),
          cost: real ? null : 0,
          elapsed: 0,
        }
        event(j, real ? 'waiting' : 'pending')
        s.queue.unshift(j)
      }
    }
  }
  function mutate(m, a) {
    edit((s) => {
      if (a.kind === 'style') saveStyle(m, s, a)
      else if (a.kind === 'enqueue') enqueue(m, s, a)
      else if (a.kind === 'pause') s.paused = !!a.paused
      else if (a.kind === 'master') {
        const target = m.assets.find((x) => x.id === a.target)
        ensure(eligible(target), '代表件需要现用独立 PNG')
        const f = m.families.find((f) => f.name === target.family)
        const spec = specification(m, s, f)
        ensure(!spec.blockers.length, spec.blockers.join('、'))
        const job = a.id ? s.queue.find((j) => j.id === a.id) : null
        if (a.id)
          ensure(
            job &&
              job.decision === '通过' &&
              job.brief.target.id === target.id &&
              current(m, job, s),
            '只能冻结当前已通过的候选',
          )
        if (job) blob(job.output)
        const id = job
          ? job.output
          : put(
              snapshot(m, {
                ...target,
                hash: target.files.find((p) => p.path === target.path).hash,
              }),
            )
        s.masters.push({
          family: f.name,
          version: s.masters.filter((b) => b.family === f.name).length + 1,
          id: target.id,
          name: target.name,
          hash: id,
          fingerprint: target.fingerprint,
          styleKey: spec.key,
          job: job?.id,
          created: now(),
        })
      } else {
        const j = s.queue.find((j) => j.id === a.id)
        ensure(j, '找不到候选')
        if (a.kind === 'review') {
          ensure(
            j.status === 'done' && j.mode !== 'baseline' && current(m, j, s),
            '演练、过期或未完成项不能评审',
          )
          ensure(['通过', '退回'].includes(a.decision), '无效评审')
          blob(j.output)
          const note = String(a.note || '')
            .trim()
            .slice(0, 1000)
          ensure(
            a.decision === '退回'
              ? note
              : !j.qa.errors.length && !j.qa.identical && (!j.qa.warnings.length || note),
            '退回或带警告通过需填写意见，硬错误及原图副本不能通过',
          )
          ensure(
            !activeMaster(
              m,
              s,
              specification(
                m,
                s,
                m.families.find((f) => f.name === j.brief.family),
              ),
            )?.job || !s.masters.some((x) => x.job === j.id),
            '已冻结的版本不可修改',
          )
          j.decision = a.decision
          j.events.push({ at: now(), status: a.decision, note })
        } else if (a.kind === 'cancel') {
          ensure(['pending', 'waiting', 'claimed'].includes(j.status), '当前状态不能取消')
          delete j.claim
          event(j, 'cancelled')
        } else if (a.kind === 'retry') {
          ensure(['failed', 'cancelled'].includes(j.status) && !j.endpoint, '仅可重试失败或取消项')
          ensure(current(m, j, s), '输入变化，请重新编译')
          event(j, j.mode === 'session' ? 'waiting' : 'pending', '手动重试')
        } else if (a.kind === 'rework') {
          ensure(
            j.mode !== 'baseline' &&
              j.status === 'done' &&
              (j.decision === '退回' || j.qa.errors.length) &&
              current(m, j, s),
            '只能返工未通过项',
          )
          const note = String(a.note || '')
            .trim()
            .slice(0, 1000)
          ensure(note, '请输入返工要求')
          enqueue(m, s, {
            ...a,
            batch: j.brief.batch,
            ids: [j.brief.target.id],
            mode: 'session',
            parentId: j.id,
            count: 1,
            instruction: note,
          })
        } else throw Error('不支持的操作')
      }
    })
    kick()
  }
  // Only the current chat's agent can run its image tool. Hand off immutable
  // local inputs and accept a result only for the current claim and revision.
  function session(m, a) {
    const j = state.queue.find((j) => j.id === a.id)
    if (a.kind === 'list')
      return state.queue
        .filter((j) => j.mode === 'session' && ['waiting', 'claimed'].includes(j.status))
        .map((j) => ({
          id: j.id,
          batch: j.brief.batch,
          target: j.brief.target.name,
          variant: j.params.variant,
          status: j.status,
          stale: !current(m, j),
        }))
    ensure(j && current(m, j), '任务不存在或输入已过期')
    const review = a.kind === 'review' || a.kind === 'note'
    if (review)
      ensure(
        j.status === 'done' && j.mode !== 'baseline' && !j.vision,
        '仅可复核尚无意见的有效候选',
      )
    else ensure(j.mode === 'session', '不是当前会话任务')
    const fileFor = (id) => {
      blob(id)
      return path.join(dir, id + '.png')
    }
    if (a.kind === 'review' || a.kind === 'take') {
      if (!review) ensure(!state.paused && j.status === 'waiting', '队列暂停或该项已被领取')
      const parent = j.parentId && state.queue.find((x) => x.id === j.parentId)
      const claim = randomUUID()
      const packet = {
        id: j.id,
        operation: review ? 'review' : 'image',
        batch: j.brief.batch,
        inputHash: j.brief.inputHash,
        prompt: j.brief.prompt,
        params: j.params,
        source: fileFor(j.brief.target.hash),
        size: j.brief.size,
        references: j.brief.refs.map((r) => ({
          role: r.role,
          note: r.note,
          file: fileFor(r.hash),
        })),
        ...(review
          ? { candidate: fileFor(j.output), qa: j.qa }
          : { claim, ...(parent ? { previous: fileFor(parent.output) } : {}) }),
      }
      if (!review)
        edit((s) => {
          const item = s.queue.find((x) => x.id === a.id)
          item.claim = hash(claim)
          item.attempts++
          event(item, 'claimed')
        })
      return packet
    }
    if (a.kind === 'note') {
      const note = String(a.note || '').trim()
      ensure(
        note && note.length <= 2000 && j.brief.inputHash === a.inputHash,
        '当前任务摘要或复核意见无效',
      )
      edit((s) => {
        const item = s.queue.find((x) => x.id === a.id)
        item.vision = { status: 'done', model: '当前会话', note, created: now() }
      })
      return { id: j.id, status: '已记录复核意见' }
    }
    ensure(
      j.status === 'claimed' && typeof a.claim === 'string' && j.claim === hash(a.claim),
      '领取凭据已失效，请核对队列',
    )
    if (a.kind === 'release') {
      edit((s) => {
        const item = s.queue.find((x) => x.id === a.id)
        delete item.claim
        event(item, 'waiting', '会话已释放')
      })
      return { id: j.id, status: 'waiting' }
    }
    ensure(a.kind === 'submit', '未知会话操作')
    const bytes = decode(a.image),
      qa = inspect(blob(j.brief.target.hash), bytes)
    const output = put(bytes)
    edit((s) => {
      const item = s.queue.find((x) => x.id === a.id)
      item.elapsed += Math.max(0, Date.now() - Date.parse(item.events.at(-1).at))
      delete item.claim
      Object.assign(item, { qa, output })
      event(item, 'done', qa.verdict)
    })
    return { id: j.id, status: 'done', qa }
  }
  async function execute(id) {
    const start = Date.now()
    try {
      edit((s) => {
        const j = s.queue.find((j) => j.id === id)
        j.attempts++
        event(j, 'running')
      })
      const j = state.queue.find((j) => j.id === id)
      const m = fresh()
      ensure(current(m, j), '输入已变化，请重新编译')
      const source = blob(j.brief.target.hash)
      let bytes = source
      if (j.mode === 'import') bytes = blob(j.imported)
      ensure(['baseline', 'import'].includes(j.mode), '旧执行方式已停用，请重新建单')
      const qa = inspect(source, bytes),
        output = put(bytes)
      edit((s) => {
        const j = s.queue.find((j) => j.id === id)
        Object.assign(j, { qa, output, elapsed: j.elapsed + Date.now() - start })
        event(j, 'done', qa.verdict)
      })
    } catch (err) {
      edit((s) => {
        const j = s.queue.find((j) => j.id === id)
        j.elapsed += Date.now() - start
        event(j, 'failed', String(err.message).slice(0, 240))
      })
    }
  }
  function pump() {
    if (closed || state.paused) return
    for (const j of state.queue.slice().reverse()) {
      if (active >= parallel) break
      if (j.status !== 'pending') continue
      active++
      execute(j.id)
        .catch((e) => console.error(e.message))
        .finally(() => {
          active--
          kick()
        })
    }
  }
  function kick() {
    if (schedule && !closed) setImmediate(pump)
  }
  if (state.queue.some((j) => j.status === 'running' || j.vision?.status === 'running'))
    edit((s) => {
      for (const j of s.queue) {
        if (j.status === 'running') event(j, j.endpoint ? 'unknown' : 'pending', '服务重启')
        if (j.vision?.status === 'running') j.vision.status = 'unknown'
      }
    })
  kick()
  return {
    details,
    session,
    overview,
    blob,
    close: () => {
      closed = true
    },
    async act(m, a) {
      ensure(a.revision === state.revision && a.token === m.token, '工作台已更新，请刷新后重试')
      mutate(m, a)
    },
    async drain() {
      pump()
      while (active || (!state.paused && state.queue.some((j) => j.status === 'pending'))) {
        await new Promise((r) => setTimeout(r, 10))
        pump()
      }
    },
  }
}
