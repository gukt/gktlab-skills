import { useState, useEffect, useRef, type ReactNode } from 'react'
import {
  Layers,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ArrowRight,
  ArrowUpRight,
  Maximize2,
  LayoutGrid,
  Check,
  Plus,
  SwatchBook,
  Upload,
  FlaskConical,
  Inbox,
  Menu,
  AudioLines,
  Box,
  FileImage,
  SlidersHorizontal,
  ScanLine,
  Contrast,
  Eye,
  CheckCheck,
  RotateCcw,
  X,
  RefreshCw,
} from 'lucide-react'
import { AssetSample, hasSample } from './AssetSample'
import { CanvasGrid } from './CanvasGrid'
import { Button } from './components/button'
import { Tooltip, TooltipContent, TooltipTrigger } from './components/tooltip'
import { Dialog, DialogContent, DialogTitle } from './components/dialog'

import { type Asset, type Model, media } from './types'
import { type Panel } from './Panels'
import {
  useProduction,
  StyleEditor,
  CopyInstruction,
  readImage,
  picture,
  Queue,
  Review,
  type Job,
} from './Production'
import { SearchBox, type Go, type useOverview } from './Workspace'
import { usePreview } from './adapters'
import { cn } from './utils'

const previews = (a: Asset) => ['图片', '动画套件'].includes(a.type) && a.status !== 'deleted'
function Thumb({ a }: { a?: Asset }) {
  const { dark } = usePreview()
  if (a && hasSample(a))
    return (
      <div className={cn('size-full rounded-md p-1', dark(a.family) && 'bg-neutral-400')}>
        <AssetSample asset={a} />
      </div>
    )
  return a && previews(a) ? (
    <img
      alt=""
      className={cn('size-full rounded-md object-contain', dark(a.family) && 'bg-neutral-400 p-1')}
      src={media(a)}
    />
  ) : a?.type === '声音' ? (
    <AudioLines />
  ) : (
    <Box />
  )
}
function tool(name: string, icon: ReactNode, click: () => void, active = false) {
  return (
    <Tooltip delayDuration={180}>
      <TooltipTrigger asChild>
        <Button
          size="icon-sm"
          variant={active ? 'secondary' : 'ghost'}
          aria-label={name}
          onClick={click}
        >
          {icon}
        </Button>
      </TooltipTrigger>
      <TooltipContent sideOffset={6}>{name}</TooltipContent>
    </Tooltip>
  )
}
const available = (a: Asset) => !['deleted', 'void', 'superseded'].includes(a.status)
const active = (j: Job) => ['waiting', 'claimed', 'running', 'pending'].includes(j.status)
type Props = {
  save: import('./types').Save
  model: Model
  params: URLSearchParams
  go: Go
  jump: (key: string) => void
  open: (panel: Panel) => void
  navigate: (next: URLSearchParams, replace?: boolean) => void
  info: ReturnType<typeof useOverview>
  refresh: () => Promise<void>
}
function findGroups(m: Model) {
  return m.families.flatMap((f) => {
    const members = m.assets.filter((a) => a.family === f.name && available(a))
    const groups = m.groups.filter((g) => g.family === f.name)
    const ids = new Set(groups.flatMap((g) => [...g.known, ...g.ids]))
    const eligible = members.filter((a) => ids.has(a.id))
    const items = eligible.length ? eligible : members
    const suggested =
      groups.find((g) => g.type === '图片' && g.base)?.base || groups.find((g) => g.base)?.base
    const lead = items.find((a) => a.id === suggested) || items.find(previews) || items[0]
    return items.length ? [{ name: f.name, items, eligible, rule: f, lead }] : []
  })
}
const tools = [
  ['board', '工作总览'],
  ['library', '素材图鉴'],
  ['gallery', '图鉴'],
  ['scenes', '同屏实景'],
  ['audit', '盘点差异'],
  ['rules', '视觉规范'],
  ['style', '美术规范'],
  ['plan', '分批计划'],
  ['tasks', '批次任务'],
  ['brief', '制作指令'],
  ['queue', '执行队列'],
  ['review', '评审墙'],
]
const views = [
  ['原色', Eye],
  ['灰度', Contrast],
  ['轮廓', ScanLine],
  ['32 px', null],
] as const
export function Canvas({ model: m, save, params, go, jump, open, navigate, info, refresh }: Props) {
  const { dark } = usePreview()
  const groups = findGroups(m)
  const tasks = m.tasks.filter((t) => t.status !== '已归档')
  const id = params.get('batch')
  const selected = tasks.find((t) => t.id === id)
  const group =
    groups.find(
      (g) =>
        g.name === (params.get('family') || selected?.data.family.name || tasks[0]?.data.family.name),
    ) || groups[0]
  const family = group?.name || ''
  const batches = tasks.filter((t) => t.data.family.name === family)
  const task = batches.find((t) => t.id === id) || batches[0]
  const batch = task?.id || ''
  const index = groups.indexOf(group)
  const gesture = useRef<{ x: number; y: number } | null>(null)
  const [sheet, setSheet] = useState(''),
    [style, setStyle] = useState(''),
    [view, setView] = useState(() => {
      try {
        return sessionStorage.getItem('studio.display.' + m.storageKey) || '原色'
      } catch {
        return '原色'
      }
    })
  const [note, setNote] = useState(''),
    [variant, setVariant] = useState(1),
    [message, setMessage] = useState('')
  useEffect(() => {
    if (!message) return
    const timer = window.setTimeout(() => setMessage(''), 3500)
    return () => window.clearTimeout(timer)
  }, [message])
  const [lineup, setLineup] = useState(false)
  const [held, setHeld] = useState(false),
    [jobId, setJobId] = useState(''),
    [shot, setShot] = useState('')
  const [jobNote, setJobNote] = useState<Record<string, string>>({})
  const file = useRef<HTMLInputElement>(null)
  const { d, act, busy, error, setError, reload } = useProduction(m, '@canvas', info?.revision)
  const [saving, setSaving] = useState(false),
    [drop, setDrop] = useState('')
  const importing = useRef('')
  const [sample, setSample] = useState('')
  const taskAssets = (task?.data.targets || []).flatMap((t) =>
    m.assets.filter((a) => a.id === t.id && available(a) && a.family === family),
  )
  const items = task && taskAssets.length ? taskAssets : group?.items || []
  const focus = items.find((a) => a.id === params.get('item'))
  const target = focus || items[0]
  const selectedItems = focus ? [focus] : items
  const summary = info?.batches || []
  const expansions = m.groups.filter((g) => g.family === family && g.known.length && g.ids.length)
  const counts = summary.reduce((n, b) => n + b.review + b.active + b.issues, 0)
  const waiting = summary.reduce((n, b) => n + b.review, 0)
  const queue =
    d?.queue.filter(
      (j) =>
        j.brief.batch === batch &&
        !j.stale &&
        j.mode !== 'baseline' &&
        selectedItems.some((a) => a.id === j.brief.target.id),
    ) || []
  const candidates = queue.filter((j) => j.qa)
  const pending = candidates.filter((j) => !j.decision)
  const taking = queue.filter((j) => j.status === 'waiting')
  const reviewing = candidates.find((j) => j.id === jobId) || pending[0]
  const failed = candidates.find(
    (j) => j.decision === '退回' && !queue.some((k) => k.parentId === j.id && k.status !== 'cancelled'),
  )
  const current = jobId === 'group' ? undefined : reviewing || failed
  const scenes = m.proof.scenes.filter((s) =>
    current ? s.ids.includes(current.brief.target.id) : selectedItems.some((a) => s.ids.includes(a.id)),
  )
  const hasScenes = m.proof.scenes.length > 0
  const scene = scenes.find((s) => s.key === shot) || scenes[0]
  const qa = current?.qa
  const comment = current
    ? (jobNote[current.id] ?? current.events.findLast((e) => e.status === current.decision)?.note ?? '')
    : ''
  const briefs =
    d?.briefs.filter((b) => b.batch === batch && selectedItems.some((a) => a.id === b.target.id)) || []
  const blocked = briefs.some((b) => b.blockers.length)
  const canTest = !!briefs.length && briefs.every((b) => b.canTest)
  const ready = !!d && d.token === m.token
  const cover = task && task.stale
  const mediaIds = new Set(selectedItems.map((a) => a.id))
  const working = queue.filter(active)
  const done = selectedItems.every((a) =>
    candidates.some((j) => j.decision === '通过' && j.brief.target.id === a.id),
  )
  const draftKey = 'studio.canvas.' + m.storageKey + '.' + family + '.' + batch
  useEffect(() => {
    try {
      const draft = JSON.parse(sessionStorage.getItem(draftKey) || '{}')
      setNote(draft.note || '')
      setVariant(draft.variant || 1)
    } catch {
      setNote('')
      setVariant(1)
    }
    setSample('')
    setMessage('')
    setError('')
    setLineup(false)
  }, [draftKey])
  useEffect(() => {
    if (sheet === '交给当前会话' && current && !taking.length) setSheet('')
  }, [sheet, current?.id, taking.length])
  useEffect(() => {
    const key = 'studio.resume.' + m.storageKey
    try {
      if (!params.has('page')) {
        const recent = new URLSearchParams(sessionStorage.getItem(key) || '')
        if (groups.some((g) => g.name === recent.get('family'))) navigate(recent, true)
      } else sessionStorage.setItem(key, params.toString())
    } catch {}
  }, [params, m.storageKey])
  function draft(value: string, count: number) {
    setNote(value)
    setVariant(count)
    try {
      sessionStorage.setItem(draftKey, JSON.stringify({ note: value, variant: count }))
    } catch {}
  }
  function change(name: string, b = '', item = '') {
    setSheet('')
    setJobId('')
    setSample('')
    setMessage('')
    setHeld(false)
    setShot('')
    navigate(
      new URLSearchParams({
        page: 'canvas',
        family: name,
        ...(b ? { batch: b } : {}),
        ...(item ? { item } : {}),
      }),
      true,
    )
  }
  function select(item?: Asset) {
    change(family, batch, item?.id)
  }
  function next(step: number) {
    if (groups.length) change(groups[(index + step + groups.length) % groups.length].name)
  }
  function rotate(step: number) {
    if (current && candidates.length > 1) {
      setJobId(
        candidates[(candidates.indexOf(current) + step + candidates.length) % candidates.length].id,
      )
      return
    }
    if (items.length)
      select(
        items[((focus ? items.indexOf(focus) : step < 0 ? 0 : -1) + items.length + step) % items.length],
      )
  }
  function showStyle(name: string) {
    setStyle(name)
    setSheet('美术规范')
  }
  function dialog(p: Panel) {
    setSheet('')
    open(p)
  }
  function review(j: Job) {
    change(j.brief.family, j.brief.batch, j.brief.target.id)
    setJobId(j.id)
  }
  function showJob(j: Job) {
    if (j.mode === 'baseline' || j.stale) {
      setSample(j.id)
      setSheet('对照记录')
    } else review(j)
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        e.isComposing ||
        document.querySelector('[role=dialog]') ||
        (e.target as HTMLElement)?.matches('input,textarea,select,[contenteditable]')
      )
        return
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault()
        next(e.key === 'ArrowDown' ? 1 : -1)
      }
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        e.preventDefault()
        rotate(e.key === 'ArrowLeft' ? -1 : 1)
      }
      if (e.key === 'Escape') {
        setSheet('')
        select()
      }
      if (e.key.toLowerCase() === 'g' && current) {
        e.preventDefault()
        setLineup((v) => !v)
      }
      if (e.code === 'Space' && current && !(e.target as HTMLElement).closest('button')) {
        e.preventDefault()
        setHeld(true)
      }
    }
    function release() {
      setHeld(false)
    }
    window.addEventListener('keydown', key)
    window.addEventListener('keyup', release)
    window.addEventListener('blur', release)
    return () => {
      window.removeEventListener('keydown', key)
      window.removeEventListener('keyup', release)
      window.removeEventListener('blur', release)
    }
  })
  useEffect(() => {
    const stop = (e: DragEvent) => {
      if (e.dataTransfer?.types.includes('Files')) e.preventDefault()
    }
    window.addEventListener('dragover', stop)
    window.addEventListener('drop', stop)
    return () => {
      window.removeEventListener('dragover', stop)
      window.removeEventListener('drop', stop)
    }
  }, [])
  if (!group || !target)
    return (
      <div className="grid min-h-80 place-items-center">
        <Button onClick={() => go('library')}>打开素材图鉴</Button>
      </div>
    )
  const ids = selectedItems.map((a) => a.id)
  async function importFile(img: File, item: string) {
    if (!d?.briefs.some((b) => b.target.id === item && b.batch === batch && b.canTest)) {
      setError('请先为此素材建立有效批次')
      return
    }
    try {
      if (img.size > 8388608) throw Error('图片不得超过 8 MiB')
      const image = await readImage(img)
      void act({ kind: 'enqueue', mode: 'import', ids: [item], batch, image }, () => {
        change(family, batch, item)
        setMessage('候选已导入')
      })
    } catch (err) {
      setError(String(err))
    }
  }
  const enqueue = (mode: 'baseline' | 'session') => {
    void act(
      { kind: 'enqueue', mode, batch, ids, count: variant, instruction: mode === 'session' ? note : '' },
      () => {
        setSheet(mode === 'session' ? '交给当前会话' : '演练结果')
      },
    )
  }
  const make = () =>
    dialog({
      kind: 'make',
      ids: task ? task.data.targets.map((a) => a.id) : focus ? [focus.id] : [group.lead.id],
      previous: task,
      goal: !task ? note : undefined,
    })
  const selectBatch = (name: string) => {
    const g = groups.find((g) => g.name === name)
    if (g) change(g.name)
  }
  const standard = d?.styles.findLast((s) => !s.family)
  const local = d?.styles.findLast((s) => s.family === family)
  const problems = [...new Set(briefs.flatMap((b) => b.blockers))]
  const checks = [
    {
      label: '全局规范',
      ok: m.global.approved,
      run: () => dialog({ kind: 'rule', name: '' }),
      text: m.global.content,
    },
    {
      label: family + ' · 家族规范',
      ok: group.rule.approved && !group.rule.stale,
      run: () => dialog({ kind: 'rule', name: family }),
      text: group.rule.content,
    },
    {
      label: '全局美术规范',
      ok: standard?.approved,
      run: () => showStyle(''),
      text: Object.values(standard?.fields || d?.defaults || {}).join(' '),
    },
    ...(local || problems.includes('扩展前需冻结代表件')
      ? [
          {
            label: '家族美术规范与代表件',
            ok: local?.approved && !problems.includes('扩展前需冻结代表件'),
            run: () => showStyle(family),
            text: Object.values(local?.fields || {}).join(' '),
          },
        ]
      : []),
  ]
  const missing = checks.filter((c) => !c.ok).length
  async function approve(i: number) {
    if (!d || !ready || saving || busy) return
    setSaving(true)
    setError('')
    try {
      if (i < 2) {
        const rule = i ? group.rule : m.global
        await save({
          kind: 'rule',
          family: i ? family : '',
          content: rule.content,
          refs: i ? group.rule.refs.map((r) => r.id) : [],
          approved: true,
        })
      } else {
        const spec = i === 2 ? standard : local
        await act({
          kind: 'style',
          family: i === 2 ? '' : family,
          fields: spec?.fields || d.defaults,
          refs: spec?.refs || [],
          approved: true,
        })
      }
    } catch (e) {
      setError(String(e))
    } finally {
      setSaving(false)
    }
  }
  const mainAction = () => {
    if (!ready)
      return error || d ? (
        <Button
          onClick={() => {
            void refresh()
            reload((n) => n + 1)
          }}
        >
          重新读取
        </Button>
      ) : (
        <Button disabled>正在读取</Button>
      )
    if (current && qa) {
      const decide = (decision: string) =>
        void act({ kind: 'review', decision, id: current.id, note: comment }, () => {
          setJobId('')
          setMessage(current.brief.target.name + ' · 已' + decision)
        })
      if (current.decision === '退回' && blocked)
        return (
          <Button onClick={() => setSheet(missing ? '规范' : '制作要求')}>
            查看返工条件
            <ArrowRight />
          </Button>
        )
      if (current.decision === '退回')
        return (
          <Button
            disabled={!comment.trim() || blocked}
            onClick={() =>
              void act({ kind: 'rework', id: current.id, note: comment }, () => {
                setJobId('')
                setSheet('交给当前会话')
              })
            }
          >
            <RotateCcw />
            单项返工
          </Button>
        )
      if (current.decision === '通过' && blocked)
        return (
          <Button onClick={() => setSheet(missing ? '规范' : '制作要求')}>
            查看冻结条件
            <ArrowRight />
          </Button>
        )
      if (current.decision === '通过')
        return (
          <Button disabled={blocked} onClick={() => setSheet('冻结代表件')}>
            冻结为代表件
          </Button>
        )
      return (
        <>
          <Button variant="outline" disabled={!comment.trim()} onClick={() => decide('退回')}>
            退回
          </Button>
          <Button
            disabled={!!qa.errors.length || qa.identical || (!!qa.warnings.length && !comment.trim())}
            onClick={() => decide('通过')}
          >
            <Check />
            通过
          </Button>
        </>
      )
    }
    if (!task)
      return group.eligible.length ? (
        <Button onClick={make}>
          <Plus />
          {focus ? '单项建单' : '为代表件建单'}
        </Button>
      ) : (
        <Button onClick={() => go('library', { family })}>
          核对素材
          <ArrowRight />
        </Button>
      )
    if (taking.length && !d.paused) return <CopyInstruction d={d} items={taking} />
    if (working.length)
      return (
        <Button onClick={() => setSheet('执行队列')}>
          {d.paused ? '队列已暂停' : '制作中 · ' + working.length}
          <ArrowRight />
        </Button>
      )
    if (missing && blocked)
      return (
        <Button onClick={() => setSheet('规范')}>
          核对制作规范
          <ArrowRight />
        </Button>
      )
    if (cover)
      return (
        <Button onClick={make}>
          按新规范建单
          <ArrowRight />
        </Button>
      )
    if (blocked || !canTest)
      return (
        <Button onClick={() => setSheet('制作要求')}>
          查看限制
          <ArrowRight />
        </Button>
      )
    if (done && focus && items.length > 1)
      return (
        <Button onClick={() => select()}>
          回到整组
          <ArrowRight />
        </Button>
      )
    if (done && expansions.length)
      return (
        <Button onClick={() => setSheet('同组扩展')}>
          扩展同组
          <ArrowRight />
        </Button>
      )
    if (done && !note.trim())
      return (
        <Button onClick={() => next(1)}>
          下一组
          <ArrowRight />
        </Button>
      )
    return (
      <Button onClick={() => enqueue('session')} data-act="canvas-enqueue">
        加入会话队列 · {ids.length * variant} 张<ArrowRight />
      </Button>
    )
  }
  const status = current
    ? (current.decision || '待评审') +
      ' · ' +
      current.brief.target.name +
      (pending.length > 1 ? ' · 余 ' + pending.length + ' 张' : '')
    : !task
      ? group.eligible.length
        ? '待选代表件'
        : '用途待核对'
      : working.length
        ? d?.paused
          ? '队列已暂停'
          : taking.length
            ? taking.length + ' 项待会话领取'
            : working.length + ' 项制作中'
        : blocked && missing
          ? missing + ' 项规范待确认'
          : cover
            ? '旧单需复核'
            : done
              ? focus
                ? '当前项已通过'
                : '本组已通过'
              : canTest
                ? '可制作'
                : '仅供对照'
  const nav = (key: string) => {
    setSheet('')
    jump(key)
  }
  const focusView = (name: string, args: Record<string, string> = {}) => {
    if (name === 'production' && args.batch) {
      const t = tasks.find((t) => t.id === args.batch)
      if (t) return change(t.data.family.name, t.id)
    }
    if (
      name === 'library' &&
      args.family &&
      groups.some((g) => g.name === args.family && (!args.id || g.items.some((a) => a.id === args.id)))
    ) {
      const familyTasks = tasks.filter((t) => t.data.family.name === args.family)
      const match = familyTasks.find((t) => t.data.targets.some((a) => a.id === args.id))
      if (!args.id || match || !familyTasks.length) return change(args.family, match?.id, args.id)
    }
    go(name, args)
  }
  const fx = view === '灰度' ? 'grayscale(1)' : view === '轮廓' ? 'brightness(0)' : ''
  const previewSize = view === '32 px' ? 32 : undefined
  const previewStyle = { filter: fx, width: previewSize, height: previewSize }
  const shortName = (name: string) => name.split(' · ')[0]
  // Keep distinguishing suffixes visible in a narrow grid of related assets.
  const prefix = items.length > 1 ? items[0].name.match(/^.*(?: · |[_-])/)?.[0] : ''
  const compact =
    prefix && items.every((a) => a.name.startsWith(prefix) && a.name.length > prefix.length)
      ? prefix
      : ''
  const sceneStep = (n: number) =>
    setShot(scenes[(scenes.indexOf(scene) + scenes.length + n) % scenes.length].key)
  const members = group.items.filter(previews)
  const at = members.findIndex((a) => a.id === current?.brief.target.id)
  const start = Math.max(0, Math.min(at - 2, members.length - 5))
  const neighbors = members.slice(start, start + 5)
  const jobGroup =
    d?.queue.filter((j) => j.brief.batch === batch && mediaIds.has(j.brief.target.id)) || []
  return (
    <div className="art-space">
      <header className="art-head">
        <div className="flex min-w-0 items-center gap-2">
          <button
            className="grid size-8 shrink-0 place-items-center rounded-[10px] bg-neutral-900 text-white"
            aria-label="全部工具"
            title="全部工具"
            onClick={() => setSheet('全部工具')}
          >
            <Layers className="size-[18px]" />
          </button>
          <strong className="hidden text-sm tracking-tight lg:block">Art Studio</strong>
          <span className="mx-1 hidden h-4 w-px bg-border lg:block" />
          <button
            className="flex min-w-0 items-center gap-1 text-sm font-medium"
            onClick={() => setSheet('全部家族')}
          >
            <span className="truncate">{m.name}</span>
            <ChevronDown className="size-3.5 shrink-0" />
          </button>
        </div>
        <div className="flex items-center gap-1 sm:gap-2">
          <Button size="sm" variant="ghost" onClick={() => setSheet(waiting ? '待评审' : '执行队列')}>
            <Inbox />
            {waiting ? '待评审' : '队列'}
            {counts > 0 && (
              <span className="rounded-full bg-foreground px-1.5 text-xs text-background">
                {waiting || counts}
              </span>
            )}
          </Button>
          <SearchBox model={m} jump={nav} go={focusView} />
          {tool('工具菜单', <Menu />, () => setSheet('全部工具'))}
        </div>
      </header>
      <div className="art-floor">
        <aside aria-label="素材家族" className="family-rail">
          {tool('全部家族', <LayoutGrid />, () => setSheet('全部家族'))}
          <div className="my-1 h-px w-7 bg-border" />
          {groups
            .slice(
              Math.max(0, Math.min(index - 3, groups.length - 7)),
              Math.max(0, Math.min(index - 3, groups.length - 7)) + 7,
            )
            .map((g) => (
              <button
                type="button"
                key={g.name}
                aria-pressed={family === g.name}
                aria-label={g.name}
                title={g.name}
                className="rail-item"
                onClick={() => selectBatch(g.name)}
              >
                <Thumb a={g.lead} />
              </button>
            ))}
          {tool('下一组', <ChevronDown />, () => next(1))}
        </aside>
        <section
          className="art-stage"
          onTouchStart={(e) => {
            const t = e.touches[0]
            gesture.current = e.touches.length === 1 ? { x: t.clientX, y: t.clientY } : null
          }}
          onTouchCancel={() => {
            gesture.current = null
          }}
          onTouchEnd={(e) => {
            const from = gesture.current
            gesture.current = null
            if (!from || held) return
            const dx = e.changedTouches[0].clientX - from.x,
              dy = e.changedTouches[0].clientY - from.y
            if (Math.abs(dx) > Math.max(58, Math.abs(dy) * 1.75)) {
              const step = dx < 0 ? 1 : -1
              if (current && candidates.length > 1) rotate(step)
              else next(step)
            }
          }}
        >
          <div className="art-title">
            <button
              className="flex min-w-0 items-center gap-1.5 text-left text-2xl font-semibold tracking-tight sm:text-3xl"
              onClick={() => setSheet('全部家族')}
            >
              <span className="truncate">{family}</span>
              <ChevronDown className="size-4 shrink-0" />
            </button>
            <button
              type="button"
              aria-label="切换批次"
              className="shrink-0 rounded-full border bg-white/70 px-2.5 py-1 font-mono text-xs text-neutral-600 hover:bg-white"
              onClick={() => setSheet('本组批次')}
            >
              {batch || items.length + ' 项'}
            </button>
          </div>
          <div className="art-main">
            <div className="flex items-center justify-center gap-1">
              <div className="art-views">
                {views.map(([name, Icon]) => (
                  <button
                    key={name}
                    aria-pressed={view === name}
                    onClick={() => {
                      setView(name)
                      try {
                        sessionStorage.setItem('studio.display.' + m.storageKey, name)
                      } catch {}
                    }}
                  >
                    {Icon && <Icon className="size-3.5" />}
                    {name}
                  </button>
                ))}
              </div>
            </div>
            {current && qa ? (
              <div className="art-proof">
                {lineup && neighbors.length > 1 ? (
                  <div
                    className="flex min-w-0 items-center justify-center gap-1 sm:gap-4"
                    data-act="lineup"
                  >
                    {neighbors.map((a) => {
                      const chosen = current.brief.target.id === a.id
                      const approved = d?.queue.find(
                        (j) => j.brief.target.id === a.id && !j.stale && j.decision === '通过',
                      )
                      const result = held ? undefined : chosen ? current : approved
                      return (
                        <div
                          key={a.id}
                          className={cn(
                            'proof-piece min-w-0 flex-1 rounded-xl px-1 pt-1 pb-2',
                            chosen && 'bg-white ring-1 ring-foreground',
                            dark(a.family) && 'bg-neutral-400',
                          )}
                        >
                          <img
                            style={previewStyle}
                            alt={a.name}
                            src={result ? picture(result.output) : media(a)}
                          />
                          <span className="max-w-full truncate text-xs">{a.name}</span>
                          <span className="text-[11px] text-muted-foreground">
                            {result ? (chosen ? '候选' : '已通过') : '原图'}
                          </span>
                        </div>
                      )
                    })}
                  </div>
                ) : (
                  <div className="flex min-h-0 items-center justify-center gap-5">
                    {[current.brief.target.hash, held ? current.brief.target.hash : current.output].map(
                      (hash, i) => (
                        <button
                          className="proof-piece"
                          key={i}
                          onClick={() => {
                            setSample(current.id)
                            setSheet('对照记录')
                          }}
                        >
                          <img style={previewStyle} src={picture(hash)} alt={i ? '候选' : '原图'} />
                          <span>{i && !held ? '候选 ' + current.params.variant : '原图'}</span>
                        </button>
                      ),
                    )}
                  </div>
                )}
                <div className="flex flex-wrap justify-center gap-2">
                  {neighbors.length > 1 && (
                    <Button
                      size="sm"
                      variant={lineup ? 'default' : 'outline'}
                      onClick={() => setLineup((v) => !v)}
                    >
                      {lineup ? '单项对照' : '同组试排'}
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="outline"
                    onKeyDown={(e) => {
                      if (e.code === 'Space') {
                        e.preventDefault()
                        setHeld(true)
                      }
                    }}
                    onBlur={() => setHeld(false)}
                    onPointerDown={(e) => {
                      e.currentTarget.setPointerCapture(e.pointerId)
                      setHeld(true)
                    }}
                    onPointerUp={() => setHeld(false)}
                    onLostPointerCapture={() => setHeld(false)}
                  >
                    按住看原图
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => {
                      setSample(current.id)
                      setSheet('对照记录')
                    }}
                  >
                    质检 · {qa.identical ? '原图副本' : qa.verdict}
                  </Button>
                  {candidates.length > 1 && (
                    <Button variant="outline" size="sm" onClick={() => rotate(1)}>
                      下一个
                      <ChevronRight />
                    </Button>
                  )}
                  {tool('收起对照', <X />, () => {
                    setJobId('group')
                  })}
                </div>
                {current.vision?.note && (
                  <button
                    type="button"
                    className="mx-auto max-w-full truncate text-sm text-muted-foreground hover:underline"
                    onClick={() => {
                      setSample(current.id)
                      setSheet('对照记录')
                    }}
                  >
                    复核意见 · {current.vision.note}
                  </button>
                )}
                {!!(qa.errors.length + qa.warnings.length) && (
                  <p className="text-center text-xs">{[...qa.errors, ...qa.warnings].join(' · ')}</p>
                )}
              </div>
            ) : (
              <div className="art-collection">
                <CanvasGrid key={draftKey} items={items} focus={focus}>
                  {(a) => (
                    <button
                      key={a.id}
                      aria-pressed={focus === a}
                      aria-label={'选中' + a.name}
                      title={a.type === '程序绘制' ? a.name + ' · 程序绘制示意' : a.name}
                      className={cn(
                        'art-piece',
                        dark(a.family) && view !== '轮廓' && 'ink',
                        drop === a.id && 'drop-target',
                      )}
                      onDragOver={(e) => {
                        if (e.dataTransfer.types.includes('Files')) {
                          e.preventDefault()
                          setDrop(a.id)
                        }
                      }}
                      onDragLeave={(e) => {
                        if (
                          !(e.relatedTarget instanceof Node) ||
                          !e.currentTarget.contains(e.relatedTarget)
                        )
                          setDrop('')
                      }}
                      onDrop={(e) => {
                        e.preventDefault()
                        setDrop('')
                        if (e.dataTransfer.files.length !== 1) {
                          setError('请向一项素材拖入一张 PNG')
                          return
                        }
                        void importFile(e.dataTransfer.files[0], a.id)
                      }}
                      onClick={() => select(focus === a ? undefined : a)}
                    >
                      <div className="piece-img">
                        {previews(a) ? (
                          <img style={previewStyle} src={media(a)} alt={a.name} />
                        ) : hasSample(a) ? (
                          <AssetSample asset={a} style={previewStyle} />
                        ) : a.type === '声音' ? (
                          <AudioLines />
                        ) : (
                          <FileImage />
                        )}
                      </div>
                      <span className="piece-name">
                        {focus === a && <Check className="size-3.5" />}
                        <span className="truncate">{a.name.slice(compact.length)}</span>
                      </span>
                    </button>
                  )}
                </CanvasGrid>
                <div className="art-caption">
                  {focus ? (
                    <>
                      <button onClick={() => select()}>整组 · {items.length} 项</button>
                      <span>/</span>
                      <button
                        className="min-w-0"
                        title={focus.name}
                        onClick={() => setSheet('查看素材')}
                      >
                        <span className="truncate">
                          {focus.name} {focus.size?.join(' × ')}
                        </span>
                        <Maximize2 className="size-3 shrink-0" />
                      </button>
                    </>
                  ) : (
                    <button onClick={() => setSheet('本组素材')}>
                      整组 · {items.length} 项 <LayoutGrid className="size-3" />
                    </button>
                  )}
                  {candidates.length > 0 && (
                    <button onClick={() => setSheet('候选记录')}>{candidates.length} 张候选</button>
                  )}
                </div>
              </div>
            )}
          </div>
          {hasScenes && (
            <div className="scene-strip" role="group" aria-label="同屏原图">
              {!scene && <span className="text-xs text-muted-foreground">暂无同屏原图</span>}
              {scenes.slice(0, 3).map((s) => (
                <button
                  key={s.key}
                  onClick={() => {
                    setShot(s.key)
                    setSheet('同屏实景')
                  }}
                  aria-label={'查看实景 · ' + s.name}
                >
                  <img alt="" src={'/screen?id=' + s.hash} />
                  <span>{shortName(s.name)}</span>
                </button>
              ))}
              {scenes.length > 3 && (
                <button onClick={() => setSheet('同屏实景')}>+{scenes.length - 3}</button>
              )}
            </div>
          )}
        </section>
        {hasScenes && (
          <aside className="art-scene">
            {scene ? (
              <>
                <button aria-label="放大实景" className="art-phone" onClick={() => setSheet('同屏实景')}>
                  <img key={scene.hash} src={'/screen?id=' + scene.hash} alt={scene.name} />
                  <Maximize2 className="size-4" />
                </button>
                <div className="flex h-8 max-w-full items-center justify-center gap-1 self-end text-xs">
                  {scenes.length > 1 && tool('上一实景', <ChevronLeft />, () => sceneStep(-1))}
                  <button
                    onClick={() => setSheet('同屏实景')}
                    className="min-w-0 truncate"
                    title={scene.name}
                  >
                    {shortName(scene.name)}
                  </button>
                  {scenes.length > 1 && tool('下一实景', <ChevronRight />, () => sceneStep(1))}
                </div>
                <span className="text-[11px] tracking-wider text-muted-foreground">
                  同屏原图 · {scenes.indexOf(scene) + 1} / {scenes.length}
                </span>
              </>
            ) : (
              <div className="scene-empty">暂无同屏原图</div>
            )}
          </aside>
        )}
      </div>
      <footer className="art-footer">
        {(message || error) && !sheet && (
          <div className="art-message" role="status">
            {error || message}
            {tool('关闭消息', <X />, () => {
              setError('')
              setMessage('')
            })}
          </div>
        )}
        <fieldset className="art-dock" disabled={busy}>
          <div className="flex min-w-0 items-center gap-1">
            <button
              className="flex min-w-0 items-center gap-2 text-sm font-medium"
              onClick={() => setSheet(current ? '候选记录' : missing && blocked ? '规范' : '制作要求')}
            >
              <span className="size-1.5 shrink-0 rounded-full bg-neutral-900" />
              <span className="truncate" role="status">
                {status}
              </span>
              <ChevronRight className="size-3.5 shrink-0 text-neutral-500" />
            </button>
            <div className="ml-auto flex shrink-0 items-center gap-1">
              {current && !current.vision && d && (
                <Button
                  variant="ghost"
                  className="hidden sm:inline-flex"
                  size="sm"
                  onClick={() => {
                    setSample(current.id)
                    setSheet('会话复核')
                  }}
                >
                  会话复核
                </Button>
              )}
              {tool('查看规范', <SwatchBook />, () => setSheet('规范'))}
              {task && canTest && (
                <>
                  {tool('原图演练', <FlaskConical />, () => enqueue('baseline'))}
                  {tool('导入候选 PNG', <Upload />, () => {
                    if (focus || items.length === 1) {
                      importing.current = target.id
                      file.current?.click()
                    } else setSheet('选择导入对象')
                  })}
                </>
              )}
              {tool('制作设置', <SlidersHorizontal />, () => setSheet('制作设置'))}
            </div>
          </div>
          <div className="dock-actions">
            {current ? (
              <input
                key={current.id}
                aria-label="评审意见"
                maxLength={1000}
                value={comment}
                onChange={(e) => setJobNote({ ...jobNote, [current.id]: e.target.value })}
                placeholder="评审意见，退回或带警告通过时必填"
              />
            ) : (
              <input
                aria-label="本轮要求"
                maxLength={1000}
                value={note}
                onChange={(e) => draft(e.target.value, variant)}
                placeholder={
                  task
                    ? '为' +
                      (focus ? '「' + focus.name + '」' : '这组 ' + items.length + ' 项') +
                      '补充制作要求…'
                    : '写下本组目标…'
                }
              />
            )}
            <div className="flex items-center justify-end gap-2">{mainAction()}</div>
          </div>
        </fieldset>
        <input
          ref={file}
          type="file"
          accept="image/png"
          hidden
          aria-label="画布导入候选"
          onChange={async (e) => {
            const img = e.target.files?.[0]
            e.target.value = ''
            if (!img) return
            await importFile(img, importing.current || target.id)
          }}
        />
      </footer>
      <Dialog
        open={!!sheet}
        onOpenChange={(value) => {
          if (!value) setSheet('')
        }}
      >
        <DialogContent
          aria-describedby={undefined}
          className={cn(
            'art-dialog max-h-[90dvh] min-w-0 overflow-y-auto sm:max-w-xl',
            ['执行队列', '美术规范', '候选记录', '演练结果', '对照记录', '待评审'].includes(sheet) &&
              'sm:max-w-5xl',
          )}
        >
          <DialogTitle className="pr-8">{sheet}</DialogTitle>
          {error && (
            <p role="alert" className="text-sm">
              {error}
            </p>
          )}
          {sheet === '全部工具' && (
            <>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
                {tools.map(([key, name]) => (
                  <button
                    key={key}
                    className="flex items-center justify-between rounded-lg border p-3 text-sm hover:bg-muted"
                    onClick={() => nav(key)}
                  >
                    {name}
                    <ArrowUpRight className="size-3.5 text-muted-foreground" />
                  </button>
                ))}
              </div>
              <div className="flex flex-wrap gap-2">
                <Button
                  variant="outline"
                  onClick={() => {
                    void refresh()
                    reload((n) => n + 1)
                    setSheet('')
                  }}
                >
                  <RefreshCw />
                  重新扫描
                </Button>
                <Button variant="outline" onClick={() => dialog({ kind: 'new' })}>
                  <Plus />
                  新建家族
                </Button>
              </div>
              <p className="text-xs leading-6 text-muted-foreground">
                ↑ ↓ 切换家族　← → 切换素材　G 同组试排　按住空格看原图　Esc 回到整组
              </p>
            </>
          )}
          {sheet === '全部家族' && (
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
              {groups.map((g) => (
                <button
                  key={g.name}
                  className="group grid justify-items-center gap-2 rounded-xl border p-3 text-sm hover:bg-muted aria-pressed:border-foreground"
                  aria-pressed={g === group}
                  onClick={() => selectBatch(g.name)}
                >
                  <div className="size-12">
                    <Thumb a={g.lead} />
                  </div>
                  {g.name} · {g.items.length}
                </button>
              ))}
            </div>
          )}
          {sheet === '同组扩展' && (
            <>
              {expansions.map((g) => (
                <div className="space-y-3" key={g.key}>
                  <p className="text-sm">
                    {g.family} · {g.type} · {g.ids.length} 项
                  </p>
                  <div className="grid grid-cols-5 gap-2">
                    {g.ids.map((id) => (
                      <div className="aspect-square rounded-lg bg-muted p-2" key={id}>
                        <Thumb a={m.assets.find((a) => a.id === id)} />
                      </div>
                    ))}
                  </div>
                  <Button
                    disabled={saving}
                    onClick={async () => {
                      setSaving(true)
                      try {
                        await save({ kind: 'wave', keys: [g.key], phase: 'rest' })
                        setSheet('')
                      } catch (e) {
                        setError(String(e))
                      } finally {
                        setSaving(false)
                      }
                    }}
                  >
                    保存扩展草稿
                  </Button>
                </div>
              ))}
            </>
          )}
          {sheet === '本组批次' && (
            <>
              {expansions.length > 0 && (
                <Button onClick={() => setSheet('同组扩展')}>
                  扩展同组
                  <ArrowRight />
                </Button>
              )}
              {batches.map((t) => (
                <button
                  key={t.id}
                  className="flex items-center justify-between gap-2 rounded-lg border p-3 text-left text-sm hover:bg-muted"
                  onClick={() => change(family, t.id)}
                >
                  {t.id} · {t.title}
                  {batch === t.id && <Check className="size-4 shrink-0" />}
                </button>
              ))}
              <Button variant="outline" onClick={() => setSheet('本组素材')}>
                查看本组素材
              </Button>
              <Button onClick={() => go('library', { family })}>从图鉴自选建单</Button>
            </>
          )}
          {['本组素材', '选择导入对象'].includes(sheet) && (
            <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
              {(sheet === '选择导入对象' ? items : group.items).map((a) => (
                <button
                  key={a.id}
                  className="grid min-w-0 justify-items-center gap-1 rounded-lg border p-2 text-xs hover:bg-muted"
                  onClick={() => {
                    if (!items.includes(a)) {
                      const t = batches.find((t) => t.data.targets.some((x) => x.id === a.id))
                      if (t) change(family, t.id, a.id)
                      else dialog({ kind: 'make', ids: [a.id] })
                      return
                    }
                    select(a)
                    if (sheet === '选择导入对象') {
                      importing.current = a.id
                      file.current?.click()
                    }
                  }}
                >
                  <div className="size-16">
                    <Thumb a={a} />
                  </div>
                  <span className="max-w-full truncate">{a.name}</span>
                </button>
              ))}
            </div>
          )}
          {sheet === '查看素材' && (
            <>
              <div
                className={cn(
                  'mx-auto grid size-56 place-items-center rounded-lg bg-muted p-3',
                  dark(target.family) && 'bg-neutral-400',
                )}
              >
                <Thumb a={target} />
              </div>
              <h3 className="text-center">
                {target.name} ·{' '}
                {target.type === '程序绘制' ? '程序绘制示意' : target.size?.join(' × ') || target.type}
              </h3>
              {target.type === '声音' && <audio controls src={media(target)} />}
              <Button variant="outline" onClick={() => go('library', { family, id: target.id })}>
                查看来源与引用
                <ArrowUpRight />
              </Button>
            </>
          )}
          {sheet === '同屏实景' && scene && (
            <>
              <img
                className="mx-auto max-h-[64dvh] rounded-xl border"
                src={'/screen?id=' + scene.hash}
                alt={scene.name}
              />
              <div className="flex flex-wrap justify-center gap-1">
                {scenes.map((s) => (
                  <Button
                    key={s.key}
                    size="sm"
                    variant={s === scene ? 'default' : 'ghost'}
                    onClick={() => setShot(s.key)}
                  >
                    {s.name}
                  </Button>
                ))}
              </div>
              <div className="flex flex-wrap justify-center gap-1">
                {groups
                  .filter((g) => g.items.some((a) => scene.ids.includes(a.id)))
                  .map((g) => (
                    <Button
                      key={g.name}
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        change(g.name)
                        setShot(scene.key)
                      }}
                    >
                      {g.name}
                    </Button>
                  ))}
              </div>
            </>
          )}
          {sheet === '规范' && (
            <>
              {checks.map((c, i) => {
                const refs =
                  i === 1 ? group.rule.refs : i === 2 ? standard?.refs : i === 3 ? local?.refs : []
                const handCheck =
                  (i === 1 && group.rule.stale) ||
                  (i === 3 && !local) ||
                  (i > 1 && problems.some((p) => p.includes('参考需复核'))) ||
                  (i === 3 && problems.includes('扩展前需冻结代表件'))
                return (
                  <section className="space-y-2 border-t pt-3 text-sm" key={c.label}>
                    <div className="flex flex-wrap items-center justify-between gap-2 font-medium">
                      <h3>{c.label}</h3>
                      <div className="flex items-center gap-1">
                        <Button variant="ghost" size="sm" onClick={c.run}>
                          编辑
                        </Button>
                        {c.ok ? (
                          <span className="flex items-center gap-1 text-xs text-muted-foreground">
                            <CheckCheck className="size-4" />
                            已确认
                          </span>
                        ) : (
                          <Button
                            size="sm"
                            disabled={saving || busy || !ready}
                            aria-label={'确认' + c.label}
                            onClick={() => (handCheck ? c.run() : void approve(i))}
                          >
                            {handCheck ? '查看' : '确认'}
                          </Button>
                        )}
                      </div>
                    </div>
                    {!c.ok && (
                      <p className="leading-6 whitespace-pre-line text-muted-foreground">{c.text}</p>
                    )}
                    {!c.ok && !!refs?.length && (
                      <div className="flex flex-wrap gap-2">
                        {refs.map((r) => {
                          const a = m.assets.find((a) => a.id === r.id)
                          return (
                            a && (
                              <div
                                key={a.id}
                                className="flex items-center gap-1 rounded-md bg-muted p-1 text-xs"
                              >
                                <div className="size-8">
                                  <Thumb a={a} />
                                </div>
                                {'role' in r ? String(r.role) + ' · ' : ''}
                                {a.name}
                              </div>
                            )
                          )
                        })}
                      </div>
                    )}
                  </section>
                )
              })}
              {(cover || missing > 0) && (
                <p className="text-xs text-muted-foreground">
                  确认全局或家族文字规范后，旧单保留，按新版本另建批次。
                </p>
              )}
              {!missing && cover ? (
                <Button onClick={make}>
                  按新规范建单
                  <ArrowRight />
                </Button>
              ) : (
                !missing && <Button onClick={() => setSheet('')}>回到画布</Button>
              )}
              <Button variant="outline" onClick={() => showStyle(family)}>
                编辑家族美术规范
              </Button>
            </>
          )}
          {sheet === '美术规范' && d && (
            <StyleEditor
              key={style + d.styles.length}
              m={m}
              family={style}
              setFamily={setStyle}
              d={d}
              act={(a) => act(a, () => setSheet(''))}
            />
          )}
          {sheet === '制作要求' && (
            <>
              {task && (
                <div className="space-y-2 text-sm">
                  <strong>
                    {task.id} · {task.title}
                  </strong>
                  <p>{task.goal}</p>
                </div>
              )}
              {problems.length > 0 && (
                <p className="rounded-lg bg-muted p-3 text-sm">{problems.join(' · ')}</p>
              )}
              {briefs.map((b) => (
                <details key={b.target.id} className="border-t pt-3 text-sm">
                  <summary>
                    {b.target.name} · {b.size?.join(' × ') || '仅规划'}
                  </summary>
                  <p className="mt-3 leading-7 whitespace-pre-wrap">{b.prompt}</p>
                </details>
              ))}
              <Button onClick={() => setSheet('规范')}>查看规范</Button>
              {task && (
                <Button variant="outline" onClick={() => dialog({ kind: 'task', id: batch })}>
                  任务单与导出
                </Button>
              )}
            </>
          )}
          {sheet === '制作设置' && (
            <>
              <div className="flex items-center justify-between gap-2 text-sm">
                每项候选
                <div className="flex gap-1">
                  {[1, 2, 3, 4].map((v) => (
                    <Button
                      size="icon-sm"
                      variant={v === variant ? 'default' : 'secondary'}
                      key={v}
                      onClick={() => draft(note, v)}
                    >
                      {v}
                    </Button>
                  ))}
                </div>
              </div>
              <Button variant="outline" onClick={() => setSheet('制作要求')}>
                制作要求
              </Button>
              <Button variant="outline" onClick={() => setSheet('本组批次')}>
                本组批次
              </Button>
              {task && (
                <Button variant="outline" onClick={() => setSheet('执行队列')}>
                  执行队列
                </Button>
              )}
              {candidates.length > 0 && (
                <Button variant="outline" onClick={() => setSheet('候选记录')}>
                  候选记录
                </Button>
              )}
              <Button variant="outline" onClick={() => showStyle(family)}>
                美术规范与代表件
              </Button>
            </>
          )}
          {sheet === '冻结代表件' && current && (
            <>
              <p className="text-sm">
                将「{current.brief.target.name}」设为后续同组参考，旧指令会过期。
              </p>
              <Button
                onClick={() =>
                  void act({ kind: 'master', id: current.id, target: current.brief.target.id }, () =>
                    setSheet(''),
                  )
                }
              >
                确认冻结
              </Button>
            </>
          )}
          {sheet === '会话复核' && d && current && <CopyInstruction d={d} items={[current]} review />}
          {sheet === '交给当前会话' && d && (
            <>
              {d.paused ? (
                <Button onClick={() => void act({ kind: 'pause', paused: false })}>继续队列</Button>
              ) : taking.length ? (
                <>
                  <p className="text-sm">把指令粘贴到当前会话。候选回传后会直接出现在画布上。</p>
                  <CopyInstruction d={d} items={taking} />
                </>
              ) : (
                <p className="text-sm">没有新的待领取项。相同要求会沿用已有记录。</p>
              )}
              <Button variant="outline" onClick={() => setSheet('执行队列')}>
                查看队列
              </Button>
            </>
          )}
          {sheet === '执行队列' && d && <Queue d={d} act={act} go={go} params={params} open={showJob} />}
          {sheet === '待评审' && d && (
            <>
              {d.queue
                .filter((j) => !j.stale && j.qa && j.mode !== 'baseline' && !j.decision)
                .map((j) => (
                  <button
                    key={j.id}
                    className="flex items-center gap-3 text-left text-sm"
                    onClick={() => review(j)}
                  >
                    <img alt="" src={picture(j.output)} className="size-12 object-contain" />
                    {j.brief.batch} · {j.brief.target.name} · 候选 {j.params.variant}
                    <ChevronRight className="ml-auto size-4" />
                  </button>
                ))}
              <Button variant="outline" onClick={() => setSheet('执行队列')}>
                执行队列
              </Button>
            </>
          )}
          {sheet === '候选记录' && d && (
            <>
              {jobGroup
                .filter((j) => j.mode !== 'baseline')
                .map((j) => (
                  <button
                    key={j.id}
                    disabled={!j.qa}
                    className="flex items-center gap-3 rounded-lg border p-3 text-left text-sm hover:bg-muted"
                    onClick={() => showJob(j)}
                  >
                    <img
                      alt=""
                      src={picture(j.output || j.brief.target.hash)}
                      className="size-12 object-contain"
                    />
                    {j.brief.target.name} · 候选 {j.params.variant} ·{' '}
                    {j.decision || j.qa?.verdict || '处理中'}
                    <ChevronRight className="ml-auto size-4" />
                  </button>
                ))}
              <Button onClick={() => setSheet('')}>回到画布</Button>
            </>
          )}
          {sheet === '对照记录' && d && (
            <Review key={sample} focus={sample} params={params} d={d} go={go} act={act} />
          )}
          {sheet === '演练结果' && d && (
            <>
              {jobGroup
                .filter((j) => j.mode === 'baseline' && !j.stale)
                .map((j) => (
                  <button
                    className="flex items-center gap-3 rounded-xl border p-3 text-sm hover:bg-muted"
                    key={j.id}
                    disabled={!j.qa}
                    onClick={() => showJob(j)}
                  >
                    <img alt="" src={picture(j.brief.target.hash)} className="size-12 object-contain" />
                    {j.brief.target.name} · 原图自检
                    <span className="ml-auto">
                      {j.qa?.verdict || (j.status === 'failed' ? '失败' : '等待中')}
                    </span>
                    <ChevronRight className="size-4" />
                  </button>
                ))}
              <Button variant="outline" onClick={() => setSheet('执行队列')}>
                查看队列
              </Button>
            </>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
