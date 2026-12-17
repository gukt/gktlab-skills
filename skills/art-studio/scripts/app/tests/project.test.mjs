import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { createServer } from '../src/server.mjs'
import { init, load, view, change, markdown } from '../src/project.mjs'
import { jobs, jsonl } from '../src/jobs.mjs'
function sample(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio-')))
  t.after(() => fs.rmSync(root, { force: true, recursive: true }))
  fs.mkdirSync(root + '/assets')
  const write = (file, data) => fs.writeFileSync(root + '/assets/' + file, data)
  for (const k of ['a', 'b', 'c']) {
    write(k + '.png', k)
    write(k + '.png.meta', JSON.stringify({ uuid: k }))
  }
  init(root)
  const get = () => view(load(root))
  const set = (action) => change(root, get().token, action)
  const draft = (ids = ['a', 'b']) => set({ kind: 'task', title: '测试批次', goal: '一致性对照', ids })
  return { root, write, get, set, draft }
}
test('按共享贴图组织 Spine 套件，缺页可见', (t) => {
  const { write, get } = sample(t)
  for (const layer of ['up', 'down']) {
    write(layer + '.atlas', 'a.png\nsize:20,20\n')
    write(layer + '.skel', layer)
  }
  const { assets, audit } = get()
  assert.equal(audit.files, 7)
  assert.equal(assets.length, 3)
  assert.equal(assets.find((a) => a.id === 'a').files.length, 5)
  write('down.atlas', 'missing.png')
  assert.equal(get().audit.orphan.length, 1)
})
test('项目初始化不可覆盖，过期页面不可写，跨家族不可混批', (t) => {
  const { root, get, set, draft } = sample(t)
  const { token } = get()
  assert.throws(() => init(root), /变化/)
  set({ kind: 'family', name: '控件', content: '保留圆角' })
  assert.throws(() => change(root, token, { kind: 'rule', content: '覆盖' }), /变化/)
  set({ kind: 'describe', id: 'a', family: '控件', name: '测试', scenes: ['首页'] })
  assert.throws(() => draft(), /家族/)
  assert.equal(get().tasks.length, 0)
})
test('任务持久化，元数据变化触发复核，保留旧单和输入摘要', (t) => {
  const { draft, get, write, set } = sample(t)
  const a = draft()
  assert.equal(a.tasks[0].stale, false)
  assert.deepEqual(get().tasks, a.tasks)
  write('a.png.meta', JSON.stringify({ uuid: 'a', filter: 'linear' }))
  const b = get()
  assert.equal(b.tasks[0].stale, true)
  assert.match(markdown(b, 'B001'), /快照已过期/)
  assert.equal(jobs(b, 'B001')[0].inputHash, jobs(a, 'B001')[0].inputHash)
  assert.throws(() => set({ kind: 'status', id: 'B001', status: '待评审' }), /过期/)
})
test('重复任务输入可识别，单件变化仅影响该件，共用参考变化整批复核', (t) => {
  const { draft, get, write, set } = sample(t)
  const rule = { kind: 'rule', family: '待分类', refs: ['c'], content: '统一参考' }
  set(rule)
  const one = jobs(draft(), 'B001')
  const two = jobs(draft(), 'B002')
  assert.deepEqual(
    one.map((j) => j.inputHash),
    two.map((j) => j.inputHash),
  )
  assert.notEqual(one[0].jobId, two[0].jobId)
  write('a.png', 'new')
  const three = jobs(draft(), 'B003')
  assert.notEqual(one[0].inputHash, three[0].inputHash)
  assert.equal(one[1].inputHash, three[1].inputHash)
  write('c.png', 'new reference')
  assert(get().families[0].stale)
  assert.throws(() => draft(), /参考/)
  set(rule)
  const four = jobs(draft(), 'B004')
  assert(four.every((j, i) => j.inputHash !== three[i].inputHash))
  assert.equal(jsonl(get(), 'B004').trim().split('\n').length, 2)
})
test('变动规范后旧单仍保留原文', (t) => {
  const { set, draft } = sample(t)
  const a = draft()
  const b = set({ kind: 'rule', content: '保留布局' })
  assert.equal(b.tasks[0].stale, true)
  assert.equal(b.tasks[0].data.global.content, a.global.content)
})
test('只能通过目录内的资源 ID 读媒体，写入校验本机来源', async (t) => {
  const { root } = sample(t)
  const server = createServer(root)
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  t.after(() => server.close())
  const url = 'http://127.0.0.1:' + server.address().port
  assert.equal((await fetch(url + '/media?id=../.studio/project.json')).status, 404)
  assert.equal((await fetch(url + '/api/change', { method: 'POST', body: '{}' })).status, 403)
  assert.equal(
    (await fetch(url + '/api/project', { headers: { origin: 'https://example.com' } })).status,
    403,
  )
})

test('同名工程副本的浏览器存储与写入令牌互相隔离', (t) => {
  const { root, get } = sample(t)
  const copy = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio-copy-')))
  t.after(() => fs.rmSync(copy, { recursive: true, force: true }))
  fs.cpSync(root, copy, { recursive: true })
  const a = get()
  const b = view(load(copy))
  assert.equal(a.name, b.name)
  assert.notEqual(a.storageKey, b.storageKey)
  assert.notEqual(a.token, b.token)
  assert.throws(() => change(copy, a.token, { kind: 'family', name: '新组', content: '示例' }), /刷新/)
  assert.equal(view(load(copy)).token, b.token)
})

test('基础 Cocos 项目只使用通用功能，未知适配器拒绝加载', (t) => {
  const { root, get } = sample(t)
  const model = get()
  assert.equal(model.canCapture, false)
  assert.equal(model.hasLegacyGallery, false)
  assert.deepEqual(model.assets.map((a) => a.name), ['a', 'b', 'c'])
  assert.ok(model.assets.every((a) => a.family === '待分类' && !a.unlisted))
  const file = path.join(root, '.studio/project.json')
  const project = JSON.parse(fs.readFileSync(file))
  fs.writeFileSync(file, JSON.stringify({ ...project, adapter: '../unregistered' }))
  assert.throws(get, /未知适配器/)
})

test('Unity 工作台读取 game/Assets 的 GUID，移动文件后仍能定位同一素材', (t) => {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio-unity-')))
  t.after(() => fs.rmSync(root, { recursive: true, force: true }))
  const assets = path.join(root, 'game/Assets')
  fs.mkdirSync(assets, { recursive: true })
  const id = 'abc12345678901234567890123456789'
  fs.writeFileSync(path.join(assets, 'icon.png'), 'test')
  fs.writeFileSync(path.join(assets, 'icon.png.meta'), 'fileFormatVersion: 2\nguid: ' + id + '\n')
  init(root, 'unity')
  assert.equal(view(load(root)).assets[0].id, id)
  for (const ext of ['.png', '.png.meta'])
    fs.renameSync(path.join(assets, 'icon' + ext), path.join(assets, 'new' + ext))
  const model = view(load(root))
  assert.equal(model.assets[0].id, id)
  assert.equal(model.assets[0].path, 'game/Assets/new.png')
  assert.equal(model.canCapture, false)
})

test('Cocos 工程迁入 game 后保留素材路径、指纹和批次', (t) => {
  const { root, get, draft } = sample(t)
  draft()
  const before = get()
  fs.mkdirSync(path.join(root, 'game'))
  fs.renameSync(path.join(root, 'assets'), path.join(root, 'game/assets'))
  const after = get()
  assert.deepEqual(after.assets, before.assets)
  assert.deepEqual(after.tasks, before.tasks)
})
