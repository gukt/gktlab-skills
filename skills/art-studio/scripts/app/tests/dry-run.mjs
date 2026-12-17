// Run both waves on a disposable copy. Never write tasks to the source.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { folder } from '../src/evidence.mjs'
import { view, load, change, markdown } from '../src/project.mjs'
import { production, productionFolder } from '../src/production.mjs'
import { jobs } from '../src/jobs.mjs'
import { exportPlan } from '../src/planning.mjs'
const root = fs.realpathSync(process.argv[2] || '../../../../../108-meowdoku')
const original = view(load(root))
assert.equal(original.proof.status, 'current', '先运行 pnpm run capture 采集实景')
const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio-dry-run-')))
try {
  for (const dir of [
    'game/assets/content',
    'game/assets/scripts',
    'game/native/engine',
    '.studio/project.json',
    'tools/art/gallery-data.js',
    'game/build/web-mobile',
  ])
    fs.cpSync(path.join(root, dir), path.join(tmp, dir), { recursive: true })
  fs.cpSync(folder(root), folder(tmp), { recursive: true })
  let m = view(load(tmp))
  assert.notEqual(m.token, original.token)
  assert.deepEqual(m.assets, original.assets)
  const available = original.groups.flatMap((g) => g.ids)
  const hold = original.groups.flatMap((g) => g.hold)
  const known = original.groups.flatMap((g) => g.known)
  assert.deepEqual([...available, ...hold, ...known].sort(), original.assets.map((a) => a.id).sort())
  assert.ok(original.assets.filter((a) => a.pending).every((a) => hold.includes(a.id)))
  const index = new Map(original.assets.map((a) => [a.id, a]))
  for (const s of original.proof.scenes) {
    assert.equal(s.unknown.length, 0, s.key)
    assert(s.ids.every((id) => index.has(id)))
  }
  const summary = {
    scenes: m.proof.scenes.length,
    observed: new Set(m.proof.scenes.flatMap((s) => s.ids)).size,
    prior: known.length,
    hold: hold.length,
    available: available.length,
  }
  const records = []
  for (const phase of ['sample', 'rest']) {
    const keys = m.groups
      .filter((g) => g.ids.length && (phase === 'sample' ? !g.known.length : g.known.length))
      .map((g) => g.key)
    const before = m.tasks.length
    if (keys.length) m = change(tmp, m.token, { kind: 'wave', phase, keys })
    assert.equal(m.tasks.length, before + keys.length)
    const drafts = m.tasks.slice(0, keys.length)
    for (const t of drafts) {
      assert(!t.stale)
      assert.equal(t.status, '草稿')
      assert.equal(new Set(t.data.targets.map((a) => a.type)).size, 1)
      assert(t.data.targets.every((a) => a.family === t.data.family.name))
      assert(t.data.family.refs.every((r) => !index.get(r.id).pending))
      if (phase === 'sample') assert.equal(t.data.targets.length, 1)
      else assert(t.data.companions.length)
      assert.match(markdown(m, t.id), /仅作规划/)
      for (const job of jobs(m, t.id)) {
        assert(job.mode === 'plan-only' && !job.stale)
        assert(job.context?.scenes.every((s) => s.ids.includes(job.target.id)) ?? true)
        records.push({ phase, simulation: true, ...job, jobId: 'simulation-' + job.jobId })
      }
    }
    summary[phase] = { drafts: drafts.length, items: records.filter((r) => r.phase === phase).length }
  }
  assert.deepEqual(records.map((r) => r.target.id).sort(), available.sort())
  assert.equal(new Set(records.map((r) => r.jobId)).size, records.length)
  assert.equal(view(load(root)).token, original.token)
  fs.mkdirSync('.local', { recursive: true })
  fs.writeFileSync('.local/visual-plan.json', JSON.stringify(exportPlan(original), null, 2) + '\n')
  fs.writeFileSync('.local/simulation.jsonl', records.map((r) => JSON.stringify(r)).join('\n') + '\n')
  if (process.argv.includes('--qa')) {
    const runner = production(tmp, { schedule: false })
    const skipped = []
    for (const t of m.tasks) {
      if (original.tasks.some((o) => o.id === t.id)) continue
      const record = runner.details(m, t.id)
      const ids = record.briefs.filter((b) => b.canTest).map((b) => b.target.id)
      skipped.push(
        ...record.briefs
          .filter((b) => !b.canTest)
          .map((b) => ({ name: b.target.name, reason: b.blockers })),
      )
      if (ids.length)
        await runner.act(m, {
          kind: 'enqueue',
          mode: 'baseline',
          ids,
          batch: t.id,
          token: m.token,
          revision: record.revision,
        })
    }
    await runner.drain()
    const { queue, atlases } = runner.details(m, '')
    runner.close()
    const report = queue.map((j) => ({
      name: j.brief.target.name,
      family: j.brief.family,
      id: j.brief.target.id,
      status: j.status,
      qa: j.qa,
      note: j.events.at(-1).note,
    }))
    fs.writeFileSync(
      '.local/quality.json',
      JSON.stringify({ mode: 'baseline', skipped, atlases, report }, null, 2) + '\n',
    )
    summary.qa = {
      checked: queue.length,
      atlasChecks: atlases.length,
      atlasErrors: atlases.filter((a) => a.errors.length),
      skipped: skipped.length,
      failed: queue
        .filter((j) => j.status !== 'done' || j.qa.verdict !== '达标' || !j.qa.identical)
        .map((j) => j.brief.target.name),
    }
    assert.equal(queue.length + skipped.length, available.length)
    assert.equal(view(load(root)).token, original.token)
  }
  console.log(summary)
} finally {
  fs.rmSync(productionFolder(tmp), { recursive: true, force: true })
  fs.rmSync(folder(tmp), { recursive: true, force: true })
  fs.rmSync(tmp, { recursive: true, force: true })
}
