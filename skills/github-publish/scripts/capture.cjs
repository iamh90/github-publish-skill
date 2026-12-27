// Isolated playback of one reviewed, self-contained HTML fixture. No desktop capture.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
let phase = 20;
const { chromium } = require('playwright');

async function capture(job) {
  const executablePath = process.env.DEMO_CHROMIUM || undefined;
  if (executablePath && !path.isAbsolute(executablePath)) throw Error('browser');
  phase = 21;
  const browser = await chromium.launch({
    executablePath, headless: true, chromiumSandbox: true,
    args: ['--disable-background-networking', '--disable-sync', '--disable-extensions',
           '--disable-features=MediaRouter', '--host-resolver-rules=MAP * ~NOTFOUND'],
  });
  try {
    if (job.format) return await images(browser, job);
    return await record(browser, job);
  } finally {
    await browser.close();
  }
}

async function record(browser, plan, format, add) {
    const url = 'https://demo.invalid/';
    const body = fs.readFileSync(plan.page);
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
    async function check() {
      if (violation || page.url() !== url || await page.evaluate(() => !!window.__blockedAsset)) {
        throw Error('external activity');
      }
    }
    for (const [index, step] of plan.steps.entries()) {
      phase = 23;
      let hold = step.frames * 100;
      if (format === 'webp' && !index && (step.click || step.fill)) {
        const before = Math.min(700, Math.floor(hold / 2));
        await add(await page.screenshot(), before);
        hold -= before;
      }
      const navigate = async () => {
        if (step.click) await page.locator(step.click).click();
        if (step.fill) await page.locator(step.fill[0]).fill(step.fill[1]);
        if (step.drag) {
          const [selector, dx, dy] = step.drag;
          const handle = page.locator(selector);
          await handle.hover();
          const box = await handle.boundingBox();
          const x = box.x + box.width / 2, y = box.y + box.height / 2;
          if (x + dx < 0 || x + dx >= 1024 || y + dy < 0 || y + dy >= 540) throw Error('drag');
          if (format === 'webp') {
            await add(await page.screenshot(), 200);
            hold -= 200;
          }
          await page.mouse.move(x, y);
          await page.mouse.down();
          for (let n = 1; n <= 6; n++) {
            await page.mouse.move(x + dx * n / 6, y + dy * n / 6);
            if (format === 'webp') {
              await add(await page.screenshot(), 100);
              hold -= 100;
            } else if (!format) await page.waitForTimeout(85);
          }
          await page.mouse.up();
        }
        await page.locator(step.expect).waitFor({ state: 'visible' });
      };
      if (format) {
        await navigate();
        await check();
        if (format === 'webp' || index === plan.steps.length - 1) {
          const shot = await page.screenshot({ type: 'png' });
          if (!(await page.locator(step.expect).isVisible())) throw Error('result');
          await add(shot, hold);
        }
        await check();
        continue;
      }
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
    await check();
    return frames;
}

// The browser encodes opaque stills. Pack full-frame VP8 chunks with their individual
// hold times, as specified by https://developers.google.com/speed/webp/docs/riff_container
const limit = 8 * 1024 * 1024;
function number(value, bytes = 3) {
  const data = Buffer.alloc(bytes);
  data.writeUIntLE(value, 0, bytes);
  return data;
}
function chunk(tag, data) {
  return Buffer.concat([Buffer.from(tag), number(data.length, 4), data, Buffer.alloc(data.length % 2)]);
}
// Chromium can include an sRGB profile. Only keep the encoded pixels, never search
// the binary payload for a marker that could also occur inside a metadata chunk.
function opaqueWebP(file) {
  if (file.toString('ascii', 0, 4) !== 'RIFF' || file.readUInt32LE(4) !== file.length - 8 ||
      file.toString('ascii', 8, 12) !== 'WEBP') throw Error('codec');
  let image;
  for (let pos = 12; pos < file.length;) {
    const tag = file.toString('ascii', pos, pos + 4);
    const n = file.readUInt32LE(pos + 4);
    const next = pos + 8 + n + (n % 2);
    if (next > file.length) throw Error('chunk');
    if (tag === 'VP8 ' && !image) image = file.subarray(pos, next);
    else if (!['VP8X', 'ICCP'].includes(tag)) throw Error('chunk');
    pos = next;
  }
  if (!image) throw Error('codec');
  return image;
}
function animation(width, height, frames) {
  const size = Buffer.concat([number(width - 1), number(height - 1)]);
  return chunk('RIFF', Buffer.concat([
    Buffer.from('WEBP'), chunk('VP8X', Buffer.concat([number(2, 4), size])), chunk('ANIM', Buffer.alloc(6)),
    ...frames.map(({ image, ms }) => chunk('ANMF', Buffer.concat([
      Buffer.alloc(6), size, number(ms), number(2, 1), image,
    ]))),
  ]));
}

function dimensions(png) {
  if (png.length > limit || png.toString('hex', 0, 8) !== '89504e470d0a1a0a' ||
      png.toString('ascii', 12, 16) !== 'IHDR') throw Error('png');
  const width = png.readUInt32BE(16), height = png.readUInt32BE(20);
  if (!width || !height || width * height > 4096 * 2304 || width > 8192 || height > 8192) throw Error('size');
  return { width, height };
}

async function images(browser, { format, output, source }) {
  phase = 25;
  const still = format === 'png';
  if (output !== (still ? 'screenshot.png' : 'demo.webp')) throw Error('output');
  // Keep the encoder and decoder separate from all fixture scripts and page state.
  const codec = await browser.newPage({ offline: true, serviceWorkers: 'block' });
  await codec.route('**/*', route => route.fulfill({ contentType: 'text/html', body: '<!doctype html>' }));
  await codec.goto('https://codec.invalid/');
  const frames = [];
  let bytes, size, length = 0;
  async function add(png, ms) {
    phase = 25;
    const { width, height } = dimensions(png);
    if (!size) size = { width, height };
    if (size.width !== width || size.height !== height) throw Error('size');
    if (still) {
      bytes = png;
      return;
    }
    const uri = await codec.evaluate(async data => {
      const img = new Image();
      img.src = 'data:image/png;base64,' + data;
      await img.decode();
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      const ctx = canvas.getContext('2d', { alpha: false });
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0);
      return canvas.toDataURL('image/webp', 0.86);
    }, png.toString('base64'));
    if (!uri.startsWith('data:image/webp;base64,')) throw Error('codec');
    const image = opaqueWebP(Buffer.from(uri.split(',')[1], 'base64'));
    const last = frames.at(-1);
    if (last && last.image.equals(image)) last.ms += ms;
    else {
      length += image.length + 24;
      if (length + 44 > limit) throw Error('size');
      frames.push({ image, ms });
    }
  }
  if (source) {
    if (source.page) await record(browser, source, format, add);
    else for (const step of source.steps) await add(fs.readFileSync(step.file), step.frames * 100);
    phase = 25;
    if (!still) {
      if (frames.length < 2) { phase = 26; throw Error('static'); }
      bytes = animation(size.width, size.height, frames);
    }
  } else bytes = fs.readFileSync(output);
  if (bytes.length > limit) throw Error('size');
  if (still) dimensions(bytes);
  else if (bytes.toString('ascii', 8, 16) !== 'WEBPVP8X' ||
           (bytes.readUIntLE(24, 3) + 1) * (bytes.readUIntLE(27, 3) + 1) > 4096 * 2304) throw Error('size');
  const info = await codec.evaluate(async ({ data, still }) => {
    const decoder = new ImageDecoder({ type: still ? 'image/png' : 'image/webp',
      data: Uint8Array.from(atob(data), c => c.charCodeAt(0)) });
    try {
      await decoder.tracks.ready;
      const count = decoder.tracks.selectedTrack.frameCount;
      if (still ? count !== 1 : count < 2 || count > 96) throw Error('frames');
      const durations = [];
      let width, height;
      for (let i = 0; i < count; i++) {
        const { image, complete } = await decoder.decode({ frameIndex: i });
        try {
          if (!complete || (i && (width !== image.displayWidth || height !== image.displayHeight))) throw Error('frame');
          width = image.displayWidth;
          height = image.displayHeight;
          if (!still) durations.push(image.duration / 1000);
        } finally { image.close(); }
      }
      return { width, height, frames: count, durations_ms: durations };
    } finally { decoder.close(); }
  }, { data: bytes.toString('base64'), still });
  if (source) {
    if (size.width !== info.width || size.height !== info.height ||
        JSON.stringify(frames.map(f => f.ms)) !== JSON.stringify(info.durations_ms)) throw Error('timing');
    fs.writeFileSync(output, bytes, { flag: 'wx' });
  }
  return info;
}

capture(JSON.parse(fs.readFileSync(0, 'utf8'))).then(result => {
  process.stdout.write(JSON.stringify(result));
}).catch(err => { process.exitCode = ['capture', 'result', 'external activity'].includes(err.message) ? 24 : phase; });
