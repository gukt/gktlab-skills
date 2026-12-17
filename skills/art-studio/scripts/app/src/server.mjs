import { gallery } from './gallery/server.mjs'
import http from 'node:http'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { load, view, change, markdown } from './project.mjs'
import { readPicture } from './evidence.mjs'
import { exportPlan } from './planning.mjs'
import { production } from './production.mjs'
import { jsonl } from './jobs.mjs'
import { inside, hash, engineRoot } from './scan.mjs'
const web = fileURLToPath(new URL('../dist/', import.meta.url))
const types = {
  '.png': 'image/png',
  '.jpeg': 'image/jpeg',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.ogg': 'audio/ogg',
  '.mp3': 'audio/mpeg',
  '.wav': 'audio/wav',
  '.ttf': 'font/ttf',
  '.otf': 'font/otf',
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css',
  '.js': 'text/javascript',
}
export function createServer(root, dev = null) {
  const configured = fs.existsSync(path.join(root, '.studio/project.json'))
  let model = configured ? view(load(root)) : null
  const worker = configured ? production(root) : null
  const server = http.createServer(async (req, res) => {
    res.setHeader('X-Content-Type-Options', 'nosniff')
    res.setHeader('Cross-Origin-Resource-Policy', 'same-origin')
    res.setHeader(
      'Content-Security-Policy',
      "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'" +
        (dev
          ? `; script-src 'self' 'nonce-${dev.nonce}'; connect-src 'self' ws://127.0.0.1:${req.socket.localPort}`
          : ''),
    )
    res.setHeader('Cache-Control', 'no-store')
    function send(status, body, type = 'application/json; charset=utf-8') {
      res.writeHead(status, { 'Content-Type': type })
      res.end(typeof body === 'string' || Buffer.isBuffer(body) ? body : JSON.stringify(body))
    }
    try {
      const host = '127.0.0.1:' + req.socket.localPort
      if (
        req.headers.host !== host ||
        (req.headers.origin && req.headers.origin !== 'http://' + host)
      )
        return send(403, { error: '仅支持本机访问' })
      const url = new URL(req.url, 'http://' + host),
        route = url.pathname
      if (route.startsWith('/api/gallery/')) return await handleGallery(req, res, url, send)
      if (!configured && req.method === 'GET' && route === '/api/project') return send(200, null)
      if (!configured && (route.startsWith('/api/') || ['/screen', '/media'].includes(route)))
        return send(404, { error: '尚未初始化制作配置' })
      if (
        req.method === 'POST' &&
        ['/api/change', '/api/production', '/api/session'].includes(route)
      ) {
        if (
          req.headers.origin !== 'http://' + host ||
          req.headers['content-type'] !== 'application/json'
        )
          return send(403, { error: '请求来源无效' })
        let data = ''
        req.setEncoding('utf8')
        for await (const chunk of req) {
          data += chunk
          if (data.length > (route !== '/api/change' ? 12000000 : 256000))
            return send(413, { error: '请求过大' })
        }
        const { token, action } = JSON.parse(data)
        if (route === '/api/session') {
          model = view(load(root))
          return send(200, worker.session(model, action))
        }
        if (route === '/api/production') {
          model = view(load(root))
          await worker.act(model, action)
          return send(200, worker.details(model, url.searchParams.get('batch')))
        }
        model = change(root, token, action)
        return send(200, model)
      }
      if (req.method !== 'GET') return send(405, { error: '不支持的请求' })
      if (route === '/api/production') {
        if (url.searchParams.get('batch') !== '@canvas') model = view(load(root))
        const result = worker.details(model, url.searchParams.get('batch'))
        if (url.searchParams.has('report')) {
          res.setHeader('Content-Disposition', 'attachment; filename="reviews.json"')
          return send(200, {
            project: model.name,
            exported: new Date().toISOString(),
            queue: result.queue,
            atlases: result.atlases,
            masters: result.masters,
            styles: result.styles,
          })
        }
        if (url.searchParams.has('download')) {
          res.setHeader('Content-Disposition', 'attachment; filename="briefs.jsonl"')
          return send(
            200,
            result.briefs.map((b) => JSON.stringify({ ...b, mode: 'preview' })).join('\n') + '\n',
            'application/x-ndjson',
          )
        }
        return send(200, result)
      }
      if (route === '/api/overview') return send(200, worker.overview(model))
      if (route === '/candidate') {
        const id = url.searchParams.get('id')
        if (!/^[0-9a-f]{64}$/.test(id)) return send(404, { error: '无效编号' })
        return send(200, worker.blob(id), 'image/png')
      }
      if (route === '/api/project') {
        model = view(load(root))
        return send(200, model)
      }
      if (route === '/api/export') {
        model = view(load(root))
        const id = url.searchParams.get('id')
        const machine = url.searchParams.get('format') === 'jsonl'
        const body = machine ? jsonl(model, id) : markdown(model, id)
        res.setHeader(
          'Content-Disposition',
          'attachment; filename="' + id + (machine ? '.jsonl' : '.md') + '"',
        )
        return send(200, body, machine ? 'application/x-ndjson' : 'text/markdown; charset=utf-8')
      }
      if (route === '/api/plan') {
        model = view(load(root))
        res.setHeader('Content-Disposition', 'attachment; filename="visual-plan.json"')
        return send(200, exportPlan(model))
      }
      if (route === '/screen') {
        const id = url.searchParams.get('id')
        if (!model.proof.scenes.some((s) => s.hash === id))
          return send(404, { error: '未找到实景' })
        return send(200, readPicture(root, id), 'image/png')
      }
      if (route === '/media') {
        const a = model.assets.find((x) => x.id === url.searchParams.get('id'))
        const type = a && types[path.extname(a.path).toLowerCase()]
        if (!type || !['图片', '声音', '动画套件', '字体'].includes(a.type))
          return send(404, { error: '无可用预览' })
        const data = fs.readFileSync(inside(engineRoot(root, model.adapter), a.path))
        if (hash(data) !== url.searchParams.get('v')) return send(409, { error: '预览已变化' })
        res.setHeader('Cache-Control', 'private, max-age=3600, immutable')
        return send(200, data, type)
      }
      if (route === '/favicon.ico') return send(204, '')
      if (dev && !route.startsWith('/api/'))
        return dev.vite.middlewares(req, res, () => send(404, { error: '未找到' }))
      if (route !== '/' && route !== '/gallery' && !/^\/assets\/[\w.-]+\.(js|css)$/.test(route))
        return send(404, { error: '未找到' })
      const page = route === '/' || route === '/gallery' ? 'index.html' : route.slice(1)
      return send(200, fs.readFileSync(path.join(web, page)), types[path.extname(page)])
    } catch (e) {
      send(400, { error: e.message })
    }
  })
  const handleGallery = gallery(root, server, 'studio')
  if (worker) server.on('close', worker.close)
  return server
}
