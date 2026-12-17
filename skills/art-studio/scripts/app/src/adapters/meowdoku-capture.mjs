// Replay an existing local Cocos Web build in an isolated, offline browser context.
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import { chromium } from 'playwright'
import { load } from '../project.mjs'
import { matchesAsset } from './meowdoku-usage.mjs'
import { hash, inside, engineRoot } from '../scan.mjs'
import { fingerprint, folder } from '../evidence.mjs'
export async function capture(root) {
  const {
    catalog: { assets },
  } = load(root)
  const game = engineRoot(root, 'meowdoku')
  const web = inside(game, 'build/web-mobile')
  const build = fingerprint(game, assets),
    dir = folder(root)
  assert.ok(build)
  fs.mkdirSync(dir, { recursive: true })
  const byPath = new Map(assets.flatMap((a) => a.files.map((f) => [f.path, a.id])))
  const viewport = { width: 432, height: 960 },
    scenes = []
  const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] })
  try {
    const p = await browser.newPage({ viewport, serviceWorkers: 'block' })
    const errors = []
    p.on('pageerror', (err) => errors.push(err.message))
    const origin = 'http://127.0.0.1:41080'
    await p.route('**/*', async (route) => {
      const u = new URL(route.request().url())
      if (u.origin !== origin) return route.abort()
      try {
        const file = inside(web, decodeURIComponent(u.pathname.slice(1)) || 'index.html')
        await route.fulfill({ path: file })
      } catch {
        await route.fulfill({ status: 404, body: '' })
      }
    })
    await p.goto(origin + '/?preview=web')
    await p.waitForFunction(() => window.meowDemo && window.meowCocos, null, { timeout: 30000 })
    const tap = async (id) => {
      const { x, y } = await p.evaluate((id) => {
        const { style } = meowCocos.document
          .querySelector('#controls')
          .children.find((e) => e.dataset.id === id)
        return {
          x: ((parseFloat(style.left) + parseFloat(style.width) / 2) * innerWidth) / 100,
          y: ((parseFloat(style.top) + parseFloat(style.height) / 2) * innerHeight) / 100,
        }
      }, id)
      await p.mouse.click(x, y)
    }
    async function take(key, name, page, modal, expect) {
      await p.waitForFunction(
        ([page, modal]) => meowDemo.getState().page === page && meowDemo.getState().modal === modal,
        [page, modal],
        { timeout: 7000 },
      )
      await p.waitForTimeout(850)
      const { paths, layers, controls } = await p.evaluate(() => {
        const frames = new Map(
          [...meowCocos.document.querySelector('#game').context.frames].map(([k, v]) => [
            v,
            k.split(':')[0].replace(/^\//, ''),
          ]),
        )
        const paths = new Set(),
          layers = new Set()
        function visit(n) {
          if (!n.activeInHierarchy || n.getComponent('cc.UIOpacity')?.opacity === 0) return
          const s = n.getComponent('cc.Sprite'),
            frame = s?.spriteFrame
          if (s?.enabled && s.color.a > 0 && frames.has(frame)) {
            const r = n.getComponent('cc.UITransform').getBoundingBoxToWorld()
            if (r.xMax > 0 && r.yMax > 0 && r.xMin < 1080 && r.yMin < 2400)
              paths.add(frames.get(frame))
          }
          const sk = n.getComponent('sp.Skeleton')
          if (sk?.enabled && sk.skeletonData?.name) layers.add(sk.skeletonData.name)
          n.children.forEach(visit)
        }
        visit(cc.director.getScene())
        return {
          paths: [...paths],
          layers: [...layers],
          controls: meowCocos.document.querySelector('#controls').children.map((e) => e.dataset.id),
        }
      })
      const resolved = paths.map(matchesAsset)
      for (const layer of layers) {
        const files = [...byPath.keys()].filter((path) => path.endsWith('/' + layer + '.skel'))
        if (files.length === 1) resolved.push(files[0])
      }
      const ids = [...new Set(resolved.map((p) => byPath.get(p)).filter(Boolean))]
      const unknown = resolved.filter((p) => !byPath.has(p))
      console.log(key, ids.length, unknown, controls.join('|'), layers)
      for (const needle of expect)
        assert.ok(
          resolved.some((p) => byPath.has(p) && p.includes(needle)),
          key + ' 缺少 ' + needle,
        )
      const data = await p.screenshot()
      const digest = hash(data)
      fs.writeFileSync(path.join(dir, digest + '.png'), data)
      scenes.push({ key, name, page, modal, ids, layers, hash: digest, unknown })
    }
    await take('home', '首页', 'home', null, ['hud-challenge-fish', 'head_0009'])
    await tap('设置')
    await take('settings', '首页设置', 'home', 'settings', ['icon_music', 'icon_auto_mark'])
    await tap('close')
    await p.waitForTimeout(450)
    await tap('profile')
    await take('profile', '资料页', 'home', 'profile', ['head_0009'])
    await tap('profile-tab-frame')
    await take('frames', '经典头像框', 'home', 'profile', ['frame_0008'])
    await p.evaluate(async () => {
      const s = meowDemo.getState().state
      s.rank.endsAt = Date.now() + 86400000
      s.rank.openPending = false
      s.toolUnlocks.taught = { cat: true, hint: true, mark: true }
      s.settings.pattern = true
      await meowDemo.openLevel(58)
    })
    await take('game', '第 58 关 · 图案模式', 'game', null, [
      'pattern_icon',
      'icon_tool_locate',
      'icon_hint_lamp',
      'icon_tool_mark',
    ])
    await tap('pause')
    await take('pause', '暂停面板', 'game', 'pause', ['icon_pattern', 'icon_music'])
    await tap('test-auto-mark')
    await take('access', '自动标注说明', 'game', 'auto-mark-access', ['icon_auto_mark'])
    await p.evaluate(() => meowDemo.previewRestoredRank('board'))
    await take('rank', '排行榜', 'rank', null, ['RankBoxesDown', 'RankBoxesUp', 'top3_gold_base'])
    await tap('挑战赛说明')
    await take('guide', '排行榜说明', 'rank', 'rankinfo', ['htp_tier3_box'])
    await p.evaluate(() => meowDemo.previewRestoredRank('gift'))
    await p.waitForTimeout(3500)
    await take('gift', '赛季领奖', 'rank-sequence', null, ['RankBoxesDown', 'RankBoxesUp'])
    assert.deepEqual(errors, [])
    assert.equal(fingerprint(game, load(root).catalog.assets), build, '采集期间工程已变化')
    const index = { version: 1, build, viewport, captured: new Date().toISOString(), scenes }
    const temp = path.join(dir, process.pid + '.tmp')
    fs.writeFileSync(temp, JSON.stringify(index, null, 2))
    fs.renameSync(temp, path.join(dir, 'index.json'))
    console.log(dir)
  } finally {
    await browser.close()
  }
}
