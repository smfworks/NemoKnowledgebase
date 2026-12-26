const http=require('http'),fs=require('fs'),path=require('path');
const {chromium}=require('/home/mikesai1/.hermes/profiles/nemo/scripts/node_modules/playwright');
const root='/home/mikesai1/workspace/sonnet-5.6-tests/01-smf-mobile-apps-page';
const server=http.createServer((req,res)=>{fs.readFile(path.join(root,decodeURIComponent(req.url.split('?')[0])),(e,b)=>{if(e){res.writeHead(404);res.end();return;}res.writeHead(200,{'Content-Type':'text/html'});res.end(b);});});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));
const b=await chromium.launch({executablePath:'/home/mikesai1/.hermes/tools/chromium-1254/chrome-linux64/chrome',args:['--disable-gpu']});
const p=await b.newPage({viewport:{width:390,height:844}});
await p.goto(`http://127.0.0.1:${server.address().port}/smf-mobile-apps.html`,{waitUntil:'domcontentloaded'});
await p.waitForTimeout(2000);
const out=await p.evaluate(()=>{
 const els=[...document.querySelectorAll('a')].filter(a=>a.closest('nav')||a.getBoundingClientRect().top<90);
 return els.map(a=>{const r=a.getBoundingClientRect();return {t:a.textContent.trim().slice(0,20), x:Math.round(r.x), w:Math.round(r.width), right:Math.round(r.right), vis:!!(r.width&&r.height)};});
});
console.log(JSON.stringify(out));
await p.screenshot({path:path.join(root,'mobile-nav.png')});
await b.close();server.close();})();
