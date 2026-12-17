import { useState, type FormEvent } from 'react'
import { AudioLines, Braces, File, ImageOff, Pencil, Star, Type } from 'lucide-react'
import { AssetSample, hasSample } from './AssetSample'
import { Alert, AlertDescription } from './components/alert'
import { Button } from './components/button'
import { DialogDescription, DialogHeader, DialogTitle } from './components/dialog'
import { Input } from './components/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/select'
import { usePreview } from './adapters'
import { cn } from './utils'
import { media, type Asset, type Model, type Save } from './types'

export const grades: Record<string, string> = {
  observed: '实测',
  'code-verified': '源码核对',
  'derived-from-code': '代码推导',
  inferred: '推断',
  unverified: '待验证',
}
export const statuses: Record<string, string> = {
  active: '现行线索',
  superseded: '已退场',
  void: '未使用',
  unverified: '待核对',
  deleted: '已删除',
}
export type LocalEntry = { favorite?: boolean; note?: string; tags?: string }

export function Preview({ asset: a, detail = false }: { asset: Asset; detail?: boolean }) {
  const { dark } = usePreview()
  const [failed, setFailed] = useState(false)
  const [duration, setDuration] = useState('')
  const image = a.type === '图片' || a.type === '动画套件'
  const src = media(a)
  const Symbol =
    a.type === '字体'
      ? Type
      : a.type === '声音'
        ? AudioLines
        : a.type === '程序绘制'
          ? Braces
          : File
  return (
    <div
      className={cn(
        'grid aspect-4/3 w-full min-w-0 place-items-center overflow-hidden bg-muted p-4 text-muted-foreground',
        detail ? 'rounded-lg' : 'px-6 py-5',
        (image || hasSample(a)) && dark(a.family, true) && 'bg-muted-foreground/50',
      )}
    >
      {failed ? (
        <div role="status" className="flex items-center gap-2 text-sm">
          <ImageOff className="size-4" />
          预览不可用
        </div>
      ) : image ? (
        <img
          src={src}
          alt={a.name}
          loading={detail ? 'eager' : 'lazy'}
          decoding="async"
          className="size-full min-h-0 object-contain"
          onError={() => setFailed(true)}
        />
      ) : hasSample(a) ? (
        <AssetSample asset={a} />
      ) : detail && a.type === '声音' ? (
        <div className="grid w-full min-w-0 justify-items-center gap-3">
          <audio
            controls
            preload="metadata"
            aria-label={a.name}
            src={src}
            className="w-full min-w-0"
            onError={() => setFailed(true)}
            onLoadedMetadata={(e) => setDuration(e.currentTarget.duration.toFixed(2))}
          />
          {duration && <span className="text-xs">{duration} 秒</span>}
        </div>
      ) : (
        <div className="flex flex-col items-center gap-3 text-xs">
          <Symbol className="size-8" strokeWidth={1.5} />
          {detail && (a.type === '程序绘制' ? '程序绘制 · 运行画面待验证' : a.type + ' · 暂无预览')}
        </div>
      )}
    </div>
  )
}

