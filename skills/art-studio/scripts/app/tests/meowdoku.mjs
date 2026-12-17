import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import { load, view } from '../src/project.mjs'
import { jobs } from '../src/jobs.mjs'
const root = fs.realpathSync(process.argv[2] || '../../../../../108-meowdoku')
const times = []
let m
for (let run = 0; run < 6; run++) {
  const start = performance.now()
  m = view(load(root))
  times.push(Math.round(performance.now() - start))
}
const files = m.assets.flatMap((a) => a.files.map((f) => f.path))
assert.equal(files.length, new Set(files).size)
assert.equal(files.length, m.audit.files)
const packages = m.assets.filter((a) => a.type === '动画套件')
const shared = packages.find((a) => a.path.endsWith('/RankBoxes.png'))
assert.equal(shared.files.length, 5)
assert.deepEqual(m.audit.orphan, [])
assert.deepEqual(m.audit.warnings, [])
assert.equal(m.audit.moves.length, 10)
assert.equal(m.audit.unresolved.length, 0)
const all = new Map(m.assets.map((a) => [a.id, a]))
for (const a of m.assets) {
  for (const id of a.links) assert(all.get(id)?.links.includes(a.id), a.path)
  for (const ref of a.references)
    assert(
      fs.readFileSync(path.join(root, 'game', ref.file), 'utf8').split('\n')[ref.line - 1]?.trim(),
      ref.file,
    )
  if (a.grade === 'code-verified' || a.grade === 'derived-from-code') assert(a.references.length > 0)
}
const lookup = (name) => m.assets.find((a) => a.path.endsWith('/' + name))
assert.deepEqual(lookup('icon_auto_mark.png').scenes, ['首页设置', '暂停面板', '自动标注说明'])
assert.deepEqual(lookup('icon_pattern.png').scenes, ['暂停面板'])
assert.equal(lookup('icon_pattern.png').links.length, 12)
assert.equal(lookup('RankBoxGold.png').status, 'superseded')
assert.equal(shared.links.length, 3)
assert.equal(lookup('frame_0100.png').status, 'unverified')
assert.equal(lookup('frame_0008.png').status, 'active')
const tasks = jobs(m, 'B001')
assert.equal(tasks.length, 3)
const key = (m) => m.target.id
const reversed = new Map([...tasks].reverse().map((t) => [t.jobId, key(t)]))
assert(tasks.every((t) => reversed.get(t.jobId) === key(t)))
assert.equal(new Set(tasks.map((t) => t.jobId)).size, 3)
assert(tasks.every((t) => t.mode === 'plan-only'))
const scenes = new Set(tasks.flatMap((j) => j.checks.map((c) => c.name)))
assert.equal(scenes.size, 9)
assert.equal(tasks.filter((t) => t.checks.find((c) => c.name === '棋盘落印')).length, 1)
const old = new Map(
  JSON.parse(
    fs
      .readFileSync(root + '/tools/art/gallery-data.js', 'utf8')
      .split(' = ')[1]
      .trim()
      .slice(0, -1),
  ).assets.map((a) => [a.path, a]),
)
console.log(
  JSON.stringify(
    {
      files: files.length,
      cards: m.assets.length,
      families: m.families.filter((f) => m.assets.some((a) => a.family === f.name)).length,
      packages: packages.length,
      code: m.assets.filter((a) => !a.files.length).length,
      unlisted: m.audit.unlisted.length,
      missing: m.audit.missing.length,
      bySource: Object.fromEntries(
        Object.entries(Object.groupBy(m.assets, (a) => a.source)).map(([k, a]) => [k, a.length]),
      ),
      byGrade: Object.fromEntries(
        Object.entries(Object.groupBy(m.assets, (a) => a.grade)).map(([k, a]) => [k, a.length]),
      ),
      mapped: m.audit.moves.length,
      pending: m.assets.filter((a) => a.pending).length,
      evidenceLinks: m.assets.reduce((n, a) => n + a.references.length, 0),
      scansMs: times,
      scenes: [...scenes],
      checksBeforeDedup: tasks.reduce((s, a) => s + a.checks.length, 0),
      pilot: tasks.map((t) => ({
        name: t.target.name,
        legacy: old.get(t.target.path).pages,
        current: t.target.scenes,
      })),
    },
    null,
    2,
  ),
)
