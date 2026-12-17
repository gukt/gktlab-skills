import { useRef, useEffect, useState, type ReactNode } from 'react'
import {
  Check,
  ChevronRight,
  FileImage,
  CircleAlert,
  Upload,
  Copy,
  ArrowUpRight,
  Download,
  RefreshCw,
  Trash2,
  ArrowRight,
  Pause,
  Play,
  Plus,
} from 'lucide-react'
import { Button } from './components/button'
import { Card } from './components/card'
import { Input } from './components/input'
import { Alert, AlertDescription } from './components/alert'
import { Select, SelectTrigger, SelectContent, SelectItem, SelectValue } from './components/select'
import { media, type Model, type Asset } from './types'
import { cn } from './utils'
type Ref = { id: string; name: string; role: string; note: string; hash: string }
type Style = {
  family: string
  version: number
  approved: boolean
  fields: Record<string, string>
  refs: Ref[]
}
type Brief = {
  target: Ref
  family: string
  size: number[]
  prompt: string
  inputHash: string
  refs: Ref[]
  blockers: string[]
  canTest: boolean
  batch: string
  scenes: { name: string; hash: string }[]
}
type Measure = {
  width: number
  height: number
  coverage: number
  margins: number[] | null
  light: number
  contrast: number
  soft: number
  rgb: number[]
}
type Result = {
  verdict: string
  errors: string[]
  warnings: string[]
  base: Measure
  candidate: Measure
  overlap: number | null
  palette: number
  identical: boolean
}
export type Job = {
  id: string
  created: string
  brief: Brief
  status: string
  mode: string
  model: string
  parentId?: string
  attempts: number
  elapsed: number
  output: string
  cost: number | null
  currency?: string
  stale: boolean
  qa?: Result
  decision?: string
  params: { variant: number; instruction: string }
  events: { at: string; note: string; status: string }[]
  vision?: {
    model: string
    status: string
    note?: string
    requestId: string
    cost?: number
    currency?: string
  }
  receipt?: string
}
export type State = {
  atlases: {
    name: string
    id: string
    regions: number
    skels: number
    atlases: number
    errors: string[]
  }[]
  styles: Style[]
  defaults: Record<string, string>
  roles: string[]
  baselines: { family: string; name: string; hash: string; version: number }[]
  briefs: Brief[]
  queue: Job[]
  revision: number
  token: string
  paused: boolean
  agentPath: string
}
export type Act = (a: Record<string, unknown>, after?: () => void) => Promise<void>
type Go = (key: string, args?: Record<string, string>) => void
const statuses: Record<string, string> = {
  waiting: '待领取',
  claimed: '会话处理中',
  pending: '等待中',
  running: '执行中',
  unknown: '回执待核对',
  cancelled: '已取消',
  failed: '失败',
  done: '已完成',
}
const modes: Record<string, string> = {
  session: '当前会话',
  baseline: '原图演练',
  import: '导入',
  edit: '编辑',
  generate: '生成',
}
const tabs: Record<string, string> = {
  brief: '制作指令',
  style: '美术规范',
  queue: '执行队列',
  review: '评审墙',
}
export const picture = (id: string) => '/candidate?id=' + id
const muted = 'text-xs text-muted-foreground'
const box = 'min-w-0 gap-3 p-4 sm:p-5'
const row = 'flex flex-wrap items-center gap-2'
function Pick({
  value,
  label,
  items,
  onChange,
}: {
  value: string
  label: string
  items: string[][]
  onChange: (v: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className="max-w-full min-w-0">
        <SelectValue placeholder={label} />
      </SelectTrigger>
      <SelectContent>
        {items.map(([id, name]) => (
          <SelectItem key={id} value={id}>
            {name}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
function Source({
  image,
  alt,
  filter = '',
  small = false,
}: {
  image: string
  alt: string
  filter?: string
  small?: boolean
}) {
  return (
    <div
      className="grid aspect-square min-w-0 place-items-center overflow-hidden rounded-lg border bg-muted"
      style={{
        backgroundImage: 'repeating-conic-gradient(#80808018 0% 25%, transparent 0% 50%)',
        backgroundSize: '16px 16px',
      }}
    >
      <img
        loading="lazy"
        src={image}
        alt={alt}
        className={cn('min-h-0 object-contain', small ? 'size-8' : 'size-full p-2')}
        style={{ filter }}
      />
    </div>
  )
}
const png = (a: Asset) =>
  a.type === '图片' &&
  a.path.endsWith('.png') &&
  !a.pending &&
  !['void', 'deleted', 'superseded'].includes(a.status)
export function StyleEditor({
  m,
  d,
  act,
  family,
  setFamily,
}: {
  m: Model
  d: State
  act: Act
  family: string
  setFamily: (s: string) => void
}) {
  const history = d.styles.filter((s) => s.family === family),
    current = history.at(-1)
  const global = d.styles.findLast((s) => !s.family)?.fields || d.defaults
  const [refs, setRefs] = useState<Ref[]>(current?.refs || [])
  const [fields, setFields] = useState<Record<string, string>>(
    current?.fields || (family ? {} : d.defaults),
  )
  const [master, setMaster] = useState('')
  const [source, setSource] = useState('')
  const images = m.assets.filter(png),
    base = d.baselines.find((b) => b.family === family)
  const choices = images
    .filter((a) => !refs.some((r) => r.id === a.id))
    .map((a) => [a.id, a.family + ' · ' + a.name])
  const members = images.filter((a) => a.family === family)
  const patch = (i: number, fields: Partial<Ref>) =>
    setRefs(refs.map((r, n) => (i === n ? { ...r, ...fields } : r)))
  return (
    <div className="space-y-4">
      <div className={row}>
        <Pick
          value={family || '_all'}
          label="规范层级"
          items={[['_all', '全局'], ...m.families.map((f) => [f.name, f.name])]}
          onChange={(v) => setFamily(v === '_all' ? '' : v)}
        />
        <span className={muted}>
          v{current?.version || 0} · {current?.approved ? '已确认' : '草案'}
          {family ? ' · 留空继承全局' : ''}
        </span>
      </div>
      <form
        className="grid items-start gap-4 lg:grid-cols-[1.2fr_1fr]"
        onSubmit={(e) => {
          e.preventDefault()
          const approved = new FormData(e.currentTarget).has('approved')
          void act({ kind: 'style', family, fields, refs, approved })
        }}
      >
        <Card className={box}>
          <h3 className="font-semibold">画面要求</h3>
          {Object.keys(d.defaults).map((k) => (
            <label key={k} className="grid gap-2 text-sm sm:grid-cols-[4em_1fr] sm:items-center">
              {k}
              <textarea
                className="resize-y rounded-md border bg-background p-2 text-sm shadow-xs"
                rows={2}
                maxLength={600}
                required={!family}
                placeholder={global[k]}
                value={fields[k] || ''}
                onChange={(e) => setFields({ ...fields, [k]: e.target.value })}
              />
            </label>
          ))}
          {family && <p className={muted}>禁止项始终叠加全局要求。</p>}
        </Card>
        <div className="min-w-0 space-y-4">
          <Card className={box}>
            <h3 className="font-semibold">参考图 · {refs.length} / 12</h3>
            {refs.map((r, i) => {
              const a = images.find((a) => a.id === r.id)
              return (
                <div
                  className="grid grid-cols-[64px_minmax(0,1fr)] items-center gap-3 border-t pt-3"
                  key={r.id}
                >
                  {a ? <Source image={media(a)} alt={a.name} /> : <span className={muted}>需重选</span>}
                  <div className="min-w-0 space-y-2">
                    <div className={row}>
                      <span className="min-w-0 flex-1 truncate text-sm">{r.name}</span>
                      <Pick
                        label="参考职责"
                        value={r.role}
                        items={d.roles.map((r) => [r, r])}
                        onChange={(role) => patch(i, { role })}
                      />
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon-sm"
                        aria-label="移除参考"
                        onClick={() => setRefs(refs.filter((x) => x.id !== r.id))}
                      >
                        <Trash2 />
                      </Button>
                    </div>
                    <Input
                      placeholder="借鉴或避免的特征"
                      maxLength={200}
                      value={r.note}
                      onChange={(e) => patch(i, { note: e.target.value })}
                    />
                  </div>
                </div>
              )
            })}
            {refs.length < 12 && (
              <div className={row}>
                <Pick value={source} label="选择参考图" items={choices} onChange={setSource} />
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  disabled={!source}
                  onClick={() => {
                    const a = images.find((a) => a.id === source)!
                    setRefs([
                      ...refs,
                      { id: a.id, name: a.name, role: family ? '家族' : '全局', note: '', hash: '' },
                    ])
                    setSource('')
                  }}
                >
                  <Plus />
                  添加
                </Button>
              </div>
            )}
            <div className="flex flex-wrap items-center justify-between gap-3 border-t pt-3">
              <label className="flex items-center gap-2 text-sm">
                <input className="accent-foreground" type="checkbox" name="approved" />
                确认本版
              </label>
              <Button data-act="saveArt" type="submit">
                保存新版本
              </Button>
            </div>
            {history.length > 0 && (
              <details className="text-sm">
                <summary className="cursor-pointer">历史版本</summary>
                {history
                  .slice()
                  .reverse()
                  .map((s) => (
                    <details key={s.version} className="mt-2 rounded-md border p-2">
                      <summary>
                        v{s.version} · {s.approved ? '已确认' : '草案'}
                      </summary>
                      {Object.entries(s.fields).map(([k, v]) => (
                        <p key={k}>
                          {k}　{v}
                        </p>
                      ))}
                      {s.refs.map((r) => (
                        <p key={r.id}>
                          {r.role} · {r.name}　{r.note}
                        </p>
                      ))}
                    </details>
                  ))}
              </details>
            )}
          </Card>
          {family && !!members.length && (
            <Card className={box}>
              <h3 className="font-semibold">家族代表件</h3>
              {base && (
                <div className={row}>
                  <img className="size-12 object-contain" src={picture(base.hash)} />
                  {base.name} · v{base.version}
                </div>
              )}
              <div className={row}>
                <Pick
                  value={master}
                  label="选择现用代表件"
                  items={members.map((a) => [a.id, a.name])}
                  onChange={setMaster}
                />
                <Button
                  type="button"
                  disabled={!master}
                  variant="outline"
                  onClick={() => void act({ kind: 'master', target: master })}
                >
                  冻结现用版本
                </Button>
              </div>
              <p className={muted}>冻结前请确认全局、家族与美术规范。变更规范后需重新冻结。</p>
            </Card>
          )}
        </div>
      </form>
    </div>
  )
}
export function readImage(file: File) {
  return new Promise<string>((ok, fail) => {
    const r = new FileReader()
    r.onerror = () => fail(Error('文件读取失败'))
    r.onload = () => ok(String(r.result).split(',')[1])
    r.readAsDataURL(file)
  })
}
function Briefs({
  m,
  d,
  batch,
  go,
  act,
  queue,
  onRule,
  rebuild,
}: {
  m: Model
  d: State
  batch: string
  go: Go
  act: Act
  queue: () => void
  onRule: (name: string) => void
  rebuild: () => void
}) {
  const task = m.tasks.find((t) => t.id === batch)
  const storageKey = 'brief:' + m.storageKey + ':' + batch + ':' + task?.created
  const initial = { focus: '', count: '1', instruction: '', all: true }
  const [draft, setDraft] = useState<typeof initial>(() => {
    try {
      return { ...initial, ...JSON.parse(sessionStorage.getItem(storageKey) || '{}') }
    } catch {
      return initial
    }
  })
  const { focus, count, instruction, all } = draft
  function patch(values: Partial<typeof initial>) {
    const next = { ...draft, ...values }
    setDraft(next)
    try {
      sessionStorage.setItem(storageKey, JSON.stringify(next))
    } catch {}
  }
  const [uploadError, setUploadError] = useState('')
  const file = useRef<HTMLInputElement>(null)
  const selected = d.briefs.find((b) => b.target.id === focus) || d.briefs[0]
  if (!selected || !task)
    return (
      <Card className="items-center border-dashed p-8 shadow-none">
        <p>还没有可制作的批次</p>
        <Button onClick={() => go('tasks')}>
          查看批次任务 <ArrowRight />
        </Button>
      </Card>
    )
  const targets = all ? d.briefs : [selected],
    ids = targets.map((b) => b.target.id)
  const can = targets.every((b) => b.canTest)
  const blockers = [...new Set(targets.flatMap((b) => b.blockers))]
  const family = m.families.find((f) => f.name === selected.family)
  const global = d.styles.findLast((s) => !s.family),
    local = d.styles.findLast((s) => s.family === selected.family)
  const style = (name = '') => go('production', { tab: 'style', family: name, batch, from: 'brief' })
  const actions: { label: string; run: () => void }[] = []
  if (!m.global.approved) actions.push({ label: '全局规范', run: () => onRule('') })
  if (family && (!family.approved || family.stale))
    actions.push({ label: '家族规范', run: () => onRule(family.name) })
  if (!global?.approved || blockers.some((x) => x.includes('参考需复核')))
    actions.push({ label: '全局美术规范', run: () => style() })
  if ((local && !local.approved) || blockers.some((x) => x.includes('参考需复核')))
    actions.push({ label: '家族美术规范', run: () => style(selected.family) })
  if (blockers.includes('扩展前需冻结代表件'))
    actions.push({ label: '冻结代表件', run: () => style(selected.family) })
  if (task.stale || task.status === '已归档') actions.push({ label: '按当前规范重新建单', run: rebuild })
  const images = new Map(
    m.assets
      .filter((a) => a.status !== 'deleted' && ['图片', '动画套件'].includes(a.type))
      .map((a) => [a.id, a]),
  )
  const multi = d.briefs.length > 1
  const index = d.briefs.indexOf(selected)
  const refs = selected.refs.filter(
    (r) => r.role !== '家族' || !d.briefs.some((b) => b.target.id === r.id),
  )
  const countJobs = ids.length * Number(count)
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Pick
          label="选择批次"
          value={batch}
          items={m.tasks.map((t) => [t.id, t.id + ' · ' + t.title])}
          onChange={(v) => go('production', { tab: 'brief', batch: v })}
        />
        <Button asChild variant="outline" size="sm">
          <a href={'/api/production?download=1&batch=' + encodeURIComponent(batch)} download>
            <Download />
            导出指令
          </a>
        </Button>
      </div>
      <div className="grid min-w-0 items-start gap-5 lg:grid-cols-[minmax(0,1fr)_minmax(340px,30%)]">
        <Card className={cn(box, 'shadow-xs')}>
          <div className="flex items-center justify-between gap-2">
            <h3 className="font-semibold">{selected.family}</h3>
            <span className={muted}>
              {d.briefs.length} 项 · {selected.size?.join(' × ') || '仅规划'} {selected.size && 'px'}
            </span>
          </div>
          <div className="grid max-h-[44dvh] grid-cols-3 gap-2 overflow-y-auto p-1 sm:grid-cols-[repeat(auto-fit,minmax(140px,1fr))] sm:gap-3">
            {d.briefs.map((b, i) => {
              const a = images.get(b.target.id)
              return (
                <button
                  key={b.target.id}
                  type="button"
                  aria-pressed={selected === b}
                  aria-label={'查看' + b.target.name}
                  className={cn(
                    'group relative min-w-0 overflow-hidden rounded-xl border bg-muted/60 transition-colors hover:bg-muted',
                    selected === b
                      ? 'border-foreground ring-1 ring-foreground'
                      : 'border-transparent hover:border-ring',
                  )}
                  onClick={() => patch({ focus: b.target.id, all: false })}
                  onKeyDown={(e) => {
                    if (!['ArrowLeft', 'ArrowRight'].includes(e.key)) return
                    e.preventDefault()
                    const next =
                      (i + (e.key === 'ArrowLeft' ? -1 : 1) + d.briefs.length) % d.briefs.length
                    ;(e.currentTarget.parentElement?.children[next] as HTMLButtonElement)?.focus()
                    patch({ focus: d.briefs[next].target.id, all: false })
                  }}
                >
                  <div className="grid aspect-square max-h-52 place-items-center p-3 sm:p-5">
                    {a ? (
                      <img alt="" src={media(a)} className="size-full min-h-0 object-contain" />
                    ) : (
                      <FileImage className="text-muted-foreground" />
                    )}
                  </div>
                  <div className="flex items-center justify-center gap-1 bg-background px-1 py-2 text-xs sm:text-sm">
                    {(all || selected === b) && <Check className="size-3.5 shrink-0" />}
                    <span className="truncate">{b.target.name}</span>
                  </div>
                </button>
              )
            })}
          </div>
          <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
            <h3 className="text-sm font-semibold">
              {selected.target.name}{' '}
              <span className="ml-1 text-xs font-normal text-muted-foreground">
                {index + 1} / {d.briefs.length}
              </span>
            </h3>
            <div className={row}>
              {selected.scenes.map((s) => (
                <a
                  key={s.hash}
                  href={'/screen?id=' + s.hash}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:underline"
                >
                  {s.name}
                  <ArrowUpRight className="size-3" />
                </a>
              ))}
            </div>
          </div>
          <p className="text-sm leading-6 text-muted-foreground">{task.goal}</p>
          {!!refs.length && (
            <div className={row}>
              {refs.map((r, i) => {
                const a = images.get(r.id)
                return (
                  a && (
                    <a
                      key={i}
                      className="flex items-center gap-2 rounded-md border py-1 pr-3 pl-1 text-xs hover:bg-muted"
                      target="_blank"
                      rel="noreferrer"
                      href={r.role === '已冻结代表件' ? picture(r.hash) : media(a)}
                    >
                      <img
                        alt=""
                        className="size-8 object-contain"
                        src={r.role === '已冻结代表件' ? picture(r.hash) : media(a)}
                      />
                      {r.role} · {r.name}
                    </a>
                  )
                )
              })}
            </div>
          )}
          <details className="border-t pt-3 text-sm">
            <summary className="font-medium">完整制作要求 · {selected.target.name}</summary>
            <p className="my-3 leading-7 whitespace-pre-wrap">{selected.prompt}</p>
            <p className={muted}>输入摘要　{selected.inputHash.slice(0, 14)}</p>
          </details>
        </Card>
        <Card
          className={cn(box, 'shadow-xs lg:sticky lg:top-[calc(var(--gallery-nav-height)+1.25rem)]')}
        >
          <h3 className="font-semibold">执行范围</h3>
          {multi && (
            <div className="grid grid-cols-2 gap-1 rounded-lg bg-muted p-1">
              {[true, false].map((flag) => (
                <Button
                  size="sm"
                  key={String(flag)}
                  aria-pressed={all === flag}
                  variant="ghost"
                  className={cn(
                    'min-w-0 px-1',
                    all === flag
                      ? 'bg-background shadow-sm hover:bg-background'
                      : 'text-muted-foreground',
                  )}
                  onClick={() => patch({ all: flag })}
                >
                  <span className="truncate">
                    {flag ? '整批 · ' + d.briefs.length + ' 项' : '仅「' + selected.target.name + '」'}
                  </span>
                </Button>
              ))}
            </div>
          )}
          {blockers.length > 0 ? (
            <div className="space-y-2">
              <p className="flex items-center gap-2 text-sm font-medium">
                <CircleAlert className="size-4 shrink-0" />
                {blockers.join(' · ')}
              </p>
              <div className="divide-y rounded-lg border">
                {actions.map((item) => (
                  <button
                    className="flex w-full items-center justify-between gap-1 px-3 py-2.5 text-left text-sm hover:bg-muted"
                    key={item.label}
                    onClick={item.run}
                  >
                    {item.label}
                    <ChevronRight className="size-4 text-muted-foreground" />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <>
              <div className="flex items-center justify-between gap-2 text-sm">
                每项候选
                <Pick
                  label="候选数量"
                  value={count}
                  onChange={(v) => patch({ count: v })}
                  items={['1', '2', '3', '4'].map((n) => [n, n + ' 张'])}
                />
              </div>
              <Input
                aria-label="本轮补充要求"
                maxLength={1000}
                placeholder="本轮补充要求（可选）"
                value={instruction}
                onChange={(e) => patch({ instruction: e.target.value })}
              />
              <Button
                data-act="enqueue"
                onClick={() =>
                  void act(
                    { kind: 'enqueue', batch, ids, mode: 'session', count: Number(count), instruction },
                    queue,
                  )
                }
              >
                加入会话队列 · {countJobs} 张<ArrowRight />
              </Button>
            </>
          )}
          <div className="grid gap-2 border-t pt-3">
            <Button
              data-act="simulate"
              variant="secondary"
              disabled={!can}
              onClick={() => void act({ kind: 'enqueue', mode: 'baseline', batch, ids }, queue)}
            >
              原图演练 · {ids.length} 项<ArrowRight />
            </Button>
            <Button
              variant="outline"
              className="min-w-0"
              disabled={!selected.canTest}
              onClick={() => file.current?.click()}
            >
              <Upload />
              <span className="truncate">导入「{selected.target.name}」候选 PNG</span>
            </Button>
            <input
              hidden
              ref={file}
              aria-label="导入候选"
              type="file"
              accept="image/png"
              disabled={!selected.canTest}
              onChange={async (e) => {
                const img = e.target.files?.[0]
                e.target.value = ''
                if (!img) return
                setUploadError('')
                try {
                  if (img.size > 8388608) throw Error('图片不得超过 8 MiB')
                  const image = await readImage(img)
                  await act(
                    { kind: 'enqueue', mode: 'import', batch, ids: [selected.target.id], image },
                    queue,
                  )
                } catch (e) {
                  setUploadError(String(e))
                }
              }}
            />
            {uploadError && (
              <p role="alert" className="text-sm">
                {uploadError}
              </p>
            )}
          </div>
        </Card>
      </div>
    </div>
  )
}
export function CopyInstruction({
  d,
  items,
  review = false,
  small = false,
}: {
  d: State
  items: Job[]
  review?: boolean
  small?: boolean
}) {
  const [copied, setCopied] = useState(false),
    [fallback, setFallback] = useState('')
  const cli = "node '" + d.agentPath.replaceAll("'", "'\\''") + "' --port " + location.port
  const ids = items.map((j) => j.id).join(' ')
  const message = review
    ? '请在当前会话执行 ' +
      cli +
      ' review ' +
      ids +
      '，查看原图、候选和参考，根据制作要求复核并用 ' +
      cli +
      ' note ' +
      ids +
      ' <inputHash> "意见" 回传。只写复核意见，保留人工决定。'
    : '请使用当前会话自带的生图能力，依次处理这些任务 ' +
      ids +
      '。每次只领取一项，运行 ' +
      cli +
      ' take <任务ID>，查看 source、references 和可选的 previous，按 prompt、params 和 size 制作透明 PNG。把候选存入临时目录后执行 ' +
      cli +
      ' submit <任务ID> <claim> <PNG绝对路径>。无法完成请执行 ' +
      cli +
      ' release <任务ID> <claim> 并说明原因。只处理以上任务，不改动游戏文件，不替我通过评审。'
  return (
    <>
      <Button
        size="sm"
        variant={small || review ? 'outline' : 'default'}
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(message)
            setCopied(true)
            setTimeout(() => setCopied(false), 2500)
          } catch {
            setFallback(message)
          }
        }}
      >
        {copied ? <Check /> : <Copy />}
        {copied
          ? '已复制，粘贴到当前会话'
          : review
            ? '复制复核指令'
            : small
              ? '复制单项指令'
              : '复制会话指令 · ' + items.length + ' 项'}
      </Button>
      {fallback && (
        <textarea
          aria-label="会话指令"
          className="w-full rounded border p-2 text-sm"
          readOnly
          autoFocus
          onFocus={(e) => e.target.select()}
          value={fallback}
        />
      )}
    </>
  )
}
function Timeline({ j }: { j: Job }) {
  return (
    <details className="text-sm">
      <summary className="cursor-pointer">记录 · {j.events.length}</summary>
      <p className="mt-2 font-mono text-xs wrap-anywhere">
        {j.id} {j.receipt}
      </p>
      {j.events.map((e, i) => (
        <p key={i} className="mt-1 text-xs wrap-anywhere">
          {new Date(e.at).toLocaleString('zh-CN')} · {statuses[e.status] || e.status}　{e.note}
        </p>
      ))}
    </details>
  )
}
export function Queue({
  d,
  act,
  open,
  params,
  go,
}: {
  d: State
  act: Act
  open: (job: Job) => void
  params: URLSearchParams
  go: Go
}) {
  const [scope, setScope] = useState(params.get('scope') || 'all')
  const [batch, setBatch] = useState(params.has('only') ? params.get('batch') || 'all' : 'all')
  const active = (j: Job) => ['waiting', 'claimed', 'pending', 'running'].includes(j.status)
  const issue = (j: Job) =>
    j.status === 'failed' ||
    (j.decision === '退回' && !d.queue.some((k) => k.parentId === j.id && k.status !== 'cancelled'))
  const batches = [...new Set(d.queue.map((j) => j.brief.batch))]
  const jobs = d.queue.filter((j) => batch === 'all' || j.brief.batch === batch)
  const filtered = jobs.filter(
    (j) =>
      scope === 'all' ||
      (scope === 'active' ? active(j) : scope === 'issues' ? issue(j) : j.status === scope),
  )
  const ready = filtered.filter((j) => j.status === 'waiting' && !j.stale)
  return (
    <div className="space-y-4">
      <div className={row}>
        <Pick
          label="队列批次"
          items={[
            ['all', '全部批次'],
            ...[...new Set([...batches, ...(batch === 'all' ? [] : [batch])])].map((b) => [b, b]),
          ]}
          value={batch}
          onChange={setBatch}
        />
        <Pick
          label="队列状态"
          items={[
            ['all', '全部状态'],
            ['active', '队列中'],
            ['waiting', '待领取'],
            ['issues', '需处理'],
            ['done', '已完成'],
            ['cancelled', '已取消'],
          ]}
          value={scope}
          onChange={setScope}
        />
        <span className={muted}>
          {jobs.length} 项 · {jobs.filter((j) => j.status === 'done').length} 已完成
        </span>
        <Button
          className="ml-auto"
          size="sm"
          variant="outline"
          data-act="pauseQueue"
          onClick={() => void act({ kind: 'pause', paused: !d.paused })}
        >
          {d.paused ? (
            <>
              <Play />
              继续队列
            </>
          ) : (
            <>
              <Pause />
              暂停调度
            </>
          )}
        </Button>
      </div>
      {d.paused ? (
        <p role="status" className="rounded-lg bg-muted p-4 text-sm">
          已暂停领取新任务，已领取的任务仍可回传。
        </p>
      ) : (
        ready.length > 0 && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border p-4 shadow-xs">
            <div>
              <h3 className="font-medium">等待当前会话领取</h3>
              <p className="mt-1 text-sm text-muted-foreground">
                将指令粘贴到当前会话，候选图回传后在评审墙查看。
              </p>
            </div>
            {new Set(ready.map((j) => j.brief.batch)).size === 1 ? (
              <CopyInstruction d={d} items={ready} />
            ) : (
              <span className="text-sm">选择一个批次后复制指令</span>
            )}
          </div>
        )
      )}
      <div className="divide-y rounded-xl border">
        {!filtered.length && (
          <div className="grid justify-items-center gap-3 p-10 text-sm text-muted-foreground">
            暂无{scope === 'issues' ? '需处理的' : ''}任务
            <Button
              size="sm"
              variant="outline"
              onClick={() => go('production', { tab: 'brief', batch: params.get('batch') || '' })}
            >
              查看制作指令
              <ArrowRight />
            </Button>
          </div>
        )}
        {filtered.map((j) => (
          <div key={j.id} className="flex flex-wrap items-center gap-x-4 gap-y-2 p-4">
            <img
              src={picture(j.brief.target.hash)}
              alt=""
              className="size-12 rounded-lg bg-muted object-contain p-1"
            />
            <div className="min-w-28 flex-1">
              <h3 className="text-sm font-medium">
                {j.brief.target.name} · {j.brief.batch}
                {j.stale ? ' · 需复核' : ''}
              </h3>
              <p className={muted}>
                {modes[j.mode]}
                {j.mode !== 'baseline' ? ' · 候选 ' + j.params.variant : ''} ·{' '}
                {new Date(j.created).toLocaleString('zh-CN')}
              </p>
            </div>
            <span className="text-sm">
              {statuses[j.status]} {j.decision || j.qa?.verdict}
            </span>
            {j.qa && (
              <Button size="sm" variant="outline" onClick={() => open(j)}>
                {j.decision === '退回' ? '查看返工' : '查看对照'}
              </Button>
            )}
            {!d.paused && !j.stale && j.status === 'waiting' && ready.length > 1 && (
              <CopyInstruction small d={d} items={[j]} />
            )}
            {['pending', 'waiting', 'claimed'].includes(j.status) && (
              <Button
                size="sm"
                variant="outline"
                onClick={() => {
                  if (
                    j.status !== 'claimed' ||
                    confirm('此项正在制作，取消后无法回传本次结果。确认取消？')
                  )
                    void act({ kind: 'cancel', id: j.id })
                }}
              >
                取消
              </Button>
            )}
            {['failed', 'cancelled'].includes(j.status) &&
              !j.stale &&
              ['session', 'baseline', 'import'].includes(j.mode) && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={() => void act({ kind: 'retry', id: j.id })}
                >
                  重试
                </Button>
              )}
            <Timeline j={j} />
          </div>
        ))}
      </div>
    </div>
  )
}
export function Quality({ qa: q }: { qa: Result }) {
  const measures: [string, (v: Measure) => string][] = [
    ['尺寸', (v) => v.width + ' × ' + v.height],
    ['主体占比', (v) => (v.coverage * 100).toFixed(1) + '%'],
    ['边距 · 左上右下', (v) => v.margins?.join(' / ') || '空'],
    ['半透明占比', (v) => (v.soft * 100).toFixed(1) + '%'],
    ['亮度 / 对比度', (v) => v.light.toFixed(1) + ' / ' + v.contrast.toFixed(1)],
    ['平均色', (v) => v.rgb.join(' · ')],
  ]
  return (
    <div className="space-y-2 text-xs">
      <p>
        轮廓重合 {q.overlap === null ? '—' : (q.overlap * 100).toFixed(1) + '%'}　色彩分布差异{' '}
        {(q.palette * 100).toFixed(1)}%
      </p>
      <details>
        <summary className="mb-1 text-muted-foreground">质检明细</summary>
        <div className="divide-y rounded-lg border px-2">
          {measures.map(([k, format]) => (
            <div key={k} className="grid grid-cols-3 gap-2 py-2 tabular-nums">
              <span className="text-muted-foreground">{k}</span>
              <span>{format(q.base)}</span>
              <span>{format(q.candidate)}</span>
            </div>
          ))}
        </div>
      </details>
      {!!(q.errors.length + q.warnings.length) && (
        <p className="font-semibold">{[...q.errors, ...q.warnings].join(' · ')}</p>
      )}
    </div>
  )
}
export function Review({
  d,
  act,
  focus,
  params,
  go,
}: {
  d: State
  act: Act
  focus: string
  params: URLSearchParams
  go: Go
}) {
  const [batch, setBatch] = useState(params.has('only') ? params.get('batch') || 'all' : 'all')
  const hasReal = d.queue.some((j) => j.qa && j.mode !== 'baseline')

  const [filter, setFilter] = useState('color'),
    [family, setFamily] = useState('all'),
    [notes, setNotes] = useState<Record<string, string>>({}),
    [show, setShow] = useState(focus ? 'focus' : params.get('scope') || (hasReal ? 'real' : 'all'))
  const entries = d.queue.filter((j) => j.qa)
  const results = entries.filter(
    (j) =>
      (family === 'all' || family === j.brief.family) &&
      (show === 'focus'
        ? j.id === focus
        : show === 'all' ||
          (show === 'real'
            ? j.mode !== 'baseline'
            : show === 'baseline'
              ? j.mode === 'baseline'
              : show === 'pending'
                ? j.mode !== 'baseline' && !j.stale && !j.decision
                : show === 'issues'
                  ? j.qa!.verdict !== '达标' || j.decision === '退回'
                  : show === j.decision)),
  )
  return (
    <div className="space-y-4">
      <div className={row}>
        <Pick
          label="评审批次"
          value={batch}
          items={[
            ['all', '全部批次'],
            ...[...new Set(entries.map((j) => j.brief.batch))].map((b) => [b, b]),
          ]}
          onChange={setBatch}
        />
        <Pick
          label="评审家族"
          items={[
            ['all', '全部家族'],
            ...[...new Set(entries.map((j) => j.brief.family))].map((n) => [n, n]),
          ]}
          value={family}
          onChange={setFamily}
        />
        <Pick
          label="评审进度"
          value={show}
          items={[
            ['real', '全部候选'],
            ['baseline', '原图演练'],
            ['all', '全部记录'],
            ['pending', '待评审'],
            ['issues', '异常及退回'],
            ['通过', '通过'],
            ...(focus ? [['focus', '当前记录']] : []),
          ]}
          onChange={setShow}
        />
        <div className={row}>
          {[
            ['color', '原色'],
            ['gray', '灰度'],
            ['mask', '轮廓'],
            ['small', '32 px'],
          ].map(([key, label]) => (
            <Button
              data-act={'view-' + key}
              key={key}
              size="sm"
              variant={key === filter ? 'default' : 'outline'}
              onClick={() => setFilter(key)}
            >
              {label}
            </Button>
          ))}
        </div>
        <span className={muted}>{results.length} 项</span>
        <Button asChild variant="outline" size="sm">
          <a href="/api/production?report=1" download>
            <Download />
            导出全部记录
          </a>
        </Button>
      </div>
      {!!d.atlases.length && (
        <details className="rounded-lg border px-4 py-3 text-sm" data-act="atlasChecks">
          <summary className="cursor-pointer font-medium">
            动画套件 · {d.atlases.length} 组　{d.atlases.filter((a) => a.errors.length).length} 异常
          </summary>
          <p className="my-2 text-xs text-muted-foreground">
            仅检查骨架配对、贴图尺寸与区域边界。动作和接缝需另验。
          </p>
          {d.atlases.map((a) => (
            <a
              key={a.id}
              className="flex flex-wrap justify-between gap-2 border-t py-2 hover:underline"
              href={'?page=library&id=' + encodeURIComponent(a.id)}
            >
              <span>{a.name}</span>
              <span>
                {a.errors.join('、') ||
                  a.skels + ' 骨架 · ' + a.atlases + ' 图集 · ' + a.regions + ' 区域'}
              </span>
            </a>
          ))}
        </details>
      )}
      {!results.length && (
        <p className="rounded-xl border border-dashed p-8 text-center text-sm text-muted-foreground">
          暂无匹配的对照记录
        </p>
      )}
      <div className="grid items-start gap-4 md:grid-cols-2 xl:grid-cols-3">
        {results.map((j) => {
          const q = j.qa!,
            note = notes[j.id] ?? j.events.findLast((e) => e.status === j.decision)?.note ?? '',
            enabled = !j.stale && j.mode !== 'baseline'
          const run = (kind: string, other = {}) => void act({ kind, id: j.id, note, ...other })
          const fx = filter === 'gray' ? 'grayscale(1)' : filter === 'mask' ? 'brightness(0)' : ''
          return (
            <Card key={j.id} className={box}>
              <div className="flex flex-wrap justify-between gap-2">
                <h3 className="font-semibold">{j.brief.target.name}</h3>
                <span className="text-sm">
                  {j.decision || q.verdict}
                  {j.stale ? ' · 需复核' : ''}
                </span>
              </div>
              <p className={muted}>
                {j.brief.family} · {j.brief.batch} · {modes[j.mode]} ·{' '}
                {new Date(j.created).toLocaleString('zh-CN')}
              </p>
              <div className="grid grid-cols-2 gap-3">
                {[j.brief.target.hash, j.output].map((id, i) => (
                  <a key={i} href={picture(id)} target="_blank" rel="noreferrer">
                    <Source
                      image={picture(id)}
                      alt={i ? '对照图' : '原图'}
                      filter={fx}
                      small={filter === 'small'}
                    />
                    <p className="pt-1 text-center text-xs">
                      {i ? (j.mode === 'baseline' ? '演练副本' : '候选 ' + j.params.variant) : '原图'}
                    </p>
                  </a>
                ))}
              </div>
              {q.identical && <p className={muted}>像素与原图一致，不能作为新候选通过。</p>}
              <Quality qa={q} />
              {j.vision && (
                <p className="text-sm wrap-anywhere">
                  复核意见 · {j.vision.note || statuses[j.vision.status]}
                </p>
              )}
              {!j.stale && !!j.brief.scenes.length && (
                <div className={row}>
                  {j.brief.scenes.map((s) => (
                    <a
                      className="text-xs underline"
                      key={s.hash}
                      target="_blank"
                      rel="noreferrer"
                      href={'/screen?id=' + s.hash}
                    >
                      {s.name}
                    </a>
                  ))}
                </div>
              )}
              <Timeline j={j} />
              {enabled && (
                <>
                  <Input
                    aria-label="评审意见"
                    placeholder="评审意见或返工要求"
                    value={note}
                    onChange={(e) => setNotes({ ...notes, [j.id]: e.target.value })}
                  />
                  <div className={row}>
                    <Button
                      size="sm"
                      disabled={
                        !!q.errors.length || q.identical || (!!q.warnings.length && !note.trim())
                      }
                      onClick={() => run('review', { decision: '通过' })}
                    >
                      通过
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      disabled={!note.trim()}
                      onClick={() => run('review', { decision: '退回' })}
                    >
                      退回
                    </Button>
                    {j.decision === '通过' && (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => run('master', { target: j.brief.target.id })}
                      >
                        冻结为代表件
                      </Button>
                    )}
                    {!j.vision && <CopyInstruction review d={d} items={[j]} />}
                    {(j.decision === '退回' || !!q.errors.length) && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={!note.trim()}
                        onClick={() =>
                          void act({ kind: 'rework', id: j.id, note }, () =>
                            go('production', { tab: 'queue', batch: j.brief.batch, only: '1' }),
                          )
                        }
                      >
                        单项返工
                      </Button>
                    )}
                  </div>
                </>
              )}
            </Card>
          )
        })}
      </div>
    </div>
  )
}
export function useProduction(m: Model, batch: string, revision?: number) {
  const [d, setD] = useState<State>(),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  const url = '/api/production?batch=' + encodeURIComponent(batch)

  async function request(action?: Record<string, unknown>) {
    const r = await fetch(
      url,
      action
        ? {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action }),
          }
        : { cache: 'no-store' },
    )
    const data = await r.json()
    if (!r.ok) throw Error(data.error)
    return data as State
  }
  const act: Act = async (a, after) => {
    if (!d || busy) return
    setError('')
    setBusy(true)
    try {
      setD(await request({ ...a, token: d.token, revision: d.revision }))
      after?.()
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  const loaded = useRef('')
  const [refresh, reload] = useState(0)
  useEffect(() => {
    if (busy) return
    if (d && d.token === m.token && d.revision === revision && refresh === 0 && loaded.current === url)
      return
    let live = true
    const update = () =>
      request()
        .then((data) => {
          if (live) {
            loaded.current = url
            setD(data)
            reload(0)
          }
        })
        .catch((e) => {
          if (live) setError(String(e))
        })
    void update()

    return () => {
      live = false
    }
  }, [url, busy, revision, m.token, refresh])
  return { d: loaded.current === url ? d : undefined, act, error, setError, busy, reload }
}
export function Production({
  model: m,
  params,
  go,
  revision,
  onRule,
  rebuild,
}: {
  model: Model
  params: URLSearchParams
  go: Go
  revision?: number
  onRule: (name: string) => void
  rebuild: () => void
}) {
  const tab = params.get('tab') || 'brief',
    batch = params.get('batch') || m.tasks[0]?.id || ''
  const [family, setFamily] = useState(params.get('family') || '')
  const nav = (tab: string, args = {}) => go('production', { tab, batch, ...args })
  const { d, busy, error, setError, act, reload } = useProduction(m, batch, revision)
  let body: ReactNode = null
  if (d)
    body =
      tab === 'style' ? (
        <StyleEditor
          key={family + '-' + d.styles.length}
          family={family}
          setFamily={setFamily}
          m={m}
          d={d}
          act={act}
        />
      ) : tab === 'queue' ? (
        <Queue
          key={params.toString()}
          params={params}
          go={go}
          d={d}
          act={act}
          open={(j) => nav('review', { focus: j.id })}
        />
      ) : tab === 'review' ? (
        <Review
          key={params.toString()}
          params={params}
          go={go}
          d={d}
          focus={params.get('focus') || ''}
          act={act}
        />
      ) : (
        <Briefs
          onRule={onRule}
          rebuild={rebuild}
          key={batch}
          d={d}
          m={m}
          batch={batch}
          go={go}
          act={act}
          queue={() => nav('queue', { only: '1' })}
        />
      )
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-2xl font-semibold tracking-tight">{tabs[tab] || tabs.brief}</h2>
        <div className={row}>
          {tab === 'style' && params.get('from') === 'brief' && (
            <Button size="sm" onClick={() => nav('brief')}>
              返回 {batch}
              <ArrowRight />
            </Button>
          )}
          <Button
            variant="outline"
            size="sm"
            disabled={busy}
            onClick={() => {
              setError('')
              reload((n) => n + 1)
            }}
          >
            <RefreshCw />
            刷新
          </Button>
        </div>
      </div>
      {error && (
        <Alert>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      {!d && !error && <p role="status">加载中</p>}
      <fieldset disabled={busy} className="min-w-0">
        {body}
      </fieldset>
    </div>
  )
}