function Edit({
  asset: a,
  model,
  save,
  done,
  cancel,
}: {
  asset: Asset
  model: Model
  save: Save
  done: () => void
  cancel: () => void
}) {
  const [family, setFamily] = useState(a.family)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fd = new FormData(event.currentTarget)
    setBusy(true)
    try {
      await save({
        kind: 'describe',
        id: a.id,
        name: fd.get('name'),
        family,
        scenes: String(fd.get('scenes'))
          .split(/[、，,]/)
          .map((x) => x.trim())
          .filter(Boolean),
        evidence: fd.get('evidence'),
      })
      done()
    } catch (err) {
      setError(err instanceof Error ? err.message : '保存失败')
      setBusy(false)
    }
  }
  return (
    <form className="grid gap-3 text-sm" onSubmit={submit}>
      <label>
        名称
        <Input name="name" className="mt-1" required defaultValue={a.name} maxLength={100} />
      </label>
      <div>
        所属家族
        <Select value={family} onValueChange={setFamily}>
          <SelectTrigger className="mt-1 w-full" aria-label="所属家族">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {model.families.map((f) => (
              <SelectItem key={f.name} value={f.name}>
                {f.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      <label>
        使用场景
        <Input
          className="mt-1"
          name="scenes"
          defaultValue={a.scenes.join('、')}
          placeholder="用顿号分隔"
        />
      </label>
      <label>
        核对依据
        <Input className="mt-1" name="evidence" maxLength={500} defaultValue={a.evidence} />
      </label>
      {error && (
        <Alert>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      <div className="flex justify-end gap-2">
        <Button type="button" variant="outline" onClick={cancel} disabled={busy}>
          取消
        </Button>
        <Button type="submit" disabled={busy}>
          保存
        </Button>
      </div>
    </form>
  )
}

export function AssetDetail({
  asset: a,
  model,
  save,
  local,
  update,
  open,
  done,
}: {
  asset: Asset
  model: Model
  save: Save
  local: LocalEntry
  update: (values: LocalEntry) => void
  open: (id: string) => void
  done: () => void
}) {
  const [editing, setEditing] = useState(false)
  const scenes = model.proof.scenes.filter((s) => s.ids.includes(a.id))
  const links = model.assets.filter((item) => a.links.includes(item.id))
  const moves = model.audit.moves.filter((move) => move.id === a.id)
  const bytes = a.files.reduce((total, f) => total + f.bytes, 0)
  function sceneNote(scene: string) {
    if (a.source === '手工登记') return a.source
    const ref = a.references.find((r) => r.note.includes(scene))
    if (!ref) return a.source
    return [ref.note === scene ? '' : ref.note, ref.file.split('/').pop() + ':' + ref.line]
      .filter(Boolean)
      .join(' · ')
  }
  const meta = [
    ['来源', a.source === grades[a.grade] ? null : a.source],
    ['证据等级', grades[a.grade] || a.grade],
    ['使用状态', statuses[a.status] || a.status],
    ['尺寸', a.size?.join(' × ')],
    ['大小', bytes ? (bytes / 1024).toFixed(1) + ' KiB' : ''],
    ['对象 ID', a.id],
    ['所属包', a.path.startsWith('assets/content/') ? a.path.split('/')[2] : null],
  ]
  return (
    <>
      <DialogHeader className="pr-6 text-left">
        <DialogTitle className="flex min-w-0 items-center gap-2">
          <span className="wrap-anywhere">{a.name}</span>
          <Button
            size="icon-sm"
            variant="ghost"
            aria-label="收藏"
            aria-pressed={!!local.favorite}
            onClick={() => update({ favorite: !local.favorite })}
          >
            <Star className={local.favorite ? 'fill-current' : ''} />
          </Button>
        </DialogTitle>
        <DialogDescription>
          {[
            a.family,
            a.type === '程序绘制' ? '程序绘制示意' : a.type,
            a.unlisted ? '旧图鉴未登记' : '',
          ]
            .filter(Boolean)
            .join(' · ')}
        </DialogDescription>
      </DialogHeader>
      <div className="grid min-w-0 items-start gap-5 md:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div className="min-w-0 space-y-3 text-sm">
          <Preview asset={a} detail />
          {!!scenes.length && (
            <section className="space-y-2">
              <h3 className="font-medium">Web 同屏 · {scenes.length}</h3>
              <div className="flex gap-2 overflow-auto">
                {scenes.map((s) => (
                  <a
                    key={s.key}
                    className="shrink-0"
                    href={'?page=scenes&shot=' + encodeURIComponent(s.key)}
                  >
                    <img className="h-28 rounded-md" src={'/screen?id=' + s.hash} alt={s.name} />
                    <p className="mt-1 text-xs text-muted-foreground">{s.name}</p>
                  </a>
                ))}
              </div>
            </section>
          )}
          {a.type === '动画套件' && (
            <p className="text-xs text-muted-foreground">贴图页 · 动作待验证</p>
          )}
          {a.files.length > 0 && (
            <details className="rounded-lg border p-3">
              <summary className="cursor-pointer text-sm font-medium">
                关联文件 · {a.files.length}
              </summary>
              <ul className="divide-y">
                {a.files.map((file) => (
                  <li key={file.path} className="space-y-1 py-2 text-xs wrap-anywhere">
                    <p>{file.path}</p>
                    {file.uuid && (
                      <p className="font-mono text-muted-foreground">UUID {file.uuid}</p>
                    )}
                    <p className="font-mono text-muted-foreground">SHA-256 {file.hash}</p>
                    {file.metaHash && (
                      <p className="font-mono text-muted-foreground">
                        .meta SHA-256 {file.metaHash}
                      </p>
                    )}
                  </li>
                ))}
              </ul>
            </details>
          )}
          <Input
            aria-label="本地标签"
            placeholder="本地标签"
            value={local.tags || ''}
            onChange={(e) => update({ tags: e.target.value })}
          />
          <Input
            aria-label="本地笔记"
            placeholder="本地笔记"
            value={local.note || ''}
            onChange={(e) => update({ note: e.target.value })}
          />
        </div>
        {editing ? (
          <Edit asset={a} model={model} save={save} done={done} cancel={() => setEditing(false)} />
        ) : (
          <div className="min-w-0 space-y-4 text-sm wrap-anywhere">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="font-medium">素材信息</h3>
              <Button
                size="sm"
                variant="outline"
                data-act="editDetail"
                onClick={() => setEditing(true)}
              >
                <Pencil />
                编辑
              </Button>
            </div>
            <dl className="space-y-1.5">
              {meta.map(([label, value]) =>
                value ? (
                  <div className="grid grid-cols-[5em_minmax(0,1fr)] gap-1" key={label}>
                    <dt className="text-muted-foreground">{label}</dt>
                    <dd className={label === '对象 ID' ? 'font-mono text-xs' : ''}>{value}</dd>
                  </div>
                ) : null,
              )}
            </dl>
            {a.path && <p className="text-xs text-muted-foreground">{a.path}</p>}
            {moves.map((move) => (
              <p key={move.from} className="text-xs text-muted-foreground">
                原路径　{move.from}
                <br />
                {move.reason}
              </p>
            ))}
            <section className="space-y-2">
              <h3 className="font-medium">使用场景</h3>
              {a.scenes.length ? (
                <ul className="divide-y rounded-lg border">
                  {a.scenes.map((scene) => (
                    <li key={scene} className="px-3 py-2">
                      {scene}
                      <p className="mt-0.5 text-xs text-muted-foreground">{sceneNote(scene)}</p>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-muted-foreground">待核对</p>
              )}
              {a.usage && <p>{a.usage}</p>}
              {a.evidence && a.evidence !== a.usage && (
                <p className="text-xs text-muted-foreground">{a.evidence}</p>
              )}
            </section>
            {a.references.length > 0 && (
              <section>
                <h3 className="font-medium">引用依据</h3>
                <ul className="divide-y">
                  {a.references.map((r, i) => (
                    <li key={i} className="py-2">
                      {r.note}
                      <p className="mt-1 font-mono text-xs text-muted-foreground">
                        {r.file}
                        {r.line > 0 && ':' + r.line}
                      </p>
                    </li>
                  ))}
                </ul>
              </section>
            )}
            {links.length > 0 && (
              <section>
                <h3 className="mb-2 font-medium">关联素材 · {links.length}</h3>
                <div className="flex flex-wrap gap-1.5">
                  {links.map((other) => (
                    <Button
                      variant="outline"
                      size="sm"
                      className="h-auto max-w-full whitespace-normal wrap-anywhere"
                      key={other.id}
                      onClick={() => open(other.id)}
                    >
                      {other.name}
                    </Button>
                  ))}
                </div>
              </section>
            )}
          </div>
        )}
      </div>
    </>
  )
}
