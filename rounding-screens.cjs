const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const root=process.cwd();
const out=path.join(root,'rounding-review');fs.mkdirSync(out,{recursive:true});
const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(root+'/'))p=path.join(root,'index.html');if(fs.existsSync(p)&&fs.statSync(p).isDirectory())p=path.join(p,'index.html');try{const type={'.html':'text/html; charset=utf-8','.json':'application/json','.png':'image/png','.woff2':'font/woff2'}[path.extname(p)]||'application/octet-stream';res.setHeader('Content-Type',type);res.end(fs.readFileSync(p))}catch{res.writeHead(404);res.end()}});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{
for(const [mode,w,h] of [['desktop',1440,960],['mobile390',390,844]])for(const scheme of ['light','dark']){
const c=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:mode==='mobile390',hasTouch:mode==='mobile390',colorScheme:scheme,reducedMotion:'reduce'});const p=await c.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
await p.goto('http://127.0.0.1:'+server.address().port+'/index.html');await p.locator('.item').first().waitFor();await p.evaluate(()=>document.fonts.ready);await p.locator('.toast').evaluate(el=>el.classList.remove('show'));await p.screenshot({path:path.join(out,mode+'-'+scheme+'-list.png')});
const report=await p.evaluate(()=>{const g=s=>getComputedStyle(document.querySelector(s));return {supported:CSS.supports('corner-shape','superellipse(2.5)'),card:g('.item').borderRadius,search:g('input[type=search]').borderRadius,cardShape:g('.item').cornerShape,scrollWidth:document.documentElement.scrollWidth,innerWidth:innerWidth}});
assert.equal(report.card,'16px');assert.equal(report.search,'12px');assert.ok(report.scrollWidth<=report.innerWidth);await p.locator('.item pre').first().click();await p.locator('.sheetwrap.open .sheet').waitFor();
let d=await p.evaluate(()=>({drawer:getComputedStyle(document.querySelector('.sheet')).borderRadius,title:getComputedStyle(document.querySelector('.sheet-title-input')).borderRadius,category:getComputedStyle(document.querySelector('.sheet-cats .movecat.on'),'::before').borderRadius,categoryText:document.querySelector('.sheet-cats').innerText,save:getComputedStyle(document.querySelector('.sheet-save')).borderRadius}));
assert.equal(d.drawer,'20px 0px 0px 20px');assert.equal(d.title,'12px');assert.equal(d.save,'999px');await p.screenshot({path:path.join(out,mode+'-'+scheme+'-detail.png')});assert.equal(errors.length,0,errors.join('\n'));console.log(JSON.stringify({mode,scheme,...report,...d}));await c.close();
}
}finally{await browser.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
