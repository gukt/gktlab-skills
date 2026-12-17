import { chromium } from 'playwright'
import { folder } from '../src/evidence.mjs'
import { createServer } from '../src/server.mjs'
import { load, view } from '../src/project.mjs'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import assert from 'node:assert/strict'
const source = fs.realpathSync(process.argv[2] || '../../../../../108-meowdoku')
const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'art-studio-ui-')))
const project = view(load(source))
const browser = await chromium.launch()
let server
try {
  for (const dir of [
    'game/assets/content',
    'game/assets/scripts',
    'game/native/engine',
    '.studio/project.json',
    'tools/art/gallery-data.js',
  ])
    fs.cpSync(path.join(source, dir), path.join(tmp, dir), { recursive: true })
  if (project.proof.status === 'current') {
    fs.cpSync(path.join(source, 'game/build/web-mobile'), path.join(tmp, 'game/build/web-mobile'), {
      recursive: true,
    })
    fs.cpSync(folder(source), folder(tmp), { recursive: true })
  }
  server = createServer(tmp)
  await new Promise((done) => server.listen(0, '127.0.0.1', done))
  fs.mkdirSync('.local', { recursive: true })
  for (const width of [1340, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 920 } })
    page.setDefaultTimeout(7000)
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('response', (r) => {
      if (r.status() >= 400) errors.push([r.status(), r.url()])
    })
    const el = (s) => page.locator(s)
    const click = (act, val) =>
      act === 'close'
        ? page.keyboard.press('Escape')
        : el('[data-act="' + act + '"]' + (val ? '[data-val="' + val + '"]' : ''))
            .first()
            .click()
    await page.goto('http://127.0.0.1:' + server.address().port+'/?page=board')
    await el('.family').first().waitFor()
    await page.waitForLoadState('networkidle')
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
    await page.screenshot({ path: '.local/board-' + width + '.png' })
    await click('openGroup', '玩法道具')
    assert.equal(await el('.tile').count(), 3)
    await click('compare')
    assert.equal(await el('.contact.compact img').count(), 3)
    assert.equal(
      await el('.contact.compact img')
        .first()
        .evaluate((im) => im.width),
      32,
    )
    assert.equal(
      await el('.tools img')
        .last()
        .evaluate((im) => im.width),
      30,
    )
    await page.waitForLoadState('networkidle')
    await page.screenshot({ path: '.local/comparison-' + width + '.png' })
    await click('close')
    await el('[role=dialog]').waitFor({ state: 'hidden' })
    await click('chooseAll')
    await click('make')
    await el('textarea').fill('检查图标与角标')
    await el('form .primary').click()
    await el('[data-act=task]').first().waitFor()
    const id = view(load(tmp)).tasks[0].id
    await click('task', id)
    assert.match(await el('[role=dialog]').innerText(), /第 21 关解锁/)
    for (const [title, pattern] of [
      ['Agent 清单', /plan-only/],
      ['导出 Markdown', /SHA-256/],
    ]) {
      const waiting = page.waitForEvent('download')
      await el('[role=dialog]').getByText(title, { exact: true }).click()
      assert.match(fs.readFileSync(await (await waiting).path(), 'utf8'), pattern)
    }
    await click('state', id + '|待评审')
    await el('[role=dialog]').waitFor({ state: 'hidden' })
    await click('nav', 'rules')
    await click('rule', '玩法道具')
    await el('textarea').fill('保持现有高光 ' + width)
    await el('form .primary').click()
    await el('[role=dialog]').waitFor({ state: 'hidden' })
    await page.reload()
    await click('nav', 'tasks')
    assert.match(await el('main').innerText(), /需复核/)
    await click('nav', 'library')
    await el('#query').fill('icon_hint_lamp')
    assert.equal(await el('.tile').count(), 1)
    await click('detail')
    assert.match(await el('[role=dialog]').innerText(), /源码核对/)
    await click('close')
    await click('nav', 'audit')
    await click('pending')
    await el('#count').waitFor()
    assert.equal(
      (await el('#count').innerText()).trim(),
      '共 ' + project.assets.filter((a) => a.pending).length + ' 项',
    )
    await click('nav', 'audit')
    await click('unlisted')
    await el('#count').waitFor()
    const unlisted = project.assets.filter((a) => a.unlisted).length
    assert.equal((await el('#count').innerText()).trim(), '共 ' + unlisted + ' 项')
    const start = await el('.tile').count()
    assert(start >= 24 && start % 24 === 0 && start < unlisted)
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight))
    await page.waitForFunction((n) => document.querySelectorAll('.tile').length > n, start)
    const visit = async (query) => {
      await page.goto('http://127.0.0.1:' + server.address().port + '/?page=library&' + query)
      await el('#count').waitFor()
    }
    await visit('family=棋盘图案&grade=derived-from-code&scene=提示画面')
    assert.equal(await el('.tile').count(), 12)
    await click('favorite')
    await click('detail')
    await el('[role=dialog]').waitFor()
    await page.getByLabel('本地笔记').fill('小格复查')
    await page.reload()
    await el('[role=dialog]').waitFor()
    assert.equal(await page.getByLabel('本地笔记').inputValue(), '小格复查')
    await el('[role=dialog]').getByText('图案', { exact: true }).last().click()
    await el('[role=dialog]').locator('li').filter({ hasText: '暂停面板' }).first().waitFor()
    assert(
      await page.evaluate(
        () =>
          document.querySelector('[role=dialog]').scrollWidth <=
          document.querySelector('[role=dialog]').clientWidth,
      ),
    )
    await click('close')
    await visit('family=设置图标')
    await page.waitForLoadState('networkidle')
    await page.screenshot({ path: '.local/settings-' + width + '.png' })
    assert.equal(await el('.tile').count(), 6)
    await click('detail')
    await el('[role=dialog]').waitFor()
    await page
      .locator('[role=dialog]')
      .evaluate((el) => Promise.all(el.getAnimations().map((a) => a.finished)))
    await page.screenshot({ path: '.local/usage-' + width + '.png' })
    assert.match(await el('[role=dialog]').innerText(), /自动标注说明/)
    await click('close')
    await page.waitForFunction(() => document.activeElement?.dataset.act === 'detail')
    await visit('favorites=1')
    assert.equal(await el('.tile').count(), 1)
    await visit('status=superseded')
    assert.equal(await el('.tile').count(), 4)
    assert(await el('.tile button[aria-label^=选择]').first().isDisabled())
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
    if (project.proof.status === 'current') {
      await click('nav', 'scenes')
      await click('shot', 'pause')
      await page.getByRole('img', { name: '暂停面板', exact: true }).waitFor()
      await page.getByRole('button', { name: '查看图鉴' }).click()
      assert.match(
        await el('#count').innerText(),
        new RegExp('共 ' + project.proof.scenes.find((s) => s.key === 'pause').ids.length + ' 项'),
      )
    }
    await click('nav', 'tasks')
    await click('nav', 'plan')
    assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
    await page.screenshot({ path: '.local/plan-' + width + '.png' })
    const down = page.waitForEvent('download')
    await page.getByText('导出计划', { exact: true }).click()
    assert.equal(JSON.parse(fs.readFileSync(await (await down).path())).mode, 'plan-only')
    if (width === 1340) {
      await page.getByLabel('设置图标代表件').click()
      await page.getByRole('option', { name: '自动标注', exact: true }).click()
      await click('pickGroup', '设置图标')
      await click('pickGroup', '棋盘图案')
    } else {
      await click('phase', 'rest')
      await click('pickGroup', '设置图标')
    }
    await click('wave')
    await click('confirmWave')
    await el('[data-act=task]').first().waitFor()
    const changed = view(load(tmp))
    const task = changed.tasks.find((t) => t.data.family.name === '设置图标')
    assert.equal(task.data.targets.length, width === 1340 ? 1 : 5)
    if (width === 1340) assert.equal(task.data.targets[0].name, '自动标注')
    if (project.proof.status === 'current') assert.ok(task.data.context.scenes.length)
    assert.deepEqual(errors, [])
    console.log(width, 'px OK', id)
    await page.close()
  }
  assert.equal(project.token, view(load(source)).token)
} finally {
  await browser.close()
  server?.close()
  fs.rmSync(folder(tmp), { recursive: true, force: true })
  fs.rmSync(tmp, { recursive: true, force: true })
}
