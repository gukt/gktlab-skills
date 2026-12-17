import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
const root = path.resolve(process.argv[2])
const ports = JSON.parse(fs.readFileSync(path.join(root, 'ports.json')))
const browser = await chromium.launch()
try {
  for (const width of [1340, 390]) {
    for (const app of ['gallery', 'studio']) {
      const page = await browser.newPage({ viewport: { width, height: 844 } })
      page.setDefaultTimeout(6000)
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      const url = 'http://127.0.0.1:' + ports.studio + '/'
      await page.goto(url + (app === 'studio' ? '?page=library' : 'gallery'))
      if (app === 'studio') await page.getByRole('button', { name: '图鉴', exact: true }).click()
      const card = page.locator('[data-entry]').first()
      await card.waitFor()
      await page.waitForTimeout(350)
      await page.screenshot({ path: '/tmp/' + app + width + '.png' })
      const fits = async () =>
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await fits()
      await page.getByLabel('下一页').first().click()
      await page.waitForURL(/n=2/)
      await page.getByRole('button', { name: '全部对象', exact: true }).click()
      await page.getByLabel('搜索', { exact: true }).fill('resources.assets:32423')
      await page.locator('[data-entry="resources.assets:32423"]').click()
      await page.getByRole('button', { name: '字段', exact: true }).click()
      await page.locator('[role=dialog] pre').first().filter({ hasText: '{' }).waitFor()
      await fits()
      await page.reload()
      await page.getByText('属性与来源').waitFor()
      if (app === 'studio') {
        assert.equal(await page.getByText(/替换制作/).count(), 0)
        await page.getByText('设为参考', { exact: true }).click()
        await page.getByText('已设为参考').waitFor()
      }
      await page.keyboard.press('Escape')
      await page.getByRole('button', { name: '试玩', exact: true }).click()
      await page.getByLabel('类型', { exact: true }).selectOption('精简片')
      await page.getByText('共 88 项').waitFor()
      await card.click()
      await page.locator('video').waitFor()
      await page.waitForFunction(() => document.querySelector('video')?.readyState >= 1)
      await fits()
      await page.screenshot({ path: '/tmp/' + app + width + 'detail.png' })
      assert.deepEqual(errors, [])
      console.log(app, width, 'OK')
      await page.close()
    }
  }
} finally {
  await browser.close()
}
