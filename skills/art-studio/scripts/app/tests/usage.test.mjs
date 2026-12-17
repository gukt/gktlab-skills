import { test } from 'node:test'
import assert from 'node:assert/strict'
import path from 'node:path'
import fs from 'node:fs'
import os from 'node:os'
import { init, view, load, change, markdown } from '../src/project.mjs'

function isolated(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'meow-usage-')))
  t.after(() => fs.rmSync(root, { recursive: true, force: true }))
  const write = (p, data) => {
    if (p.startsWith('assets/')) p = 'game/' + p
    fs.mkdirSync(path.dirname(path.join(root, p)), { recursive: true })
    fs.writeFileSync(path.join(root, p), data)
  }
  const get = () => view(load(root))
  return { root, write, get }
}
test('老图鉴编号只按当前允许的头像映射，不会误取排行榜的同名头像', (t) => {
  const { root, write, get } = isolated(t)
  const old = 'assets/content/home/sprites/profile/avatars/head_0009.png'
  const newPath = 'assets/content/profile/sprites/avatars/head_0009.png'
  const other = 'assets/content/gameplay/sprites/rank_activity/avatars/head_0009.png'
  write(
    'tools/art/gallery-data.js',
    'window.ATLAS_DATA = ' + JSON.stringify({ assets: [], audit: { missingOnDisk: [old] } }) + ';',
  )
  write('assets/scripts/Profile.ts', 'const PROFILE_AVATAR_IDS = [9, 10];')
  write('assets/scripts/ContentPacks.ts', "return 'profile';")
  write(
    'assets/scripts/generated/main.ts',
    'paths["avatar" + id] = x; drawProfileAvatar(state.profile.avatar);drawProfileAvatar(selected);isPlayer ? avatar : PROFILE_AVATAR_IDS',
  )
  write(other, 'avatar')
  write(newPath, 'avatar')
  init(root, 'meowdoku')
  assert.equal(get().audit.moves[0].to, newPath)
  write('assets/scripts/Profile.ts', 'const PROFILE_AVATAR_IDS = [10];')
  assert.deepEqual(get().audit.unresolved, [old])
})
test('上下层共享一张贴图，缺骨架会出现异常，独立旧配色无法误入新任务', (t) => {
  const { root, write, get } = isolated(t)
  write(
    'assets/scripts/SpineView.ts',
    '["RankBoxesDown", "RankBoxesUp"]\n["Purple", "Blue", "Green"]\nplace - 1',
  )
  write('assets/scripts/generated/main.ts', 'loadRankBoxes(ctx);rankBoxes?.playClick;rankBoxes.playGift')
  const dir = 'assets/content/feedback/spine/ui_box02/'
  for (const name of ['RankBoxGold', 'RankBoxes']) write(dir + name + '.png', name)
  for (const name of ['RankBoxesDown', 'RankBoxesUp']) {
    write(dir + name + '.atlas', 'RankBoxes.png\n')
    write(dir + name + '.skel', name)
  }
  init(root, 'meowdoku')
  const m = get()
  assert.equal(m.audit.orphan.length, 0)
  const old = m.assets.find((a) => a.status === 'superseded')
  assert.throws(
    () => change(root, m.token, { kind: 'task', ids: [old.id], title: '试验', goal: '重复' }),
    /退场/,
  )
  fs.unlinkSync(path.join(root, 'game', dir, 'RankBoxesUp.skel'))
  assert.match(get().audit.orphan.join(' '), /RankBoxesUp.skel/)
})
test('设置自动图集元数据变化后要求复核，旧单仍保留引用依据', (t) => {
  const { root, write, get } = isolated(t)
  const dir = 'assets/content/settings/sprites/'
  write(dir + 'icon_pattern.png', 'pattern')
  write(dir + 'settings-icons.pac', 'cc.SpriteAtlas')
  write(dir + 'settings-icons.pac.meta', 'v1')
  write('assets/scripts/platform/Platform.ts', 'path + "/spriteFrame"')
  write(
    'assets/scripts/generated/main.ts',
    'const sprite = {\n settingpattern: "setting/icon_pattern"\n };\nfunction drawSettingIcon(){};drawSettingsRow(patternLabel)',
  )
  init(root, 'meowdoku')
  const m = get()
  const result = change(root, m.token, {
    kind: 'task',
    ids: [m.assets[0].id],
    title: '图案',
    goal: '对照',
  })
  assert.match(markdown(result, 'B001'), /settings-icons.pac#L1/)
  assert.equal(result.tasks[0].stale, false)
  write(dir + 'settings-icons.pac.meta', 'v2')
  assert.equal(get().tasks[0].stale, true)
})
test('关联素材改名或内容变化会提示复核，导出保留建单时的对照名', (t) => {
  const { root, write, get } = isolated(t)
  const setting = 'assets/content/settings/sprites/icon_pattern.png'
  const pattern = 'assets/content/gameplay/sprites/game/pattern_icon/pattern_paw.png'
  write(setting, '开关')
  write(pattern, '猫爪')
  write('assets/scripts/generated/pattern-view.ts', "const ORIGINAL_PATTERN_NAMES = ['paw']")
  init(root, 'meowdoku')
  const m = get(),
    target = m.assets.find((a) => a.path === setting),
    ref = m.assets.find((a) => a.path === pattern)
  const result = change(root, m.token, { kind: 'task', ids: [target.id], title: '图案', goal: '对照' })
  assert.equal(result.tasks[0].stale, false)
  assert.equal(result.tasks[0].data.targets[0].related[0].fingerprint, ref.fingerprint)
  write(pattern, '另一张')
  assert.equal(get().tasks[0].stale, true)
  write(pattern, '猫爪')
  assert.equal(get().tasks[0].stale, false)
  const changed = change(root, get().token, {
    kind: 'describe',
    id: ref.id,
    family: ref.family,
    name: '更名后的图案',
    scenes: [],
  })
  assert.equal(changed.tasks[0].stale, true)
  assert.ok(markdown(changed, 'B001').includes('关联对照　' + ref.name))
  assert.doesNotMatch(markdown(changed, 'B001'), /更名后的图案/)
})
