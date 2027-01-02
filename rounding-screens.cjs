const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const root=process.cwd(),out=path.join(root,'rounding-review');fs.mkdirSync(out,{recursive:true});
const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(root+'/'))p=path.join(root,'index.html');try{const type={'.html':'text/html; charset=utf-8','.json':'application/json','.png':'image/png','.woff2':'font/woff2'}[path.extname(p)]||'application/octet-stream';res.setHeader('Content-Type',type);res.end(fs.readFileSync(p))}catch{res.writeHead(404);res.end()}});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{
for(const [mode,w,h] of [['desktop',1440,960],['mobile390',390,844],['mobile320',320,720]])for(const scheme of ['light','dark']){
 const mobile=mode!=='desktop';
 const c=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:mobile,hasTouch:mobile,colorScheme:scheme,reducedMotion:'reduce'});const p=await c.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('http://127.0.0.1:'+server.address().port+'/index.html');await p.locator('.item').first().waitFor();await p.evaluate(()=>document.fonts.ready);
 if(mobile){
  await p.locator('.toast.show').waitFor();
  const hint=await p.evaluate(()=>{const el=document.querySelector('.toast'),t=el.querySelector('span'),s=getComputedStyle(el);return {text:t.textContent,icon:!!el.querySelector('svg'),height:t.getBoundingClientRect().height,line:parseFloat(getComputedStyle(t).lineHeight),w:el.getBoundingClientRect().width,radius:s.borderRadius,material:s.backdropFilter,pointer:s.pointerEvents}});
  assert.equal(hint.text,'点标题看用法，点正文看详情');assert.equal(hint.icon,false);assert.ok(hint.height<=hint.line+1,JSON.stringify(hint));assert.ok(hint.w<=w-32);assert.equal(hint.radius,'16px');assert.equal(hint.pointer,'none');
  await p.screenshot({path:path.join(out,mode+'-'+scheme+'-hint.png')});
  await p.reload();await p.locator('.item').first().waitFor();await p.waitForTimeout(100);assert.equal(await p.locator('.toast.show').count(),0);console.log(mode,scheme,'hint',JSON.stringify(hint));
 }
 await p.locator('.item pre').first().click();await p.locator('.sheetwrap.open .sheet').waitFor();await p.locator('.sheet-body-input').waitFor({state:'visible'});assert.ok((await p.locator('.sheet-body-input').inputValue()).length>30);await p.waitForTimeout(400);
 const measure=()=>p.evaluate(()=>{const el=document.querySelector('.sheet-title-input'),body=document.querySelector('.sheet-body-input'),source=document.querySelector('.sheet .source'),cat=document.querySelector('.sheet-cats .movecat'),a=getComputedStyle(el),x=e=>e.getBoundingClientRect().left+parseFloat(getComputedStyle(e).paddingLeft);return {x:x(el),body:x(body),source:x(source),cat:x(cat),title:el.getBoundingClientRect().toJSON(),bodyRect:body.getBoundingClientRect().toJSON(),bg:a.backgroundColor,radius:a.borderRadius,weight:a.fontWeight,size:a.fontSize,bodySize:getComputedStyle(body).fontSize,scroll:document.querySelector('.sheet-scroll').scrollWidth,client:document.querySelector('.sheet-scroll').clientWidth}});
 const idle=await measure();assert.equal(idle.bg,'rgba(0, 0, 0, 0)');assert.equal(idle.radius,'12px');assert.equal(idle.size,'20px');assert.equal(idle.weight,'600');assert.equal(idle.bodySize,'14px');for(const k of ['body','source','cat'])assert.ok(Math.abs(idle.x-idle[k])<1,JSON.stringify(idle));assert.ok(idle.scroll<=idle.client);
 await p.screenshot({path:path.join(out,mode+'-'+scheme+'-detail.png')});
 await p.locator('.sheet-title-input').click();await p.waitForTimeout(150);const focus=await measure();assert.notEqual(focus.bg,idle.bg);assert.equal(focus.x,idle.x);assert.deepEqual(focus.title,idle.title);assert.deepEqual(focus.bodyRect,idle.bodyRect);await p.screenshot({path:path.join(out,mode+'-'+scheme+'-focus.png')});
 await p.locator('.sheet-title-input').fill('验收测试标题');await p.locator('.sheet-save').click();await p.locator('.toast.show').waitFor();assert.equal(await p.locator('.toast span').innerText(),'保存成功');assert.equal(await p.locator('.toast svg').count(),1);
 assert.equal(errors.length,0,errors.join('\n'));console.log(mode,scheme,'alignment',JSON.stringify({idle:idle.x,body:idle.body,source:idle.source,cat:idle.cat,focus:focus.x,radius:focus.radius,scroll:idle.scroll,client:idle.client}));await c.close()
}
}finally{await browser.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
