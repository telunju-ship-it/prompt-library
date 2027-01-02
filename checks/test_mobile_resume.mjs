import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const html=fs.readFileSync(new URL('../index.html',import.meta.url),'utf8');
function section(start,end){const a=html.indexOf(start),b=html.indexOf(end,a);assert.ok(a>=0&&b>a,`missing ${start}`);return html.slice(a,b)}

function viewFixture(stored){
  const disk={},input={value:''},win={scrollY:0,scrollTo(x,y){this.scrollY=y}};
  const ctx=vm.createContext({board:'mine',cat:'全部',window:win,$:()=>input,
    load:()=>stored,save:(key,val)=>{disk[key]=structuredClone(val)}});
  vm.runInContext(section('const VIEW_KEY=','let stars;')+'\nglobalThis.viewAPI={readViewState,persistViewState,restoreViewState,touch:()=>{viewTouched=true}};',ctx);
  return {ctx,disk,input,win,api:ctx.viewAPI};
}

// Resume the actual last board, filter, search and scroll position on a fresh load.
{
  const f=viewFixture({board:'daily',cat:'开发',query:'截图',scrollY:720});
  assert.equal(f.ctx.board,'daily');assert.equal(f.ctx.cat,'开发');assert.equal(f.input.value,'截图');
  f.api.persistViewState();assert.equal(f.disk.pl_view_state,undefined,'不能在数据载入前覆盖旧位置');
  f.api.restoreViewState();assert.equal(f.win.scrollY,720);
  assert.deepEqual(f.disk.pl_view_state,{board:'daily',cat:'开发',query:'截图',scrollY:720});
  f.ctx.board='mine';f.ctx.cat='规则';f.input.value='问题';f.win.scrollY=180;f.api.persistViewState();
  assert.deepEqual(f.disk.pl_view_state,{board:'mine',cat:'规则',query:'问题',scrollY:180});
}
{
  const f=viewFixture({board:'daily',cat:'开发',query:'',scrollY:900});
  f.api.touch();f.win.scrollY=30;f.api.restoreViewState();assert.equal(f.win.scrollY,30,'用户已操作时不应跳回旧位置');
}
for(const invalid of [null,[],{board:'bad',cat:4,query:{},scrollY:-1}]){
  const f=viewFixture(invalid);assert.equal(f.ctx.board,'mine');assert.equal(f.ctx.cat,'全部');assert.equal(f.input.value,'');
  f.api.restoreViewState();assert.equal(f.win.scrollY,0);
}
{
  const f=viewFixture({});f.ctx.save=()=>{throw Error('storage disabled')};
  assert.doesNotThrow(()=>f.api.restoreViewState(),'不能因为保存浏览位置失败而阻止页面使用');
}

