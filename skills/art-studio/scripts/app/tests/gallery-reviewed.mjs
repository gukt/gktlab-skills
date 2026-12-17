import { chromium } from 'playwright'
import assert from 'node:assert/strict'
const base = 'http://127.0.0.1:' + Number(process.argv[2] || 41201)
const browser = await chromium.launch()
try {
  for (const width of [1340, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 844 } })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.setDefaultTimeout(9000)
    const fits = async () =>
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    // Exercise the old origin with disposable localStorage. Never write sample notes to the project.
    const imports = []
    if (width === 1340 && base.endsWith(':41201')) {
      await page.addInitScript(() =>
        localStorage.setItem(
          'ms.atlas.S01',
          JSON.stringify({ star: true, tags: 'demo', notes: 'original note' }),
        ),
      )
      await page.route('**/api/gallery/import', (route) => {
        imports.push(route.request().postDataJSON())
        return route.fulfill({ json: { added: 1, skipped: 0 } })
      })
    }
    await page.goto(base + '/gallery')
    if (width === 1340 && base.endsWith(':41201')) {
      await page.getByText(/旧图鉴标注已导入/).waitFor()
      assert.deepEqual(imports, [{ S01: { star: true, tags: 'demo', note: 'original note' } }])
      assert(await page.evaluate(() => !!localStorage.getItem('ms.atlas.S01')))
    }
    await page.getByText('共 136 项').waitFor()
    await page.waitForFunction(() => document.querySelector('article img')?.naturalWidth > 0)
    await page.screenshot({ path: '/tmp/atlas-' + width + '.png' })
    await fits()
    await page.getByLabel('关卡', { exact: true }).selectOption('11')
    await page.getByRole('button', { name: '生命', exact: true }).click()
    await page.getByRole('button', { name: '退出', exact: true }).click()
    await page.waitForURL(/scene=/)
    await page.getByRole('button', { name: '更多筛选' }).click()
    await page.getByLabel('素材类别', { exact: true }).waitFor()
    await fits()
    await page.goto(base + '/gallery?id=V16')
    await page.locator('video').first().waitFor()
    await page.waitForFunction(() => document.querySelector('video')?.readyState >= 1)
    await page.getByText('关联记录').waitFor()
    await fits()
    await page.keyboard.press('Escape')
    await page.getByRole('button', { name: '缺口', exact: true }).click()
    await page.getByText('共 17 项').waitFor()
    await page.getByRole('button', { name: '全部', exact: true }).click()
    await page.getByText(/共 211,?602 项/).waitFor()
    await page.getByLabel('搜索', { exact: true }).fill('A-000015aef40f95405d22')
    await page.locator('[data-entry="A-000015aef40f95405d22"]').click()
    await page.locator('audio').waitFor()
    await page.goto(base + '/#V41')
    await page.locator('[role=dialog] video').waitFor()
    await fits()
    assert.deepEqual(errors, [])
    console.log(width, 'OK')
    if (width === 1340 && base.endsWith(':41201')) assert.equal(imports.length, 1)
    await page.close()
  }
} finally {
  await browser.close()
}
