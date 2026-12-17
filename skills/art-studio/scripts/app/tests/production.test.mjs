import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { createServer } from '../src/server.mjs'
import { promisify } from 'node:util'
import { execFile } from 'node:child_process'
import { PNG } from 'pngjs'
import { init, change, load, view } from '../src/project.mjs'
import { defaults } from '../src/briefs.mjs'
import { production, productionFolder } from '../src/production.mjs'
import { inspect, pixels } from '../src/quality.mjs'

// Tiny numeric fixtures exercise alpha and histogram boundaries, never product files.
function fixture({ w = 16, color = 124, shift = 0, solid = false, blank = false } = {}) {
  const png = new PNG({ width: w, height: 16 })
  for (let i = 0; i < w * 16; i++) {
    const x = i % w,
      y = Math.floor(i / w)
    if (!blank && (solid || (x >= 3 + shift && x < 13 + shift && y >= 3 && y < 13)))
      png.data.set([color, color, color, 255], i * 4)
  }
  return PNG.sync.write(png)
}
const source = fixture(),
  candidate = fixture({ color: 123 }),
  image = candidate.toString('base64')
function setup(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'production-')))
  fs.mkdirSync(path.join(root, 'assets'))
  for (const id of ['one', 'two', 'three']) {
    fs.writeFileSync(path.join(root, 'assets', id + '.png'), source)
    fs.writeFileSync(path.join(root, 'assets', id + '.png.meta'), JSON.stringify({ uuid: id }))
  }
  init(root)
  let m = view(load(root))
  const update = (a) => (m = change(root, m.token, a))
  update({ kind: 'rule', content: '全局测试', approved: true })
  update({ kind: 'rule', family: '待分类', content: '家族测试', refs: ['three'], approved: true })
  update({ kind: 'task', title: '测试', goal: '比对', ids: ['one', 'two'] })
  const open = () => production(root, { schedule: false })
  const p = open(),
    read = () => p.details(m, 'B001')
  const act = (a) => p.act(m, { token: m.token, revision: read().revision, ...a })
  const approve = () => act({ kind: 'style', family: '', fields: defaults, refs: [], approved: true })
  t.after(() => {
    p.close()
    for (const dir of [root, productionFolder(root)]) fs.rmSync(dir, { recursive: true, force: true })
  })
  return { root, p, read, act, approve, open, update, get: () => m }
}
const enqueue = { kind: 'enqueue', batch: 'B001', ids: ['one'], mode: 'baseline' }
const real = { ...enqueue, mode: 'session', count: 2 }
test('PNG 质检区分硬错误与风格警告，拒绝损坏或超大输入', () => {
  assert.equal(inspect(source, source).identical, true)
  assert.equal(inspect(source, candidate).verdict, '达标')
  for (const opt of [{ w: 24 }, { blank: true }, { solid: true }])
    assert.equal(inspect(source, fixture(opt)).verdict, '不合格')
  const drift = inspect(source, fixture({ color: 240, shift: 3 }))
  for (const warning of ['轮廓偏移', '主体触及边缘', '色彩分布变化', '明暗或对比度变化'])
    assert(drift.warnings.includes(warning))
  assert.throws(() => pixels(Buffer.from('x')))
  const large = Buffer.from(source)
  large.writeUInt32BE(65535, 16)
  assert.throws(() => pixels(large))
})
test('结构化继承、反例职责、版本历史、冻结失效与演练隔离', async (t) => {
  const { act, p, read, approve } = setup(t)
  await assert.rejects(act({ kind: 'master', target: 'one' }), /未确认/)
  await approve()
  await act({
    kind: 'style',
    family: '待分类',
    fields: { 光影: '固定侧光', 禁止项: '避免金属' },
    refs: [{ id: 'three', role: '反例', note: '高亮' }],
    approved: true,
  })
  const brief = read().briefs[0]
  assert.match(brief.prompt, /固定侧光/)
  assert.match(brief.prompt, /水印.*避免金属/)
  assert.match(brief.prompt, /反例.*避免模仿/)
  assert.equal(brief.refs.length, 1)
  await act({ kind: 'master', target: 'one' })
  assert.equal(read().baselines.length, 1)
  await act(enqueue)
  await act(enqueue)
  await p.drain()
  const [j] = read().queue
  assert.equal(read().queue.length, 1)
  assert.equal(j.status, 'done')
  await assert.rejects(act({ kind: 'review', id: j.id, decision: '通过' }))
  await approve()
  assert.equal(read().styles.length, 3)
  assert.equal(read().baselines.length, 0)
  assert(read().queue[0].stale)
})
test('暂停、取消、恢复、重复提交和过期页面保护', async (t) => {
  const { act, p, read, open, get } = setup(t)
  const initial = read()
  await act({ kind: 'pause', paused: true })
  await assert.rejects(p.act(get(), { ...enqueue, revision: initial.revision, token: initial.token }))
  await act({ ...enqueue, ids: ['one', 'two'] })
  await p.drain()
  const id = read().queue[0].id
  await act({ kind: 'cancel', id })
  await act({ kind: 'retry', id })
  p.close()
  const worker = open()
  const d = worker.details(get(), 'B001')
  assert.equal(d.queue.length, 2)
  await worker.act(get(), { kind: 'pause', paused: false, revision: d.revision, token: d.token })
  await worker.drain()
  assert(worker.details(get(), 'B001').queue.every((j) => j.status === 'done'))
  worker.close()
})
test('人工导入、硬错误拦截、评审保留、候选冻结及版本过期', async (t) => {
  const { act, p, read, approve } = setup(t)
  await approve()
  for (const bytes of [source, fixture({ w: 15 }), fixture({ color: 245 }), candidate]) {
    await act({ ...enqueue, mode: 'import', image: bytes.toString('base64') })
    await p.drain()
    const j = read().queue[0]
    const accept = { kind: 'review', id: j.id, decision: '通过' }
    if (bytes !== candidate) await assert.rejects(act(accept))
    if (bytes === candidate) {
      await act(accept)
      await act({ kind: 'master', target: 'one', id: j.id })
      assert.equal(read().baselines[0].hash, j.output)
      assert.equal(read().queue[0].decision, '通过')
    } else await act({ ...accept, decision: '退回', note: '边距有误' })
  }
  assert.equal(read().queue.length, 4)
  assert(read().queue.every((j) => j.stale))
})

