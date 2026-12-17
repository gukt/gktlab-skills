import { useState, useEffect, useRef } from 'react'
import {
  ArrowRight,
  ClipboardCheck,
  Images,
  Layers,
  LayoutDashboard,
  ListChecks,
  Search,
  SwatchBook,
  ChevronRight,
} from 'lucide-react'
import { Button } from './components/button'
import { Dialog, DialogContent, DialogTitle, DialogTrigger } from './components/dialog'
import { cn } from './utils'
import { media, type Model } from './types'

const labels: Record<string, string> = {
  board: '工作总览',
  library: '工程素材',
  gallery: '图鉴',
  scenes: '同屏实景',
  audit: '盘点差异',
  rules: '视觉规范',
  style: '美术规范',
  plan: '分批计划',
  tasks: '批次任务',
  brief: '制作指令',
  queue: '执行队列',
  review: '评审墙',
}
const groups = [
  { title: '总览', Icon: LayoutDashboard, home: 'board', pages: ['board'] },
  { title: '素材', Icon: Images, home: 'library', pages: ['library', 'gallery', 'scenes', 'audit'] },
  { title: '规范', Icon: SwatchBook, home: 'rules', pages: ['rules', 'style'] },
  { title: '制作', Icon: ListChecks, home: 'tasks', pages: ['plan', 'tasks', 'brief', 'queue'] },
  { title: '评审', Icon: ClipboardCheck, home: 'review', pages: ['review'] },
]
export type Go = (key: string, args?: Record<string, string>) => void
export const route = (p: URLSearchParams) =>
  p.get('page') === 'production' ? p.get('tab') || 'brief' : p.get('page') || 'canvas'
