import fs from 'node:fs'
import path from 'node:path'
import { randomUUID } from 'node:crypto'
import { scan, hash, inside, engineRoot } from './scan.mjs'
import { evidence } from './evidence.mjs'
import { plan, contextFor, safeReferences } from './planning.mjs'
import { defaultRoot } from './default-project.mjs'
import { adapterFor } from './adapters/index.mjs'

function requireThat(ok, message) {
  if (!ok) throw Error(message)
}
function text(s, max = 4000) {
  requireThat(
    typeof s === 'string' && s.trim() && s.length <= max,
    '请填写有效内容，最多 ' + max + ' 字',
  )
  return s.trim()
}
const uniq = (a) => [...new Set(a)]
const dir = '.studio',
  file = dir + '/project.json'
const digest = (value) => hash(JSON.stringify(value))
const media = (a) => ({
  id: a.id,
  name: a.name,
  type: a.type,
  path: a.path,
  files: a.files,
  fingerprint: a.fingerprint,
})
function save(root, project, expected) {
  const folder = inside(root, dir)
  const lock = path.join(folder, '.lock'),
    temp = path.join(folder, randomUUID() + '.tmp')
  const fd = fs.openSync(lock, 'wx')
  try {
    const current = fs.existsSync(path.join(root, file))
      ? fs.readFileSync(inside(root, file))
      : null
    requireThat((current ? hash(current) : null) === expected, '项目已有变化，请刷新后重试')
    fs.writeFileSync(temp, JSON.stringify(project, null, 2) + '\n', { flag: 'wx' })
    fs.renameSync(temp, path.join(root, file))
  } finally {
    fs.closeSync(fd)
    fs.rmSync(lock)
    fs.rmSync(temp, { force: true })
  }
}
export function init(root, adapter = 'cocos') {
  const setup = adapterFor(adapter)
  requireThat(fs.existsSync(path.join(engineRoot(root, adapter), setup.assetRoot)), '缺少 ' + setup.assetRoot + ' 目录')
  const cat = scan(root, adapter)
  const project = {
    schema: 1,
    name: setup.name ?? path.basename(root),
    adapter,
    global: {
      version: 1,
      content: setup.baseRule,
      approved: false,
    },
    families: Object.entries(setup.guide).map(([name, content]) => ({
      name,
      version: 1,
      content,
      approved: false,
      refs: setup.refs.flatMap((stem) =>
        cat.assets
          .filter((a) => a.family === name && path.basename(a.path) === stem + '.png')
          .map(media),
      ),
    })),
    edits: {},
    tasks: [],
  }
  fs.mkdirSync(path.join(root, dir), { recursive: true })
  save(root, project, null)
}
function index(project, catalog) {
  const assets = catalog.assets.map((a) => {
    const edit = project.edits[a.id]
    if (!edit) return a
    return {
      ...a,
      ...edit,
      grade: edit.scenes.length && edit.evidence ? 'inferred' : 'unverified',
      pending: a.pending && !(edit.scenes.length && edit.evidence),
    }
  })
  const byId = new Map(assets.map((a) => [a.id, a]))
  const families = project.families.map((f) => ({
    ...f,
    stale: f.refs.some(
      (r) => byId.get(r.id)?.fingerprint !== r.fingerprint || byId.get(r.id)?.family !== f.name,
    ),
  }))
  return { assets, byId, families }
}
function snapshot({ project, catalog, proof }, ids, withContext = true, companions = []) {
  const { families, byId } = index(project, catalog)
  requireThat(Array.isArray(ids) && ids.length > 0, '请选择素材')
  const targets = uniq(ids).map((id) => byId.get(id))
  requireThat(targets.every(Boolean), '素材已移除，请重新选择')
  requireThat(
    targets.every((a) => !['void', 'superseded', 'deleted'].includes(a.status)),
    '退场或未使用的素材仅作对照',
  )
  const family = families.find((f) => f.name === targets[0].family)
  requireThat(family && targets.every((a) => a.family === family.name), '每批只能选择一个家族')
  requireThat(!family.stale, '参考图有变化，请先核对家族规范')
  const context = withContext ? contextFor(proof, targets, [...byId.values()]) : null
  const checks = adapterFor(project.adapter).checks
  const scenes = uniq(targets.flatMap((a) => (a.scenes.length ? a.scenes : ['待核对使用场景'])))
  return {
    global: project.global,
    family: safeReferences(family, byId),
    ...(companions.length
      ? {
          companions: companions.map((id) => {
            const a = byId.get(id)
            requireThat(
              a &&
                a.family === family.name &&
                !a.pending &&
                !['superseded', 'deleted', 'void'].includes(a.status),
              '前序对照需复核',
            )
            return media(a)
          }),
        }
      : {}),
    ...(context ? { context } : {}),
    targets: targets.map((a) => ({
      ...a,
      related: a.links.map((id) => {
        const { name, path, fingerprint } = byId.get(id)
        return { id, name, path, fingerprint }
      }),
    })),
    checks: scenes.map((name) => ({
      name,
      note: Object.hasOwn(checks, name)
        ? checks[name]
        : name.includes('解锁')
          ? '核对首次引导、放大效果和点击区域。'
          : '核对当前使用路径、触发状态、显示比例与同屏层级。',
    })),
  }
}
export function load(root) {
  const raw = fs.readFileSync(inside(root, file))
  const project = JSON.parse(raw)
  requireThat(project.schema === 1, '无法识别项目版本')
  const catalog = scan(root, project.adapter)
  const proof = evidence(root, catalog.assets, engineRoot(root, project.adapter))
  return {
    project,
    catalog,
    proof,
    // Preserve notes in the original workspace and isolate same-name project copies.
    storageKey: root === defaultRoot ? project.name : hash(root),
    revision: hash(raw),
    token: digest([hash(root), hash(raw), catalog, proof]),
  }
}
export function view(state) {
  const { project, token, catalog } = state
  const setup = adapterFor(project.adapter)
  const { assets, families } = index(project, catalog)
  const tasks = project.tasks.map((t) => {
    let stale = true
    try {
      const current = snapshot(
        state,
        t.data.targets.map((a) => a.id),
        !!t.data.context,
        t.data.companions?.map((a) => a.id),
      )
      // Older tasks contain no source-position index. Compare their original fields only.
      if (!('grade' in t.data.targets[0]))
        current.targets = current.targets.map(
          ({ grade, status, references, links, usage, pending, related, ...old }) => old,
        )
      stale = digest(current) !== digest(t.data)
    } catch {}
    return { ...t, stale }
  })
  return {
    name: project.name,
    adapter: project.adapter,
    storageKey: state.storageKey,
    canCapture: Boolean(setup.capture),
    hasLegacyGallery: Boolean(setup.legacyGallery),
    global: project.global,
    families,
    assets,
    audit: catalog.audit,
    proof: state.proof,
    groups: plan({ assets, families, tasks, global: project.global, proof: state.proof }),
    tasks,
    token,
  }
}
export function change(root, token, action) {
  const state = load(root),
    p = state.project
  requireThat(token === state.token, '素材或项目已有变化，请刷新后重试')
  const { byId } = index(p, state.catalog)
  const f = p.families.find((f) => f.name === action.family)
  switch (action.kind) {
    case 'family': {
      const name = text(action.name, 32)
      requireThat(!p.families.some((f) => f.name === name), '家族已存在')
      p.families.push({
        name,
        version: 1,
        content: text(action.content),
        approved: false,
        refs: [],
      })
      break
    }
    case 'describe': {
      requireThat(f && byId.has(action.id), '找不到家族或素材')
      const scenes = uniq(action.scenes.map((s) => text(s, 80)))
      p.edits[action.id] = {
        name: text(action.name, 100),
        family: f.name,
        scenes,
        source: '手工登记',
        evidence: String(action.evidence || '').slice(0, 500),
      }
      break
    }
    case 'rule': {
      const rule = action.family ? f : p.global
      requireThat(rule, '未知家族')
      if (f)
        f.refs = uniq(action.refs).map((id) => {
          const a = byId.get(id)
          requireThat(
            a?.family === f.name && ['图片', '动画套件'].includes(a.type),
            '只能选择本家族的图像',
          )
          return media(a)
        })
      rule.content = text(action.content)
      rule.approved = action.approved === true
      rule.version++
      break
    }
    case 'wave': {
      const model = view(state)
      requireThat(
        Array.isArray(action.keys) &&
          action.keys.length &&
          ['sample', 'rest'].includes(action.phase),
        '请选择分组和阶段',
      )
      const drafts = uniq(action.keys).map((key) => {
        const group = model.groups.find((g) => g.key === key)
        requireThat(group && group.ids.length, '计划已有变化，请刷新')
        requireThat(action.phase !== 'sample' || !group.known.length, '代表件已有任务单')
        const lead = action.leads?.[key] ?? group.ids[0]
        requireThat(action.phase !== 'sample' || group.ids.includes(lead), '代表件不在本组')
        const ids = action.phase === 'sample' ? [lead] : group.ids
        requireThat(action.phase === 'sample' || group.known.length, '先为代表件建单')
        return {
          data: snapshot(state, ids, true, group.known),
          title:
            group.family +
            ' · ' +
            group.type +
            ' · ' +
            (action.phase === 'sample' ? '代表件' : '同组扩展'),
          goal: group.method,
        }
      })
      for (const draft of drafts)
        p.tasks.unshift({
          ...draft,
          id: 'B' + String(p.tasks.length + 1).padStart(3, '0'),
          created: new Date().toISOString(),
          status: '草稿',
        })
      break
    }
    case 'task': {
      const previous = action.previous && p.tasks.find((t) => t.id === action.previous)
      if (action.previous)
        requireThat(
          previous &&
            Array.isArray(action.ids) &&
            JSON.stringify(previous.data.targets.map((a) => a.id)) === JSON.stringify(action.ids),
          '续单素材与原单不一致',
        )
      const data = snapshot(
        state,
        action.ids,
        true,
        previous?.data.companions?.map((a) => a.id),
      )
      p.tasks.unshift({
        id: 'B' + String(p.tasks.length + 1).padStart(3, '0'),
        title: text(action.title, 100),
        goal: text(action.goal),
        created: new Date().toISOString(),
        status: '草稿',
        data,
      })
      break
    }
    case 'status': {
      const task = p.tasks.find((t) => t.id === action.id)
      requireThat(task && ['草稿', '待评审', '已归档'].includes(action.status), '无效的任务或状态')
      if (action.status === '待评审')
        requireThat(
          !view(state).tasks.find((t) => t.id === task.id).stale,
          '任务已过期，请按最新规范新建任务',
        )
      task.status = action.status
      break
    }
    default:
      throw Error('未知操作')
  }
  save(root, p, state.revision)
  return view(load(root))
}
export function markdown(model, id) {
  const task = model.tasks.find((t) => t.id === id)
  requireThat(task, '找不到任务单')
  const { global: g, family: f, targets, checks } = task.data
  const version = (r) => 'v' + r.version + (r.approved ? ' · 已确认' : ' · 草案')
  const item = (a) => [
    '### ' + a.name + ' · ' + a.type,
    '',
    ...(a.scenes
      ? [
          '场景　' + (a.scenes.join('、') || '待核对'),
          '依据　' + a.source + ' ' + (a.evidence || ''),
          ...(a.references || []).map((r) => '- ' + r.note + '　`' + r.file + '#L' + r.line + '`'),
          ...(a.related?.length ? ['关联对照　' + a.related.map((x) => x.name).join('、')] : []),
          '',
        ]
      : []),
    ...(a.files.length
      ? a.files.map(
          (x) =>
            '- `' +
            x.path +
            '` ' +
            (x.size ? x.size.join(' × ') + ' ' : '') +
            (x.uuid ? 'UUID ' + x.uuid + ' ' : '') +
            'SHA-256 ' +
            x.hash +
            (x.metaHash ? ' · .meta SHA-256 ' + x.metaHash : ''),
        )
      : ['程序绘制条目　' + a.id + '，需复核绘制代码。']),
    '',
  ]
  return [
    '# ' + task.id + '　' + task.title,
    '',
    model.name + ' / ' + f.name + ' / ' + task.status + ' / ' + task.created,
    task.stale ? '**快照已过期，请重新核对后另建批次。**' : '',
    '仅作规划。此单不授权生成、覆盖、发布素材。',
    '',
    task.goal,
    '',
    '## 全局规范 ' + version(g),
    '',
    g.content,
    '',
    '## ' + f.name + ' ' + version(f),
    '',
    f.content,
    '',
    '## 同组参考',
    '',
    ...(f.refs.length ? f.refs.flatMap(item) : ['尚未指定图像参考。', '']),
    ...(f.held?.length
      ? ['以下旧参考已排除，待核对　' + f.held.map((r) => r.name).join('、'), '']
      : []),
    ...(task.data.companions
      ? ['## 前序对照（未确认）', '', ...task.data.companions.flatMap(item)]
      : []),
    ...(task.data.context
      ? [
          '## Web 同屏基线',
          '',
          '版本摘要　' + task.data.context.build,
          ...task.data.context.scenes.map((s) => '- ' + s.name + '　SHA-256 ' + s.hash),
          '同屏保留　' + task.data.context.peers.map((a) => a.name).join('、'),
          '',
        ]
      : []),
    '## 计划调整',
    '',
    ...targets.flatMap(item),
    '## 待验收场景',
    '',
    ...checks.map((c) => '- [ ] ' + c.name + '　' + c.note),
    '- [ ] 同版全局对照，记录小尺寸、同屏及跨页截图。',
    '- [ ] 复核动态引用、技术依赖及回退版本。',
    '',
  ].join('\n')
}
