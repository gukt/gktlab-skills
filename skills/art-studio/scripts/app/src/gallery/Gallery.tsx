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
} from 'lucide-react'
import { Button } from '../ui/button'
import { Dialog, DialogContent, DialogTitle, DialogDescription } from '../ui/dialog'
import type { Asset, Detail, Relation, Result } from './model'

const base = '/api/gallery/'
const media = (path: string) => base + 'media?path=' + encodeURIComponent(path)
const field = 'h-9 rounded-md border bg-background px-3 shadow-xs min-w-0'
const tabs = { media: '素材', all: '全部对象', play: '试玩', gaps: '缺口', saved: '收藏' }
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
        className="w-full h-full max-h-[52dvh] object-contain"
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
  if (/\.(wav|mp3|ogg)$/i.test(path))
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
  refresh,
}: {
  data: Detail
  select: (id: string) => void
  actions?: Actions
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
            <Preview key={path} path={path} full />
          </div>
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
          {actions?.(a)}
        </section>
        <section className="min-w-0">
          <div className="text-muted-foreground mb-3">
            来源 · {a.origin} {a.field_status && ' / 字段 ' + a.field_status}
          </div>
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
          <Links title="引用" rows={data.outgoing} select={select} />
          <Links title="被引用" rows={data.incoming} select={select} />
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
export function Gallery({ actions, library }: { actions?: Actions; library?: () => void }) {
  const [params, route] = useState(() => new URLSearchParams(location.search))
  const [result, set] = useState<Result>(),
    [detail, inspect] = useState<Detail>(),
    [error, warn] = useState(''),
    [issue, report] = useState(''),
    [rev, bump] = useState(0)
  const refresh = () => bump((n) => n + 1)
  const tab = params.get('tab') || 'media',
    id = params.get('id'),
    q = params.get('q') || ''
  const filter = new URLSearchParams(params)
  filter.delete('id')
  const query = filter.toString()
  function change(patch: Record<string, string>, replace = false) {
    const next = new URLSearchParams(params)
    for (const [k, v] of Object.entries(patch))
      if (v) next.set(k, v)
      else next.delete(k)
    history[replace ? 'replaceState' : 'pushState'](null, '', '?' + next)
    route(next)
  }
  useEffect(() => {
    const pop = () => route(new URLSearchParams(location.search))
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
  const reset = (t = tab) => change({ tab: t, q: '', n: '', type: '', origin: '', id: '' })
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
      <div className={library ? 'bg-background' : 'sticky top-0 z-20 bg-background'}>
        <header className="flex items-center justify-between gap-1 border-b min-h-14 sm:grid sm:grid-cols-[1fr_auto_1fr]">
          {library ? (
            <Button
              variant="outline"
              size="sm"
              className="hidden sm:inline-flex justify-self-start"
              onClick={library}
            >
              工程素材
            </Button>
          ) : (
            <strong className="hidden sm:block text-base">{result?.project}</strong>
          )}
          <nav className="flex gap-0.5 mx-auto">
            {Object.entries(tabs).map(([k, label]) =>
              k === 'play' && result && !result.play ? null : (
                <Button
                  key={k}
                  size="sm"
                  variant={tab === k ? 'default' : 'ghost'}
                  className="px-2 sm:px-4"
                  aria-pressed={tab === k}
                  onClick={() => reset(k)}
                >
                  {label}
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
              placeholder="搜索名称、ID、标签或笔记"
              value={q}
              onChange={(e) => change({ q: e.target.value, n: '' }, true)}
            />
          </label>
          {(['type', 'origin'] as const).map((k) => (
            <select
              key={k}
              aria-label={k === 'type' ? '类型' : '来源'}
              className={field + ' flex-1 sm:max-w-52'}
              value={params.get(k) || ''}
              onChange={(e) => change({ [k]: e.target.value, n: '' })}
            >
              <option value="">{k === 'type' ? '全部类型' : '全部来源'}</option>
              {k === 'type'
                ? result?.types.map((t) => (
                    <option key={t.type} value={t.type}>
                      {t.type} · {t.n}
                    </option>
                  ))
                : result?.origins.map((o) => <option key={o}>{o}</option>)}
            </select>
          ))}
          <Button className="ml-auto" aria-label="重置" variant="ghost" onClick={() => reset()}>
            <RotateCcw />
            <span className="hidden sm:inline">重置</span>
          </Button>
        </div>
      </div>
      {tab === 'saved' && (
        <label className="flex gap-2 items-center py-3">
          <Upload size={16} />
          导入 bitlife-saved{' '}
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
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-[repeat(auto-fill,minmax(164px,1fr))] sm:gap-5">
            {result.items.map((a) => (
              <button
                key={a.id}
                data-entry={a.id}
                className="min-w-0 text-left group"
                onClick={() => select(a.id)}
              >
                <div
                  className={
                    'relative flex items-center justify-center bg-muted rounded-lg overflow-hidden group-hover:ring-1 ring-foreground text-muted-foreground ' +
                    (a.type === '截图' ? 'aspect-[3/4]' : 'aspect-[4/3]')
                  }
                >
                  <Preview path={a.path} />
                  {!!a.star && (
                    <Star className="absolute right-2 top-2 size-4" fill="currentColor" />
                  )}
                </div>
                <p className="truncate font-medium mt-2" title={a.title}>
                  {a.title}
                </p>
                <p className="text-xs text-muted-foreground truncate mt-1">
                  {a.type} · {a.origin}
                </p>
              </button>
            ))}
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
