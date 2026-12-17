import { useEffect, useRef, type ReactNode } from 'react'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/select'

export const portraitGrid = 'grid grid-cols-2 gap-3 sm:grid-cols-[repeat(auto-fill,minmax(165px,1fr))] sm:gap-4'
export const portraitAspect = 'aspect-[600/1298]'

export function FilterBar({ children }: { children: ReactNode }) {
  return (
    <form className="sticky top-(--gallery-nav-height) z-30 -mx-4 -mb-3 flex flex-wrap gap-2 bg-background px-4 py-3 sm:-mx-8 sm:px-8"
      onSubmit={(event) => event.preventDefault()}>
      {children}
    </form>
  )
}

export function ResultsBar({ count, info }: { count: string; info?: ReactNode }) {
  return (
    <div className="mt-5 mb-4 flex min-h-6 items-center gap-1 text-sm text-muted-foreground">
      <p role="status">{count}</p>
      {info}
    </div>
  )
}

export function FilterSelect({ label, all, options, value, onChange }: {
  label: string
  all: string
  options: [string, string][]
  value: string
  onChange: (value: string) => void
}) {
  return (
    <Select value={value || 'all'} onValueChange={(choice) => onChange(choice === 'all' ? '' : choice)}>
      <SelectTrigger aria-label={label} className="max-w-full flex-1 whitespace-nowrap sm:flex-none">
        <SelectValue />
      </SelectTrigger>
      <SelectContent position="popper" align="end">
        <SelectItem value="all">{all}</SelectItem>
        {options.map(([key, name]) => <SelectItem key={key} value={key}>{name}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}

export function ScrollTrigger({ onVisible }: { onVisible: () => void }) {
  const marker = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!marker.current) return
    const observer = new IntersectionObserver((entries) => {
      if (entries.at(-1)?.isIntersecting) onVisible()
    }, { rootMargin: '0px 0px 480px 0px' })
    observer.observe(marker.current)
    return () => observer.disconnect()
  }, [onVisible])
  return <div ref={marker} className="h-px" aria-hidden="true" />
}
