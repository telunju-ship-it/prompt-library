import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const html=fs.readFileSync(new URL('../index.html',import.meta.url),'utf8');
const code=html.slice(html.indexOf('function commitGuide('),html.indexOf('$("guideCancel").onclick'));
function harness({custom=[],overrides={},fail=false}={}){
  const initial={pl_custom:JSON.stringify(custom),pl_overrides:JSON.stringify(overrides)},store=new Map(Object.entries(initial));
  const storage={getItem:k=>store.has(k)?store.get(k):null,setItem:(k,v)=>{if(fail){fail=false;throw Error('quota')}store.set(k,String(v))}};
  const ctx={custom,overrides,localStorage:storage,save:(k,v)=>storage.setItem(k,JSON.stringify(v))};
  vm.createContext(ctx);vm.runInContext(code+'\nglobalThis.run=commitGuide;',ctx);
  return {ctx,store};
}
{
  const h=harness({overrides:{base:{title:'已保存标题',content:'已保存正文'}}});
  assert.equal(h.ctx.run('base','有想法时','复制后描述'),true);
  const row=JSON.parse(h.store.get('pl_overrides')).base;
  assert.equal(row.title,'已保存标题');assert.equal(row.content,'已保存正文');
  assert.equal(row.guide_when,'有想法时');assert.equal(row.guide_how,'复制后描述');
}
{
  const h=harness({custom:[{id:'local-1',title:'自建标题',content:'自建正文'}]});
  assert.equal(h.ctx.run('local-1','适合的情况','使用方法'),true);
  const row=JSON.parse(h.store.get('pl_custom'))[0];
  assert.equal(row.content,'自建正文');assert.equal(row.guide_how,'使用方法');
}
{
  const original={base:{title:'原文标题',content:'原文内容'}},expected=JSON.stringify(original),h=harness({overrides:original,fail:true});
  assert.equal(h.ctx.run('base','新场景','新方法'),false);
  assert.equal(h.store.get('pl_overrides'),expected);
}
// 验证独立窗口的保存、校验和取消，不触及详情草稿。
function dialogHarness({fail=false}={}){
  const original={base:{title:'已保存标题',content:'已保存正文'}},saved=JSON.stringify(original),store=new Map([['pl_overrides',saved]]);
  const ls={getItem:k=>store.get(k)??null,setItem:(k,v)=>{if(fail){fail=false;throw Error('quota')}store.set(k,String(v))}};
  const elements={guideDialog:{open:false,showModal(){this.open=true},close(){this.open=false;this.onclose?.()}},
    guideWhen:{value:''},guideHow:{value:''},guideError:{hidden:true,textContent:''},guideSave:{},guideCancel:{},
    sheetwrap:{dataset:{id:'base'},querySelector:()=>({innerHTML:''})}};
  const ctx={custom:[],overrides:original,localStorage:ls,save:(k,v)=>ls.setItem(k,JSON.stringify(v)),
    $:id=>elements[id],byId:id=>({id,...original[id]}),usageInfo:()=>({when:'用途待补充',how:'用法待补充'}),
    guideHTML:()=>'',render:()=>{},toast:()=>{}};
  const all=html.slice(html.indexOf('let guideItemId='),html.indexOf('function openSheet(p)'));
  vm.createContext(ctx);vm.runInContext(all+'\nglobalThis.open=openGuideEditor;',ctx);
  return {ctx,elements,store,saved};
}
{
  const h=dialogHarness();h.ctx.open('base');assert.equal(h.elements.guideDialog.open,true);
  h.elements.guideWhen.value='自己的场景';h.elements.guideHow.value='自己的做法';h.elements.guideSave.onclick();
  const row=JSON.parse(h.store.get('pl_overrides')).base;
  assert.equal(row.title,'已保存标题');assert.equal(row.content,'已保存正文');assert.equal(row.guide_how,'自己的做法');
  assert.equal(h.elements.guideDialog.open,false);
}
{
  const h=dialogHarness();h.ctx.open('base');h.elements.guideSave.onclick();
  assert.equal(h.elements.guideError.hidden,false);assert.equal(h.elements.guideDialog.open,true);
  assert.equal(h.store.get('pl_overrides'),h.saved);
  h.elements.guideCancel.onclick();assert.equal(h.elements.guideDialog.open,false);
}
{
  const h=dialogHarness({fail:true});h.ctx.open('base');h.elements.guideHow.value='我的方法';h.elements.guideSave.onclick();
  assert.match(h.elements.guideError.textContent,/保存失败/);assert.equal(h.elements.guideDialog.open,true);
  assert.equal(h.elements.guideHow.value,'我的方法');assert.equal(h.store.get('pl_overrides'),h.saved);
}
console.log('PASS 说明独立保存、不改标题正文、窗口反馈和失败回滚');
