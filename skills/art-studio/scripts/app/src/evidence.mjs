import fs from 'node:fs'
import path from 'node:path'
import { hash, inside } from './scan.mjs'
export const folder = (root) => path.join(root, '.studio/scenes')
export function fingerprint(root, assets) {
  const dir = 'build/web-mobile'
  if (!fs.existsSync(path.join(root, dir, 'index.html'))) return null
  const keys = assets.map((a) => a.fingerprint)
  for (const [base, select] of [
    ['assets/scripts', /\.ts$/],
    ['assets/content', /\.(json|pac)(\.meta)?$/],
    [dir, /\.(html|js|json)$/],
  ]) {
    const files = fs.readdirSync(inside(root, base), { recursive: true, withFileTypes: true })
    for (const file of files
      .filter((f) => f.isFile() && select.test(f.name))
      .map((f) => path.relative(root, path.join(f.parentPath, f.name)))
      .sort()) {
      keys.push(file, hash(fs.readFileSync(inside(root, file))))
    }
  }
  return hash(JSON.stringify(keys))
}
export function evidence(root, assets, game = root) {
  const dir = folder(root)
  if (!fs.existsSync(path.join(dir, 'index.json'))) return { status: 'empty', scenes: [] }
  try {
    const data = JSON.parse(fs.readFileSync(inside(dir, 'index.json')))
    if (data.version !== 1 || data.build !== fingerprint(game, assets))
      return { status: 'stale', scenes: [] }
    for (const scene of data.scenes) readPicture(root, scene.hash)
    return { ...data, status: 'current' }
  } catch {
    return { status: 'invalid', scenes: [] }
  }
}
export function readPicture(root, id) {
  if (!/^[a-f0-9]{64}$/.test(id)) throw Error('截图编号无效')
  const data = fs.readFileSync(inside(folder(root), id + '.png'))
  if (hash(data) !== id) throw Error('截图已变化')
  return data
}
