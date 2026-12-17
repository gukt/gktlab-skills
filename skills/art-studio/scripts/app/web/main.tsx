import { Preview as StudioPreview } from './AssetDetail'
import { Gallery } from '../src/gallery/Gallery'
import type { Asset as Original } from '../src/gallery/model'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'
import { Navigation, Overview, useOverview, route, toPage } from './Workspace'
import { ArrowRight, ArrowUpRight, Plus, RefreshCw } from 'lucide-react'
import { Button } from './components/button'
import { Card } from './components/card'
import { Alert, AlertDescription } from './components/alert'
import { TooltipProvider } from './components/tooltip'
import { SampleProject, previewFor } from './adapters'
import { Canvas } from './Canvas'
import { Production } from './Production'
import { Planning, Scenes } from './Planning'
import { Library } from './Library'
import { Panels, type Panel, Downloads } from './Panels'
import { media, type Model, type Rule, type Family } from './types'
import { cn } from './utils'
import './styles.css'

const version = (r: Rule) => 'v' + r.version + (r.approved ? ' · 已确认' : ' · 草案')
function Section({
  title,
  action,
  children,
}: {
  title: string
  action?: ReactNode
  children: ReactNode
}) {
  return (
    <>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-semibold tracking-tight">{title}</h2>
        {action}
      </div>
      {children}
    </>
  )
}
async function request(change?: object): Promise<Model> {
  const res = await fetch(
    change ? '/api/change' : '/api/project',
    change
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(change),
        }
      : { cache: 'no-store' },
  )
  const result = await res.json()
  if (!res.ok) throw Error(result.error || '无法读取项目')
  return result
}
function currentParams() {
  const params = new URLSearchParams(location.search)
  if (
    location.pathname === '/gallery' ||
    (!params.has('page') &&
      (location.hash || ['mode', 'kind', 'scene', 'level', 'id'].some((k) => params.has(k))))
  ) {
    params.set('page', 'gallery')
    if (location.hash) params.set('id', decodeURIComponent(location.hash.slice(1)))
    if (location.pathname !== '/gallery' || location.hash) {
      const direct = new URLSearchParams(params)
      direct.delete('page')
      history.replaceState(null, '', '/gallery?' + direct)
    }
  }
  return params
}
function Studio() {
  const [galleryOnly, setGalleryOnly] = useState(false)
  const [model, setModel] = useState<Model>()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [params, setParams] = useState(() => currentParams())
  const [panel, setPanel] = useState<Panel>()
  const opener = useRef<HTMLElement | null>(null)
  const page = params.get('page') || 'canvas'
  const active = route(params)
  const info = useOverview(model?.token || '', active)
  const last = useRef(new Map<string, { params: URLSearchParams; y: number }>())
  const [reference, pin] = useState<Original>()
  useEffect(() => {
    if (model) pin(JSON.parse(localStorage.getItem('gallery.ref.' + model.storageKey) || 'null'))
  }, [model?.storageKey])
  const [chosen, setChosen] = useState<string[]>([])
  const [visible, setVisible] = useState(24)
  const batch =
    params.get('batch') ||
    last.current.get('brief')?.params.get('batch') ||
    model?.tasks[0]?.id ||
    ''
  function navigate(next: URLSearchParams, replace = false, y = 0) {
    if (route(next) !== active) {
      last.current.set(active, { params, y: window.scrollY })
      window.scrollTo(0, 0)
      if (y) requestAnimationFrame(() => window.scrollTo(0, y))
    }
    history[replace ? 'replaceState' : 'pushState'](
      null,
      '',
      next.get('page') === 'gallery' ? '/gallery' : '/?' + next.toString(),
    )
    setParams(next)
  }
  function jump(key: string) {
    if (key === 'canvas' && last.current.has('canvas')) {
      navigate(last.current.get('canvas')!.params)
      return
    }
    if (key === active) {
      window.scrollTo(0, 0)
      return
    }
    const saved = last.current.get(key)
    if (saved && ['library', 'plan', 'scenes'].includes(key)) {
      const p = new URLSearchParams(saved.params)
      if (key === 'library') p.delete('id')
      navigate(p, false, saved.y)
    } else navigate(toPage(key, batch))
  }
  const go = (key: string, args: Record<string, string> = {}) =>
    navigate(new URLSearchParams({ page: key, ...args }))
  async function refresh() {
    setBusy(true)
    try {
      const result = await request()
      setGalleryOnly(!result)
      setModel(result)
      setError('')
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  async function save(action: Record<string, unknown>) {
    const next = await request({ token: model?.token, action })
    setModel(next)
    if (page === 'canvas' && (action.kind === 'task' || action.kind === 'wave')) {
      const created = next.tasks[0]
      const item = params.get('item')
      const family = created.data.family.name
      try {
        const key = 'studio.canvas.' + next.storageKey + '.' + family + '.'
        const draft = sessionStorage.getItem(
          key +
            (params.get('batch') ||
              model?.tasks.find((t) => t.status !== '已归档' && t.data.family.name === family)
                ?.id ||
              ''),
        )
        if (draft) sessionStorage.setItem(key + created.id, draft)
      } catch {}
      navigate(
        new URLSearchParams({
          page: 'canvas',
          batch: created.id,
          family,
          ...(item && created.data.targets.some((a) => a.id === item) ? { item } : {}),
        }),
        true,
      )
      return
    }
    if (action.kind === 'task' || action.kind === 'wave') {
      setChosen([])
      go('tasks', { batch: next.tasks[0]?.id || '' })
    }
    if (action.kind === 'family') go('rules')
  }
  useEffect(() => {
    void refresh()
    const pop = () => {
      setPanel(undefined)
      setParams(currentParams())
    }
    window.addEventListener('popstate', pop)
    return () => window.removeEventListener('popstate', pop)
  }, [])
  if (galleryOnly) return <Gallery />
  const open = (p: Panel) => {
    opener.current = document.activeElement as HTMLElement
    setPanel(p)
  }
  const create = (
    <Button variant="outline" onClick={() => open({ kind: 'new' })}>
      <Plus />
      新建家族
    </Button>
  )
  const reload = (
    <Button variant="outline" size="sm" disabled={busy} onClick={refresh}>
      <RefreshCw className={cn(busy && 'animate-spin')} />
      重新扫描
    </Button>
  )
  function rule(r: Rule | Family) {
    const name = 'name' in r ? r.name : ''
    return (
      <Card key={name} className="gap-2 p-4 sm:p-5">
        <div className="flex items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-3">
            <h3 className="font-semibold">{name || '全局规范'}</h3>
            <span className="text-xs text-muted-foreground">
              {version(r)}
              {'stale' in r && r.stale ? ' · 参考已变化' : ''}
            </span>
          </div>
          <Button
            variant="ghost"
            size="sm"
            data-act="rule"
            data-val={name}
            onClick={() => open({ kind: 'rule', name })}
          >
            编辑
          </Button>
        </div>
        <p className="text-sm leading-6 whitespace-pre-wrap text-muted-foreground wrap-anywhere">
          {r.content}
        </p>
      </Card>
    )
  }
  function content(m: Model) {
    if (page === 'canvas')
      return (
        <Canvas
          model={m}
          params={params}
          save={save}
          open={open}
          go={go}
          jump={jump}
          navigate={navigate}
          info={info}
          refresh={refresh}
        />
      )
    if (page === 'production')
      return (
        <Production
          key={params.get('batch') || ''}
          model={m}
          params={params}
          go={go}
          revision={info?.revision}
          onRule={(name) => open({ kind: 'rule', name })}
          rebuild={() => {
            const task = m.tasks.find((t) => t.id === batch)
            if (task)
              open({ kind: 'make', ids: task.data.targets.map((a) => a.id), previous: task })
          }}
        />
      )
    if (page === 'gallery')
      return (
        <Gallery
          sample={(item) => {
            if (!['程序绘制', '字体', '动画套件'].includes(item.type)) return null
            const asset = m.assets.find(
              (a) => a.id === item.id || (item.path && item.path === 'game/' + a.path),
            )
            return asset ? <StudioPreview asset={asset} /> : null
          }}
          library={() => go('library')}
          actions={(item) => {
            const matches = m.assets.filter(
              (a) =>
                a.status === 'active' &&
                !a.pending &&
                a.files.some((f) => f.hash === item.sha256 && !!item.sha256),
            )
            const target =
              item.recordKind === 'object' &&
              matches.length === 1 &&
              m.families.some((f) => f.name === matches[0].family && !f.stale)
                ? matches[0]
                : null
            return (
              <div className="flex flex-wrap gap-2">
                <Button
                  variant="outline"
                  onClick={() => {
                    localStorage.setItem('gallery.ref.' + m.storageKey, JSON.stringify(item))
                    pin(item)
                  }}
                >
                  {reference?.id === item.id ? '已设为参考' : '设为参考'}
                </Button>
                {target && (
                  <Button
                    onClick={() => {
                      go('library', { id: target.id })
                      open({ kind: 'make', ids: [target.id] })
                    }}
                  >
                    替换制作 · {target.name}
                  </Button>
                )}
              </div>
            )
          }}
        />
      )
    if (page === 'library')
      return (
        <Library
          model={m}
          params={params}
          navigate={navigate}
          chosen={chosen}
          setChosen={setChosen}
          visible={visible}
          setVisible={setVisible}
          save={save}
          onTask={(ids) => open({ kind: 'make', ids })}
          onRule={(name) => open({ kind: 'rule', name })}
          onCompare={(items) => open({ kind: 'compare', items })}
        />
      )
    if (page === 'plan')
      return (
        <Planning
          model={m}
          go={go}
          params={params}
          save={save}
          rule={(name) => open({ kind: 'rule', name })}
        />
      )
    if (page === 'scenes') return <Scenes model={m} go={go} params={params} />
    if (page === 'rules')
      return (
        <Section title="视觉规范" action={<div className="flex gap-2">{create}</div>}>
          <div className="grid items-start gap-4 md:grid-cols-2">
            <div className="md:col-span-2">{rule(m.global)}</div>
            {m.families.map(rule)}
          </div>
        </Section>
      )
    if (page === 'audit')
      return (
        <Section title="盘点差异" action={reload}>
          <AuditPanel model={m} library={(args) => go('library', args)} />
        </Section>
      )
    if (page === 'tasks')
      return (
        <Section
          title="批次任务"
          action={
            <Button onClick={() => go('library')}>
              <Plus />
              从图鉴选材
            </Button>
          }
        >
          {!m.tasks.length && <p role="status">暂无任务</p>}
          <div className="divide-y border-y">
            {m.tasks.map((t) => (
              <div key={t.id} className="flex flex-wrap items-center justify-between gap-4 py-5">
                <div>
                  <h3 className="font-medium wrap-anywhere">
                    {t.id}　{t.title}
                  </h3>
                  <p className="mt-1 text-sm text-muted-foreground">
                    {t.status}
                    {t.stale ? ' · 需复核' : ''}　{t.data.family.name} · {t.data.targets.length} 项
                    · {t.data.checks.length} 个场景
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Button size="sm" onClick={() => go('production', { tab: 'brief', batch: t.id })}>
                    制作指令
                    <ArrowRight />
                  </Button>
                  <Downloads id={t.id} />
                  <Button
                    size="sm"
                    variant="outline"
                    data-act="task"
                    data-val={t.id}
                    onClick={() => open({ kind: 'task', id: t.id })}
                  >
                    查看
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </Section>
      )
    const families = m.families
      .map((f) => ({
        f,
        list: m.assets.filter((a) => a.family === f.name && a.status !== 'deleted'),
      }))
      .filter((g) => g.list.length)
    return (
      <Section
        title="工作总览"
        action={
          <div className="flex items-center gap-2">
            {reload}
            {create}
          </div>
        }
      >
        <Overview m={m} go={go} info={info} batch={batch} />
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-lg font-semibold">
            素材家族{' '}
            <span className="ml-1 text-sm font-normal text-muted-foreground">
              {families.length}
            </span>
          </h3>
          <Button variant="ghost" size="sm" onClick={() => go('library')}>
            全部素材 · {m.assets.length}
            <ArrowRight />
          </Button>
        </div>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-[repeat(auto-fill,minmax(295px,1fr))] sm:gap-5">
          {families.map(({ f, list }) => {
            const selected = f.refs.flatMap((r) =>
              list.filter(
                (a) =>
                  !a.pending &&
                  a.status !== 'superseded' &&
                  r.fingerprint === a.fingerprint &&
                  a.id === r.id,
              ),
            )
            const items = (
              selected.length
                ? selected
                : list.filter((a) => !a.pending && a.type === '图片' && a.status !== 'superseded')
            ).slice(0, 3)
            return (
              <Card
                key={f.name}
                className="family relative min-w-0 gap-0 overflow-hidden py-0 shadow-xs transition-shadow hover:shadow-md"
              >
                <div
                  className={cn(
                    'relative aspect-[2.3] min-h-0 overflow-hidden bg-muted',
                    previewFor(m.adapter).dark(f.name, true) && 'bg-muted-foreground/50',
                  )}
                >
                  <div className="absolute inset-2 flex items-center justify-evenly gap-1 sm:inset-4">
                    {items.map((a) => (
                      <img
                        key={a.id}
                        src={media(a)}
                        alt=""
                        loading="lazy"
                        className="h-full w-[27%] object-contain only:w-3/4"
                      />
                    ))}
                    {!items.length && (
                      <span className="text-xl font-medium text-muted-foreground">
                        {list[0].type}
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 px-3 py-3 sm:px-4">
                  <h3 className="text-sm font-semibold">{f.name}</h3>
                  <span className="text-xs text-muted-foreground">
                    {list.length} 项 ·{' '}
                    {f.stale ? '待复核' : selected.length ? selected.length + ' 参考' : '自动选样'}
                  </span>
                </div>
                <Button
                  className="absolute inset-0 h-full w-full rounded-xl hover:bg-foreground/5 focus-visible:ring-inset"
                  data-act="openGroup"
                  data-val={f.name}
                  variant="ghost"
                  aria-label={f.name}
                  onClick={() => go('library', { family: f.name })}
                />
              </Card>
            )
          })}
        </div>
      </Section>
    )
  }
  return (
    <TooltipProvider>
      {page !== 'canvas' && page !== 'gallery' && (
        <Navigation active={active} model={model} info={info} go={go} jump={jump} />
      )}
      <main
        className={
          page === 'canvas' || page === 'gallery'
            ? ''
            : cn('mx-auto max-w-[1580px] px-4 pb-20 sm:px-8', page !== 'library' && 'pt-6 sm:pt-8')
        }
      >
        <h1 className="sr-only">素材工作台 · {model?.name}</h1>
        {reference && model && (
          <aside className="flex gap-2 items-center border-b bg-background p-2 text-sm">
            <a
              className="truncate underline"
              target="_blank"
              rel="noreferrer"
              href={'/api/gallery/media?path=' + encodeURIComponent(reference.path)}
            >
              原版参考 · {reference.title}
            </a>
            <Button
              size="sm"
              variant="ghost"
              onClick={() => {
                localStorage.removeItem('gallery.ref.' + model.storageKey)
                pin(undefined)
              }}
            >
              移除参考
            </Button>
          </aside>
        )}
        {error && (
          <Alert>
            <AlertDescription>
              {error}
              <Button variant="outline" onClick={refresh}>
                重试
              </Button>
            </AlertDescription>
          </Alert>
        )}
        {model ? (
          <SampleProject value={model}>{content(model)}</SampleProject>
        ) : (
          !error && <p role="status">加载中</p>
        )}
      </main>
      {panel && model && (
        <Panels
          model={model}
          panel={panel}
          close={() => setPanel(undefined)}
          open={setPanel}
          save={save}
          opener={opener.current}
        />
      )}
    </TooltipProvider>
  )
}
function AuditPanel({
  model: m,
  library,
}: {
  model: Model
  library: (args: Record<string, string>) => void
}) {
  const a = m.audit
  const pending = m.assets.filter((s) => s.pending)
  const groups = Object.entries(Object.groupBy(pending, (s) => s.family)).sort(
    ([, a], [, b]) => b!.length - a!.length,
  )
  const reviews = Object.entries(Object.groupBy(pending, (s) => s.review || '尚无线索'))
  const gradeCount = (grade: string) => m.assets.filter((a) => a.grade === grade).length
  return (
    <div className="space-y-5">
      <p className="text-sm text-muted-foreground" role="status">
        {a.files} 个文件　·　{m.assets.length} 张卡片　·　{gradeCount('code-verified')}{' '}
        项源码核对　·　
        {gradeCount('derived-from-code')} 项代码推导
      </p>
      {m.hasLegacyGallery && (
        <>
          <Card className="gap-4 p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h3 className="font-semibold">旧图鉴未登记 · {a.unlisted.length} 个文件</h3>
              <Button
                size="sm"
                variant="outline"
                data-act="unlisted"
                onClick={() => library({ only: '1' })}
              >
                查看全部
                <ArrowUpRight />
              </Button>
            </div>
            <p className="text-sm text-muted-foreground">
              涉及 {m.assets.filter((s) => s.unlisted).length} 张卡片
            </p>
            {!!pending.length && (
              <div className="flex flex-wrap gap-2">
                {reviews.map(([key, rows]) => (
                  <Button
                    key={key}
                    size="sm"
                    variant="outline"
                    onClick={() => library({ pending: '1', review: key })}
                  >
                    {key}　{rows!.length}
                  </Button>
                ))}
              </div>
            )}
            <div className="flex flex-wrap gap-2">
              {!!pending.length && (
                <Button size="sm" data-act="pending" onClick={() => library({ pending: '1' })}>
                  全部待核对　{pending.length}
                </Button>
              )}
              {groups.map(([family, rows]) => (
                <Button
                  size="sm"
                  variant="secondary"
                  key={family}
                  onClick={() => library({ pending: '1', family })}
                >
                  {family}　{rows!.length}
                </Button>
              ))}
            </div>
          </Card>
          <Card className="gap-4 p-5">
            <h3 className="font-semibold">
              旧路径对应 · {a.moves.length} / {a.missing.length}
            </h3>
            <div className="divide-y">
              {a.moves.map((move) => (
                <div
                  key={move.from}
                  className="flex flex-wrap items-center justify-between gap-2 py-3 text-sm"
                >
                  <div className="min-w-0 space-y-1 wrap-anywhere">
                    <p className="text-muted-foreground">{move.from}</p>
                    <p>{move.to}</p>
                    <p className="text-xs text-muted-foreground">{move.reason}</p>
                  </div>
                  <Button size="sm" variant="outline" onClick={() => library({ id: move.id })}>
                    详情
                    <ArrowRight />
                  </Button>
                </div>
              ))}
            </div>
          </Card>
        </>
      )}
      {(
        [
          ['未对应路径', a.unresolved],
          ['缺失依赖', a.orphan],
          ['引用异常', a.warnings],
        ] as const
      ).map(([name, rows]) => (
        <details className="rounded-xl border p-4 text-sm" key={name} open={!!rows.length}>
          <summary className="cursor-pointer">
            {name} · {rows.length}
          </summary>
          {rows.map((s, i) => (
            <p className="mt-2 wrap-anywhere" key={i}>
              {s}
            </p>
          ))}
        </details>
      ))}
    </div>
  )
}
createRoot(document.getElementById('root')!).render(<Studio />)
