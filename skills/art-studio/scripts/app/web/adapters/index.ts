import { createContext, lazy, useContext, type ComponentType } from 'react'
import type { Asset, Model } from '../types'

type PreviewAdapter = {
  Drawing?: ComponentType<{ id: string; assets: Asset[] }>
  viewBox?: (asset: Asset) => string | undefined
  fontText?: (asset: Asset) => [string, string]
  dark: (family: string, compact?: boolean) => boolean
}
const defaults: PreviewAdapter = { dark: () => false }
const previews = new Map<string, PreviewAdapter>([
  [
    'meowdoku',
    {
      Drawing: lazy(() => import('./MeowdokuSample')),
      viewBox: ({ id }) =>
        ['code-cross', 'code-cross-out'].includes(id) ? '0 20 100 60' : undefined,
      fontText: ({ path }) => [
        /HanSanQuanYuan|OriginalChinese/.test(path) ? '猫咪' : 'Aa',
        path.endsWith('/OriginalChinese.ttf') ? '开始游戏' : '012345',
      ],
      dark: (family, compact) =>
        ['棋盘图案', '棋盘标记', '反馈与特效'].includes(family) ||
        (!compact && family === '数字与文字'),
    },
  ],
])

export const SampleProject = createContext<Model | null>(null)
export const previewFor = (adapter?: string) => previews.get(adapter ?? '') ?? defaults
export const usePreview = () => previewFor(useContext(SampleProject)?.adapter)
