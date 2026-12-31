import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

// 只在隔离内存中模拟浏览器存储；不访问用户的网页数据。
const source=fs.readFileSync(new URL('../backup.js',import.meta.url),'utf8')
  .replace(/\}\)\(\);\s*$/, 'globalThis.backupTest={buildPlan,showPreview,applyPrepared};})();');
const base={id:'base',title:'原始标题',content:'原始正文',category:'规则',board:'mine'};
const daily={id:'daily',title:'每日条目',content:'每日正文',category:'个人',board:'daily'};
const removed={id:'removed',title:'旧条目',content:'旧正文',category:'开发',board:'daily',when:'旧场景',note:'旧场景',_backupGuide:{when:'旧场景',how:'这是旧条目的用法'}};
function harness(initial={}){
  const storage=new Map(Object.entries(initial)),elements=new Map(),events=[];let failKey='';
  const localStorage={getItem:k=>storage.has(k)?storage.get(k):null,setItem:(k,v)=>{if(k===failKey){failKey='';throw Error('quota')}storage.set(k,String(v))},removeItem:k=>storage.delete(k)};
  const el=()=>({hidden:false,textContent:'',children:[],classList:{toggle:()=>true,remove:()=>{}},setAttribute:()=>{},append(...x){this.children.push(...x)},replaceChildren(){this.children=[]}});
  const $=id=>{if(!elements.has(id))elements.set(id,el());return elements.get(id)};
  const ctx={localStorage,$,document:{createElement:el,body:el()},prompts:[base,daily],guides:{},
    overrides:{},custom:[],customCats:[],renameMap:{},deletedCats:new Set(),stars:new Set(),selected:new Set(),catListDirty:false,
    render:()=>{},toast:m=>events.push(m),setTimeout:()=>{},URL:{},Blob:class{},console};
  vm.createContext(ctx);vm.runInContext(source,ctx);
  return {ctx,storage,events,failOnce:k=>{failKey=k}};
}
const backup={format:'prompt-library-backup',version:1,data:{
  overrides:{base:{title:'备份标题',content:'备份正文'},daily:{deleted:true}},
  custom:[{id:'local-1',title:'新条目',content:'第一行\n\n  第二行',category:'规则',board:'mine',note:'',guide_when:'合适的场景',guide_how:'具体的做法'}],
  cats:['设计'],rename:{},delcats:['旧分类'],stars:['daily'],catalog:[base,daily,removed]
}};

{
  const h=harness();h.ctx.backupTest.showPreview(backup,'backup.json');
  assert.equal(h.storage.size,0,'预览时不得改动本机数据');
  h.ctx.backupTest.applyPrepared();
  const ov=JSON.parse(h.storage.get('pl_overrides')),custom=JSON.parse(h.storage.get('pl_custom'));
  assert.equal(ov.base.title,'备份标题');assert.equal(ov.base.content,'备份正文');
  assert.equal(ov.daily,undefined,'不执行备份中的删除');
  assert.equal(custom.find(p=>p.id==='local-1').content,'第一行\n\n  第二行');
  assert.equal(custom.find(p=>p.id==='local-1').guide_when,'合适的场景');
  assert.equal(custom.find(p=>p.id==='local-1').guide_how,'具体的做法');
  assert.match(custom.find(p=>p.id==='removed').note,/旧场景.*这是旧条目的用法/);
  assert.deepEqual(JSON.parse(h.storage.get('stars')),['daily']);
  assert.deepEqual(JSON.parse(h.storage.get('pl_delcats')),[]);
}
{
  const existing=JSON.stringify({base:{title:'本机标题',content:'本机正文'}}),h=harness({pl_overrides:existing});
  const plan=h.ctx.backupTest.buildPlan(backup);assert.ok(plan.conflicts.includes('原始标题'));
  h.ctx.backupTest.showPreview(backup,'backup.json');h.ctx.backupTest.applyPrepared();
  assert.equal(h.storage.get('pl_overrides'),existing,'冲突必须保留本机内容');
}
{
  const existing=JSON.stringify({base:{title:'本机标题'}}),h=harness({pl_overrides:existing});
  h.ctx.backupTest.showPreview(backup,'backup.json');h.failOnce('pl_custom');h.ctx.backupTest.applyPrepared();
  assert.equal(h.storage.get('pl_overrides'),existing,'写入失败须回滚');
  assert.equal(h.storage.has('pl_custom'),false);assert.match(h.events.at(-1),/导入失败/);
}
{
  const h=harness();h.ctx.backupTest.showPreview(backup,'backup.json');
  h.storage.set('pl_cats',JSON.stringify(['刚刚新增']));h.ctx.backupTest.applyPrepared();
  assert.equal(h.storage.has('pl_overrides'),false,'预览后本机变化时不能直接导入');
  assert.match(h.events.at(-1),/重新检查预览/);
}
{
  const h=harness();assert.throws(()=>h.ctx.backupTest.buildPlan({format:'other',version:1,data:{}}));
  assert.equal(h.storage.size,0,'无效备份不能改动数据');
}
{
  const broken='["损坏的条目"]',h=harness({pl_custom:broken});
  assert.throws(()=>h.ctx.backupTest.buildPlan(backup),/本机数据格式异常/);
  assert.equal(h.storage.get('pl_custom'),broken,'损坏数据仍须原样保留');
}
console.log('PASS 备份预览、恢复、冲突保护、删除保护、失败回滚、并发变化无效文件和损坏数据保护');
