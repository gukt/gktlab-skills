import { useEffect, useLayoutEffect, useRef, useState, type ReactNode, type CSSProperties } from 'react'
import type { Asset } from './types'

const narrow = '(max-width: 540px)'
const pageNumber = (el: HTMLElement) => Math.round(el.scrollTop / el.clientHeight)

// Browsing a page never changes the production selection.
export function CanvasGrid({
  items,
  focus,
  children,
}: {
  items: Asset[]
  focus?: Asset
  children: (asset: Asset) => ReactNode
}) {
  const viewport = useRef<HTMLDivElement>(null)
  const [columns, setColumns] = useState(() => (matchMedia(narrow).matches ? 3 : 4))
  const size = columns * 3
  const pages = Math.ceil(items.length / size)
  const selected = focus ? items.indexOf(focus) : -1
  const anchor = useRef(0)
  useEffect(() => {
    const media = matchMedia(narrow)
    const resize = () => setColumns(media.matches ? 3 : 4)
    media.addEventListener('change', resize)
    return () => media.removeEventListener('change', resize)
  }, [])
  useLayoutEffect(() => {
    const el = viewport.current!
    if (selected >= 0) anchor.current = selected
    const align = () => {
      el.scrollTop = Math.floor(anchor.current / size) * el.clientHeight
    }
    align()
    const observer = new ResizeObserver(align)
    observer.observe(el)
    return () => observer.disconnect()
  }, [size, selected])
  useEffect(() => {
    if (pages === 1) return
    const el = viewport.current!
    const turn = (step: number) => {
      const page = pageNumber(el) + step
      if (page < 0 || page >= pages) return
      el.scrollTo({
        top: page * el.clientHeight,
        behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
      })
    }
    // Native snapping handles touch. Wheel deltas vary from a tiny trackpad
    // movement to multiple page heights, so consume one gesture at a time.
    let last = 0,
      delta = 0,
      consumed = false
    const wheel = (event: WheelEvent) => {
      if (event.ctrlKey || event.metaKey || Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return
      event.preventDefault()
      if (event.timeStamp - last > 150 || event.deltaY * delta < 0) {
        delta = 0
        consumed = false
      }
      last = event.timeStamp
      if (consumed) return
      delta += event.deltaY * (event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? el.clientHeight : 1)
      if (Math.abs(delta) < 24) return
      consumed = true
      turn(Math.sign(delta))
    }
    const key = (event: KeyboardEvent) => {
      if (event.key !== 'PageDown' && event.key !== 'PageUp') return
      if (
        event.ctrlKey ||
        event.altKey ||
        event.metaKey ||
        event.isComposing ||
        document.querySelector('[role=dialog]') ||
        (event.target as HTMLElement)?.closest('input,textarea,select,[contenteditable]')
      )
        return
      event.preventDefault()
      turn(event.key === 'PageDown' ? 1 : -1)
    }
    el.addEventListener('wheel', wheel, { passive: false })
    window.addEventListener('keydown', key)
    return () => {
      window.removeEventListener('keydown', key)
      el.removeEventListener('wheel', wheel)
    }
  }, [pages])
  return (
    <div
      ref={viewport}
      className="art-pages"
      role="region"
      aria-label="素材网格"
      tabIndex={pages > 1 ? 0 : undefined}
      style={{ '--columns': columns } as CSSProperties}
      onScroll={(e) => {
        anchor.current = pageNumber(e.currentTarget) * size
      }}
    >
      {Array.from({ length: pages }, (_, i) => {
        const assets = items.slice(i * size, (i + 1) * size)
        return (
          <div
            key={i}
            className="art-pieces"
            role="group"
            aria-label={'第 ' + (i * size + 1) + ' 至 ' + (i * size + assets.length) + ' 项'}
          >
            {assets.map(children)}
          </div>
        )
      })}
    </div>
  )
}
