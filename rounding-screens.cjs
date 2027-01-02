const {chromium}=require('playwright');
const http=require('http'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const root=process.cwd(),out=path.join(root,'rounding-review');fs.mkdirSync(out,{recursive:true});
const server=http.createServer((req,res)=>{let p=path.resolve(root,'.'+new URL(req.url,'http://localhost').pathname);if(!p.startsWith(root+'/'))p=path.join(root,'index.html');try{const type={'.html':'text/html; charset=utf-8','.json':'application/json','.png':'image/png','.woff2':'font/woff2'}[path.extname(p)]||'application/octet-stream';res.setHeader('Content-Type',type);res.end(fs.readFileSync(p))}catch{res.writeHead(404);res.end()}});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const browser=await chromium.launch({headless:true,args:['--no-sandbox']});try{
for(const [mode,w,h] of [['desktop',1440,960],['mobile390',390,844],['mobile320',320,720]])for(const scheme of ['light','dark']){
 const mobile=mode!=='desktop';
 const c=await browser.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:mobile,hasTouch:mobile,colorScheme:scheme,reducedMotion:'no-preference'});const p=await c.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto('http://127.0.0.1:'+server.address().port+'/index.html');await p.locator('.item').first().waitFor();await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>document.querySelector('.toast').classList.remove('show'));
 await p.evaluate(()=>window.scrollTo(0,300));await p.waitForTimeout(150);
 const card=p.locator('.item').first();await card.locator('pre').scrollIntoViewIfNeeded();const y=await p.evaluate(()=>scrollY);await card.locator('pre').click();
 await p.locator('.sheetwrap.open .sheet').waitFor();await p.locator('.sheet-body-input').waitFor();await p.waitForTimeout(300);
 const geom=()=>p.evaluate(()=>{const g=s=>document.querySelector(s),b=s=>g(s).getBoundingClientRect().toJSON(),s=g('.sheet'),t=g('.sheet-body-input'),f=g('.sheet-title-input');return {wrap: b('.sheetwrap'),sheet:b('.sheet'),save:b('.sheet-save'),back:getComputedStyle(g('.sheet-back')).display,list:getComputedStyle(g('#wrap')).visibility,inert:g('#wrap').inert,transform:getComputedStyle(s).transform,opacity:getComputedStyle(s).opacity,bg:getComputedStyle(g('.sheetwrap')).backgroundColor,viewport:visualViewport.height,bodyH:t.offsetHeight,title:f.value,content:t.value,selection:[t.selectionStart,t.selectionEnd],pointer:getComputedStyle(g('.sheetwrap')).pointerEvents,scroll:document.querySelector('.sheet-scroll').scrollTop}});
 const first=await geom();assert.ok(first.inert);assert.ok(first.content.length>10);assert.equal(first.title.length>0,true);
 if(mobile){
  assert.equal(first.list,'hidden');assert.equal(first.transform,'none');assert.equal(first.opacity,'1');assert.ok(['flex','inline-flex'].includes(first.back));assert.ok(first.bg!=='rgba(0, 0, 0, 0)');
  await p.locator('.sheet-title-input').click();await p.setViewportSize({width:w,height:Math.round(h*.57)});await p.waitForTimeout(150);
  const small=await geom();assert.equal(small.list,'hidden');assert.equal(small.transform,'none');assert.ok(Math.abs(small.sheet.height-small.viewport)<2,JSON.stringify(small));assert.ok(small.save.bottom<=small.viewport+1);assert.equal(small.bodyH,first.bodyH);
  await p.screenshot({path:path.join(out,mode+'-'+scheme+'-keyboard.png')});
  await p.locator('.sheet-body-input').evaluate(el=>{el.focus({preventScroll:true});el.setSelectionRange(5,5)});
  await p.keyboard.press('Backspace');const edit=await geom();assert.equal(edit.selection[0],4);assert.equal(edit.content.length,first.content.length-1);
  await p.setViewportSize({width:w,height:h});await p.waitForTimeout(150);const expanded=await geom();assert.deepEqual(expanded.selection,edit.selection);assert.equal(expanded.content,edit.content);assert.equal(expanded.list,'hidden');assert.ok(expanded.save.bottom<=h+1);
  await p.locator('.sheet-back').click();await p.locator('#draftConfirm').waitFor();await p.locator('#draftCancel').click();assert.equal(await p.locator('.sheetwrap.open').count(),1);assert.equal(await p.evaluate(()=>document.activeElement.matches('input,textarea')),false);
  await p.locator('.sheet-back').click();await p.locator('#draftDiscard').click();await p.waitForTimeout(550);assert.equal(await p.locator('.sheetwrap.open').count(),0);assert.equal(await p.evaluate(()=>document.querySelector('#wrap').inert),false);assert.ok(Math.abs(await p.evaluate(()=>scrollY)-y)<3, 'list scroll position');
  await card.locator('pre').click();await p.locator('.sheetwrap.open').waitFor();await p.locator('.sheet-body-input').waitFor();assert.equal(await p.locator('.sheet-body-input').inputValue(),first.content);await p.locator('.sheet-back').click();await p.waitForTimeout(550);assert.equal(await p.locator('#draftConfirm').isVisible(),false);
 }else{
  assert.equal(first.back,'none');assert.equal(first.list,'visible');await p.locator('.sheet-title-input').fill('QA修改标题');await p.locator('.sheet-save').click();await p.locator('.toast.show').waitFor();assert.equal(await p.locator('.toast span').innerText(),'保存成功');
 }
 console.log(mode,scheme,'PASS', 'height',first.bodyH,'y',y,'field-sizing',await p.evaluate(()=>CSS.supports('field-sizing','content')));assert.equal(errors.length,0,errors.join('\n'));await c.close();
}
 // Simulate older browser text sizing fallback: no actual textarea height reset on height-only viewport change.
 const c=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});const p=await c.newPage();
 await p.addInitScript(()=>{const supports=CSS.supports.bind(CSS);CSS.supports=(a,b)=>a==='field-sizing'?false:supports(a,b)});
 await p.goto('http://127.0.0.1:'+server.address().port+'/index.html');await p.locator('.item').first().waitFor();await p.locator('.item pre').first().click();await p.locator('.sheet-body-measure').waitFor({state:'attached'});await p.addStyleTag({content:'.sheet-body-input{field-sizing:fixed}'});const h=await p.locator('[data-s-body]').evaluate(el=>el.style.height);assert.ok(parseFloat(h)>=240);await p.setViewportSize({width:390,height:480});await p.waitForTimeout(150);assert.equal(await p.locator('[data-s-body]').evaluate(el=>el.style.height),h);await c.close();console.log('fallback sizing PASS');
}finally{await browser.close();server.close()}})().catch(e=>{console.error(e);server.close();process.exitCode=1});
