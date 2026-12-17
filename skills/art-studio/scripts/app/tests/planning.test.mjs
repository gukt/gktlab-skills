import { test } from 'node:test'
import assert from 'node:assert/strict'
import os from 'node:os'
import fs from 'node:fs'
import path from 'node:path'
import { folder, fingerprint, readPicture } from '../src/evidence.mjs'
import { hash } from '../src/scan.mjs'
import { change, load, view, init, markdown } from '../src/project.mjs'
import { jobs } from '../src/jobs.mjs'
import { exportPlan, plan } from '../src/planning.mjs'

function sample(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'visual-plan-')))
  const dir = folder(root)
  t.after(() => {
    for (const p of [dir, root]) fs.rmSync(p, { recursive: true, force: true })
  })
  for (const relative of ['assets/content', 'assets/scripts', 'build/web-mobile'])
    fs.mkdirSync(path.join(root, relative), { recursive: true })
  for (const name of ['a', 'b', 'c', 'd', 'e']) {
    fs.writeFileSync(path.join(root, 'assets/content/' + name + '.png'), name)
    fs.writeFileSync(
      path.join(root, 'assets/content/' + name + '.png.meta'),
      JSON.stringify({ uuid: name }),
    )
  }
  fs.writeFileSync(path.join(root, 'build/web-mobile/index.html'), 'web')
  init(root)
  const get = () => view(load(root)),
    set = (action) => change(root, get().token, action)
  set({ kind: 'family', name: '第二组', content: '确认对照' })
  for (const id of ['d', 'e'])
    set({ kind: 'describe', id, name: id, family: '第二组', scenes: ['主界面'], evidence: '现行' })
  const build = fingerprint(root, get().assets)
  fs.mkdirSync(dir, { recursive: true })
  const scenes = [
    ['a', 'b', 'd'],
    ['a', 'c', 'e'],
  ].map((ids, i) => {
    const key = 's' + i,
      digest = hash(key)
    fs.writeFileSync(path.join(dir, digest + '.png'), key)
    return { key, name: key, hash: digest, ids }
  })
  fs.writeFileSync(
    path.join(dir, 'index.json'),
    JSON.stringify({ version: 1, build, scenes, viewport: { width: 432, height: 960 } }),
  )
  return { root, get, set, scenes, keys: get().groups.map((g) => g.key) }
}
test('各家族独立建单，指定代表件，整批校验，重复请求不产生重单', (t) => {
  const { get, set, keys } = sample(t)
  assert.equal(get().groups[0].ids[0], 'a')
  const wave = { kind: 'wave', keys, phase: 'sample', leads: { [keys[0]]: 'b' } }
  assert.throws(() => set({ ...wave, phase: 'rest' }), /代表件/)
  assert.throws(() => set({ ...wave, leads: { [keys[1]]: 'a' } }), /不在本组/)
  assert.equal(get().tasks.length, 0)
  const next = set({ ...wave, keys: [...keys, keys[0]] })
  assert.equal(next.tasks.length, 2)
  assert.equal(next.tasks[1].data.targets[0].id, 'b')
  assert.throws(() => set(wave), /已有任务单/)
  const end = set({ ...wave, phase: 'rest' })
  assert.equal(end.tasks.length, 4)
  assert.deepEqual(
    jobs(end, 'B003')[0].priorForComparison.map((a) => a.id),
    ['b'],
  )
  const ids = end.tasks.flatMap((t) => t.data.targets.map((a) => a.id))
  assert.deepEqual(ids.sort(), ['a', 'b', 'c', 'd', 'e'])
  assert(
    end.tasks.every(
      (t) =>
        !t.stale && t.status === '草稿' && t.data.targets.every((a) => a.family === t.data.family.name),
    ),
  )
  assert.equal(exportPlan(end).mode, 'plan-only')
})
test('续建同组扩展单保留代表件与原单，拒绝悄悄变更范围', (t) => {
  const { set, keys } = sample(t)
  set({ kind: 'wave', keys: [keys[0]], phase: 'sample' })
  const previous = set({ kind: 'wave', keys: [keys[0]], phase: 'rest' }).tasks[0]
  const action = {
    kind: 'task',
    title: previous.title,
    goal: previous.goal,
    previous: previous.id,
    ids: previous.data.targets.map((a) => a.id),
  }
  assert.throws(() => set({ ...action, ids: ['a'] }), /原单/)
  const result = set(action)
  assert.deepEqual(result.tasks[1], previous)
  assert.deepEqual(result.tasks[0].data.companions, previous.data.companions)
})
test('任务单冻结同屏关系，单项只带关联场景，版本变化不再沿用旧实景', (t) => {
  const { root, get, set } = sample(t)
  const m = set({ kind: 'task', ids: ['b', 'c'], title: '场景', goal: '核对' })
  assert.equal(m.tasks[0].data.context.scenes.length, 2)
  assert.match(markdown(m, 'B001'), /Web 同屏基线/)
  const [b, c] = jobs(m, 'B001')
  assert.deepEqual(
    b.context.peers.map((p) => p.id),
    ['a', 'd'],
  )
  assert.deepEqual(
    c.context.peers.map((p) => p.id),
    ['a', 'e'],
  )
  fs.writeFileSync(path.join(root, 'assets/scripts/current.ts'), 'new version')
  const current = get()
  assert.equal(current.proof.status, 'stale')
  assert.equal(current.proof.scenes.length, 0)
  assert(current.tasks[0].stale)
  assert.equal(jobs(current, 'B001')[0].inputHash, b.inputHash)
})
test('截图缺损或路径越界时拒绝提供实景', (t) => {
  const { root, get, scenes } = sample(t)
  assert.throws(() => readPicture(root, '../index.json'))
  fs.writeFileSync(path.join(folder(root), scenes[0].hash + '.png'), 'changed')
  assert.equal(get().proof.status, 'invalid')
  assert.throws(() => readPicture(root, scenes[0].hash))
})
test('推荐计划不包含留存文件、用途待查或非视觉项，所有卡片归属唯一', (t) => {
  const m = sample(t).get()
  m.assets[0].pending = true
  m.assets[1].status = 'superseded'
  m.assets[2].type = '声音'
  m.families[0].refs = [m.assets[0], m.assets[1]]
  const safe = exportPlan(m).families[0]
  assert.equal(safe.refs.length, 0)
  assert.deepEqual(
    safe.held.map((a) => a.id),
    ['a', 'b'],
  )
  const groups = plan(m)
  assert.deepEqual(groups.flatMap((g) => g.hold).sort(), ['a', 'b', 'c'])
  assert.deepEqual(groups.flatMap((g) => g.ids).sort(), ['d', 'e'])
})
