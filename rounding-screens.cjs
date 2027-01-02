const {chromium}=require('playwright');
const fs=require('fs'),http=require('http'),path=require('path'),assert=require('node:assert/strict');const root=process.cwd(),out=path.join(root,'rounding-review');fs.mkdirSync(out,{recursive:true});
const server=http.createServer((req,res)=>{const p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);try{const type={'.html':'text/html; charset=utf-8','.json':'application/json','.woff2':'font/woff2','.png':'image/png'}[path.extname(p)]||'application/octet-stream';res.setHeader('Content-Type',type);res.end(fs.readFileSync(p))}catch{res.writeHead(404);res.end()}});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{
for(const [mode,w,h] of [['desktop',1440,960],['mobile390',390,844],['mobile320',320,720]])for(const scheme of ['light','dark']){
 const c=await browser.newContext({viewport:{width:w,height:h},isMobile:mode!=='desktop',hasTouch:mode!=='desktop',deviceScaleFactor:1,colorScheme:scheme,reducedMotion:'reduce'});const p=await c.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('http://127.0.0.1:'+server.address().port+'/index.html');await p.locator('.item').first().waitFor();await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>document.querySelector('.toast').classList.remove('show'));
 const state=()=>p.evaluate(()=>{const card=document.querySelector('.item'),r=card.getBoundingClientRect(),g=getComputedStyle(card);return {radius:g.borderRadius,shape:g.cornerShape,card:[r.x,r.y,r.width,r.height],title:card.querySelector('.title').getBoundingClientRect().toJSON(),search:getComputedStyle(document.querySelector('input[type=search]')).borderRadius,viewport:innerWidth,scroll:document.documentElement.scrollWidth,panel:getComputedStyle(document.querySelector('#catPanel')).borderRadius,inner:getComputedStyle(document.documentElement).getPropertyValue('--r-sk-inner').trim()}});
 const after=await state();assert.equal(after.radius,'24px');assert.equal(after.search,'12px');assert.equal(after.panel,'16px');assert.ok(after.scroll<=after.viewport);assert.equal(after.shape,'superellipse(2.5)');
 await p.screenshot({path:path.join(out,mode+'-'+scheme+'-24px.png')});
 await p.evaluate(()=>document.documentElement.style.setProperty('--r-card','16px'));const before=await state();assert.equal(before.radius,'16px');assert.deepEqual(before.card,after.card);assert.deepEqual(before.title,after.title);
 await p.screenshot({path:path.join(out,mode+'-'+scheme+'-16px.png')});
 await p.evaluate(()=>document.documentElement.style.removeProperty('--r-card'));
 await p.getByRole('tab',{name:/每日收集/}).click();await p.locator('.item').first().waitFor();assert.equal(await p.locator('.item').first().evaluate(x=>getComputedStyle(x).borderRadius),'24px');assert.equal(errors.length,0,errors.join('\n'));
 console.log(mode,scheme,JSON.stringify({before:before.radius,after:after.radius,shape:after.shape,card:after.card,layoutUnchanged:true,inputs:after.search,panel:after.panel}));await c.close()
}
}finally{await browser.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