// Exercise real event routing for touch, mouse, assistive activation and batch mode.
function interactionFixture(mobile=true,hasNote=true){
  function emitter(){return {events:{},addEventListener(name,fn){(this.events[name]??=[]).push(fn)},fire(name,event){for(const fn of this.events[name]||[]){if(event.stopped)break;fn(event)}}}}
  const list=emitter(),doc=emitter(),close=emitter(),panel={hidden:true},body={innerHTML:''};let focused=false;
  close.focus=()=>{focused=true};
  const tip={innerHTML:'<p><b>怎么用</b>补充情况</p>'};
  const title={textContent:'示例提示词',parentElement:{querySelector:()=>hasNote?tip:null}};
  const card={dataset:{id:'one'},querySelector:()=>null};
  const copy={dataset:{copy:'one'},closest:()=>card},link={};
  const target=(kind)=>({closest:s=>s==='.item'?card:s==='.title'&&kind==='title'?title:s==='[data-copy]'&&kind==='copy'?copy:s==='a'&&kind==='link'?link:null});
  const noteTitle={textContent:''},nodes={list,touchNoteClose:close,touchNote:panel,touchNoteBody:body,touchNoteTitle:noteTitle};
  const opened=[],copied=[],selected=new Set(),context=vm.createContext({$:id=>nodes[id],document:doc,
    sheetHistoryReturning:false,enterSheetHistory:()=>{},leaveSheetHistory:()=>{},window:{matchMedia:()=>({matches:mobile}),getSelection:()=>''},managing:false,selected,
    byId:id=>({id,content:'原文'}),openSheet:p=>opened.push(p.id),syncSelUI:()=>{},renderBatch:()=>{},lastItems:[],copyText:content=>copied.push(content),confirm:()=>false});
  vm.runInContext(section('// 手机轻点标题看用法','$("batchbar").addEventListener("click"'),context);
  function event(kind,pointerType){return {target:target(kind),pointerType,prevented:false,stopped:false,preventDefault(){this.prevented=true},stopImmediatePropagation(){this.stopped=true},stopPropagation(){}}}
  function down(kind,pointerType='touch'){const e=event(kind,pointerType);doc.fire('pointerdown',e);list.fire('pointerdown',e);return e}
  function click(kind,clickPointer,downPointer='touch'){
    if(downPointer!==null)down(kind,downPointer);
    const e=event(kind,clickPointer);doc.fire('click',e);if(!e.stopped)list.fire('click',e);return e;
  }
  return {list,doc,close,panel,body,title,noteTitle,opened,copied,selected,context,down,click,event,get focused(){return focused}};
}
{
  const f=interactionFixture();
  f.down('title');assert.ok(f.panel.hidden,'触碰和滚动本身不能提前打开说明');
  f.click('title',undefined,'touch');
  assert.equal(f.panel.hidden,false);assert.equal(f.body.innerHTML,'<p><b>怎么用</b>补充情况</p>');
  assert.equal(f.noteTitle.textContent,'示例提示词');assert.ok(f.focused);assert.deepEqual(f.opened,[]);
  const dismiss=f.click('body','touch');assert.ok(f.panel.hidden);assert.ok(dismiss.stopped,'点说明外面只关闭，不能误打开编辑');
  f.click('body','touch');assert.deepEqual(f.opened,['one'],'再次点正文应打开编辑');
  f.click('title','touch');f.close.fire('click',{});assert.ok(f.panel.hidden,'关闭按钮可以关闭说明');
  const menu=f.event('title','touch');f.list.fire('contextmenu',menu);assert.ok(menu.prevented,'触屏标题不弹系统选字菜单');
  f.click('copy','touch');assert.deepEqual(f.copied,['原文']);assert.deepEqual(f.opened,['one'],'复制不能误打开编辑');
  f.click('link','touch');assert.deepEqual(f.opened,['one'],'来源链接不能误打开编辑');
}
{
  const f=interactionFixture(false);f.click('title','mouse','mouse');assert.deepEqual(f.opened,['one']);assert.ok(f.panel.hidden,'电脑鼠标点标题继续进入编辑');
}
{
  const f=interactionFixture(false);f.click('title',undefined,'touch');assert.equal(f.panel.hidden,false,'带触屏的电脑也可触碰标题看说明');
}
{
  const f=interactionFixture();f.click('title',undefined,null);assert.equal(f.panel.hidden,false,'手机辅助功能产生的点击也可查看说明');
}
{
  const f=interactionFixture();f.context.managing=true;f.click('title','touch');assert.ok(f.selected.has('one'));assert.ok(f.panel.hidden,'批量模式下点标题仍选中卡片');
}
{
  const f=interactionFixture(true,false);f.click('title','touch');assert.match(f.body.innerHTML,/暂无使用说明/);assert.deepEqual(f.opened,[]);
}
assert.match(html,/-webkit-user-select:none;user-select:none;-webkit-touch-callout:none/);
assert.match(html,/window\.addEventListener\("pagehide",persistViewState\)/);
assert.match(html,/document\.visibilityState==="hidden"\)persistViewState/);
console.log('PASS 手机点标题看用法、正文编辑、外侧关闭、批量选择、桌面与辅助功能兼容、浏览位置恢复');
