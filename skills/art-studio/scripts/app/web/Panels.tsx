import { useState, type ReactNode } from 'react'
import { Button } from './components/button'
import { Input } from './components/input'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from './components/dialog'
import { Alert, AlertDescription } from './components/alert'
import { cn } from './utils'
import { media, type Asset, type Model, type Save, type Rule } from './types'

export type Panel =
  | { kind: 'new' }
  | { kind: 'rule'; name: string }
  | { kind: 'make'; ids: string[]; goal?: string; previous?: import('./types').Task }
  | { kind: 'compare'; items: Asset[] }
  | { kind: 'task'; id: string }
const version = (r: Rule) => 'v' + r.version + (r.approved ? ' · 已确认' : ' · 草案')
export function Downloads({ id }: { id: string }) {
  return (
    <>
      <Button variant="outline" size="sm" asChild>
        <a href={'/api/export?id=' + id} download>
          导出 Markdown
        </a>
      </Button>
      <Button variant="outline" size="sm" asChild>
        <a href={'/api/export?format=jsonl&id=' + id} download>
          Agent 清单
        </a>
      </Button>
    </>
  )
}
function Comparison({ items }: { items: Asset[] }) {
  const trio = ['icon_tool_locate_m01', 'icon_hint_lamp', 'icon_tool_mark_golden_x'].map((key) =>
    items.find((a) => a.path.endsWith('/' + key + '.png')),
  )
  return (
    <div className="space-y-5">
      {trio.every(Boolean) && (
        <>
          <h3>工具栏比例示意 · 390 宽</h3>
          <div className="tools flex justify-center gap-6 rounded-lg bg-muted py-6 sm:gap-10">
            {trio.map((a, i) => (
              <div
                key={a!.id}
                className="relative grid size-[59px] place-items-center rounded-full bg-background shadow-sm"
              >
                <img alt={a!.name} src={media(a!)} width={i === 2 ? 30 : 39} />
                <b className="absolute -right-1 -bottom-1 grid size-[23px] place-items-center rounded-full bg-primary text-primary-foreground">
                  3
                </b>
              </div>
            ))}
          </div>
        </>
      )}
      {[64, 32].map((n) => (
        <section key={n}>
          <h3 className="mb-2 text-sm font-medium">
            {n} px · {n === 64 ? '浅底' : '深底灰度'}
          </h3>
          <div
            className={cn(
              'contact grid grid-cols-[repeat(auto-fit,minmax(78px,1fr))] gap-3 rounded-lg p-3',
              n === 32 ? 'compact bg-primary text-primary-foreground' : 'bg-muted',
            )}
          >
            {items.map((a) => (
              <figure key={a.id} className="flex min-w-0 flex-col items-center justify-end gap-2">
                <img
                  src={media(a)}
                  alt={a.name}
                  width={n}
                  height={n}
                  className={cn('object-contain', n === 32 ? 'size-8 grayscale' : 'size-16')}
                />
                <figcaption className="max-w-full truncate text-xs">{a.name}</figcaption>
              </figure>
            ))}
          </div>
        </section>
      ))}
    </div>
  )
}
export function Panels({
  model,
  panel,
  save,
  open,
  close,
  opener,
}: {
  model: Model
  panel: Panel
  save: Save
  open: (p: Panel) => void
  close: () => void
  opener: HTMLElement | null
}) {
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  const write = async (action: Record<string, unknown>) => {
    setBusy(true)
    try {
      await save(action)
      close()
    } catch (e) {
      setError(String(e))
    } finally {
      setBusy(false)
    }
  }
  function form(content: ReactNode, submit: (f: FormData) => Record<string, unknown>, label: string) {
    return (
      <form
        onSubmit={(e) => {
          e.preventDefault()
          void write(submit(new FormData(e.currentTarget)))
        }}
        className="space-y-4 text-sm"
      >
        {content}
        <div className="flex justify-end gap-3">
          <Button type="button" variant="outline" onClick={close}>
            取消
          </Button>
          <Button disabled={busy} className="primary">
            {label}
          </Button>
        </div>
      </form>
    )
  }
  const textArea =
    'mt-2 w-full rounded-lg border bg-background px-3 py-2 leading-relaxed focus-visible:outline-ring'
  const familyName = panel.kind === 'rule' ? panel.name : ''
  let content: ReactNode, title: string
  switch (panel.kind) {
    case 'rule':
    case 'new': {
      const family = model.families.find((f) => f.name === familyName)
      const current = family || model.global
      const candidates = family
        ? model.assets.filter(
            (a) =>
              a.family === family.name &&
              ['图片', '动画套件'].includes(a.type) &&
              !['deleted', 'void'].includes(a.status),
          )
        : []
      title = panel.kind === 'new' ? '新建家族' : (familyName || '全局规范') + ' · ' + version(current)
      content = form(
        <>
          {panel.kind === 'new' && (
            <label className="block">
              家族名称
              <Input name="name" required maxLength={32} />
            </label>
          )}
          <label className="block">
            视觉要求
            <textarea
              name="content"
              className={textArea}
              required
              maxLength={4000}
              rows={5}
              defaultValue={panel.kind === 'new' ? '' : current.content}
            />
          </label>
          {family?.stale && <p>参考有变化，保存会按当前文件重新记录。</p>}
          {candidates.length > 0 && (
            <>
              <h3>同组参考图</h3>
              <div className="grid max-h-72 grid-cols-[repeat(auto-fill,minmax(96px,1fr))] gap-2 overflow-auto">
                {candidates.map((a) => (
                  <label
                    className="relative grid cursor-pointer justify-items-center gap-1 rounded-lg border bg-muted p-2 has-checked:border-foreground"
                    key={a.id}
                  >
                    <input
                      className="absolute top-1 left-1 accent-foreground"
                      type="checkbox"
                      name="refs"
                      value={a.id}
                      defaultChecked={family?.refs.some((r) => r.id === a.id)}
                    />
                    <img src={media(a)} loading="lazy" className="size-16 object-contain" alt="" />
                    <span className="max-w-full truncate text-xs">{a.name}</span>
                    {(a.pending || a.status === 'superseded') && (
                      <span className="text-xs text-muted-foreground">仅作留存</span>
                    )}
                  </label>
                ))}
              </div>
            </>
          )}
          {panel.kind === 'rule' && (
            <label className="flex items-center gap-2">
              <input className="accent-foreground" type="checkbox" name="approved" />
              确认本版规范
            </label>
          )}
        </>,
        (f) =>
          panel.kind === 'new'
            ? { kind: 'family', content: f.get('content'), name: f.get('name') }
            : {
                kind: 'rule',
                family: familyName,
                refs: f.getAll('refs'),
                approved: f.has('approved'),
                content: f.get('content'),
              },
        panel.kind === 'new' ? '保存' : '保存新版本',
      )
      break
    }
    case 'compare':
      title = '同组对照 · ' + panel.items[0].family
      content = <Comparison items={panel.items} />
      break
    case 'make': {
      const selected = model.assets.filter((a) => panel.ids.includes(a.id)),
        f = model.families.find((x) => x.name === selected[0]?.family)
      title = '新建批次任务'
      const scenes = [
        ...new Set(selected.flatMap((a) => (a.scenes.length ? a.scenes : ['待核对使用场景']))),
      ]
      if (!f || selected.length !== panel.ids.length || selected.some((a) => a.family !== f.name))
        content = '素材已变化，请重新选择。'
      else if (f.stale) content = '请先核对家族参考图并保存规范。'
      else
        content = form(
          <>
            <label className="block">
              任务名称
              <Input
                required
                maxLength={100}
                name="title"
                defaultValue={panel.previous?.title ?? f.name + ' · ' + selected.length + ' 项'}
              />
            </label>
            <label className="block">
              本批目标
              <textarea
                defaultValue={panel.previous?.goal ?? panel.goal}
                required
                name="goal"
                rows={3}
                maxLength={4000}
                className={textArea}
              />
            </label>
            <p className="wrap-anywhere">{selected.map((a) => a.name).join('、')}</p>
            <h3 className="font-semibold">关联验收 · {scenes.length}</h3>
            <p>{scenes.join('、')}</p>
            <div className="rounded-lg bg-muted p-4">
              全局 {version(model.global)}　家族 {version(f)}
              <p className="mt-2">{f.content}</p>
            </div>
          </>,
          (data) => ({
            kind: 'task',
            previous: panel.previous?.id,
            ids: panel.ids,
            title: data.get('title'),
            goal: data.get('goal'),
          }),
          '保存草稿',
        )
      break
    }
    case 'task': {
      const task = model.tasks.find((t) => t.id === panel.id)!
      const d = task.data
      title = task.id + '　' + task.title
      const refs = d.family.refs.filter(
        (r) => model.assets.find((a) => a.id === r.id)?.fingerprint === r.fingerprint,
      )
      const action = (status: string) => (
        <Button
          size="sm"
          data-act="state"
          data-val={task.id + '|' + status}
          disabled={busy}
          onClick={() => write({ kind: 'status', id: task.id, status })}
        >
          {status === '已归档' ? '归档' : status === '草稿' ? '恢复草稿' : '提交待评审'}
        </Button>
      )
      content = (
        <div className="space-y-4 text-sm wrap-anywhere">
          <p>
            {task.status}
            {task.stale ? ' · 需复核' : ''}　{task.goal}
          </p>
          <h3 className="font-medium">全局规范 · {version(d.global)}</h3>
          <p>{d.global.content}</p>
          <h3 className="font-medium">
            {d.family.name} · {version(d.family)}
          </h3>
          <p>{d.family.content}</p>
          <div className="flex flex-wrap gap-3">
            {refs.map((a) => (
              <img
                className="size-16 rounded-lg bg-muted object-contain p-1"
                key={a.id}
                src={media(a)}
                alt={a.name}
              />
            ))}
          </div>
          {d.family.held && (
            <p className="text-xs text-muted-foreground">
              已排除旧参考　{d.family.held.map((r) => r.name).join('、')}
            </p>
          )}
          {d.companions && <p>前序对照（未确认）　{d.companions.map((r) => r.name).join('、')}</p>}
          <h3 className="font-medium">计划调整</h3>
          <ul className="divide-y">
            {d.targets.map((a) => (
              <li key={a.id} className="py-2">
                {a.name} · {a.source}
                <p className="text-xs text-muted-foreground">{a.path || a.id}</p>
                {a.usage && <p>{a.usage}</p>}
              </li>
            ))}
          </ul>
          <h3 className="font-medium">待验收场景</h3>
          {d.context && <p>Web 同屏基线　{d.context.scenes.map((s) => s.name).join('、')}</p>}
          <ul className="divide-y">
            {d.checks.map((c) => (
              <li className="py-2" key={c.name}>
                {c.name}
                <p className="text-muted-foreground">{c.note}</p>
              </li>
            ))}
          </ul>
          <div className="flex flex-wrap gap-2">
            <Downloads id={task.id} />
            <Button
              variant="outline"
              size="sm"
              onClick={() => open({ kind: 'make', previous: task, ids: d.targets.map((a) => a.id) })}
            >
              按当前版本另建
            </Button>
            {action(task.status === '已归档' ? '草稿' : '已归档')}
            {!task.stale && task.status === '草稿' && action('待评审')}
          </div>
        </div>
      )
      break
    }
  }
  return (
    <Dialog
      defaultOpen
      onOpenChange={(v) => {
        if (!v) close()
      }}
    >
      <DialogContent
        className="max-h-[90dvh] overflow-y-auto sm:max-w-2xl"
        onCloseAutoFocus={(e) => {
          e.preventDefault()
          opener?.focus({ preventScroll: true })
        }}
      >
        <DialogHeader>
          <DialogTitle className="pr-6 leading-snug wrap-anywhere">{title}</DialogTitle>
          <DialogDescription className="sr-only">{model.name}</DialogDescription>
        </DialogHeader>
        {content}
        {error && (
          <Alert>
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}
      </DialogContent>
    </Dialog>
  )
}
