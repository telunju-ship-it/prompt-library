require('fs').mkdirSync('rounding-review',{recursive:true});
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
for(const [w,h,mobile] of [[1440,900,false],[390,844,true],[320,700,true]]) for(const scheme of ['light','dark']){
 const ctx=await browser.newContext({viewport:{width:w,height:h},colorScheme:scheme,reducedMotion:"reduce",isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1});
 const page=await ctx.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.addInitScript(()=>localStorage.setItem('pl_touch_hint','true'));await page.goto('http://127.0.0.1:8765/');await page.locator('.item').first().waitFor();
 const first=page.locator('.item').first(),last=page.locator('.item').last(),bar=page.locator('#batchbar');
 await page.evaluate(()=>document.fonts.ready);await page.waitForTimeout(300);const initial=await first.boundingBox();
 await page.locator('#manageToggle').click();await bar.waitFor();
 assert.equal(await page.locator('#batchMove').isDisabled(),true);assert.equal(await page.locator('#batchDel').isDisabled(),true);
 assert.equal(await page.locator('#addToggle').isVisible(),false);assert.equal(await first.locator('.copy').isVisible(),false);assert.equal(await first.locator('.del').isVisible(),false);assert.equal(await page.locator('#catToggle').isVisible(),false);
 await page.screenshot({path:`rounding-review/batch-${w}-${scheme}-empty.png`});
 assert.ok(Math.abs((await first.boundingBox()).y-initial.y)<1,'top position unchanged');
 await first.locator('.title').click();assert.equal(await page.locator('#batchCount').innerText(),'1');
 assert.equal(await first.locator('.sel').isChecked(),true);assert.equal(await page.locator('#touchNote').isVisible(),false);
 const aligned=await first.evaluate(el=>['.title','.source','pre'].map(s=>el.querySelector(s).getBoundingClientRect().left));assert.ok(aligned.every(x=>Math.abs(x-aligned[0])<1));
 await page.locator('#selAll').click();assert.equal(await page.locator('#selAll').innerText(),'取消全选');await page.locator('#selAll').click();assert.equal(await page.locator('#batchCount').innerText(),'0');
 await first.locator('pre').click();await page.locator('#batchMove').click();assert.equal(await page.locator('#batchCat').isVisible(),true);await page.screenshot({path:`rounding-review/batch-${w}-${scheme}-menu.png`});
 const menu=await page.locator('#batchCat').boundingBox();assert.ok(menu.x>=0&&menu.x+menu.width<=w&&menu.y>=0);
 await page.keyboard.press('Escape');assert.equal(await page.locator('#batchCat').isVisible(),false);assert.equal(await bar.isVisible(),true);
 await last.scrollIntoViewIfNeeded();await page.waitForTimeout(100);
 const r=await bar.boundingBox();assert.ok(r.y>=0&&r.y+r.height<=h&&r.x>=0&&r.x+r.width<=w);assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await page.screenshot({path:`rounding-review/batch-${w}-${scheme}-scroll.png`});
 await page.locator('#batchMove').click();const cat=page.locator('[data-batch-cat]').first();const target=await cat.getAttribute('data-batch-cat');const id=await first.getAttribute('data-id');await cat.click();assert.equal(await bar.isVisible(),false);
 assert.equal(await page.evaluate(id=>JSON.parse(localStorage.getItem('pl_overrides'))[id].category,id),target);
 await page.locator('#manageToggle').click();await page.locator('.item').first().locator('.title').click();await page.locator('#q').fill('不存在的查询XYZ');assert.equal(await page.locator('#batchCount').innerText(),'0');assert.equal(await page.locator('#batchDel').isDisabled(),true);await page.locator('#q').fill('');assert.equal(await page.locator('#batchCount').innerText(),'0');
 await page.locator('.item').first().locator('.title').click();page.once('dialog',d=>d.dismiss());await page.locator('#batchDel').click();assert.equal(await page.locator('#batchCount').innerText(),'1');
 page.once('dialog',d=>d.accept());await page.locator('#batchDel').click();assert.equal(await bar.isVisible(),false);assert.equal(await page.locator('#addToggle').isVisible(),true);
 assert.deepEqual(errors,[]); console.log('PASS',w,scheme,'bar',r.width,r.height);await ctx.close();
}
await browser.close();
})().catch(e=>{console.error(e);process.exit(1)})
