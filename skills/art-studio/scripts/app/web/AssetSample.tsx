import { Suspense, useContext, useEffect, useState, type CSSProperties } from 'react'
import { media, type Asset } from './types'

import { SampleProject, usePreview } from './adapters'

export const hasSample = (a: Asset) =>
  a.status !== 'deleted' && (a.type === '程序绘制' || a.type === '字体')

function FontSpecimen({ asset }: { asset: Asset }) {
  const [family, setFamily] = useState<string>()
  const src = media(asset)
  const [title, subtitle] = usePreview().fontText?.(asset) ?? ['Aa', '012345']
  useEffect(() => {
    let disposed = false
    const face = new FontFace('sample-' + asset.fingerprint, 'url("' + src + '")')
    face.load().then(
      () => {
        if (disposed) return
        document.fonts.add(face)
        setFamily(face.family)
      },
      () => {
        if (!disposed) setFamily('')
      },
    )
    return () => {
      disposed = true
      document.fonts.delete(face)
    }
  }, [src, asset.fingerprint])
  if (!family)
    return (
      <text x="50" y="55" textAnchor="middle" fontSize="14">
        {family === '' ? '字体不可用' : '…'}
      </text>
    )
  return (
    <g fontFamily={family} textAnchor="middle" fill="#262626">
      <text x="50" y="53" fontSize="42">
        {title}
      </text>
      <text x="50" y="81" fontSize="19">
        {subtitle}
      </text>
    </g>
  )
}

export function AssetSample({ asset, style }: { asset: Asset; style?: CSSProperties }) {
  const model = useContext(SampleProject)
  const font = asset.type === '字体'
  const { Drawing, viewBox } = usePreview()
  const label = asset.name + (font ? ' · 字体样张' : ' · 程序绘制示意')
  return (
    <svg
      className="asset-sample"
      role="img"
      aria-label={label}
      viewBox={viewBox?.(asset) ?? '0 0 100 100'}
      style={style}
    >
      <title>{label}</title>
      {font ? (
        <FontSpecimen key={asset.fingerprint} asset={asset} />
      ) : (
        model &&
        Drawing && (
          <Suspense fallback={null}>
            <Drawing id={asset.id} assets={model.assets} />
          </Suspense>
        )
      )}
    </svg>
  )
}