export function toPage(key: string, batch: string) {
  return new URLSearchParams(
    ['style', 'brief', 'queue', 'review'].includes(key)
      ? { page: 'production', tab: key, ...(batch ? { batch } : {}) }
      : { page: key },
  )
}
type Summary = {
  id: string
  blockers: string[]
  active: number
  waiting: number
  passed: number
  review: number
  issues: number
}
type Snapshot = { batches: Summary[]; paused: boolean; revision: number; token: string }
export function useOverview(token: string, key: string) {
  const [info, setInfo] = useState<Snapshot>()
  useEffect(() => {
    let live = true
    async function update() {
      if (document.hidden) return
      try {
        const r = await fetch('/api/overview', { cache: 'no-store' })
        if (!r.ok) throw Error()
        const data: Snapshot = await r.json()
        if (live)
          setInfo((old) => (old?.token === data.token && old.revision === data.revision ? old : data))
      } catch {
        if (live) setInfo(undefined)
      }
    }
    void update()
    const timer = setInterval(update, 3000)
    window.addEventListener('focus', update)
    return () => {
      live = false
      clearInterval(timer)
      window.removeEventListener('focus', update)
    }
  }, [token, key])
  return info
}
type NavProps = { model?: Model; jump: (key: string) => void; go: Go }
export function SearchBox({ model, jump, go }: NavProps) {
  const [open, setOpen] = useState(false),
    [query, setQuery] = useState(''),
    [index, setIndex] = useState(0)
  const list = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (
        (e.metaKey || e.ctrlKey) &&
        e.key.toLowerCase() === 'k' &&
        !document.querySelector('[role=dialog]')
      ) {
        e.preventDefault()
        setOpen(true)
      }
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [])
  const q = query.trim().toLowerCase()
  const entries = [
    ...Object.entries(labels).map(([key, title]) => ({ title, type: '页面', run: () => jump(key) })),
    ...(model?.tasks || []).map((t) => ({
      title: t.id + ' · ' + t.title,
      type: '批次',
      run: () => go('production', { batch: t.id, tab: 'brief' }),
    })),
    ...(model?.families || []).map((f) => ({
      title: f.name,
      type: '家族',
      run: () => go('library', { family: f.name }),
    })),
    ...(model?.assets || [])
      .filter((a) => a.status !== 'deleted')
      .map((a) => ({
        title: a.name,
        type: a.family,
        run: () => go('library', { id: a.id, family: a.family }),
      })),
  ]
    .filter((x) => (x.title + ' ' + x.type).toLowerCase().includes(q))
    .slice(0, 40)
  const choose = (i: number) => {
    if (entries[i]) {
      setOpen(false)
      entries[i].run()
    }
  }
  useEffect(() => {
    if (!open) {
      setIndex(0)
      setQuery('')
    }
  }, [open])
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button
          aria-label="快速跳转"
          variant="ghost"
          size="sm"
          className="justify-self-end text-muted-foreground max-sm:size-9 lg:border lg:bg-muted/50"
        >
          <Search />
          <span className="hidden lg:inline">跳转</span>
          <kbd className="ml-3 hidden rounded border bg-background px-1 text-xs lg:block">
            {navigator.platform.includes('Mac') ? '⌘' : 'Ctrl '}K
          </kbd>
        </Button>
      </DialogTrigger>
      <DialogContent aria-describedby={undefined} className="gap-0 overflow-hidden p-0">
        <DialogTitle className="sr-only">快速跳转</DialogTitle>
        <div className="flex items-center gap-3 border-b px-4 pr-12">
          <Search className="size-4" />
          <input
            role="combobox"
            aria-label="快速跳转"
            aria-expanded="true"
            aria-controls="jump-results"
            aria-activedescendant={entries[index] ? 'jump-' + index : undefined}
            className="h-14 min-w-0 flex-1 text-sm outline-none"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value)
              setIndex(0)
              list.current?.scrollTo(0, 0)
            }}
            placeholder="查找批次、素材、家族或页面"
            onKeyDown={(e) => {
              if (e.nativeEvent.isComposing || !entries.length) return
              if (e.key === 'Enter') {
                e.preventDefault()
                choose(index)
              }
              if (['ArrowUp', 'ArrowDown'].includes(e.key)) {
                e.preventDefault()
                const next = (index + (e.key === 'ArrowUp' ? -1 : 1) + entries.length) % entries.length
                setIndex(next)
                list.current?.children[next]?.scrollIntoView({ block: 'nearest' })
              }
            }}
          />
        </div>
        <div id="jump-results" ref={list} role="listbox" className="max-h-[55dvh] overflow-auto p-2">
          {entries.map((item, i) => (
            <button
              type="button"
              key={i}
              id={'jump-' + i}
              role="option"
              aria-selected={i === index}
              tabIndex={-1}
              className="flex w-full cursor-pointer items-center justify-between gap-3 rounded-md px-3 py-2.5 text-sm aria-selected:bg-muted"
              onMouseMove={() => setIndex(i)}
              onClick={() => choose(i)}
            >
              <span className="truncate">{item.title}</span>
              <span className="shrink-0 text-xs text-muted-foreground">{item.type}</span>
            </button>
          ))}
          {!entries.length && (
            <p className="p-6 text-center text-sm text-muted-foreground">没有找到匹配项</p>
          )}
        </div>
      </DialogContent>
    </Dialog>
  )
}
export function Navigation({ active, info, ...props }: NavProps & { active: string; info?: Snapshot }) {
  const current = groups.find((g) => g.pages.includes(active)) || groups[0]
  const outstanding = info?.batches.reduce((sum, b) => sum + b.review, 0) || 0
  return (
    <header className="sticky top-0 z-40 border-b bg-background/95 backdrop-blur">
      <div className="mx-auto grid h-14 max-w-[1580px] grid-cols-[auto_1fr_auto] items-center gap-1 px-2 sm:grid-cols-[1fr_auto_1fr] sm:px-6 lg:px-8">
        <button
          onClick={() => props.jump('canvas')}
          title="回到画布"
          className="flex min-w-0 items-center gap-2"
        >
          <div className="grid size-7 shrink-0 place-items-center rounded-lg bg-primary text-background">
            <Layers className="size-4" />
          </div>
          <span className="hidden shrink-0 text-sm font-semibold tracking-tight md:block">回到画布</span>
          <span className="hidden truncate border-l pl-2 text-xs text-muted-foreground xl:block">
            {props.model?.name}
          </span>
        </button>
        <nav aria-label="工作区" className="grid grid-cols-5 sm:flex sm:gap-1">
          {groups.map(({ title, home, Icon, pages }) => (
            <Button
              key={home}
              variant={pages.includes(active) ? 'secondary' : 'ghost'}
              data-act={home === 'review' ? 'tab-review' : 'nav'}
              data-val={home}
              aria-current={pages.includes(active) ? 'page' : undefined}
              onClick={() => props.jump(home)}
              className={cn(
                'relative min-w-0 px-0 text-[13px] sm:px-3 sm:text-sm',
                !pages.includes(active) && 'text-muted-foreground',
              )}
            >
              <Icon className="hidden sm:block" />
              {title}
              {home === 'review' && outstanding > 0 && (
                <span
                  aria-label={outstanding + ' 项待评审'}
                  className="absolute top-1 right-1 size-1.5 rounded-full bg-primary"
                />
              )}
            </Button>
          ))}
        </nav>
        <SearchBox {...props} />
      </div>
      {current.pages.length > 1 && (
        <nav
          aria-label={current.title + '导航'}
          className="flex h-10 justify-center gap-1 border-t border-border/60 px-1 sm:gap-4"
        >
          {current.pages.map((key) => (
            <button
              key={key}
              type="button"
              aria-current={active === key ? 'page' : undefined}
              data-act={['brief', 'queue', 'style'].includes(key) ? 'tab-' + key : 'nav'}
              data-val={key}
              className="cursor-pointer border-b-2 border-transparent px-2 text-xs text-muted-foreground transition-colors hover:text-foreground aria-[current=page]:border-foreground aria-[current=page]:font-medium aria-[current=page]:text-foreground sm:px-3 sm:text-sm"
              onClick={() => props.jump(key)}
            >
              {labels[key]}
            </button>
          ))}
        </nav>
      )}
    </header>
  )
}
export function Overview({ m, go, info, batch }: { m: Model; go: Go; info?: Snapshot; batch: string }) {
  const rows = info?.batches || []
  const current =
    m.tasks.find((t) => t.id === batch && t.status !== '已归档') ||
    m.tasks.find((t) => t.status !== '已归档')
  const b = rows.find((r) => r.id === current?.id)
  const stats = [
    ['待评审', 'review'],
    ['需处理', 'issues'],
    ['队列中', 'active'],
  ] as const
  const targets = current?.data.targets || []
  const open = (tab: string, id = current?.id || '', extra = {}) =>
    go('production', { tab, batch: id, ...extra })
  return (
    <section className="mb-8 grid min-w-0 overflow-hidden rounded-xl border shadow-xs lg:grid-cols-[1fr_360px]">
      <div className="flex min-w-0 flex-wrap items-center justify-between gap-4 p-5 sm:gap-6 sm:p-6">
        <div className="min-w-0 flex-1 space-y-3">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            {current ? (
              <>
                <span className="rounded bg-muted px-2 py-1 font-mono font-medium text-foreground">
                  {current.id}
                </span>
                {current.data.family.name} · {targets.length} 项
              </>
            ) : (
              '开始制作'
            )}
          </div>
          <h3 className="font-semibold wrap-anywhere sm:text-xl">
            {current?.title || '选择第一组素材'}
          </h3>
          {current && (
            <p className="text-sm text-muted-foreground">
              {current.stale
                ? '任务需复核'
                : b?.review
                  ? b.review + ' 个候选待评审'
                  : b?.active
                    ? info?.paused
                      ? '队列已暂停'
                      : b.waiting
                        ? b.waiting + ' 项待会话领取'
                        : '制作中'
                    : b?.blockers.length
                      ? b.blockers.join(' · ')
                      : b
                        ? b.passed + ' / ' + targets.length + ' 项已通过'
                        : current.status}
            </p>
          )}
          <Button
            size="sm"
            onClick={() =>
              !current
                ? go('library')
                : current.stale
                  ? go('tasks')
                  : b?.review
                    ? open('review', current.id, { scope: 'pending', only: '1' })
                    : b?.active
                      ? open('queue')
                      : open('brief')
            }
          >
            {!current
              ? '去选素材'
              : current.stale
                ? '查看批次'
                : b?.review
                  ? '开始评审'
                  : b?.active
                    ? '查看队列'
                    : b?.blockers.length
                      ? '查看制作要求'
                      : '继续制作'}
            <ArrowRight />
          </Button>
        </div>
        <div className="flex max-w-[42%] flex-wrap justify-end gap-2 max-sm:max-w-[30%]">
          {targets
            .flatMap((t) =>
              m.assets.filter((a) => a.id === t.id && a.type === '图片' && a.status !== 'deleted'),
            )
            .slice(0, 3)
            .map((a, i) => (
              <img
                key={a.id}
                src={media(a)}
                alt={a.name}
                className={cn(
                  'size-20 rounded-xl bg-muted/80 object-contain p-2 xl:size-24',
                  i > 0 && 'max-sm:hidden',
                )}
              />
            ))}
        </div>
      </div>
      <div className="grid grid-cols-3 divide-x border-t lg:my-6 lg:mr-6 lg:divide-x-0 lg:divide-y lg:border-t-0 lg:border-l lg:pl-6 lg:grid-cols-1">
        {stats.map(([name, key]) => (
          <button
            key={key}
            type="button"
            className="group flex cursor-pointer flex-col items-center justify-between gap-1 p-3 text-sm text-muted-foreground hover:bg-muted/70 lg:flex-row lg:px-2"
            onClick={() =>
              key === 'review'
                ? open('review', '', { scope: 'pending' })
                : open('queue', '', { scope: key })
            }
          >
            {name}
            <span className="flex items-center gap-3 text-lg font-semibold text-foreground tabular-nums">
              {info ? rows.reduce((n, r) => n + r[key], 0) : '—'}
              <ChevronRight className="hidden size-4 text-muted-foreground group-hover:text-foreground lg:block" />
            </span>
          </button>
        ))}
      </div>
    </section>
  )
}
