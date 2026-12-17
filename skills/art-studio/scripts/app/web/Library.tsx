import { useRef, useState } from 'react'
import { Check, ChevronDown, Circle, RotateCcw, Search, SquareCheck, Star, X } from 'lucide-react'
import { Alert, AlertDescription } from './components/alert'
import { Button } from './components/button'
import { Card, CardContent, CardTitle } from './components/card'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/dialog'
import { Input } from './components/input'
import { FilterBar, FilterSelect, ScrollTrigger } from './controls'
import { AssetDetail, Preview, grades, statuses, type LocalEntry } from './AssetDetail'
import { cn } from './utils'
import type { Asset, LibraryProps } from './types'

const pageSize = 24
const available = (a: Asset) => !['deleted', 'superseded', 'void'].includes(a.status)
const unique = (items: string[]) => Array.from(new Set(items)).filter(Boolean)
function readLocal(key: string): Record<string, LocalEntry> {
  try {
    const entries = JSON.parse(localStorage.getItem(key) || '{}')
    if (entries && typeof entries === 'object' && !Array.isArray(entries)) return entries
  } catch {}
  return {}
}

function ScenePicker({
  items,
  selected,
  change,
}: {
  items: string[]
  selected: string[]
  change: (values: string[]) => void
}) {
  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button
          type="button"
          variant="outline"
          aria-label="使用场景"
          className="flex-1 justify-between font-normal sm:flex-none"
        >
          {selected.length ? '场景 · ' + selected.length : '全部场景'}
          <ChevronDown className="opacity-50" />
        </Button>
      </DialogTrigger>
      <DialogContent className="max-h-[82dvh] overflow-y-auto sm:max-w-2xl" aria-describedby={undefined}>
        <DialogHeader>
          <DialogTitle>使用场景</DialogTitle>
        </DialogHeader>
        <div className="flex flex-wrap gap-2">
          <Button size="sm" variant={selected.length ? 'outline' : 'default'} onClick={() => change([])}>
            全部场景
          </Button>
          {items.map((name) => {
            const chosen = selected.includes(name)
            return (
              <Button
                size="sm"
                key={name}
                aria-pressed={chosen}
                className="h-auto max-w-full whitespace-normal wrap-anywhere"
                variant={chosen ? 'default' : 'outline'}
                onClick={() => change(chosen ? selected.filter((s) => s !== name) : [...selected, name])}
              >
                {chosen && <Check />}
                {name}
              </Button>
            )
          })}
        </div>
      </DialogContent>
    </Dialog>
  )
}

