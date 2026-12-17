import assert from 'node:assert/strict'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { chromium } from 'playwright'
import { PNG } from 'pngjs'
import { init } from '../src/project.mjs'
import { createServer } from '../src/server.mjs'
import { productionFolder } from '../src/production.mjs'

const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'studio cocos-')))
let browser, server
try {
  fs.mkdirSync(path.join(root, 'assets'))
  for (const name of ['sun', 'moon']) {
    const png = new PNG({ width: 4, height: 4 })
    png.data.fill(255)
    fs.writeFileSync(path.join(root, 'assets', name + '.png'), PNG.sync.write(png))
  }
  init(root)
  server = createServer(root)
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  const url = 'http://127.0.0.1:' + server.address().port
  browser = await chromium.launch()
  const page = await browser.newPage()
  const errors = []
  page.setDefaultTimeout(6000)
  page.on('pageerror', (err) => errors.push(err.message))
  page.on('response', (r) => {
    if (r.status() >= 400 || /MeowdokuSample/.test(r.url())) errors.push(r.url())
  })
  for (const width of [1340, 390]) {
    await page.setViewportSize({ width, height: 900 })
    await page.goto(url + '/?page=library')
    await page.waitForFunction(() => {
      const images = [...document.querySelectorAll('.tile img')]
      return images.length === 2 && images.every((img) => img.naturalWidth === 4)
    })
    await page.getByPlaceholder('搜索名称、路径、场景或笔记').fill('moon')
    await page.waitForFunction(() => document.querySelectorAll('.tile').length === 1)
    assert.match(await page.locator('.tile').innerText(), /moon/)
    await page.goto(url + '/?page=audit')
    await page.getByText(/2 个文件/).first().waitFor()
    assert.doesNotMatch(await page.locator('body').innerText(), /旧图鉴|旧路径对应/)
    await page.goto(url + '/?page=scenes')
    await page.getByText('暂无实景记录').waitFor()
    assert.doesNotMatch(await page.locator('body').innerText(), /pnpm run capture/)
    console.log(width + ' px · 通用 Cocos 图鉴、搜索、盘点、实景空状态通过')
  }
  assert.deepEqual(errors, [])
} finally {
  await browser?.close()
  if (server) await new Promise((resolve) => server.close(resolve))
  for (const dir of [productionFolder(root), root]) fs.rmSync(dir, { recursive: true, force: true })
}
