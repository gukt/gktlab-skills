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
  m4a: 'audio/mp4',
  flac: 'audio/flac',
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
  media: "(kind='material' or (kind not in ('capture','level','archive') and preview=1))",
  archive: "kind='archive'",
  levels: "kind='level'",
  package: "kind='object' and preview=1",
  all: "kind!='capture'",
  featured: 'featured=1',
  play: "kind='capture'",
  gaps: 'gap=1',
  saved: 'id in (select id from notes where star=1)',
}
export function gallery(root, server, app) {
  const index = path.join(root, '.studio/cache/index.db')
  const config = path.join(root, '.studio/project.json')
  const settings = fs.existsSync(config)
    ? JSON.parse(fs.readFileSync(config, 'utf8')).gallery
    : null
  let db, ino, notes, curated, facets, sections
  const choices = new Map()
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
    choices.clear()
    sections = settings?.collection
      ? db
          .prepare('select distinct kind from assets')
          .all()
          .map((r) => r.kind)
      : []
    curated = !!db.prepare('select 1 from assets where featured=1 limit 1').get()
    facets = {}
    for (const { key, value } of db
      .prepare('select distinct key,value from facets order by key,value')
      .all()) {
      ;(facets[key] ??= []).push(value)
    }
    facets.level = db
      .prepare("select distinct level from assets where level!='' order by cast(level as integer)")
      .all()
      .map((r) => r.level)
    facets.status = db
      .prepare("select distinct status from assets where status!='deleted'")
      .all()
      .map((r) => r.status)
    if (facets.status.length < 2) delete facets.status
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
    const tab = Object.hasOwn(scopes, p.tab) ? p.tab : curated ? 'featured' : 'media'
    let scope = scopes[tab]
    if (settings?.collection && tab === 'media') scope = "kind='material'"
    if (settings?.collection && tab === 'all')
      scope = sections.includes('object') ? "kind='object'" : "kind in ('material','archive')"
    if (curated && tab === 'all') scope = "kind!='gap'"
    if (curated && tab === 'featured') {
      if (p.status || p.q || p.category || p.asset_status || p.type) scope = "kind!='gap'"
      else if (p.kind === 'asset' || p.origin === 'original-package') scope = scopes.media
      if (!p.status) scope += " and status='active'"
    }
    const where = [scope, "status!='deleted'"],
      args = []
    for (const k of ['type', 'origin', 'level', 'status'])
      if (p[k]) {
        where.push(k + '=?')
        args.push(p[k])
      }
    for (const k of [
      'category',
      'grade',
      'batch',
      'tier',
      'device_group',
      'asset_status',
      'scene',
      'kind',
    ])
      if (p[k]) {
        const values = k === 'scene' ? p[k].split(',').slice(0, 100) : [p[k]]
        where.push(
          'id in (select id from facets where key=? and value in (' +
            values.map(() => '?').join(',') +
            '))',
        )
        args.push(k, ...values)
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
        'select id,title,type,path,origin,gap,level,scenes,status,poster,id in (select id from notes where star) star' +
          sql +
          ' order by rowid limit 36 offset ?',
      )
      .all(...args, (page - 1) * 36)
    if (!choices.has(scope) || tab === 'saved') {
      const types = db
        .prepare(
          'select type,count(*) n from assets where ' + scope + ' group by type order by n desc',
        )
        .all()
      const origins = db
        .prepare('select distinct origin from assets where ' + scope + ' order by origin limit 500')
        .all()
        .map((r) => r.origin)
      const scoped = {}
      if (sections.length) {
        for (const { key, value } of db
          .prepare(
            'select distinct key,value from facets join assets using(id) where ' +
              scope +
              ' order by key,value',
          )
          .all()) {
          ;(scoped[key] ??= []).push(value)
        }
        scoped.status = db
          .prepare('select distinct status from assets where ' + scope)
          .all()
          .map((r) => r.status)
        if (scoped.status.length < 2) delete scoped.status
        if (['levels', 'play', 'saved'].includes(tab)) scoped.level = facets.level
      }
      choices.set(scope, { types, origins, facets: sections.length ? scoped : facets })
    }
    return {
      total,
      page,
      curated,
      sections,
      importAtlas:
        settings?.legacyPort === server.address().port ? settings.legacyStorage : undefined,
      facets,
      items: items.map((item) => ({ ...item, scenes: parse(item.scenes) })),
      ...choices.get(scope),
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
        !['save', 'import', 'family'].includes(route)
      )
        return send(403, {})
      let body = ''
      req.setEncoding('utf8')
      for await (const chunk of req) {
        body += chunk
        if (body.length > 8e6) return send(413, {})
      }
      if (route === 'family') {
        const { family } = parse(body)
        if (!family || typeof family !== 'string') return send(400, {})
        const rows = db
          .prepare(
            "select id,tags,note from assets join facets using(id) left join notes using(id) where kind='material' and key='category' and value=?",
          )
          .all(family)
        return send(
          200,
          annotate(Object.fromEntries(rows.map((r) => [r.id, { ...r, star: true }])), false),
        )
      }
      return send(200, annotate(parse(body), route === 'import'))
    }
    if (route === 'media') return stream(p.path, req, res, send)
    if (route === 'list') return send(200, list(p))
    if (route === 'selection')
      return send(
        200,
        db
          .prepare(
            "select id,title,type,path from assets join notes using(id) where star=1 and kind='material'",
          )
          .all(),
      )
    if (route === 'detail') {
      const row = db.prepare('select detail from details where id=?').get(p.id)
      if (!row) return send(404, { error: '找不到对象' })
      const item = parse(row.detail)
      if (item.path)
        item.sha256 = db.prepare('select sha256 from files where path=?').get(item.path)?.sha256
      item.recordKind = db.prepare('select kind from assets where id=?').get(p.id).kind
      return send(200, {
        item,
        related:
          item.level && ['capture', 'level'].includes(item.recordKind)
            ? db
                .prepare('select id,title from assets where level=? and kind=?')
                .all(String(item.level), item.recordKind === 'level' ? 'capture' : 'level')
            : [],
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