test('会话只允许领取已确认任务，暂停、重复领取、释放和取消使旧凭据失效', async (t) => {
  const { p, read, get, act, approve } = setup(t)
  await assert.rejects(act(real), /未确认/)
  await approve()
  await assert.rejects(act({ ...real, mode: 'generate' }))
  await act(real)
  await act(real)
  await p.drain()
  assert.equal(read().queue.length, 2)
  assert(!('operations' in read()))
  const id = read().queue[0].id
  const send = (kind, claim) => p.session(get(), { kind, id, claim, image })
  await act({ kind: 'pause', paused: true })
  assert.throws(() => send('take'))
  await act({ kind: 'pause', paused: false })
  const first = send('take')
  assert.deepEqual(fs.readFileSync(first.source), source)
  assert.throws(() => send('take'))
  send('release', first.claim)
  const second = send('take')
  assert.throws(() => send('submit', first.claim))
  await act({ kind: 'cancel', id })
  await act({ kind: 'retry', id })
  assert.throws(() => send('submit', second.claim))
  assert.equal(send('list').length, 2)
  const third = send('take')
  await approve()
  assert.throws(() => send('submit', third.claim), /过期/)
})
test('会话回传质检，复核与人工决定独立，单项返工携带上一版', async (t) => {
  const { p, read, get, act, approve } = setup(t)
  await approve()
  await act(real)
  const id = read().queue[0].id
  const send = (kind, args = {}) => p.session(get(), { kind, id, ...args })
  const { claim } = send('take')
  assert.throws(() => send('submit', { claim, image: 'AAAA' }))
  assert.equal(send('submit', { claim, image }).qa.verdict, '达标')
  assert.throws(() => send('submit', { claim, image }))
  const { inputHash, candidate: file } = send('review')
  assert.throws(() => send('note', { inputHash: 'bad', note: '偏暗' }))
  send('note', { inputHash, note: '偏暗' })
  assert.equal(read().queue[0].decision, undefined)
  await act({ kind: 'review', id, decision: '退回', note: '偏暗' })
  await act({ kind: 'rework', id, note: '提亮' })
  const next = send('take', { id: read().queue[0].id })
  assert.equal(next.previous, file)
  assert.equal(next.params.instruction, '提亮')
  assert.equal(read().queue.length, 3)
})
test('CLI 在指定端口领取并交还 PNG，服务器不代替会话生图', async (t) => {
  const { p, root, read, act, approve } = setup(t)
  await approve()
  await act(real)
  p.close()
  const server = createServer(root)
  await new Promise((r) => server.listen(0, '127.0.0.1', r))
  try {
    const cli = async (...args) =>
      JSON.parse(
        (
          await promisify(execFile)(process.execPath, [
            read().agentPath,
            '--port',
            String(server.address().port),
            ...args,
          ])
        ).stdout,
      )
    const [{ id, status }] = await cli('list')
    assert.equal(status, 'waiting')
    const { claim } = await cli('take', id)
    const file = path.join(root, 'result.png')
    fs.writeFileSync(file, candidate)
    assert.equal((await cli('submit', id, claim, file)).qa.verdict, '达标')
    assert.equal((await cli('list')).length, 1)
  } finally {
    server.close()
  }
})
test('Spine 静态检查按旋转后的区域识别越界，并校验页名和尺寸', async () => {
  const { checkPage } = await import('../src/atlas-check.mjs')
  const page = 'a.png\nsize: 10, 16\nslot\nbounds: 0,0,16,10\nrotate:90'
  assert.deepEqual(checkPage(page, 10, 16, 'a.png'), { regions: 1, errors: [] })
  assert.match(checkPage(page.replace('90', '0'), 10, 16, 'a.png').errors.join(), /越界/)
  assert.match(checkPage(page, 22, 16, 'b.png').errors.join(), /贴图页.*尺寸/)
})
