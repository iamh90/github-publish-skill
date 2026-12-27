// Isolated playback of one reviewed, self-contained HTML fixture. No desktop capture.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
let phase = 20;
const { chromium } = require('playwright');

async function capture(plan) {
  const executablePath = process.env.DEMO_CHROMIUM || undefined;
  if (executablePath && !path.isAbsolute(executablePath)) throw Error('browser');
  const url = 'https://demo.invalid/';
  const body = fs.readFileSync(plan.page);
  phase = 21;
  const browser = await chromium.launch({
    executablePath, headless: true, chromiumSandbox: true,
    args: ['--disable-background-networking', '--disable-sync', '--disable-extensions',
           '--disable-features=MediaRouter', '--host-resolver-rules=MAP * ~NOTFOUND'],
  });
  try {
    const context = await browser.newContext({
      viewport: { width: 1024, height: 540 }, serviceWorkers: 'block',
      acceptDownloads: false, permissions: [], offline: true,
    });
    let violation = false;
    let served = false;
    await context.route('**/*', route => {
      const req = route.request();
      if (!served && req.url() === url && req.method() === 'GET' && req.isNavigationRequest()) {
        served = true;
        return route.fulfill({ status: 200, body, contentType: 'text/html; charset=utf-8', headers: {
          'Content-Security-Policy': "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; form-action 'none'; base-uri 'none'; frame-src 'none'",
        }});
      }
      violation = true;
      return route.abort();
    });
    await context.routeWebSocket('**/*', socket => { violation = true; socket.close(); });
    const page = await context.newPage();
    page.setDefaultTimeout(4000);
    await page.addInitScript(() => {
      document.addEventListener('securitypolicyviolation', () => { window.__blockedAsset = true; });
    });
    context.on('page', popup => { violation = true; popup.close().catch(() => {}); });
    for (const event of ['pageerror', 'dialog', 'download', 'crash']) {
      page.on(event, () => { violation = true; });
    }
    phase = 22;
    await page.goto(url, { waitUntil: 'load' });
    const frames = [];
    let next = 0;
    for (const step of plan.steps) {
      phase = 23;
      const navigate = async () => {
        if (step.click) await page.locator(step.click).click();
        if (step.fill) await page.locator(step.fill[0]).fill(step.fill[1]);
        await page.locator(step.expect).waitFor({ state: 'visible' });
      };
      const times = [];
      const start = performance.now();
      let failure;
      const action = navigate().catch(err => { failure = err; });
      const end = start + step.frames * 100;
      do {
        const file = 'capture-' + next++ + '.png';
        const at = performance.now() - start;
        await page.screenshot({ path: file, type: 'png' });
        times.push({ at, file });
        if (failure || violation || page.url() !== url) throw Error('capture');
        await new Promise(resolve => setTimeout(resolve, Math.max(0, 98 - (performance.now() - start - at))));
      } while (performance.now() < end - 95);
      await action;
      if (failure || violation || page.url() !== url || await page.evaluate(() => !!window.__blockedAsset)
          || !(await page.locator(step.expect).isVisible())) throw Error('result');
      const last = 'capture-' + next++ + '.png';
      await page.screenshot({ path: last, type: 'png' });
      // Resample by timestamps so a slower computer cannot shorten a step.
      frames.push(Array.from({ length: step.frames }, (_, n) => n === step.frames - 1 ? last :
        times.reduce((prev, current) => current.at <= n * 100 ? current : prev).file));
    }
    if (violation) throw Error('external activity');
    return frames;
  } finally {
    await browser.close();
  }
}

capture(JSON.parse(fs.readFileSync(0, 'utf8'))).then(result => {
  process.stdout.write(JSON.stringify(result));
}).catch(err => { process.exitCode = ['capture', 'result', 'external activity'].includes(err.message) ? 24 : phase; });
