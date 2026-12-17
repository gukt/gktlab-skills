// Read-only layout smoke test against the running local studio.
import { chromium } from 'playwright'
import assert from 'node:assert/strict'
const browser = await chromium.launch()
try {
  const page = await browser.newPage()
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', (r) => {
    if (r.status() >= 400) errors.push([r.status(), r.url()])
  })
  let reads = 0
  page.on('request', (r) => {
    if (r.url().includes('/api/production')) reads++
  })
  await page.goto('http://127.0.0.1:' + Number(process.argv[2] || 4188) + '/?page=canvas', {
    waitUntil: 'networkidle',
  })
  const title = page.locator('.art-title')
  await title.waitFor()
  assert.equal(await title.locator('span.font-mono').count(), 0)
  await title.locator('button').first().click()
  const picker = page.getByRole('dialog')
  const total = await picker.locator('button[aria-pressed]').count()
  await page.keyboard.press('Escape')
  await picker.waitFor({ state: 'detached' })
  assert(total > 0)
  for (const [width, height] of [
    [1440, 900],
    [1343, 954],
    [1024, 768],
    [740, 820],
    [640, 708],
    [390, 844],
    [320, 610],
  ]) {
    await page.setViewportSize({ width, height })
    const columnsPerRow = width <= 540 ? 3 : 4
    await page.waitForFunction(
      (n) =>
        getComputedStyle(document.querySelector('.art-pieces')).gridTemplateColumns.split(' ').length ===
        n,
      columnsPerRow,
    )
    const names = new Set()
    let reference
    const geometry = () =>
      page.evaluate(() => {
        const box = (selector) => {
          const rect = document.querySelector(selector)?.getBoundingClientRect()
          return rect && [rect.x, rect.y, rect.width, rect.height]
        }
        const first = document.querySelector('.art-pieces')
        const row = [...first.children].filter(
          (tile) => tile.offsetTop === first.firstElementChild.offsetTop,
        )
        return {
          columns: row.length,
          boxes: Object.fromEntries(
            [
              '.art-title',
              '.art-views',
              '.art-pages',
              '.art-piece',
              '.piece-img',
              '.art-caption',
              '.art-scene',
              '.scene-strip',
              '.art-dock',
            ].map((selector) => [selector, box(selector)]),
          ),
        }
      })
    for (let i = 0; i < total; i++) {
      const beforeDecode = await geometry()
      await page.evaluate(() => Promise.all([...document.images].map((im) => im.decode())))
      const name = await title.locator('button').first().innerText()
      names.add(name)
      const { columns, boxes } = await geometry()
      assert.deepEqual(beforeDecode.boxes, boxes, width + ' ' + name + ' 图片加载引起位移')
      assert.equal(columns, Math.min(columnsPerRow, await page.locator('.art-piece').count()))
      reference ??= boxes
      assert.deepEqual(boxes, reference, width + ' ' + name + ' 切换家族引起位移')
      const [w, h] = await page.evaluate(() => [document.body.scrollWidth, document.body.scrollHeight])
      assert(w <= width && h <= height + 1, JSON.stringify({ width, height, name, w, h }))
      await page.keyboard.press('ArrowDown')
      if (total > 1)
        await page.waitForFunction(
          (old) => document.querySelector('.art-title button')?.innerText !== old,
          name,
        )
    }
    assert.equal(names.size, total)
    if (width === 390 && (await page.locator('.scene-strip button').count())) {
      await page.locator('.scene-strip button').first().click()
      const modal = page.getByRole('dialog')
      await modal.getByRole('img').first().waitFor()
      assert(await modal.evaluate((e) => e.scrollWidth <= e.clientWidth))
      await page.keyboard.press('Escape')
      await modal.waitFor({ state: 'detached' })
    }
    if (names.has('排行榜')) {
      const grid = page.locator('.art-pages')
      await page.goto(
        'http://127.0.0.1:' + Number(process.argv[2] || 4188) + '/?page=canvas&family=排行榜',
        { waitUntil: 'networkidle' },
      )
      assert.equal(await page.getByText('换一页', { exact: true }).count(), 0)
      assert.equal(await page.getByRole('button', { name: '上一家族' }).count(), 0)
      const tiles = grid.locator('.art-piece')
      const count = await tiles.count()
      assert(count > 12)
      const perPage = columnsPerRow * 3
      const pages = Math.ceil(count / perPage)
      const sizes = await tiles.evaluateAll((nodes) =>
        nodes.map((tile) => {
          const image = tile.querySelector('.piece-img')
          return [tile.offsetWidth, tile.offsetHeight, image.offsetWidth, image.offsetHeight]
        }),
      )
      for (const size of sizes) assert.deepEqual(size, sizes[0])
      const last = tiles.last()
      await grid.hover()
      async function atPage(index) {
        await page.waitForFunction(
          (i) => {
            const grid = document.querySelector('.art-pages')
            return (
              Math.abs(grid.children[i].getBoundingClientRect().top - grid.getBoundingClientRect().top) <
              1.1
            )
          },
          index,
          { timeout: 3000 },
        )
      }
      await page.mouse.wheel(0, 80)
      await atPage(1)
      assert.equal(await grid.locator('[aria-pressed=true]').count(), 0)
      await page.keyboard.press('PageUp')
      await atPage(0)
      await tiles.first().click()
      const selectedUrl = page.url()
      assert.deepEqual((await geometry()).boxes, reference, width + ' 选中素材后引起位移')
      await grid.hover()
      for (let n = 1; n < pages; n++) {
        await page.mouse.wheel(0, 900)
        await atPage(n)
      }
      assert.equal(page.url(), selectedUrl)
      assert.equal(await tiles.first().getAttribute('aria-pressed'), 'true')
      assert.equal(
        await last.evaluate(
          (node) =>
            node.getBoundingClientRect().bottom <=
            node.closest('.art-pages').getBoundingClientRect().bottom,
        ),
        true,
      )
      assert.equal(await page.evaluate(() => window.scrollY), 0)
      await page.mouse.wheel(0, -100)
      await atPage(pages - 2)
      await page.goto('http://127.0.0.1:' + Number(process.argv[2] || 4188) + '/?page=canvas', {
        waitUntil: 'networkidle',
      })
    }
    console.log(width, height, names.size, '组通过')
  }
  assert.deepEqual(errors, [])
  console.log('制作数据读取次数', reads)
} finally {
  await browser.close()
}
