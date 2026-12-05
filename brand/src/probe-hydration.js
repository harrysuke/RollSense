const { chromium } = require('playwright')

;(async () => {
  const browser = await chromium.launch()
  for (const path of ['/', '/techniques', '/dashboard']) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } })
    const msgs = []
    page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') msgs.push(m.type() + ': ' + m.text().slice(0, 400)) })
    page.on('pageerror', (e) => msgs.push('PAGEERROR: ' + e.message.slice(0, 200)))
    await page.goto('http://127.0.0.1:3000' + path, { waitUntil: 'networkidle', timeout: 40000 }).catch((e) => msgs.push('GOTO ' + e.message.slice(0, 60)))
    await page.waitForTimeout(1200)
    const info = await page.evaluate(() => ({ len: document.body.innerText.length }))
    console.log('=== ' + path + ' ===', JSON.stringify(info))
    msgs.slice(0, 4).forEach((m) => console.log('   ', m))
    await page.close()
  }
  await browser.close()
})()
