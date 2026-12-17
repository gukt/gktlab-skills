import assert from 'node:assert/strict'
import { chromium } from 'playwright'
const browser = await chromium.launch()
try {
  for (const [port, counts] of [
    [41081, { media: 201, archive: 373, play: 304 }],
    [41191, { media: 1499, levels: 3500, play: 351 }],
  ]) {
    const base = 'http://127.0.0.1:' + port
    const list = async (p) => (await fetch(base + '/api/gallery/list?' + p)).json()
    const first = (await list('tab=media')).items[0].id
    for (const [tab, n] of Object.entries(counts)) assert.equal((await list('tab=' + tab)).total, n)
    for (const width of [1340, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 844 } })
      page.setDefaultTimeout(7000)
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      const imports = []
      await page.route('**/api/gallery/import', (route) => {
        imports.push(route.request().postDataJSON())
        return route.fulfill({ json: { added: 1, skipped: 0 } })
      })
      await page.addInitScript(
        ({ port, first }) => {
          localStorage.setItem(
            port === 41081 ? 'meowdoku-art-selection-v1' : 'colony-flow.gallery.asset-favorites',
            JSON.stringify([first]),
          )
          if (port === 41191) {
            localStorage.setItem('colony-flow.gallery.note.A-test', 'note')
            localStorage.setItem('colony-flow.gallery.extracted-favorites', '["A-test"]')
          }
        },
        { port, first },
      )
      for (const tab of Object.keys(counts)) {
        const filter = tab === 'levels' ? '&level=27' : ''
        await page.goto(base + '/gallery?tab=' + tab + filter)
        const card = page.locator('[data-entry]').first()
        await card.waitFor()
        assert(
          await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
          [port, width, tab].join(' '),
        )
        await card.click()
        await page.locator('[role=dialog] summary').last().waitFor()
        if (tab === 'levels') await page.getByText('27-victory').first().waitFor()
        await page.keyboard.press('Escape')
      }
      assert.equal(imports.length, 1)
      assert(imports[0][first].star)
      if (port === 41191) assert.deepEqual(imports[0]['A-test'], { note: 'note', star: true })
      assert.deepEqual(errors, [])
      console.log(port, width, 'OK')
      await page.close()
    }
  }
} finally {
  await browser.close()
}