export function Library({
  model,
  params,
  navigate,
  save,
  onTask,
  onRule,
  onCompare,
  chosen,
  setChosen,
  visible,
  setVisible,
}: LibraryProps) {
  const get = (key: string) => params.get(key) || ''
  const query = get('q'),
    term = query.trim().toLowerCase()
  const family = get('family'),
    type = get('type'),
    source = get('source'),
    grade = get('grade'),
    status = get('status')
  const only = get('only') === '1',
    pending = get('pending') === '1',
    favorites = get('favorites') === '1'
  const shot = get('shot')
  const frame = model.proof.scenes.find((s) => s.key === shot)
  const scenes = params.getAll('scene')
  const localKey = 'gktlab-art-studio.library.' + model.adapter + '.' + model.storageKey
  const [local, setLocal] = useState(() => readLocal(localKey))
  const [storageError, setStorageError] = useState(false)
  const trigger = useRef<HTMLButtonElement | null>(null)
  const list = model.assets
  const current = list.find((a) => a.id === get('id'))
  const rule = model.families.find((f) => f.name === family)
  const picked = list.filter(
    (a) => chosen.includes(a.id) && available(a) && (!family || family === a.family),
  )
  const currentFamily = picked[0]?.family
  const oldPaths = new Map(model.audit.moves.map((move) => [move.id, move.from]))
  const filtered = list.filter((a) => {
    if (get('review') && (a.review || '尚无线索') !== get('review')) return false
    if (shot && !frame?.ids.includes(a.id)) return false
    if (status ? a.status !== status : a.status === 'deleted') return false
    if (
      (family && a.family !== family) ||
      (type && a.type !== type) ||
      (source && a.source !== source) ||
      (grade && a.grade !== grade)
    )
      return false
    if ((only && !a.unlisted) || (pending && !a.pending) || (favorites && !local[a.id]?.favorite))
      return false
    if (scenes.length && !a.scenes.some((s) => scenes.includes(s))) return false
    if (!term) return true
    return [
      a.name,
      a.id,
      a.family,
      a.usage,
      local[a.id]?.note,
      local[a.id]?.tags,
      oldPaths.get(a.id),
      ...a.scenes,
      ...a.files.flatMap((f) => [f.path, f.uuid]),
      ...a.references.map((r) => r.file),
    ].some((s) => s?.toLowerCase().includes(term))
  })
  const selectable = filtered.filter(available)
  const images = filtered.filter((a) => a.type === '图片')
  function update(id: string, values: LocalEntry) {
    const next = { ...local, [id]: { ...local[id], ...values } }
    setLocal(next)
    try {
      localStorage.setItem(localKey, JSON.stringify(next))
      setStorageError(false)
    } catch {
      setStorageError(true)
    }
  }
  function reset(next: URLSearchParams) {
    next.set('page', 'library')
    setVisible(pageSize)
    navigate(next, true)
    window.scrollTo(0, 0)
  }
  function change(key: string, value: string | string[]) {
    const next = new URLSearchParams(params)
    next.delete(key)
    if (Array.isArray(value)) value.forEach((v) => next.append(key, v))
    else if (value) next.set(key, value)
    if (key === 'family') setChosen([])
    reset(next)
  }
  function show(id: string, replace = true) {
    const next = new URLSearchParams(params)
    if (id) next.set('id', id)
    else next.delete('id')
    navigate(next, replace)
  }
  const options = (
    key: 'type' | 'source' | 'grade' | 'status',
    labels?: Record<string, string>,
  ): [string, string][] =>
    unique([...list.map((a) => a[key]), get(key)]).map((s) => [s, labels?.[s] || s])
  return (
    <>
      <FilterBar>
        <div className="relative w-full sm:min-w-52 sm:flex-1">
          <Search className="pointer-events-none absolute top-2.5 left-3 size-4 text-muted-foreground" />
          <Input
            id="query"
            type="search"
            className="pl-9"
            aria-label="搜索"
            placeholder="搜索名称、路径、场景或笔记"
            value={query}
            onChange={(e) => change('q', e.target.value)}
          />
        </div>
        <FilterSelect
          label="素材家族"
          all="全部家族"
          value={family}
          options={model.families.map((f) => [f.name, f.name])}
          onChange={(v) => change('family', v)}
        />
        <FilterSelect
          label="素材类型"
          all="全部类型"
          value={type}
          options={options('type')}
          onChange={(v) => change('type', v)}
        />
        <ScenePicker
          items={unique([...list.flatMap((a) => a.scenes), ...scenes])}
          selected={scenes}
          change={(v) => change('scene', v)}
        />
        <FilterSelect
          label="来源"
          all="全部来源"
          value={source}
          options={options('source')}
          onChange={(v) => change('source', v)}
        />
        <FilterSelect
          label="证据等级"
          all="证据等级"
          value={grade}
          options={options('grade', grades)}
          onChange={(v) => change('grade', v)}
        />
        <FilterSelect
          label="使用状态"
          all="使用状态"
          value={status}
          options={options('status', statuses)}
          onChange={(v) => change('status', v)}
        />
        <Button
          type="button"
          size="icon"
          variant={favorites ? 'secondary' : 'outline'}
          aria-label="只看收藏"
          aria-pressed={favorites}
          title="只看收藏"
          onClick={() => change('favorites', favorites ? '' : '1')}
        >
          <Star className={favorites ? 'fill-current' : ''} />
        </Button>
        <Button
          type="button"
          size="icon"
          variant="ghost"
          aria-label="重置筛选"
          title="重置筛选"
          onClick={() => {
            setChosen([])
            reset(new URLSearchParams())
          }}
        >
          <RotateCcw />
        </Button>
      </FilterBar>

      <div className="mt-5 mb-4 flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
        <p role="status" id="count">
          共 {filtered.length} 项
        </p>
        {(shot || only || pending) && (
          <Button
            size="xs"
            variant="secondary"
            onClick={() => {
              const next = new URLSearchParams(params)
              next.delete('only')
              next.delete('shot')
              next.delete('review')
              next.delete('pending')
              reset(next)
            }}
          >
            {get('review')
              ? get('review')
              : shot
                ? frame?.name || '实景已变化'
                : pending
                  ? '待核对引用'
                  : '旧图鉴未登记'}
            <X />
          </Button>
        )}
        {scenes.map((s) => (
          <Button
            key={s}
            size="xs"
            variant="secondary"
            onClick={() =>
              change(
                'scene',
                scenes.filter((v) => v !== s),
              )
            }
          >
            {s}
            <X />
          </Button>
        ))}
        {rule && (
          <div className="ml-auto flex flex-wrap gap-2 text-foreground">
            <Button variant="ghost" size="sm" onClick={() => onRule(rule.name)}>
              家族规范 v{rule.version}
              {rule.stale ? ' · 待复核' : rule.approved ? '' : ' · 草案'}
            </Button>
            {images.length > 0 && (
              <Button variant="outline" size="sm" data-act="compare" onClick={() => onCompare(images)}>
                同组对照
              </Button>
            )}
            <Button
              variant="outline"
              size="sm"
              data-act="chooseAll"
              disabled={!selectable.length}
              onClick={() => setChosen(selectable.map((a) => a.id))}
            >
              全选筛选结果{selectable.length !== filtered.length && ' · ' + selectable.length}
            </Button>
          </div>
        )}
      </div>
      {storageError && (
        <Alert>
          <AlertDescription>本机存储不可用，收藏与笔记暂时保留在本页。</AlertDescription>
        </Alert>
      )}
      {get('id') && !current && (
        <Alert>
          <AlertDescription>找不到该素材</AlertDescription>
          <Button variant="ghost" onClick={() => show('')}>
            关闭
          </Button>
        </Alert>
      )}
      {!filtered.length ? (
        <Card className="items-center border-dashed py-16 text-sm text-muted-foreground shadow-none">
          没有匹配结果
        </Card>
      ) : (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-[repeat(auto-fill,minmax(174px,1fr))] sm:gap-4">
          {filtered.slice(0, visible).map((a) => {
            const chosenHere = chosen.includes(a.id)
            const favorite = !!local[a.id]?.favorite
            const incompatible = !!currentFamily && currentFamily !== a.family
            const meta = [
              a.type === '动画套件' ? a.files.length + ' 个文件' : a.size?.join(' × ') || a.type,
              a.status === 'void' || a.status === 'superseded'
                ? statuses[a.status]
                : a.grade === 'derived-from-code'
                  ? grades[a.grade]
                  : a.source,
            ]
            return (
              <Card
                key={a.id}
                className={cn(
                  'tile relative min-w-0 gap-0 overflow-hidden py-0 shadow-xs',
                  chosenHere && 'border-foreground ring-1 ring-foreground',
                )}
              >
                <Preview key={a.fingerprint} asset={a} />
                <CardContent className="min-w-0 px-3 py-2.5">
                  <CardTitle className="truncate text-sm font-medium">{a.name}</CardTitle>
                  <p className="mt-1 truncate text-xs text-muted-foreground">{meta.join(' · ')}</p>
                </CardContent>
                <Button
                  variant="ghost"
                  aria-label={'查看' + a.name}
                  title={a.name}
                  data-act="detail"
                  data-val={a.id}
                  className="absolute inset-0 size-full rounded-xl p-0 hover:bg-foreground/5 focus-visible:ring-foreground focus-visible:ring-inset"
                  onClick={(e) => {
                    trigger.current = e.currentTarget
                    show(a.id, false)
                  }}
                />
                <Button
                  size="icon-sm"
                  variant={chosenHere ? 'default' : 'outline'}
                  aria-label={'选择' + a.name}
                  aria-pressed={chosenHere}
                  className={cn('absolute top-2 left-2', !chosenHere && 'bg-background/85')}
                  disabled={incompatible || !available(a)}
                  title={incompatible ? '每批仅限同家族' : '选择' + a.name}
                  onClick={() =>
                    setChosen(
                      chosenHere
                        ? chosen.filter((id) => id !== a.id)
                        : [...picked.map((x) => x.id), a.id],
                    )
                  }
                >
                  {chosenHere ? <SquareCheck /> : <Circle />}
                </Button>
                <Button
                  size="icon-sm"
                  variant="outline"
                  className="absolute top-2 right-2 bg-background/85"
                  data-act="favorite"
                  aria-label={'收藏' + a.name}
                  aria-pressed={favorite}
                  title={'收藏' + a.name}
                  onClick={() => update(a.id, { favorite: !favorite })}
                >
                  <Star className={favorite ? 'fill-current' : ''} />
                </Button>
              </Card>
            )
          })}
        </div>
      )}
      {filtered.length > visible && <ScrollTrigger onVisible={() => setVisible((n) => n + pageSize)} />}
      {picked.length > 0 && (
        <div className="sticky bottom-3 z-20 mx-auto mt-4 flex w-fit max-w-full items-center gap-2 rounded-xl border bg-background p-2 pl-4 text-sm shadow-sm">
          <span className="min-w-0 truncate font-medium">
            {currentFamily} · 已选 {picked.length}
          </span>
          <Button variant="ghost" size="sm" data-act="clear" onClick={() => setChosen([])}>
            清空
          </Button>
          <Button size="sm" data-act="make" onClick={() => onTask(picked.map((a) => a.id))}>
            生成任务单
          </Button>
        </div>
      )}
      <Dialog
        open={!!current}
        onOpenChange={(open) => {
          if (!open) show('')
        }}
      >
        <DialogContent
          className="max-h-[90dvh] overflow-y-auto sm:max-w-5xl"
          onCloseAutoFocus={(e) => {
            e.preventDefault()
            trigger.current?.focus({ preventScroll: true })
          }}
        >
          {current && (
            <AssetDetail
              key={current.id}
              asset={current}
              model={model}
              save={save}
              local={local[current.id] || {}}
              update={(values) => update(current.id, values)}
              open={(id) => show(id)}
              done={() => {
                setChosen([])
                show('')
              }}
            />
          )}
        </DialogContent>
      </Dialog>
    </>
  )
}
