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

// Drive the real long-press handlers without relying on the phone's text-selection menu.
{
  function emitter(){return {events:{},addEventListener(name,fn){(this.events[name]??=[]).push(fn)},fire(name,event){for(const fn of this.events[name]||[])fn(event)}}}
  const list=emitter(),doc=emitter(),close=emitter(),panel={hidden:true},body={innerHTML:''},timers=new Map();let next=0,focused=false;
  close.focus=()=>{focused=true};
  const tip={innerHTML:'<p><b>怎么用</b>补充情况</p>'};
  const title={textContent:'示例提示词',parentElement:{querySelector:()=>tip},hasAttribute:()=>true};
  const target={closest:s=>s==='.title'?title:null};
  const noteTitle={textContent:''},nodes={list,touchNoteClose:close,touchNote:panel,touchNoteBody:body,touchNoteTitle:noteTitle};
  const ctx=vm.createContext({$:id=>nodes[id],document:doc,
    setTimeout:fn=>{timers.set(++next,fn);return next},clearTimeout:id=>timers.delete(id)});
  vm.runInContext(section('// 触屏长按标题查看说明','$("list").addEventListener("click",e=>{\n  if(e.target.closest(".selwrap"))'),ctx);
  const down=()=>list.fire('pointerdown',{target,pointerType:'touch',pointerId:1,clientX:20,clientY:20});
  const runTimers=()=>{for(const [id,fn] of [...timers]){timers.delete(id);fn()}};
  down();doc.fire('pointerup',{pointerId:1});runTimers();assert.ok(panel.hidden,'轻点不应打开说明');
  down();doc.fire('pointermove',{pointerId:1,clientX:20,clientY:45});runTimers();assert.ok(panel.hidden,'滚动时不应误打开说明');
  down();runTimers();assert.equal(panel.hidden,false);assert.equal(body.innerHTML,tip.innerHTML);assert.equal(noteTitle.textContent,'示例提示词');assert.ok(focused);
  let prevented=false,stopped=false;
  list.fire('contextmenu',{target,preventDefault(){prevented=true}});assert.ok(prevented,'长按标题不应弹系统菜单');
  prevented=false;list.fire('click',{target,preventDefault(){prevented=true},stopImmediatePropagation(){stopped=true}});
  assert.ok(prevented&&stopped,'长按后的合成点击不能打开编辑面板');
  doc.fire('pointerdown',{target:{closest:()=>null}});assert.ok(panel.hidden,'点说明外侧可以关闭');
  down();runTimers();close.fire('click',{});assert.ok(panel.hidden,'关闭按钮可以关闭说明');
}
assert.match(html,/-webkit-user-select:none;user-select:none;-webkit-touch-callout:none/);
assert.match(html,/window\.addEventListener\("pagehide",persistViewState\)/);
assert.match(html,/document\.visibilityState==="hidden"\)persistViewState/);
console.log('PASS 长按说明、移动取消、轻点不变、系统菜单抑制、说明关闭、页面状态恢复与存储异常');
