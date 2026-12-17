import { chromium } from 'playwright'
import { createServer } from '../src/server.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const browser = await chromium.launch()
try {
  for (const name of ['108-meowdoku', '119-colony-flow', '120-marble-sort']) {
    const root = fs.realpathSync('../../../../../' + name)
    const server = createServer(root)
    await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
    try {
      const url = 'http://127.0.0.1:' + server.address().port
      const model = await (await fetch(url + '/api/project')).json()
      assert(model.assets.length)
      for (const width of [1340, 390]) {
        const page = await browser.newPage({ viewport: { width, height: 844 } })
        const errors = []
        page.on('pageerror', (e) => errors.push(e.message))
        for (const view of ['library', 'plan', 'audit', 'canvas']) {
          await page.goto(url + '/?page=' + view)
          await page.waitForFunction(() => document.body.innerText.length > 45, null, {
            timeout: 8000,
          })
          assert(
            await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
            name + ' ' + view,
          )
        }
        assert.deepEqual(errors, [])
        console.log(name, width, model.assets.length, 'OK')
        await page.close()
      }
    } finally {
      server.close()
    }
  }
} finally {
  await browser.close()
}
