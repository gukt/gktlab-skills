import { PNG } from 'pngjs'
import { hash } from './scan.mjs'

// Uploaded candidates are untrusted. Bound the decoded size before sync inflation.
export function pixels(bytes) {
  if (
    !Buffer.isBuffer(bytes) ||
    bytes.length > 8 * 1024 ** 2 ||
    bytes.length < 33 ||
    bytes.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a' ||
    bytes.toString('ascii', 12, 16) !== 'IHDR'
  )
    throw Error('需要有效的 PNG，最大 8 MiB')
  const w = bytes.readUInt32BE(16),
    h = bytes.readUInt32BE(20)
  if (!w || !h || w > 4096 || h > 4096 || w * h > 8388608 || bytes[28] !== 0)
    throw Error('只支持非交错 PNG，单边最多 4096，最多 8388608 像素')
  try {
    return PNG.sync.read(bytes, { checkCRC: true })
  } catch {
    throw Error('PNG 数据损坏或格式不受支持')
  }
}
const round = (n) => Math.round(n * 1000) / 1000
function measure({ width: w, height: h, data }) {
  let l = w,
    t = h,
    r = -1,
    b = -1,
    solid = 0,
    alpha = 0,
    soft = 0,
    lum = 0,
    square = 0,
    edge = 0
  const rgb = [0, 0, 0],
    bins = new Array(64).fill(0)
  for (let i = 0; i < data.length; i += 4) {
    const a = data[i + 3] / 255
    if (a < 0.05) continue
    const x = (i / 4) % w,
      y = Math.floor(i / 4 / w)
    l = Math.min(l, x)
    r = Math.max(r, x)
    t = Math.min(t, y)
    b = Math.max(b, y)
    if (x === 0 || y === 0 || x === w - 1 || y === h - 1) edge++
    solid++
    alpha += a
    if (a < 0.98) soft++
    for (let k = 0; k < 3; k++) rgb[k] += data[i + k] * a
    const v = 0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]
    lum += v * a
    square += v * v * a
    bins[(data[i] >> 6) * 16 + (data[i + 1] >> 6) * 4 + (data[i + 2] >> 6)] += a
  }
  const n = alpha || 1,
    mean = lum / n
  return {
    width: w,
    height: h,
    coverage: round(alpha / (w * h)),
    visible: solid,
    soft: round(soft / (solid || 1)),
    edge,
    margins: solid ? [l, t, w - 1 - r, h - 1 - b] : null,
    rgb: rgb.map((v) => Math.round(v / n)),
    light: round(mean),
    contrast: round(Math.sqrt(Math.max(0, square / n - mean ** 2))),
    bins: bins.map((b) => b / n),
  }
}
export function inspect(original, output) {
  const a = pixels(original),
    b = pixels(output)
  const { bins: before, ...base } = measure(a),
    { bins: after, ...candidate } = measure(b)
  const errors = [],
    warnings = []
  const same = a.width === b.width && a.height === b.height
  if (!same) errors.push('画布尺寸变化')
  if (!candidate.visible) errors.push('主体为空')
  if (base.visible < a.width * a.height * 0.99 && candidate.visible === b.width * b.height)
    errors.push('透明背景消失')
  if (base.edge === 0 && candidate.edge) warnings.push('主体触及边缘')
  if (
    base.margins &&
    candidate.margins &&
    same &&
    base.margins.some(
      (v, i) => Math.abs(v - candidate.margins[i]) > Math.max(1, (i % 2 ? a.height : a.width) * 0.05),
    )
  )
    warnings.push('透明边距变化')
  if (Math.abs(base.coverage - candidate.coverage) > Math.max(0.02, 0.15 * base.coverage))
    warnings.push('主体占比变化')
  if (Math.abs(base.soft - candidate.soft) > 0.1) warnings.push('半透明边缘变化')
  let intersect = 0,
    union = 0
  if (same)
    for (let i = 3; i < a.data.length; i += 4) {
      intersect += Math.min(a.data[i], b.data[i])
      union += Math.max(a.data[i], b.data[i])
    }
  const overlap = same ? round(intersect / (union || 1)) : null
  if (overlap !== null && overlap < 0.75) warnings.push('轮廓偏移')
  const palette = round(before.reduce((sum, v, i) => sum + Math.abs(v - after[i]), 0) / 2)
  if (palette > 0.35) warnings.push('色彩分布变化')
  if (Math.abs(base.light - candidate.light) > 25 || Math.abs(base.contrast - candidate.contrast) > 22)
    warnings.push('明暗或对比度变化')
  const identical = same && a.data.equals(b.data)
  return {
    version: 1,
    base,
    candidate,
    overlap,
    palette,
    identical,
    hash: hash(output),
    errors,
    warnings,
    verdict: errors.length ? '不合格' : warnings.length ? '需复核' : '达标',
  }
}
