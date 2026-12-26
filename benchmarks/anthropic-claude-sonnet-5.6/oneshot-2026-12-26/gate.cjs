// Playwright still + gate driven from Node. Does not edit the HTML.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('/home/mikesai1/.hermes/profiles/nemo/scripts/node_modules/playwright');

const root = '/home/mikesai1/workspace/sonnet-5.6-tests/01-smf-mobile-apps-page';
const htmlName = 'smf-mobile-apps.html';
const execPath = '/home/mikesai1/.hermes/tools/chromium-1254/chrome-linux64/chrome';
const still = path.join(root, 'screenshot-desktop.png');
const mobile = path.join(root, 'screenshot-mobile.png');
const gatePath = path.join(root, 'runtime-gate.json');

const mime = { '.html': 'text/html; charset=utf-8' };
const server = http.createServer((req, res) => {
  const p = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p, (err, buf) => {
    if (err) { res.writeHead(404); res.end('nf'); return; }
    res.writeHead(200, { 'Content-Type': mime[path.extname(p)] || 'application/octet-stream' });
    res.end(buf);
  });
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  const url = `http://127.0.0.1:${port}/${htmlName}`;
  const pageerrors = [];
  const consoleErrors = [];
  const result = {};
  const browser = await chromium.launch({ executablePath: execPath, args: ['--disable-gpu'] });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    page.on('pageerror', e => pageerrors.push(String(e)));
    page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForTimeout(3000);
    result.title = await page.title();
    result.doc_height = await page.evaluate(() => document.documentElement.scrollHeight);
    result.h1 = await page.evaluate(() => (document.querySelector('h1') || {}).innerText || null);
    result.links = await page.evaluate(() =>
      Array.from(document.querySelectorAll('a[href^=http]')).map(a => a.textContent.trim().slice(0, 40) + ' -> ' + a.href));
    result.buttons = await page.evaluate(() =>
      Array.from(document.querySelectorAll('button')).slice(0, 12).map(b => ({
        t: (b.innerText || '').trim().slice(0, 40), aria: b.getAttribute('aria-label'), op: getComputedStyle(b).opacity
      })));
    result.nav_items = await page.evaluate(() =>
      Array.from(document.querySelectorAll('a[href^="#"]')).map(a => (a.textContent || '').trim().slice(0, 30)));
    await page.screenshot({ path: still, timeout: 30000 });
    const m = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    await m.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await m.waitForTimeout(2500);
    await m.screenshot({ path: mobile, timeout: 30000 });
    await m.close();
  } finally {
    await browser.close();
    server.close();
  }
  const gate = { pageerrors, console_errors: consoleErrors, result, url };
  fs.writeFileSync(gatePath, JSON.stringify(gate, null, 2));
  console.log(JSON.stringify(gate, null, 2).slice(0, 4000));
  console.log('still', fs.statSync(still).size, 'mobile', fs.existsSync(mobile) ? fs.statSync(mobile).size : 0);
})();
