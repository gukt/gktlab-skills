import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createGunzip } from 'node:zlib'
import { pipeline } from 'node:stream'

const mime = {
  png: 'image/png',
  jpg: 'image/jpeg',
  jpeg: 'image/jpeg',
  webp: 'image/webp',
  gif: 'image/gif',
  mp3: 'audio/mpeg',
  ogg: 'audio/ogg',
  wav: 'audio/wav',
  mp4: 'video/mp4',
  webm: 'video/webm',
  json: 'application/json',
  txt: 'text/plain',
  tsv: 'text/plain',
  shader: 'text/plain',
  jsonl: 'text/plain',
}
const parse = (s) => JSON.parse(s)
const scopes = {
  media: "kind!='capture' and preview=1",
  all: "kind!='capture'",
  play: "kind='capture'",
  gaps: 'gap=1',
  saved: 'id in (select id from notes where star=1)',
}
export function gallery(root, server, app) {
  const index = path.join(root, '.studio/cache/index.db')
  let db, ino, notes
  server.on('close', () => {
    db?.close()
    notes?.close()
  })
  function connect() {
    if (!fs.existsSync(index))
      execFileSync('python3', ['-B', path.join(import.meta.dirname, 'index.py'), root])
    const next = fs.statSync(index).ino
    if (db && next === ino) return
    db?.close()
    const { DatabaseSync } = createRequire(import.meta.url)('node:sqlite')
    db = new DatabaseSync(index, { readOnly: true })
    const dir = path.join(root, '.studio/annotations')
    fs.mkdirSync(dir, { recursive: true })
    const save = path.join(dir, 'annotations.db')
    notes ??= new DatabaseSync(save)
    notes.exec(
      'pragma busy_timeout=5000;create table if not exists notes(id text primary key,star integer,tags text,note text)',
    )
    db.prepare('attach database ? as local').run(save)
    ino = next
  }
  function annotate(data, legacy) {
    const insert = notes.prepare(
      'insert ' + (legacy ? 'or ignore' : 'or replace') + ' into notes values(?,?,?,?)',
    )
    let added = 0
    notes.exec('begin immediate')
    try {
      for (const [id, v] of Object.entries(data)) {
        if (!db.prepare('select 1 from assets where id=?').get(id)) continue
        if (
          !v ||
          typeof v !== 'object' ||
          typeof (v.note ?? '') !== 'string' ||
          typeof (v.tags ?? '') !== 'string'
        )
          throw Error('标注格式错误')
        added += Number(insert.run(id, v.star ? 1 : 0, v.tags ?? '', v.note ?? '').changes)
      }
      notes.exec('commit')
      return { added, skipped: Object.keys(data).length - added }
    } catch (e) {
      notes.exec('rollback')
      throw e
    }
  }
  function list(p) {
    const where = [Object.hasOwn(scopes, p.tab) ? scopes[p.tab] : scopes.media],
      args = []
    for (const k of ['type', 'origin'])
      if (p[k]) {
        where.push(k + '=?')
        args.push(p[k])
      }
    if (p.q) {
      where.push(
        '(instr(search,?) or id in (select id from notes where instr(lower(tags||char(32)||note),?)))',
      )
      args.push(p.q.toLowerCase(), p.q.toLowerCase())
    }
    const sql = ' from assets where ' + where.join(' and ')
    const total = db.prepare('select count(*) n' + sql).get(...args).n
    const page = Math.max(1, Math.min(Math.ceil(total / 36), parseInt(p.n) || 1))
    const items = db
      .prepare(
        'select id,title,type,path,origin,gap,id in (select id from notes where star) star' +
          sql +
          ' order by rowid limit 36 offset ?',
      )
      .all(...args, (page - 1) * 36)
    const types = db
      .prepare(
        'select type,count(*) n from assets where ' + where[0] + ' group by type order by n desc',
      )
      .all()
    const origins = db
      .prepare(
        'select distinct origin from assets where ' + where[0] + ' order by origin limit 500',
      )
      .all()
      .map((x) => x.origin)
    return {
      total,
      page,
      items,
      types,
      origins,
      project: path.basename(root),
      build: db.prepare('select build from meta').get().build,
      play: !!db.prepare("select 1 from assets where kind='capture'").get(),
    }
  }
  function stream(name, req, res, send) {
    if (!name || !db.prepare('select 1 from files where path=?').get(name))
      return send(404, { error: '未登记' })
    const file = path.resolve(root, name)
    if (
      !file.startsWith(root + path.sep) ||
      !fs.existsSync(file) ||
      fs.realpathSync(file) !== file ||
      !fs.statSync(file).isFile()
    )
      return send(404, { error: '媒体缺失' })
    const gz = name.endsWith('.json.gz')
    const type = gz
      ? 'application/json'
      : mime[path.extname(name).slice(1).toLowerCase()] || 'application/octet-stream'
    res.setHeader('Content-Type', type)
    res.setHeader('Content-Security-Policy', "default-src 'none'; sandbox")
    if (gz) return pipeline(fs.createReadStream(file), createGunzip(), res, () => {})
    const size = fs.statSync(file).size
    let start = 0,
      end = size - 1
    res.setHeader('Accept-Ranges', 'bytes')
    if (req.headers.range) {
      const match = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range)
      if (match) {
        start = match[1] ? Number(match[1]) : Math.max(0, size - Number(match[2]))
        if (match[1] && match[2]) end = Math.min(end, Number(match[2]))
      }
      if (!match || start > end) {
        res.setHeader('Content-Range', 'bytes */' + size)
        return send(416, '')
      }
      res.statusCode = 206
      res.setHeader('Content-Range', 'bytes ' + start + '-' + end + '/' + size)
    }
    res.setHeader('Content-Length', end - start + 1)
    if (!size || req.method === 'HEAD') return res.end()
    pipeline(fs.createReadStream(file, { start, end }), res, () => {})
  }
  return async (req, res, url, send) => {
    const p = Object.fromEntries(url.searchParams),
      route = url.pathname.slice('/api/gallery/'.length)
    const token = process.env.GKTLAB_TOKEN
    if (route === 'identity')
      return send(200, {
        root,
        app,
        pid: process.pid,
        version: process.env.GKTLAB_VERSION,
        proof: token && createHash('sha256').update(token).digest('hex'),
      })
    if (route === 'stop') {
      if (!token || req.method !== 'POST' || req.headers.authorization !== 'Bearer ' + token)
        return send(403, {})
      send(200, { ok: true })
      server.close(() => process.exit(0))
      server.closeIdleConnections()
      return
    }
    connect()
    if (req.method === 'POST') {
      if (
        req.headers.origin !== 'http://' + req.headers.host ||
        req.headers['content-type'] !== 'application/json' ||
        !['save', 'import'].includes(route)
      )
        return send(403, {})
      let body = ''
      req.setEncoding('utf8')
      for await (const chunk of req) {
        body += chunk
        if (body.length > 8e6) return send(413, {})
      }
      return send(200, annotate(parse(body), route === 'import'))
    }
    if (route === 'media') return stream(p.path, req, res, send)
    if (route === 'list') return send(200, list(p))
    if (route === 'detail') {
      const row = db.prepare('select detail from details where id=?').get(p.id)
      if (!row) return send(404, { error: '找不到对象' })
      const item = parse(row.detail)
      if (item.path)
        item.sha256 = db.prepare('select sha256 from files where path=?').get(item.path)?.sha256
      item.recordKind = db.prepare('select kind from assets where id=?').get(p.id).kind
      return send(200, {
        item,
        annotation: notes.prepare('select * from notes where id=?').get(p.id) || {},
        usage: db
          .prepare('select detail from usage where id=?')
          .all(p.id)
          .map((x) => parse(x.detail)),
        incoming: db
          .prepare('select src id,field,occurrences,evidence from relations where dst=?')
          .all(p.id),
        outgoing: db
          .prepare('select dst id,field,occurrences,evidence from relations where src=?')
          .all(p.id),
      })
    }
    return send(404, {})
  }
}
