import { useState } from 'react'
import { ArrowUpRight, Download, Check, ChevronRight } from 'lucide-react'
import { Select, SelectTrigger, SelectContent, SelectItem, SelectValue } from './components/select'
import { Button } from './components/button'
import { Card } from './components/card'
import { Alert, AlertDescription } from './components/alert'
import { Dialog, DialogContent, DialogTitle, DialogDescription } from './components/dialog'
import { media, type Model, type Save, type Scene, type Asset } from './types'
import { usePreview } from './adapters'
import { cn } from './utils'

type Go = (key: string, args?: Record<string, string>) => void
export const screen = (s: Scene) => '/screen?id=' + s.hash
function Thumb({ a, go }: { a: Asset; go: Go }) {
  const { dark } = usePreview()
  return (
    <button
      title={a.name}
      aria-label={a.name}
      onClick={() => go('library', { id: a.id })}
      className={cn(
        'grid size-12 shrink-0 place-items-center rounded-lg border bg-muted p-1.5 hover:border-foreground focus-visible:ring-2',
        dark(a.family) && 'bg-muted-foreground/60',
      )}
    >
      <img
        className="size-full min-h-0 object-contain"
        src={media(a)}
        alt={a.name}
        loading="lazy"
      />
    </button>
  )
}
export function Planning({
  model: m,
  params,
  go,
  save,
  rule,
}: {
  model: Model
  params: URLSearchParams
  go: Go
  save: Save
  rule: (name: string) => void
}) {
  const [chosen, setChosen] = useState<string[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(''),
    [confirm, setConfirm] = useState(false)
  const [leads, setLeads] = useState<Record<string, string>>({})
  const assets = new Map(m.assets.map((a) => [a.id, a]))
  const phase = ['hold', 'known', 'rest'].includes(params.get('phase') || '')
    ? params.get('phase')!
    : 'sample'
  const groups = m.groups.filter((g) =>
    phase === 'hold'
      ? g.hold.length
      : phase === 'known'
        ? g.known.length
        : g.ids.length && (phase === 'sample' ? !g.known.length : g.known.length),
  )
  const ids = (g: Model['groups'][number]) =>
    phase === 'hold'
      ? g.hold
      : phase === 'known'
        ? g.known
        : phase === 'rest'
          ? g.ids
          : g.ids.includes(leads[g.key])
            ? [leads[g.key]]
            : g.ids.slice(0, 1)
  const entries = groups.filter((g) => chosen.includes(g.key))
  const selectable = phase === 'sample' || phase === 'rest'
  const available = groups.filter((g) => !m.families.find((f) => f.name === g.family)?.stale)
  const count = (list: typeof groups) => list.reduce((n, g) => n + ids(g).length, 0)
  const scenes = m.proof.scenes.filter((s) =>
    entries.some((g) => ids(g).some((id) => s.ids.includes(id))),
  )
  const submit = async () => {
    setBusy(true)
    setError('')
    try {
      await save({ kind: 'wave', phase, leads, keys: entries.map((g) => g.key) })
    } catch (e) {
      setError(String(e))
      setBusy(false)
    }
  }
  return (
    <>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl font-semibold tracking-tight">分批计划</h2>
        <Button variant="outline" size="sm" asChild>
          <a href="/api/plan" download>
            <Download />
            导出计划
          </a>
        </Button>
      </div>
      <Card className="mb-4 gap-2 p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <strong className="text-sm">
            全局规范 · v{m.global.version} {m.global.approved ? '已确认' : '草案'}
          </strong>
          <Button size="sm" variant="ghost" onClick={() => rule('')}>
            编辑
          </Button>
        </div>
        <p className="text-sm leading-6 text-muted-foreground">{m.global.content}</p>
      </Card>
      <div className="sticky top-(--gallery-nav-height) z-20 mb-2 flex flex-wrap items-center justify-between gap-2 bg-background py-3">
        <div className="flex flex-wrap gap-1">
          {[
            ['sample', '代表件'],
            ['rest', '同组扩展'],
            ['known', '已建单'],
            ['hold', '暂不安排'],
          ].map(([key, label]) => (
            <Button
              key={key}
              data-act="phase"
              data-val={key}
              size="sm"
              variant={phase === key ? 'secondary' : 'ghost'}
              onClick={() => {
                setChosen([])
                go('plan', { phase: key })
              }}
            >
              {label}
            </Button>
          ))}
        </div>
        {selectable && !!available.length && (
          <div className="flex gap-2">
            <Button
              size="sm"
              variant="outline"
              onClick={() =>
                setChosen(entries.length === available.length ? [] : available.map((g) => g.key))
              }
            >
              {entries.length === available.length ? '取消全选' : '全选'}
            </Button>
            <Button
              size="sm"
              data-act="wave"
              disabled={!entries.length}
              onClick={() => {
                setError('')
                setConfirm(true)
              }}
            >
              生成草稿{entries.length ? ' · ' + entries.length : ''}
            </Button>
          </div>
        )}
      </div>
      <p role="status" className="mb-4 text-sm text-muted-foreground">
        {groups.length} 组 · {count(groups)} 项{' '}
        {phase === 'sample' ? ' · 每组先选一件' : phase === 'rest' ? ' · 已有任务单的组' : ''}
      </p>
      {!groups.length && (
        <div className="rounded-xl border border-dashed p-10 text-center text-sm text-muted-foreground">
          暂无匹配分组
        </div>
      )}
      <div className="grid items-start gap-4 md:grid-cols-2 xl:grid-cols-3">
        {groups.map((g) => {
          const checked = chosen.includes(g.key),
            f = m.families.find((f) => f.name === g.family)!
          const list = ids(g)
          const screens = m.proof.scenes.filter((s) => list.some((id) => s.ids.includes(id)))
          return (
            <Card key={g.key} className={cn('min-w-0 gap-3 p-4', checked && 'border-foreground')}>
              <div className="flex items-center gap-3">
                {selectable && (
                  <button
                    type="button"
                    data-act="pickGroup"
                    data-val={g.family}
                    aria-label={'选择' + g.family + g.type}
                    aria-pressed={checked}
                    disabled={f.stale}
                    className={cn(
                      'grid size-6 shrink-0 place-items-center rounded-md border disabled:opacity-40',
                      checked && 'bg-primary text-primary-foreground',
                    )}
                    onClick={() =>
                      setChosen(checked ? chosen.filter((k) => k !== g.key) : [...chosen, g.key])
                    }
                  >
                    {checked && <Check className="size-4" />}
                  </button>
                )}
                <h3 className="min-w-0 flex-1 truncate font-semibold">{g.family}</h3>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => go('library', { family: g.family, type: g.type })}
                >
                  {g.type}
                  <ArrowUpRight />
                </Button>
              </div>
              {selectable ? (
                <>
                  <div className="flex items-center gap-3">
                    <Thumb a={assets.get(list[0])!} go={go} />
                    <div className="min-w-0 flex-1 text-sm">
                      {phase === 'sample' && g.ids.length > 1 ? (
                        <Select
                          value={list[0]}
                          onValueChange={(id) => setLeads({ ...leads, [g.key]: id })}
                        >
                          <SelectTrigger
                            aria-label={g.family + '代表件'}
                            className="w-full min-w-0"
                          >
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {g.ids.map((id) => (
                              <SelectItem key={id} value={id}>
                                {assets.get(id)?.name}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      ) : (
                        <p className="truncate">
                          {assets.get(list[0])!.name}
                          {list.length > 1 ? ' 等 ' + list.length + ' 项' : ''}
                        </p>
                      )}
                      <p className="mt-1 text-xs text-muted-foreground">
                        {phase === 'sample'
                          ? g.ids.length === 1
                            ? '组内仅此一项'
                            : '同组另有 ' + (g.ids.length - 1) + ' 项'
                          : '已建单 ' + g.known.length + ' 项'}
                      </p>
                    </div>
                  </div>
                  <p className="text-sm leading-6 wrap-anywhere">{f.content}</p>
                  {!!screens.length && (
                    <div className="flex flex-wrap gap-1">
                      {screens.map(({ key, name }) => (
                        <Button
                          key={key}
                          size="sm"
                          variant="secondary"
                          className="h-7 px-2 text-xs"
                          onClick={() => go('scenes', { shot: key })}
                        >
                          {name}
                        </Button>
                      ))}
                    </div>
                  )}
                  <div className="flex items-center justify-between gap-2 border-t pt-2">
                    <span className="text-xs text-muted-foreground">
                      {g.blockers.filter((x) => x !== '全局草案').join(' · ') || '家族规范已确认'}
                    </span>
                    <Button size="sm" variant="ghost" onClick={() => rule(g.family)}>
                      规范
                      <ChevronRight />
                    </Button>
                  </div>
                </>
              ) : (
                <p className="text-sm">
                  {list.length} 项 ·{' '}
                  {phase === 'hold' && g.type === '图片' ? '用途或状态待复核' : g.method}
                </p>
              )}
              <details className="text-sm">
                <summary className="cursor-pointer text-muted-foreground">查看清单</summary>
                <div className="mt-2 grid gap-1">
                  {list.map((id) => (
                    <button
                      className="truncate rounded px-2 py-1 text-left hover:bg-muted"
                      key={id}
                      onClick={() => go('library', { id })}
                    >
                      {assets.get(id)?.name}
                    </button>
                  ))}
                </div>
              </details>
            </Card>
          )
        })}
      </div>
      <Dialog open={confirm} onOpenChange={setConfirm}>
        <DialogContent className="max-h-[85dvh] overflow-auto">
          <DialogTitle>
            {phase === 'sample' ? '代表件' : '同组扩展'} · {entries.length} 张草稿
          </DialogTitle>
          <DialogDescription>
            {count(entries)} 项素材 · {scenes.length} 张同屏基线 · 仅作规划
          </DialogDescription>
          {entries.map((g) => (
            <div key={g.key} className="space-y-1 border-t pt-2 text-sm">
              <strong>
                {g.family} · {g.type}
              </strong>
              <p className="wrap-anywhere">
                {ids(g)
                  .map((id) => assets.get(id)?.name)
                  .join('、')}
              </p>
              <p className="text-xs text-muted-foreground">{g.blockers.join(' · ')}</p>
            </div>
          ))}
          {!!scenes.length && (
            <p className="text-sm">联合核对　{scenes.map((s) => s.name).join('、')}</p>
          )}
          {error && (
            <Alert>
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}
          <Button data-act="confirmWave" disabled={busy || !entries.length} onClick={submit}>
            保存草稿
          </Button>
        </DialogContent>
      </Dialog>
    </>
  )
}

export function Scenes({
  model: m,
  params,
  go,
}: {
  model: Model
  params: URLSearchParams
  go: Go
}) {
  const { scenes, status, viewport, build } = m.proof
  const current = scenes.find((s) => s.key === params.get('shot')) || scenes[0]
  if (!current)
    return (
      <div
        role="status"
        className="space-y-3 rounded-xl border border-dashed p-10 text-center text-sm"
      >
        <p>
          {status === 'stale'
            ? '工程已变化，请重新采集'
            : status === 'invalid'
              ? '实景记录不完整，请重新采集'
              : '暂无实景记录'}
        </p>
        {m.canCapture && <code>pnpm run capture</code>}
      </div>
    )
  const items = m.assets.filter((a) => current.ids.includes(a.id))
  const families = Object.entries(Object.groupBy(items, (a) => a.family))
  return (
    <>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-semibold tracking-tight">同屏实景</h2>
        <span className="text-sm text-muted-foreground">
          Web · {viewport?.width} × {viewport?.height} · {scenes.length} 个场景 ·{' '}
          {build?.slice(0, 10)}
        </span>
      </div>
      <div className="mb-5 flex flex-wrap gap-1">
        {scenes.map((s) => (
          <Button
            key={s.key}
            size="sm"
            data-act="shot"
            data-val={s.key}
            variant={s === current ? 'default' : 'ghost'}
            onClick={() => go('scenes', { shot: s.key })}
          >
            {s.name}
          </Button>
        ))}
      </div>
      <div className="grid items-start gap-6 md:grid-cols-[minmax(260px,1fr)_2fr]">
        <div className="grid justify-items-center rounded-xl border bg-muted p-3 md:sticky md:top-[calc(var(--gallery-nav-height)+1rem)]">
          <a href={screen(current)} target="_blank" rel="noreferrer">
            <img
              className="max-h-[68dvh] w-auto rounded-lg object-contain"
              alt={current.name}
              src={screen(current)}
            />
          </a>
        </div>
        <div className="min-w-0">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-semibold">
              {current.name} · {items.length} 项
            </h3>
            <Button
              size="sm"
              variant="outline"
              onClick={() => go('library', { shot: current.key })}
            >
              查看图鉴
              <ArrowUpRight />
            </Button>
          </div>
          <p className="my-3 text-xs text-muted-foreground">
            按活动绘制节点记录，包含浮层下方的素材。
          </p>
          {families.map(([name, list]) => (
            <section key={name} className="space-y-2 border-t py-3">
              <h4 className="text-sm font-medium">
                {name} · {list!.length}
              </h4>
              <div className="flex flex-wrap gap-2">
                {list!.map((a) => (
                  <Thumb key={a.id} a={a} go={go} />
                ))}
              </div>
            </section>
          ))}
        </div>
      </div>
    </>
  )
}
