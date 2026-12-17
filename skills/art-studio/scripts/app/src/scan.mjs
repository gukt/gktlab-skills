import fs from 'node:fs'
import path from 'node:path'
import { createHash } from 'node:crypto'
import { adapterFor } from './adapters/index.mjs'
export const hash = (value) => createHash('sha256').update(value).digest('hex')
const media = /\.(png|jpe?g|webp|ogg|wav|mp3|ttf|otf|atlas|skel)$/i
export function inside(root, file) {
  const full = path.resolve(root, file)
  if (!full.startsWith(root + path.sep) || fs.realpathSync(full) !== full)
    throw Error('资源路径越界或使用了链接')
  return full
}
function collect(root, dir, out) {
  if (!fs.existsSync(path.join(root, dir))) return
  for (const entry of fs.readdirSync(inside(root, dir), { withFileTypes: true })) {
    const rel = path.join(dir, entry.name)
    if (entry.isDirectory()) collect(root, rel, out)
    else if (entry.isFile() && media.test(rel)) out.add(rel)
  }
}
function info(root, file, setup) {
  const bytes = fs.readFileSync(inside(root, file))
  const meta = file + '.meta'
  const metadata = fs.existsSync(path.join(root, meta)) ? fs.readFileSync(inside(root, meta)) : null
  const id = metadata ? setup.readId(metadata) : null
  const size =
    /\.png$/i.test(file) && bytes.length >= 24 && bytes.toString('ascii', 1, 4) === 'PNG'
      ? [bytes.readUInt32BE(16), bytes.readUInt32BE(20)]
      : null
  return {
    path: file,
    uuid: id || null,
    metaHash: metadata ? hash(metadata) : null,
    hash: hash(bytes),
    bytes: bytes.length,
    size,
  }
}
// Keep Cocos asset IDs relative to Creator's project, even in a nested checkout.
export function engineRoot(root, adapter) {
  const { gameDirectory } = adapterFor(adapter)
  if (gameDirectory) return inside(root, gameDirectory)
  if (adapter === 'cocos' && fs.existsSync(path.join(root, 'game/assets'))) return inside(root, 'game')
  return root
}
export function scan(projectRoot, adapter) {
  const root = engineRoot(projectRoot, adapter)
  const setup = adapterFor(adapter)
  const legacy = setup.legacyGallery?.(projectRoot) ?? { assets: [], audit: { missingOnDisk: [] } }
  const old = new Map(legacy.assets.flatMap((a) => a.files.map((f) => [f, a])))
  const known = new Set([...old.keys(), ...legacy.audit.missingOnDisk])
  const disk = new Set()
  for (const dir of setup.directories) collect(root, dir, disk)
  const files = [...disk].sort()
  const orphan = [],
    edges = new Map()
  const link = (a, b) => {
    if (!disk.has(b)) {
      orphan.push(a + ' → ' + b)
      return
    }
    if (!edges.has(a)) edges.set(a, new Set())
    edges.get(a).add(b)
    if (!edges.has(b)) edges.set(b, new Set())
    edges.get(b).add(a)
  }
  for (const f of files.filter((f) => f.endsWith('.atlas'))) {
    const pages = fs
      .readFileSync(inside(root, f), 'utf8')
      .split(/\r?\n/)
      .map((s) => s.trim())
      .filter((s) => /\.(png|jpe?g|webp)$/i.test(s))
    if (!pages.length) orphan.push(f + ' → 未找到贴图')
    for (const p of pages) link(f, path.join(path.dirname(f), p))
    const skel = f.slice(0, -6) + '.skel'
    if (disk.has(skel)) link(f, skel)
  }
  const seen = new Set(),
    assets = []
  for (const f of files) {
    if (seen.has(f)) continue
    const set = new Set([f])
    for (const item of set) {
      seen.add(item)
      for (const next of edges.get(item) || []) set.add(next)
    }
    const pack = [...set].sort()
    const primary = pack.find((x) => /\.(png|jpe?g|webp)$/i.test(x)) || f
    const parts = pack.map((file) => info(root, file, setup))
    const main = parts.find((p) => p.path === primary)
    const stem = path.parse(primary).name
    const type =
      pack.length > 1
        ? '动画套件'
        : /\.(ogg|wav|mp3)$/i.test(f)
          ? '声音'
          : /\.(ttf|otf)$/i.test(f)
            ? '字体'
            : /\.(skel|atlas)$/i.test(f)
              ? '动画文件'
              : '图片'
    const desc = setup.describe(primary, old.get(primary), stem)
    assets.push({
      ...desc,
      id: main.uuid || 'file-' + hash(primary).slice(0, 20),
      type,
      path: primary,
      size: main.size,
      files: parts,
      fingerprint: hash(JSON.stringify(parts)),
      unlisted: Boolean(setup.legacyGallery) && pack.some((x) => !known.has(x)),
    })
  }
  for (const a of legacy.assets.filter((a) => !a.files.length))
    assets.push({
      ...setup.describe('', a, a.name),
      id: a.id,
      type: '程序绘制',
      path: '',
      files: [],
      fingerprint: hash(JSON.stringify(a)),
    })
  setup.sortAssets?.(assets)
  if (new Set(assets.map((a) => a.id)).size !== assets.length)
    throw Error('检测到重复资源标识，请先核对 .meta')
  const audit = {
    files: files.length,
    unlisted: setup.legacyGallery ? files.filter((f) => !known.has(f)) : [],
    missing: [...known].filter((f) => !disk.has(f)),
    orphan,
    moves: [],
    unresolved: [],
    warnings: [],
  }
  for (const a of assets) {
    Object.assign(a, {
      references: [],
      links: [],
      usage: '',
      status: 'unverified',
      grade: a.source === '路径推断' ? 'inferred' : 'unverified',
      pending: false,
    })
  }
  setup.inventory?.(root, assets, audit)
  for (const a of assets) a.pending = Boolean(a.unlisted && a.status === 'unverified')
  return { assets, audit }
}
