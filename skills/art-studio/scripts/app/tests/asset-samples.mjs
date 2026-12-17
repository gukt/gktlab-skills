// Read-only preview coverage for the Meowdoku adapter.
import { chromium } from 'playwright'
import assert from 'node:assert/strict'
const url = 'http://127.0.0.1:' + Number(process.argv[2] || 4188)
const browser = await chromium.launch()
try {
  const page = await browser.newPage({ viewport: { width: 1343, height: 954 } })
  page.setDefaultTimeout(6000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', (r) => {
    if (r.status() >= 400) errors.push([r.url(), r.status()])
  })
  const open = (search) => page.goto(url + '/?' + search, { waitUntil: 'networkidle' })
  await open('page=canvas&family=棋盘标记')
  const grid = page.locator('.art-pages')
  const tiles = grid.locator('.art-piece')
  assert.equal(await tiles.count(), 5)
  assert.equal(await tiles.locator('img').count(), 1)
  assert.equal(await tiles.locator('.asset-sample').count(), 4)
  assert.equal(await tiles.locator('svg.lucide').count(), 0)
  const board = page.getByRole('button', { name: '选中棋盘色块与边线' })
  const sample = board.locator('.asset-sample')
  assert.equal(await sample.locator('rect').count(), 17)
  const bounds = await grid.boundingBox()
  for (const name of ['灰度', '轮廓', '32 px', '原色']) {
    await page.getByRole('button', { name, exact: true }).click()
    const result = await sample.evaluate((el) => [el.style.filter, el.getBoundingClientRect().width])
    if (name === '32 px') assert.equal(result[1], 32)
    assert.equal(result[0], name === '灰度' ? 'grayscale(1)' : name === '轮廓' ? 'brightness(0)' : '')
    assert.deepEqual(await grid.boundingBox(), bounds)
  }
  await board.click()
  await page.locator('.art-caption').getByRole('button', { name: '棋盘色块与边线' }).click()
  await page.getByRole('dialog').locator('.asset-sample rect').first().waitFor()
  assert.match(await page.getByRole('dialog').innerText(), /程序绘制示意/)
  await page.keyboard.press('Escape')
  await page.getByRole('dialog').waitFor({ state: 'detached' })
  await page.setViewportSize({ width: 390, height: 844 })
  await page.waitForFunction(
    () =>
      getComputedStyle(document.querySelector('.art-pieces')).gridTemplateColumns.split(' ').length ===
      3,
  )
  for (const tile of await tiles.all()) {
    assert(
      await tile.evaluate((el) => {
        const parent = el.querySelector('.piece-img').getBoundingClientRect()
        const graphic = el.querySelector('img,svg.asset-sample').getBoundingClientRect()
        return (
          graphic.width > 0 &&
          graphic.height > 0 &&
          graphic.width <= parent.width &&
          graphic.height <= parent.height
        )
      }),
    )
  }
  await page.setViewportSize({ width: 1343, height: 954 })
  await open('page=library&type=程序绘制')
  const samples = page.locator('.tile .asset-sample')
  assert.equal(await samples.count(), 18)
  for (const box of await samples.evaluateAll((els) =>
    els.map((el) => {
      const b = el.getBBox()
      return {
        name: el.getAttribute('aria-label'),
        width: b.width,
        height: b.height,
        shapes: el.querySelectorAll('rect,circle,path,image').length,
      }
    }),
  ))
    assert(box.shapes && box.width > 0 && box.height > 0, box.name)
  assert.equal(await samples.locator('image').count(), 22)
  await open('page=library&type=字体')
  await page.waitForFunction(
    () => document.querySelectorAll('.tile .asset-sample g[font-family]').length === 10,
  )
  assert.equal(await samples.count(), 10)
  assert(
    await samples.evaluateAll((els) =>
      els.every((el) =>
        document.fonts.check('16px ' + el.querySelector('g').getAttribute('font-family')),
      ),
    ),
  )
  assert.deepEqual(errors, [])
  console.log('棋盘标记 5 项、四种显示模式、详情、18 个程序示意和 10 套字体通过')
} finally {
  await browser.close()
}
