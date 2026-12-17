import { useEffect, useState, type ReactNode } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  FileBox,
  FileText,
  Music,
  Search,
  Star,
  RotateCcw,
  Film,
  Upload,
  SlidersHorizontal,
  Play,
} from 'lucide-react'
import { Button } from '../ui/button'
import { Dialog, DialogContent, DialogTitle, DialogDescription } from '../ui/dialog'
import type { Asset, Detail, Relation, Result } from './model'

const base = '/api/gallery/'
const media = (path: string) => base + 'media?path=' + encodeURIComponent(path)
const field = 'h-9 rounded-md border bg-background px-3 shadow-xs min-w-0'
const tabs = {
  featured: '精选',
  media: '素材',
  package: '原包',
  archive: '归档',
  levels: '关卡',
  all: '全部对象',
  play: '试玩',
  saved: '收藏',
  gaps: '缺口',
}
const labels: Record<string, string> = {
  level: '关卡',
  type: '类型',
  origin: '来源',
  category: '素材类别',
  status: '状态',
  grade: '证据',
  batch: '批次',
  device_group: '设备',
  tier: '分级',
  asset_status: '素材状态',
  kind: '媒体',
}
const more = [
  'category',
  'origin',
  'grade',
  'device_group',
  'tier',
  'batch',
  'asset_status',
  'kind',
]
async function importAtlas(storage: string) {
  // Read only the configured legacy origin. Keep the user's original notes intact.
  const key = storage === 'ms.atlas.' ? 'studio.imported.ms.atlas' : 'studio.imported.' + storage
  if (localStorage.getItem(key)) return
  const records = Object.create(null)
  for (const k of Object.keys(localStorage)) {
    if (!k.startsWith(storage)) continue
    try {
      if (storage === 'colony-flow.gallery.' && k.startsWith(storage + 'note.')) {
        const id = k.slice(storage.length + 5)
        records[id] = { ...records[id], note: localStorage.getItem(k) }
        continue
      }
      const v = JSON.parse(localStorage.getItem(k)!)
      if (
        Array.isArray(v) &&
        [
          'meowdoku-art-selection-v1',
          'colony-flow.gallery.asset-favorites',
          'colony-flow.gallery.extracted-favorites',
        ].includes(k)
      ) {
        for (const id of v) if (typeof id === 'string') records[id] = { ...records[id], star: true }
        continue
      }
      if (storage !== 'ms.atlas.') continue
      if (!v || typeof v !== 'object' || Array.isArray(v)) continue
      records[k.slice(9)] = {
        star: !!v.star,
        tags: String(v.tags ?? ''),
        note: String(v.notes ?? v.note ?? ''),
      }
    } catch {
      continue
    }
  }
  if (!Object.keys(records).length) return
  const r = await api('import', records)
  localStorage.setItem(key, JSON.stringify(r))
  return r
}
function readParams() {
  const p = new URLSearchParams(location.search)
  const scenes = [...p.getAll('scene'), ...p.getAll('scenes')].join(',')
  if (scenes) p.set('scene', scenes)
  p.delete('scenes')
  if (!p.has('tab')) {
    const mode = p.get('mode')
    if (mode) p.set('tab', mode === 'favorites' ? 'saved' : mode)
    else if (p.get('kind') === 'asset') p.set('tab', 'media')
  }
  p.delete('mode')
  return p
}
async function api(name: string, data?: unknown) {
  const response = await fetch(
    base + name,
    data
      ? {
          method: 'POST',
          body: JSON.stringify(data),
          headers: { 'Content-Type': 'application/json' },
        }
      : {},
  )
  const result = await response.json()
  if (!response.ok) throw Error(result.error || '请求失败')
  return result
}
function TextPreview({ path }: { path: string }) {
  const [text, set] = useState('读取中…')
  useEffect(() => {
    const ctrl = new AbortController()
    fetch(media(path), { signal: ctrl.signal })
      .then(async (r) => {
        if (!r.ok) throw Error()
        const content = await r.text()
        try {
          return JSON.stringify(JSON.parse(content), null, 2)
        } catch {
          return content
        }
      })
      .then((s) => set(s.slice(0, 80000) + (s.length > 80000 ? '…' : '')))
      .catch(() => set('文件缺失或读取失败'))
    return () => ctrl.abort()
  }, [path])
  return (
    <pre className="w-full overflow-auto max-h-96 whitespace-pre-wrap break-all text-xs p-3">
      {text}
    </pre>
  )
}
function Preview({ path, full = false }: { path: string; full?: boolean }) {
  const [error, fail] = useState(false)
  if (error) return <span>媒体缺失或格式不支持</span>
  const src = media(path),
    onError = () => fail(true)
  if (/\.(png|jpe?g|webp|gif)$/i.test(path))
    return (
      <img
        className={
          full ? 'w-full h-full max-h-[52dvh] object-contain' : 'w-full h-full object-contain'
        }
        loading="lazy"
        alt=""
        src={src}
        onError={onError}
      />
    )
  if (/\.(mp4|webm)$/i.test(path))
    return full ? (
      <video className="w-full max-h-[52dvh]" controls playsInline src={src} onError={onError} />
    ) : (
      <Film />
    )
  if (/\.(wav|mp3|ogg|m4a|flac)$/i.test(path))
    return full ? <audio controls className="w-full" src={src} onError={onError} /> : <Music />
  if (/\.(txt|tsv|jsonl?|json.gz|shader)$/i.test(path))
    return full ? <TextPreview path={path} /> : <FileText />
  return full ? <span>暂无预览</span> : <FileBox />
}
function Links({
  title,
  rows,
  select,
}: {
  title: string
  rows: Relation[]
  select: (id: string) => void
}) {
  const [limit, set] = useState(20)
  return (
    <details className="border-t py-3">
      <summary>
        {title} · {new Set(rows.map((r) => r.id)).size} 个对象 / {rows.length} 条
      </summary>
      {rows.slice(0, limit).map((r, i) => (
        <button
          className="block text-left w-full hover:bg-muted py-2"
          key={i}
          onClick={() => select(r.id)}
        >
          <span className="underline">{r.id}</span>
          <small className="block text-muted-foreground">
            {r.evidence} · {r.field} {r.occurrences && '× ' + r.occurrences}
          </small>
        </button>
      ))}
      {limit < rows.length && (
        <Button variant="outline" onClick={() => set(limit + 50)}>
          更多
        </Button>
      )}
    </details>
  )
}
type Actions = (item: Asset) => ReactNode
function Inspector({
  data,
  select,
  actions,
  sample,
  refresh,
}: {
  data: Detail
  select: (id: string) => void
  actions?: Actions
  sample?: Actions
  refresh: () => void
}) {
  const { item: a, annotation } = data
  const [mark, set] = useState(annotation),
    [message, say] = useState(''),
    [path, show] = useState(a.path)
  async function save() {
    try {
      await api('save', { [a.id]: mark })
      say('已保存')
      refresh()
    } catch (e) {
      say(String(e))
    }
  }
  return (
    <>
      <DialogTitle className="pr-7">{a.title}</DialogTitle>
      <DialogDescription>
        {a.type} · {a.id}
      </DialogDescription>
      <div className="grid min-w-0 gap-5 md:grid-cols-2 text-sm">
        <section className="min-w-0 space-y-3">
          <div className="flex min-h-44 items-center justify-center rounded-lg bg-muted overflow-hidden">
            {(path === a.path && sample?.(a)) || <Preview key={path} path={path} full />}
          </div>
          {a.before && (
            <div className="rounded-lg bg-muted p-2">
              <p>原版对照</p>
              <Preview path={a.before} full />
            </div>
          )}
          {a.trigger && <p>{a.trigger}</p>}
          {a.note && <p>{a.note}</p>}
          {a.category && <p>{a.category}</p>}
          {a.recordKind === 'material' && a.category && (
            <Button
              variant="outline"
              onClick={async () => {
                try {
                  const r = await api('family', { family: a.category })
                  set({ ...mark, star: true })
                  say('已收藏同家族 ' + r.added + ' 项')
                  refresh()
                } catch (e) {
                  say(String(e))
                }
              }}
            >
              收藏整个家族
            </Button>
          )}
          {!!data.related?.length && (
            <div className="flex gap-2 flex-wrap">
              同关记录
              {data.related.map((x) => (
                <Button key={x.id} variant="outline" onClick={() => select(x.id)}>
                  {x.title}
                </Button>
              ))}
            </div>
          )}
          {path && (
            <a
              className="block underline text-xs"
              href={media(path)}
              target="_blank"
              rel="noreferrer"
            >
              {path}
            </a>
          )}
          <div className="flex gap-2 flex-wrap">
            {[
              ...new Set([
                a.path,
                a.field_path,
                a.raw_path,
                ...(a.outputs || []).map((x) => x.path),
              ]),
            ].map(
              (p) =>
                p && (
                  <Button
                    key={p}
                    variant={p === path ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => show(p)}
                  >
                    {p === a.field_path
                      ? '字段'
                      : p === a.raw_path
                        ? '原始文件'
                        : p === a.path
                          ? '预览'
                          : p.split('/').pop()}
                  </Button>
                ),
            )}
          </div>
          {a.path && actions?.(a)}
        </section>
        <section className="min-w-0">
          <div className="text-muted-foreground mb-3">
            来源 · {a.origin} {a.field_status && ' / 字段 ' + a.field_status}
          </div>
          {a.action && (
            <div className="rounded-lg bg-muted p-3 mb-3">
              <p className="font-medium">
                {[a.level && '第 ' + a.level + ' 关', ...(a.scenes || [])]
                  .filter(Boolean)
                  .join(' · ')}
              </p>
              <p>{a.action}</p>
            </div>
          )}
          {a.errors?.map((s, i) => (
            <p key={i} className="mb-2">
              {s}
            </p>
          ))}
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              aria-pressed={!!mark.star}
              onClick={() => {
                set({ ...mark, star: !mark.star })
                say('待保存')
              }}
            >
              <Star fill={mark.star ? 'currentColor' : 'none'} />
              收藏
            </Button>
            <input
              className={field + ' flex-1'}
              placeholder="标签"
              value={mark.tags || ''}
              onChange={(e) => {
                set({ ...mark, tags: e.target.value })
                say('待保存')
              }}
            />
          </div>
          <textarea
            className="w-full border rounded-md p-3 mt-2"
            rows={2}
            placeholder="笔记"
            value={mark.note || ''}
            onChange={(e) => {
              set({ ...mark, note: e.target.value })
              say('待保存')
            }}
          />
          <div className="flex gap-3 items-center my-3">
            <Button size="sm" onClick={save}>
              保存标注
            </Button>
            <small role="status">{message}</small>
          </div>
          {a.recordKind === 'capture' && data.outgoing.length ? (
            <div className="flex flex-wrap items-center gap-1">
              <span className="text-muted-foreground">关联记录</span>
              {data.outgoing.map((r) => (
                <Button key={r.id} size="sm" variant="outline" onClick={() => select(r.id)}>
                  {r.id}
                </Button>
              ))}
            </div>
          ) : (
            <>
              <Links title="引用" rows={data.outgoing} select={select} />
              <Links title="被引用" rows={data.incoming} select={select} />
            </>
          )}
          {data.usage.map((r, i) => (
            <p key={i}>
              {r.scene} · {r.evidence} · {r.confidence} · {r.source_path}
            </p>
          ))}
          <details className="border-t py-3">
            <summary>属性与来源</summary>
            <pre className="whitespace-pre-wrap break-all text-xs mt-3">
              {JSON.stringify(a, null, 2)}
            </pre>
          </details>
        </section>
      </div>
    </>
  )
}
export function Gallery({
  actions,
  library,
  sample,
}: {
  sample?: Actions
  actions?: Actions
  library?: () => void
}) {
  const [params, route] = useState(readParams)
  const [expanded, expand] = useState(false)
  const [notice, notify] = useState('')
  const [playing, play] = useState('')

  const [result, set] = useState<Result>(),
    [detail, inspect] = useState<Detail>(),
    [error, warn] = useState(''),
    [issue, report] = useState(''),
    [rev, bump] = useState(0)
  const refresh = () => bump((n) => n + 1)
  useEffect(() => {
    if (result?.importAtlas)
      importAtlas(result.importAtlas)
        .then((r) => {
          if (r) {
            notify('旧图鉴标注已导入 ' + r.added + ' 条，跳过 ' + r.skipped + ' 条')
            refresh()
          }
        })
        .catch(() => notify('无法导入旧标注，原浏览器记录仍保留'))
  }, [result?.project, result?.importAtlas])
  const curated = !!result?.curated
  const tab = params.get('tab') || (curated ? 'featured' : 'media'),
    id = params.get('id'),
    q = params.get('q') || ''
  const filter = new URLSearchParams(params)
  filter.delete('id')
  const query = filter.toString()
  function change(patch: Record<string, string>, replace = false) {
    play('')
    const next = new URLSearchParams(params)
    for (const [k, v] of Object.entries(patch))
      if (v) next.set(k, v)
      else next.delete(k)
    history[replace ? 'replaceState' : 'pushState'](null, '', '?' + next)
    route(next)
  }
  useEffect(() => {
    const pop = () => route(readParams())
    window.addEventListener('popstate', pop)
    window.addEventListener('focus', refresh)
    return () => {
      window.removeEventListener('popstate', pop)
      window.removeEventListener('focus', refresh)
    }
  }, [])
  useEffect(() => {
    let live = true
    warn('')
    const timer = setTimeout(
      () =>
        api('list?' + query)
          .then((r) => {
            if (live) set(r)
          })
          .catch((e) => {
            if (live) warn(String(e))
          }),
      q ? 160 : 0,
    )
    return () => {
      live = false
      clearTimeout(timer)
    }
  }, [query, rev])
  useEffect(() => {
    let live = true
    inspect(undefined)
    report('')
    if (id)
      api('detail?id=' + encodeURIComponent(id))
        .then((r) => {
          if (live) inspect(r)
        })
        .catch((e) => {
          if (live) report(String(e))
        })
    return () => {
      live = false
    }
  }, [id])
  const reset = (t = tab) => {
    expand(false)
    play('')
    change({
      ...Object.fromEntries([...params.keys()].filter((k) => k !== 'page').map((k) => [k, ''])),
      tab: t,
    })
  }
  const scenes = params.get('scene')?.split(',').filter(Boolean) || []
  const count = more.filter((k) => params.get(k)).length
  const dropdown = (k: string) => {
    const options =
      k === 'type'
        ? result?.types.map((t) => t.type)
        : k === 'origin'
          ? result?.origins
          : result?.facets?.[k]
    if (k === 'level' && options && options.length > 500)
      return (
        <input
          key={k}
          className={field + ' w-28 text-sm'}
          type="number"
          min="1"
          placeholder="跳转关卡"
          aria-label="关卡"
          value={params.get(k) || ''}
          onChange={(e) => change({ level: e.target.value, n: '' })}
        />
      )
    if (!options?.length && !params.get(k)) return null
    return (
      <select
        key={k}
        aria-label={labels[k]}
        className={
          field +
          ' flex-1 max-w-48 text-xs sm:text-sm max-sm:px-1 ' +
          (params.get(k) ? 'border-foreground' : '')
        }
        value={params.get(k) || ''}
        onChange={(e) => change({ [k]: e.target.value, n: '' })}
      >
        <option value="">全部{labels[k]}</option>
        {options?.map((v) => (
          <option key={v} value={v}>
            {k === 'level'
              ? '第 ' + v + ' 关'
              : (
                  {
                    replaced: '已替换',
                    unchanged: '未替换',
                    new: '新增',
                    partial: '部分',
                    active: '有效',
                    superseded: '已替代',
                    asset: '素材',
                    page: '截图',
                    video: '视频',
                    observed: '实机观察',
                    'code-verified': '代码验证',
                  } as Record<string, string>
                )[v] || v}
          </option>
        ))}
      </select>
    )
  }
  const select = (id: string) => change({ id })
  const page = result?.page || 1,
    pages = Math.max(1, Math.ceil((result?.total || 0) / 36))
  const pager = (
    <div className="flex items-center gap-2">
      <Button
        aria-label="上一页"
        size="icon"
        variant="outline"
        disabled={page <= 1}
        onClick={() => {
          change({ n: String(page - 1) })
          scrollTo(0, 0)
        }}
      >
        <ArrowLeft />
      </Button>
      {page} / {pages}
      <Button
        aria-label="下一页"
        size="icon"
        variant="outline"
        disabled={page >= pages}
        onClick={() => {
          change({ n: String(page + 1) })
          scrollTo(0, 0)
        }}
      >
        <ArrowRight />
      </Button>
    </div>
  )
  return (
    <div className="mx-auto max-w-[1580px] text-sm px-3 sm:px-6 pb-12">
      <div className="sticky top-0 z-30 bg-background">
        <header className="flex items-center justify-between gap-1 border-b min-h-14 sm:grid sm:grid-cols-[1fr_auto_1fr]">
          <div className="flex gap-3 items-center min-w-0">
            {library && (
              <Button
                variant="outline"
                size="sm"
                aria-label="返回工程素材"
                className="px-2"
                onClick={library}
              >
                <ArrowLeft />
                <span className="hidden sm:inline">工作台</span>
              </Button>
            )}
            <strong className="hidden sm:block truncate text-base">{result?.project}</strong>
          </div>
          <nav className="flex gap-0.5 mx-auto overflow-x-auto max-w-full">
            {Object.entries(tabs).map(([k, label]) =>
              (k === 'archive' && !result?.sections?.includes('archive')) ||
              (k === 'levels' && !result?.sections?.includes('level')) ||
              (k === 'package' && !result?.sections?.includes('object')) ||
              (k === 'featured' && !curated) ||
              (k === 'play' && result && !result.play) ? null : (
                <Button
                  key={k}
                  size="sm"
                  variant={tab === k ? 'default' : 'ghost'}
                  className="px-1.5 text-xs sm:text-sm sm:px-4 transition-none"
                  aria-pressed={tab === k}
                  onClick={() => reset(k)}
                >
                  {curated && k === 'all' ? '全部' : label}
                </Button>
              ),
            )}
          </nav>
          <span className="hidden sm:block text-right text-muted-foreground text-xs">
            {result?.build}
          </span>
        </header>
        <div className="flex flex-wrap gap-2 py-3 border-b">
          <label className="relative basis-full sm:flex-1 sm:max-w-sm">
            <Search className="absolute top-2.5 left-3 size-4 text-muted-foreground" />
            <input
              type="search"
              aria-label="搜索"
              className={field + ' w-full pl-9'}
              placeholder="搜索图鉴 · 名称、ID、标签或笔记"
              value={q}
              onChange={(e) => change({ q: e.target.value, n: '' }, true)}
            />
          </label>
          {dropdown('level')}
          {dropdown('type')}
          {dropdown('status')}
          <Button
            variant={expanded || count ? 'secondary' : 'outline'}
            size="icon"
            aria-label="更多筛选"
            aria-expanded={expanded}
            onClick={() => expand(!expanded)}
            className="relative"
          >
            <SlidersHorizontal />
            {!!count && (
              <span className="absolute -right-1 -top-1 rounded-full bg-foreground text-background text-[10px] px-1">
                {count}
              </span>
            )}
          </Button>
          <Button className="ml-auto" aria-label="重置" variant="ghost" onClick={() => reset()}>
            <RotateCcw />
            <span className="hidden sm:inline">重置</span>
          </Button>
          {expanded && (
            <div className="basis-full flex flex-wrap gap-2 [&>select]:min-w-32">
              {more.map(dropdown)}
            </div>
          )}
          {!!result?.facets?.scene?.length && (
            <div className="basis-full flex gap-1 overflow-x-auto py-1 items-center [scrollbar-width:thin]">
              {['', ...result.facets.scene].map((v) => (
                <Button
                  key={v}
                  aria-pressed={v ? scenes.includes(v) : !scenes.length}
                  className="rounded-full px-3 h-7 text-xs font-normal"
                  variant={(v ? scenes.includes(v) : !scenes.length) ? 'default' : 'secondary'}
                  onClick={() =>
                    change({
                      scene: v
                        ? (scenes.includes(v)
                            ? scenes.filter((x) => x !== v)
                            : [...scenes, v]
                          ).join(',')
                        : '',
                      n: '',
                    })
                  }
                >
                  {v || '全部场景'}
                </Button>
              ))}
            </div>
          )}
        </div>
      </div>
      {tab === 'saved' && result?.sections?.includes('archive') && (
        <Button
          variant="outline"
          onClick={async () => {
            const rows = await api('selection')
            const csv = [
              'ID,名称,类型,路径',
              ...rows.map((row: Record<string, string>) =>
                Object.values(row)
                  .map((v) => '"' + v.replace(/^[=+@-]/, "'$&").replaceAll('"', '""') + '"')
                  .join(','),
              ),
            ].join('\r\n')
            const a = document.createElement('a')
            a.href = URL.createObjectURL(new Blob(['\ufeff' + csv], { type: 'text/csv' }))
            a.download = '替换清单.csv'
            a.click()
            setTimeout(() => URL.revokeObjectURL(a.href), 1000)
          }}
        >
          导出工程素材替换清单
        </Button>
      )}
      {tab === 'saved' && (
        <label className="flex gap-2 items-center py-3">
          <Upload size={16} />
          导入标注 JSON{' '}
          <input
            type="file"
            accept=".json"
            className="min-w-0 flex-1"
            onChange={async (e) => {
              const f = e.target.files?.[0]
              if (!f) return
              try {
                const r = await api('import', JSON.parse(await f.text()))
                alert('已导入 ' + r.added + '，跳过 ' + r.skipped)
                refresh()
              } catch (e) {
                alert(String(e))
              }
            }}
          />
        </label>
      )}
      {notice && (
        <p role="status" className="py-2 text-muted-foreground">
          {notice}
        </p>
      )}
      {error ? (
        <Button variant="outline" onClick={refresh}>
          {error} · 重试
        </Button>
      ) : !result ? (
        <p>加载中…</p>
      ) : (
        <>
          <div className="flex justify-between items-center py-3 text-muted-foreground">
            <span role="status">共 {result.total.toLocaleString()} 项</span>
            {pager}
          </div>
          {!result.total && <p className="py-16 text-center text-muted-foreground">没有匹配结果</p>}
          <div
            className={
              tab === 'gaps'
                ? 'grid gap-3 md:grid-cols-2'
                : 'grid grid-cols-2 gap-3 sm:grid-cols-[repeat(auto-fill,minmax(164px,1fr))] sm:gap-5'
            }
          >
            {result.items.map((a) =>
              tab === 'gaps' ? (
                <button
                  key={a.id}
                  data-entry={a.id}
                  className="rounded-xl border text-left p-4 hover:bg-muted"
                  onClick={() => select(a.id)}
                >
                  <span className="text-muted-foreground text-xs">
                    {a.status || a.type} · {a.id}
                  </span>
                  <p className="mt-1 break-words">{a.title}</p>
                </button>
              ) : (
                <article key={a.id} className="min-w-0 group relative">
                  <button
                    aria-label={a.title}
                    data-entry={a.id}
                    className="absolute inset-0 z-10 rounded-xl focus-visible:ring-2"
                    onClick={() => select(a.id)}
                  />
                  <div
                    className={
                      'relative flex items-center justify-center bg-muted rounded-lg overflow-hidden group-hover:ring-1 ring-foreground text-muted-foreground ' +
                      (a.poster || a.type === '截图' || tab === 'levels'
                        ? 'aspect-[554/1200]'
                        : 'aspect-[4/3]')
                    }
                  >
                    {playing === a.id ? (
                      <video
                        className="relative z-20 w-full h-full"
                        controls
                        autoPlay
                        playsInline
                        src={media(a.path)}
                        onEnded={() => play('')}
                      />
                    ) : (
                      <>
                        {sample?.(a) ?? <Preview path={a.poster || a.path} />}
                        {a.poster && (
                          <button
                            aria-label={'播放 ' + a.id}
                            className="absolute z-20 bg-black/65 text-white rounded-full p-3 hover:bg-black/80"
                            onClick={() => play(a.id)}
                          >
                            <Play size={20} fill="currentColor" />
                          </button>
                        )}
                      </>
                    )}
                    {a.level && (
                      <span className="absolute left-2 bottom-2 rounded-md px-2 py-1 text-xs bg-black/65 text-white">
                        第 {a.level} 关
                      </span>
                    )}
                    {!!a.star && (
                      <Star className="absolute right-2 top-2 size-4" fill="currentColor" />
                    )}
                  </div>
                  <p className="truncate font-medium mt-2" title={a.title}>
                    {a.title}
                  </p>
                  <p className="text-xs text-muted-foreground truncate mt-1">
                    {a.level || a.poster
                      ? [a.id, a.type, ...(a.scenes || [])].join(' · ')
                      : a.type + ' · ' + a.origin}
                  </p>
                </article>
              ),
            )}
          </div>
          {pages > 1 && <div className="flex justify-center py-6">{pager}</div>}
        </>
      )}
      <Dialog
        open={!!id}
        onOpenChange={(open) => {
          if (!open) change({ id: '' }, true)
        }}
      >
        <DialogContent className="max-h-[90dvh] overflow-y-auto sm:max-w-5xl grid-cols-[minmax(0,1fr)] p-4 sm:p-6">
          {detail ? (
            <Inspector
              key={detail.item.id}
              data={detail}
              select={select}
              sample={sample}
              actions={actions}
              refresh={refresh}
            />
          ) : (
            <>
              <DialogTitle>条目详情</DialogTitle>
              <DialogDescription>{issue || '读取中…'}</DialogDescription>
            </>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
