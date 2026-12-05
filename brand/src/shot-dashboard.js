const { chromium } = require('playwright')

;(async () => {
  const browser = await chromium.launch()
  const page = await browser.newPage({ viewport: { width: 1440, height: 1100 }, deviceScaleFactor: 2 })
  const errors = []
  const failed = []
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
  page.on('pageerror', (e) => errors.push('PAGEERROR: ' + e.message))
  page.on('response', (r) => { if (r.status() >= 400) failed.push(`${r.status()} ${r.url()}`) })

  await page.goto('http://127.0.0.1:3000/dashboard', { waitUntil: 'networkidle', timeout: 45000 })
  await page.waitForTimeout(1500)

  await page.screenshot({ path: 'out/dash-light.png' })
  await page.screenshot({ path: 'out/dash-light-full.png', fullPage: true })

  await page.evaluate(() => {
    localStorage.setItem('rollsense-theme', 'dark')
    document.documentElement.classList.add('dark')
  })
  await page.waitForTimeout(700)
  await page.screenshot({ path: 'out/dash-dark.png' })

  const probe = await page.evaluate(() => {
    const text = document.body.innerText
    const cards = [...document.querySelectorAll('article.card')].map((c) => c.innerText.split('\n').filter(Boolean).slice(0, 4).join(' / '))
    return {
      textLength: text.length,
      competitionCards: document.querySelectorAll('article.card').length,
      meters: document.querySelectorAll('article .h-2 > div').length,
      tableRows: document.querySelectorAll('tbody tr').length,
      sectionTitles: [...document.querySelectorAll('h2')].map((h) => h.innerText),
      cardSummaries: cards.slice(0, 4),
      hasNavDashboard: !!document.body.innerText.includes('Dashboard'),
    }
  })

  console.log(JSON.stringify(probe, null, 1))
  console.log('FAILED REQUESTS:', failed.length ? failed.slice(0, 10) : 'none')
  console.log('CONSOLE ERRORS:', errors.length ? errors.slice(0, 6) : 'none')
  await browser.close()
})()
