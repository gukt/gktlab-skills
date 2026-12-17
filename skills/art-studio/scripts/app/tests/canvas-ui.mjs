import { chromium } from 'playwright'
import { createServer } from '../src/server.mjs'
import { productionFolder } from '../src/production.mjs'
import { load, view } from '../src/project.mjs'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import assert from 'node:assert/strict'
const source = fs.realpathSync(process.argv[2] || '../../../../../108-meowdoku')
const before = view(load(source))
const browser = await chromium.launch()
try {
  for (const width of [1340, 390]) {
    const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio-qa-')))
    let server
    try {
      for (const dir of [
        'game/assets/content',
        'game/assets/scripts',
        'game/native/engine',
        '.studio/project.json',
        'tools/art/gallery-data.js',
      ])
        fs.cpSync(path.join(source, dir), path.join(root, dir), { recursive: true })
      server = createServer(root)
      await new Promise((r) => server.listen(0, '127.0.0.1', r))
      const url = 'http://127.0.0.1:' + server.address().port
      const page = await browser.newPage({ viewport: { width, height: 920 } })
      page.setDefaultTimeout(12000)
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      page.on('response', (r) => {
        if (!r.ok()) errors.push([r.status(), r.url()])
      })
      const click = (act) =>
        page
          .locator('[data-act="' + act + '"]')
          .first()
          .click()
      const btn = (name) => page.getByRole('button', { name, exact: true }).first().click()
      const wait = async (text) => page.getByText(text, { exact: false }).first().waitFor()

      try {
        await page.goto(url)
        await btn('核对制作规范')
        await page.keyboard.press('Escape')
        await page.locator('[role=dialog]').waitFor({ state: 'detached' })
        await btn('灰度')
        await btn('选中提示')
        assert.equal(
          await page.getByRole('button', { name: '选中提示' }).getAttribute('aria-pressed'),
          'true',
        )
        await page.getByLabel('本轮要求').fill('保留留白')
        await page.keyboard.press('Control+k')
        const jump = page.getByRole('combobox', { name: '快速跳转' })
        await jump.fill('设置图标')
        await jump.press('Enter')
        await wait('待选代表件')
        await page.locator('[role=dialog]').waitFor({ state: 'detached' })
        await page.keyboard.press('ArrowUp')
        await wait('3 项规范待确认')
        await btn('选中提示')
        assert.equal(await page.getByLabel('本轮要求').inputValue(), '保留留白')
        await page.reload()
        await page.getByRole('button', { name: '核对制作规范' }).waitFor()
        assert.equal(
          await page.getByRole('button', { name: '灰度' }).getAttribute('aria-pressed'),
          'true',
        )
        assert.equal(
          await page.getByRole('button', { name: '选中提示' }).getAttribute('aria-pressed'),
          'true',
        )
        await btn('核对制作规范')
        for (const name of ['确认全局规范', '确认玩法道具 · 家族规范', '确认全局美术规范'])
          await btn(name)
        await btn('按新规范建单')
        await page.locator('form .primary').click()
        await page.locator('[data-act=canvas-enqueue]').waitFor()
        assert.equal(await page.getByLabel('本轮要求').inputValue(), '保留留白')
        await click('canvas-enqueue')
        await page.context().grantPermissions(['clipboard-read', 'clipboard-write'], { origin: url })
        await btn('复制会话指令 · 1 项')
        const message = await page.evaluate(() => navigator.clipboard.readText())
        assert(message.includes(String(server.address().port)))
        await page.keyboard.press('Escape')
        await page.locator('[role=dialog]').waitFor({ state: 'detached' })
        const session = async (action) => {
          const res = await fetch(url + '/api/session', {
            method: 'POST',
            headers: { Origin: url, 'Content-Type': 'application/json' },
            body: JSON.stringify({ action }),
          })
          const result = await res.json()
          assert(res.ok, result.error)
          return result
        }
        const jobs = await session({ kind: 'list' })
        assert.equal(jobs.length, 1)
        const [{ id }] = jobs
        assert(message.includes(id))
        const { claim, params, source: original } = await session({ kind: 'take', id })
        assert.equal(params.instruction, '保留留白')
        await session({ kind: 'submit', id, claim, image: fs.readFileSync(original).toString('base64') })
        await page.getByLabel('评审意见').fill('调整轮廓')
        assert(await page.getByRole('button', { name: '通过', exact: true }).isDisabled())
        await btn('同组试排')
        assert.equal(await page.locator('[data-act=lineup] img').count(), 3)
        assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
        await btn('单项对照')
        await page.keyboard.press('g')
        await page.locator('[data-act=lineup]').waitFor()
        await page.keyboard.press('g')
        const hold = page.getByRole('button', { name: '按住看原图' })
        await hold.focus()
        await page.keyboard.down('Space')
        assert.equal(await page.locator('.proof-piece span').last().innerText(), '原图')
        await page.keyboard.up('Space')
        await page.getByText('候选 1', { exact: true }).waitFor()
        await btn('退回')
        await btn('单项返工')
        await wait('交给当前会话')
        assert.equal((await session({ kind: 'list' })).length, 1)
        await page.keyboard.press('Escape')
        await page.locator('[role=dialog]').waitFor({ state: 'detached' })
        await page.keyboard.press('Escape')
        await page.locator('[role=dialog]').waitFor({ state: 'detached' })
        const transfer = await page.evaluateHandle((data) => {
          const dt = new DataTransfer()
          dt.items.add(
            new File([Uint8Array.from(atob(data), (c) => c.charCodeAt(0))], 'candidate.png', {
              type: 'image/png',
            }),
          )
          return dt
        }, fs.readFileSync(original).toString('base64'))
        await page
          .getByRole('button', { name: '选中放猫' })
          .dispatchEvent('drop', { dataTransfer: transfer })
        await wait('待评审 · 放猫')
        await page.getByLabel('评审意见').waitFor()
        assert.equal(new URL(page.url()).searchParams.get('page'), 'canvas')
        assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
        assert.deepEqual(errors, [])
        console.log(width, 'px · 画布切组、规范、续单、领取、回传、退回、单项返工、拖放通过')
      } catch (e) {
        console.error(await page.locator('body').innerText(), errors)
        throw e
      }
      await page.close()
    } finally {
      server?.close()
      fs.rmSync(productionFolder(root), { recursive: true, force: true })
      fs.rmSync(root, { recursive: true, force: true })
    }
  }
  assert.equal(view(load(source)).token, before.token)
} finally {
  await browser.close()
}
