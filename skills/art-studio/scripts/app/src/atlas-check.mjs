import fs from 'node:fs'
import path from 'node:path'
import { hash, inside } from './scan.mjs'

// Static Spine page checks only. Bounds use the packed orientation of each region.
export function checkPage(body, w, h, page) {
  const lines = body
    .trim()
    .split(/\r?\n/)
    .map((x) => x.trim())
  const errors = []
  if (lines[0] !== page) errors.push('贴图页不匹配')
  const size = lines
    .find((x) => x.startsWith('size:'))
    ?.slice(5)
    .split(',')
    .map(Number)
  if (size?.[0] !== w || size?.[1] !== h) errors.push('图集尺寸与贴图不符')
  let regions = 0
  for (const [i, line] of lines.entries()) {
    if (!line.startsWith('bounds:')) continue
    const numbers = line.slice(7).split(',').map(Number)
    let [x, y, width, height] = numbers
    let rotate = '0'
    for (let k = i + 1; k < lines.length && lines[k].includes(':'); k++)
      if (lines[k].startsWith('rotate:')) rotate = lines[k].slice(7).trim()
    if (['true', '90', '270'].includes(rotate)) [width, height] = [height, width]
    else if (!['0', 'false', '180'].includes(rotate)) errors.push('未知旋转值 ' + rotate)
    if (
      numbers.length !== 4 ||
      !numbers.every(Number.isInteger) ||
      x < 0 ||
      y < 0 ||
      width <= 0 ||
      height <= 0 ||
      x + width > w ||
      y + height > h
    )
      errors.push('区域越界 · ' + lines[i - 1])
    regions++
  }
  if (!regions) errors.push('没有可解析的 bounds 区域')
  return { errors, regions }
}
export function atlasChecks(root, m) {
  return m.assets
    .filter((a) => a.type === '动画套件' && a.status === 'active')
    .map((a) => {
      const errors = []
      const atlases = a.files.filter((f) => f.path.endsWith('.atlas'))
      const skels = a.files.filter((f) => f.path.endsWith('.skel'))
      let regions = 0
      for (const sk of skels) {
        if (!sk.bytes || !atlases.some((f) => f.path === sk.path.replace(/\.skel$/, '.atlas')))
          errors.push('骨架为空或缺少同名图集')
      }
      if (!skels.length) errors.push('缺少骨架')
      for (const atlas of atlases) {
        const data = fs.readFileSync(inside(root, atlas.path))
        if (hash(data) !== atlas.hash) errors.push('图集已变化')
        const result = checkPage(data.toString(), ...(a.size || [0, 0]), path.basename(a.path))
        errors.push(...result.errors)
        regions += result.regions
      }
      return {
        name: a.name,
        id: a.id,
        fingerprint: a.fingerprint,
        regions,
        skels: skels.length,
        atlases: atlases.length,
        errors,
      }
    })
}
