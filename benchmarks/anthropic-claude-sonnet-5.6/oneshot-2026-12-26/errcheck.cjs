// Which request returns 404? Throwaway probe.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('/home/mikesai1/.hermes/profiles/nemo/scripts/node_modules/playwright');
const root = '/home/mikesai1/workspace/sonnet-5.6-tests/01-smf-mobile-apps-page';
const execPath = '/home/mikesai1/.hermes/tools/chromium-1254/chrome-linux64/chrome';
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
  const url = `http://127.0.0.1:${port}/smf-mobile-apps.html`;
  const browser = await chromium.launch({ executablePath: execPath, args: ['--disable-gpu'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const bad = [];
  page.on('response', r => { if (r.status() >= 400) bad.push(r.status() + ' ' + r.url()); });
  page.on('requestfailed', r => bad.push('FAILED ' + r.url() + ' ' + (r.failure() || {}).errorText));
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(3000);
  console.log(JSON.stringify(bad));
  await browser.close();
  server.close();
})();
