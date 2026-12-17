import fs from 'node:fs'
import path from 'node:path'
import { defaultRoot } from './src/default-project.mjs'
import { parseArgs } from 'node:util'
import { readBriefs } from './src/production.mjs'
import { exportPlan } from './src/planning.mjs'
import { jsonl } from './src/jobs.mjs'
import { createServer } from './src/server.mjs'
import { init, load, view, change, markdown } from './src/project.mjs'
const {
  values,
  positionals: [command = 'serve', id],
} = parseArgs({
  allowPositionals: true,
  options: {
    project: { type: 'string' },
    adapter: { type: 'string' },
    port: { type: 'string' },
    json: { type: 'boolean' },
    family: { type: 'string' },
    ids: { type: 'string' },
    title: { type: 'string' },
    goal: { type: 'string' },
  },
})
try {
  const root = fs.realpathSync(path.resolve(values.project || defaultRoot))
  if (command === 'init') {
    init(root, values.adapter)
    console.log('已初始化 ' + root + '/.studio')
  } else if (command === 'serve' || command === 'dev') {
    const port = Number(values.port || 4188)
    const dev = command === 'dev' ? { nonce: crypto.randomUUID() } : null
    const server = createServer(root, dev)
    if (dev) {
      const vite = await import('vite')
      dev.vite = await vite.createServer({
        configFile: path.join(import.meta.dirname, 'vite.config.ts'),
        html: { cspNonce: dev.nonce },
        server: {
          middlewareMode: true,
          hmr: { server },
          fs: {
            allow: ['web', 'src', 'node_modules'].map((dir) =>
              path.resolve(import.meta.dirname, dir),
            ),
          },
        },
      })
      server.on('close', () => dev.vite.close())
    }
    server.listen(port, '127.0.0.1', () =>
      console.log('GKT Lab Art Studio · http://127.0.0.1:' + port + ' · ' + root),
    )
  } else {
    const model = view(load(root))
    if (command === 'brief')
      console.log(
        readBriefs(root, model, id)
          .map((b) => JSON.stringify(b))
          .join('\n'),
      )
    else if (command === 'plan') console.log(JSON.stringify(exportPlan(model), null, 2))
    else if (command === 'scan') {
      const { assets, audit, tasks, families } = model
      console.log(
        values.json
          ? JSON.stringify(model, null, 2)
          : [
              model.name +
                ' · ' +
                audit.files +
                ' 个文件 · ' +
                assets.length +
                ' 张卡片 · ' +
                families.length +
                ' 个家族',
              '旧图鉴未登记 ' +
                audit.unlisted.length +
                ' · 失效路径 ' +
                audit.missing.length +
                ' · 缺失依赖 ' +
                audit.orphan.length,
              '旧路径对应 ' +
                audit.moves.length +
                ' · 未对应 ' +
                audit.unresolved.length +
                ' · 未登记中待核对 ' +
                assets.filter((a) => a.pending).length +
                ' 张卡片 · 引用异常 ' +
                audit.warnings.length,
              ...families.map(
                (f) =>
                  f.name +
                  '  ' +
                  assets.filter((a) => a.family === f.name).length +
                  (f.stale ? '  参考已变化' : ''),
              ),
              ...tasks.map((t) => [t.id, t.title, t.status, t.stale ? '已过期' : ''].join(' ')),
            ].join('\n'),
      )
    } else if (command === 'task') {
      if (!values.ids && !values.family) throw Error('请指定 --family 或 --ids')
      const ids =
        values.ids?.split(',') ||
        model.assets
          .filter(
            (a) =>
              a.family === values.family && !['void', 'superseded', 'deleted'].includes(a.status),
          )
          .map((a) => a.id)
      const next = change(root, model.token, {
        kind: 'task',
        title: values.title,
        goal: values.goal,
        ids,
      })
      console.log(next.tasks[0].id)
    } else if (command === 'export')
      process.stdout.write(values.json ? jsonl(model, id) : markdown(model, id))
    else throw Error('命令可用 init / dev / serve / scan / plan / task / brief / export')
  }
} catch (e) {
  console.error(e.message)
  process.exitCode = 1
}
