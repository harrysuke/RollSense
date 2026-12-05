// Capture the live RollSense app with Playwright.
// usage: node shoot.js <url> <out.png> [width] [height] [theme] [selector]
const { chromium } = require('playwright');

(async () => {
  const [, , url, out, wArg, hArg, theme, selector] = process.argv;
  const width = parseInt(wArg || '1280', 10);
  const height = parseInt(hArg || '900', 10);

  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 2,
    colorScheme: theme === 'dark' ? 'dark' : 'light',
  });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
  if (theme === 'dark') {
    await page.evaluate(() => {
      localStorage.setItem('rollsense-theme', 'dark');
      document.documentElement.classList.add('dark');
    });
    await page.waitForTimeout(600);
  }
  await page.waitForTimeout(500);

  if (selector) {
    const el = await page.$(selector);
    if (el) {
      await el.screenshot({ path: out });
      console.log('captured element', selector, '->', out);
      await browser.close();
      return;
    }
    console.log('selector not found:', selector);
  }
  await page.screenshot({ path: out });
  console.log('captured', url, '->', out);
  await browser.close();
})();
