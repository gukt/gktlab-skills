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
      await page.goto(url + '/?page=production&batch=B001')
      await page.locator('summary').filter({ hasText: '完整制作要求' }).click()
      await wait('技术规格')
      await btn('规范')
      await click('tab-style')
      await page
        .locator('textarea')
        .first()
        .fill('测试色彩' + width)
      await page.getByLabel('选择参考图').click()
      await page.getByRole('option').first().click()
      await btn('添加')
      await page.getByLabel('参考职责').click()
      await page.getByRole('option', { name: '反例' }).click()
      await click('saveArt')
      await wait('v1 · 草案')
      await btn('制作')
      await click('tab-brief')
      await page.locator('summary').filter({ hasText: '完整制作要求' }).click()
      await wait('测试色彩' + width)
      await wait('避免模仿')
      const download = page.waitForEvent('download')
      await page.getByText('导出指令', { exact: true }).click()
      const lines = fs
        .readFileSync(await (await download).path(), 'utf8')
        .trim()
        .split('\n')
      assert.equal(lines.length, 3)
      assert.equal(JSON.parse(lines[0]).mode, 'preview')
      await click('simulate')
      await wait('3 项 · 3 已完成')
      await click('tab-review')
      await wait('演练副本')
      await click('view-mask')
      assert.equal(await page.getByAltText('原图', { exact: true }).count(), 3)
      assert.equal(await page.getByRole('button', { name: '通过', exact: true }).count(), 0)
      await btn('制作')
      await click('tab-brief')
      const pathToImage = before.assets.find((a) => a.name === '放猫' && a.family === '玩法道具').path
      await page.getByLabel('导入候选').setInputFiles(path.join(root, 'game', pathToImage))
      await wait('4 项 · 4 已完成')
      await click('tab-review')
      await page.getByLabel('评审意见').fill('隔离测试')
      await btn('退回')
      await page.getByText('退回', { exact: true }).filter({ visible: true }).first().waitFor()
      await page.waitForFunction(() =>
        Array.from(document.querySelectorAll('span')).some((s) => s.textContent === '退回'),
      )
      await page.reload()
      await page.waitForFunction(() =>
        Array.from(document.querySelectorAll('span')).some((s) => s.textContent === '退回'),
      )
      assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth))
      assert.deepEqual(errors, [])
      await page.close()
      console.log(width, 'px · 规范、编译、排队、导入、退回与持久化通过')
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
