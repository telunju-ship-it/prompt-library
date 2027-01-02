import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const root=new URL('../',import.meta.url);
const html=fs.readFileSync(new URL('index.html',root),'utf8');
const prompts=JSON.parse(fs.readFileSync(new URL('prompts.json',root),'utf8'));
const section=(start,end)=>{
  const a=html.indexOf(start),b=html.indexOf(end,a);
  assert.ok(a>=0&&b>a,`missing source section: ${start}`);
  return html.slice(a,b);
};

// Exercise the actual search functions with real prompts and user-facing queries.
const search=vm.createContext({});
vm.runInContext(section('const SEARCH_KEYWORDS=','// 每日收集的用法')+'\nglobalThis.searchAPI={searchScore,SEARCH_KEYWORDS};',search);
const {searchScore,SEARCH_KEYWORDS}=search.searchAPI;
const byId=id=>prompts.find(p=>p.id===id);
assert.ok(searchScore(byId('idea-unclear'),'需求不清')>0,'说法不同也应找到需求澄清');
assert.ok(searchScore(byId('idea-unclear'),'需求 不 清')>0,'输入空格不妨碍查找');
assert.ok(searchScore(byId('daily-fake-door'),'验证需求')>0,'每日收集也能用日常说法搜索');
assert.ok(searchScore(byId('idea-unclear'),'点子说不清')>searchScore(byId('idea-unclear'),'需求不清'),'标题直接命中应排在同义词之前');
assert.equal(searchScore({id:'local',title:'天气',content:'今天晴朗'},'需求不清'),0,'无关条目不能被同义词误召回');
assert.ok(searchScore({id:'local',title:'新增',content:'原文',when:'梳理会议纪要'},'会议纪要')>0,'新条目的用途字段应可搜索');
for(const id of Object.keys(SEARCH_KEYWORDS))assert.ok(byId(id),`关键词对应的提示词不存在：${id}`);

// Existing favorites and daily collection use the same headings; raw prompt text is untouched.
{
  const scope=vm.createContext({esc:t=>String(t??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')});
  vm.runInContext(section('const DAILY_USAGE=','// 全局统一提示词排版')+'\nglobalThis.usageAPI={noteTip,DAILY_USAGE};',scope);
  const {noteTip,DAILY_USAGE}=scope.usageAPI;
  for(const p of prompts.filter(p=>p.board==='daily')){
    const tip=noteTip(p);
    for(const label of ['什么时候用','怎么用','在哪用'])assert.ok(tip.includes(`<b>${label}</b>`),`${p.id} 缺少 ${label}`);
    assert.ok(DAILY_USAGE[p.id]?.how,`${p.id} 缺少具体用法`);
  }
  const favorite=noteTip(byId('idea-unclear'));
  for(const label of ['什么时候用','怎么用','在哪用'])assert.ok(favorite.includes(`<b>${label}</b>`));
  assert.match(noteTip(byId('daily-rewind-retry')),/Claude Code：先在终端操作/);
  assert.match(noteTip(byId('daily-fake-door')),/假门测试：/);
  assert.match(noteTip({id:'new',board:'daily',note:'<script>坏内容</script>'}),/&lt;script&gt;/);
  assert.match(noteTip({id:'new',board:'daily',note:'新条目'}),/尚未整理具体用法/);
  assert.match(noteTip({id:'new',board:'daily'}),/尚未整理具体用法/);
  assert.match(noteTip(byId('daily-ban-obvious')),/千篇一律/);
  assert.match(byId('daily-ban-obvious').note,/predictable/,'展示层不能改变原始备注');
  const edited=noteTip({...byId('daily-fake-door'),content:'已替换为另一段正文'});
  assert.match(edited,/正文已修改/);assert.doesNotMatch(edited,/假门测试：/,'正文修改后不能继续显示原条目的专属用法');
  const tip={innerHTML:noteTip(byId('daily-fake-door'))},title={textContent:''},pre={textContent:''},src={dataset:{h:''},innerHTML:''},sel={checked:false,setAttribute(){}},button={setAttribute(){}};
  const nodes={'.title':title,'.notetip':tip,'pre':pre,'.source':src,'.sel':sel,'.copy':button,'.del':button};
  const card={querySelector:s=>nodes[s],classList:{toggle(){}}};
  const update=vm.createContext({formatPrompt:s=>s,srcHTML:()=>'',noteTip,selected:new Set()});
  vm.runInContext(section('function updateCard(el,p){','function syncSelUI()'),update);
  update.updateCard(card,{...byId('daily-fake-door'),content:'已替换为另一段正文'});
  assert.match(tip.innerHTML,/正文已修改/,'保存正文后，应同步刷新已经显示的卡片说明');
}
{
  const q={value:'需求不清'};
  const scope=vm.createContext({$:()=>q,board:'mine',cat:'全部',tag:'',searchScore});
  vm.runInContext(section('function currentItems(items0){','function render(opts={})'),scope);
  assert.ok(scope.currentItems(prompts).some(p=>p.id==='idea-unclear'),'实际筛选应返回同义词命中');
  scope.cat='规则';assert.ok(!scope.currentItems(prompts).some(p=>p.id==='idea-unclear'),'分类筛选仍须生效');
  scope.cat='全部';scope.board='daily';q.value='验证需求';
  assert.ok(scope.currentItems(prompts).some(p=>p.id==='daily-fake-door'),'每日板块应能搜索常见叫法');
}

// Empty results describe the active scope and offer only relevant ways to widen it.
{
  function element(){return {children:[],textContent:'',className:'',append(x){this.children.push(x)},get childElementCount(){return this.children.length}}}
  const list={children:[],querySelectorAll:()=>[],append(x){this.children.push(x)}};
  const q={value:'需求不清'},scope=vm.createContext({
    $:id=>id==='list'?list:q,document:{createElement:element},REDUCE:{matches:true},
    board:'mine',cat:'规则',tag:'',all:()=>prompts,searchScore,render:()=>{}
  });
  vm.runInContext(section('function renderList(items,opts){','function renderSkeleton()'),scope);
  scope.renderList([],{motion:'instant'});
  const empty=list.children[0];
  assert.match(empty.textContent,/我的收藏 · 规则/);
  const buttons=empty.children[0].children;
  assert.ok(buttons.some(b=>b.textContent==='搜索全部分类'));
  buttons.find(b=>b.textContent==='搜索全部分类').onclick();
  assert.equal(scope.cat,'全部');assert.equal(q.value,'需求不清');
  list.children=[];scope.cat='全部';q.value='验证需求';scope.renderList([],{motion:'instant'});
  assert.ok(list.children[0].children[0].children.some(b=>b.textContent==='去每日收集查找'));
}

function classes(initial=[]){
  const s=new Set(initial);
  return {add:x=>s.add(x),remove:x=>s.delete(x),contains:x=>s.has(x),toggle:(x,on)=>on?s.add(x):s.delete(x)};
}
function fixture(mobile=false){
  const disk=Object.create(null),messages=[],buttons=['规则','开发','个人'].map(cat=>({
    dataset:{cat},classList:classes(),attributes:{},setAttribute(k,v){this.attributes[k]=v}
  }));
  const handlers={},entries=[{existing:'kept'}],pending=[];let index=0,backs=0,failPush=false;
  const history={get state(){return entries[index]},get index(){return index},get backs(){return backs},get pending(){return pending.length},
    pushState(state){if(failPush)throw Error('history unavailable');entries.splice(index+1);entries.push(state);index++},
    back(){backs++;if(index>0){index--;pending.push(entries[index])}},
    flush(){while(pending.length)handlers.popstate?.({state:pending.shift()})},failPush(){failPush=true}};
  const title={value:'',matches:()=>true,blur(){this.blurred=true}},body={value:'',scrollHeight:240,style:{},clientWidth:358},saveButton={},copyButton={},deleteButton={},backButton={focus(){this.focused=true}};
  const list={inert:false},viewportStyle=new Map();
  const viewport={height:844,offsetTop:0,scale:1};
  const win={history,scrollY:180,scrollTo(x,y){this.scrollY=y},visualViewport:viewport,CSS:{supports:()=>true},matchMedia:()=>({matches:mobile}),addEventListener:(name,fn)=>{handlers[name]=fn}};
  const doc={activeElement:null,body:{classList:classes()},contains:()=>false,documentElement:{style:{setProperty:(k,v)=>viewportStyle.set(k,v),removeProperty:k=>viewportStyle.delete(k)}}};
  const nodes={'[data-s-title]':title,'[data-s-body]':body,'[data-s-save]':saveButton,'[data-s-copy]':copyButton,'[data-s-del]':deleteButton,'[data-s-back]':backButton};
  const w={classList:classes(),dataset:{},offsetWidth:480,contains:e=>e===title||e===body,innerHTML:'',setAttribute(){},querySelector:s=>nodes[s],querySelectorAll:s=>s==='[data-s-cat]'?buttons:[]};
  const dialog={hidden:true},cancel={focus(){}},discard={};
  const context=vm.createContext({
    $:id=>({sheetwrap:w,draftConfirm:dialog,draftCancel:cancel,draftDiscard:discard,wrap:list})[id]||null,esc:s=>String(s),srcHTML:()=>'',catsOf:()=>buttons.map(b=>b.dataset.cat),
    window:win,document:doc,
    sheetDraft:null,sheetId:'',sheetBodyEl:null,sheetTimer:0,sheetListScrollY:null,lastFocus:null,custom:[],overrides:{},
    localStorage:{getItem:key=>disk[key]??null},save(key,val){if(context.failSave)throw Error('storage full');disk[key]=JSON.stringify(val)},
    toast:t=>messages.push(t),render:()=>{},setTimeout:()=>0,clearTimeout:()=>{},copyText:()=>{},confirm:()=>true
  });
  vm.runInContext(section('function copyButtonHTML(', 'function cardHTML('),context);
  vm.runInContext(section('const SHEET_HISTORY_KEY=','function setOverride('),context);
  return {context,disk,messages,buttons,title,body,saveButton,w,history,dialog,cancel,discard,backButton,list,viewport,viewportStyle,win,doc};
}

// System/browser back closes the detail, discards the draft and stays on the list.
{
  const f=fixture(),p={id:'one',title:'原题',content:'原文',category:'规则'};
  f.context.openSheet(p);assert.equal(f.history.index,1);assert.equal(f.history.state.existing,'kept');
  f.body.value='未保存内容';f.body.oninput();
  f.history.back();f.history.flush();f.discard.onclick();f.history.flush();
  assert.ok(!f.w.classList.contains('open'));assert.equal(f.history.index,0);
  assert.equal(f.history.backs,2,'确认放弃后返回列表');assert.equal(f.disk.pl_overrides,undefined);
  f.context.openSheet(p);assert.equal(f.body.value,'原文','返回后未保存的正文应丢弃');
}
// Cancelling Back after editing restores the history entry and preserves all fields.
{
  const f=fixture(),p={id:'one',title:'原题',content:'原文',category:'规则'};
  f.context.openSheet(p);f.body.value='保留草稿';f.title.value='新标题';f.buttons[1].onclick();
  f.context.confirm=()=>false;f.history.back();f.history.flush();
  assert.ok(f.w.classList.contains('open'));assert.equal(f.history.index,1);
  assert.equal(f.body.value,'保留草稿');assert.equal(f.title.value,'新标题');
  f.cancel.onclick();f.context.closeSheet();assert.ok(f.w.classList.contains('open'));f.cancel.onclick();
  f.saveButton.onclick();f.history.flush();
  assert.equal(JSON.parse(f.disk.pl_overrides).one.content,'保留草稿');assert.equal(f.history.index,0);
}
// Unchanged drafts never prompt.
{
  const f=fixture();f.context.openSheet({id:'one',title:'原题',content:'原文',category:'规则'});
  f.context.confirm=()=>{throw Error('unexpected confirmation')};f.context.closeSheet();f.history.flush();
  assert.ok(!f.w.classList.contains('open'));
}
// Closing manually or saving consumes the detail entry and doesn't trap later Back navigation.
{
  const f=fixture(),p={id:'one',title:'原题',content:'原文',category:'规则'};
  f.context.openSheet(p);f.context.closeSheet();assert.equal(f.history.index,0);f.history.flush();
  assert.equal(f.history.backs,1);f.context.openSheet(p);f.body.value='已保存';f.body.oninput();f.saveButton.onclick();
  assert.equal(JSON.parse(f.disk.pl_overrides).one.content,'已保存');assert.equal(f.history.index,0);f.history.flush();
  assert.equal(f.history.backs,2);assert.ok(!f.w.classList.contains('open'));
}
// A quick reopen while the browser is returning should open the new card after navigation.
{
  const f=fixture();f.context.openSheet({id:'one',title:'第一条',content:'原文一',category:'规则'});
  f.context.closeSheet();f.context.openSheet({id:'two',title:'第二条',content:'原文二',category:'开发'});
  assert.ok(!f.w.classList.contains('open'));f.history.flush();
  assert.ok(f.w.classList.contains('open'));assert.equal(f.title.value,'第二条');assert.equal(f.history.index,1);
  f.history.back();f.history.flush();assert.ok(!f.w.classList.contains('open'));assert.equal(f.history.index,0);
}
// Browsers that reject history changes can still open, edit and close the detail.
{
  const f=fixture();f.history.failPush();assert.doesNotThrow(()=>f.context.openSheet({id:'one',title:'原题',content:'原文',category:'规则'}));
  assert.ok(f.w.classList.contains('open'));assert.doesNotThrow(()=>f.context.closeSheet());assert.equal(f.history.backs,0);
}

// Selecting a category must not close the editor, write early, or discard edits.
{
  const f=fixture(),p={id:'idea-unclear',title:'原始标题',content:'原始正文',category:'规则'};
  f.context.overrides[p.id]={board:'mine'};f.context.openSheet(p);
  f.title.value='新标题';f.title.oninput();f.body.value='修改后的正文\n第二行';f.body.oninput();
  f.buttons[1].onclick();
  assert.ok(f.w.classList.contains('open'),'切换分类后面板应保持打开');
  assert.equal(f.title.value,'新标题');assert.equal(f.body.value,'修改后的正文\n第二行');
  assert.equal(f.buttons[1].attributes['aria-pressed'],'true');
  assert.equal(f.disk.pl_overrides,undefined,'点击分类不能提前写入');
  f.saveButton.onclick();
  const row=JSON.parse(f.disk.pl_overrides)[p.id];
  assert.deepEqual(row,{board:'mine',title:'新标题',content:'修改后的正文\n第二行',category:'开发'});
  assert.ok(!f.w.classList.contains('open'));assert.equal(f.messages.at(-1),'保存成功');
}

// Closing outside discards the entire draft, while a click inside keeps it open.
{
  const f=fixture();f.context.openSheet({id:'one',title:'原题',content:'原文',category:'规则'});
  f.title.value='未保存';f.title.oninput();f.buttons[1].onclick();
  f.w.onclick({target:{closest:()=>({})}});assert.ok(f.w.classList.contains('open'));
  f.w.onclick({target:{closest:()=>null}});f.discard.onclick();assert.ok(!f.w.classList.contains('open'));
  assert.equal(f.disk.pl_overrides,undefined,'点外侧关闭不能写入标题、正文或分类');
}

// A failed write leaves the editor and all three draft fields intact.
{
  const f=fixture();f.context.openSheet({id:'one',title:'原题',content:'原文',category:'规则'});
  f.title.value='新题';f.title.oninput();f.body.value='新正文';f.body.oninput();f.buttons[1].onclick();
  f.context.failSave=true;f.saveButton.onclick();
  assert.ok(f.w.classList.contains('open'));assert.equal(f.messages.at(-1),'保存失败，请重试');
  assert.equal(f.title.value,'新题');assert.equal(f.body.value,'新正文');assert.equal(f.context.sheetDraft.category,'开发');
  assert.equal(f.disk.pl_overrides,undefined);
}

// A read-back mismatch for the category also rolls back and keeps the draft.
{
  const f=fixture();f.context.openSheet({id:'one',title:'原题',content:'原文',category:'规则'});
  f.body.value='未丢失的正文';f.body.oninput();f.buttons[1].onclick();
  f.context.localStorage.getItem=key=>{
    if(!f.disk[key])return null;
    const result=JSON.parse(f.disk[key]);if(result.one)result.one.category='规则';
    return JSON.stringify(result);
  };
  f.saveButton.onclick();
  assert.ok(f.w.classList.contains('open'));assert.equal(f.messages.at(-1),'保存失败，请重试');
  assert.equal(f.body.value,'未丢失的正文');assert.equal(f.context.sheetDraft.category,'开发');
  assert.deepEqual(JSON.parse(f.disk.pl_overrides),{});
}

// Locally added prompts use the same all-fields save behavior.
{
  const f=fixture(),p={id:'local-1',title:'旧题',content:'旧文',category:'规则'};
  f.context.custom=[p];f.context.openSheet(p);f.body.value='本地新正文';f.body.oninput();f.buttons[2].onclick();f.saveButton.onclick();
  assert.deepEqual(JSON.parse(f.disk.pl_custom),[{id:'local-1',title:'旧题',content:'本地新正文',category:'个人'}]);
}
// Mobile viewport changes must not rebuild the editor, write a draft, or reactivate the background.
{
  const f=fixture(true),p={id:'one',title:'原题',content:'原文。',category:'规则'};
  f.context.openSheet(p);assert.ok(f.list.inert);assert.equal(f.viewportStyle.get('--sheet-vv-height'),'844px');
  f.body.value='原文';f.body.oninput();f.title.value='修改标题';f.title.oninput();
  f.viewport.height=410;f.viewport.offsetTop=24;f.context.syncSheetViewport();
  assert.equal(f.viewportStyle.get('--sheet-vv-height'),'410px');assert.equal(f.viewportStyle.get('--sheet-vv-top'),'24px');
  assert.equal(f.body.value,'原文');assert.equal(f.title.value,'修改标题');assert.equal(f.disk.pl_overrides,undefined);
  f.doc.activeElement=f.title;f.backButton.onclick();assert.ok(f.title.blurred);assert.ok(!f.dialog.hidden);
  f.cancel.onclick();assert.ok(f.backButton.focused);assert.ok(f.w.classList.contains('open'));
  f.win.scrollY=22;f.backButton.onclick();f.discard.onclick();f.history.flush();
  assert.equal(f.win.scrollY,180);assert.equal(f.list.inert,false);assert.equal(f.viewportStyle.size,0);
}
console.log('PASS 搜索别名与排序；分类、标题、正文统一保存；关闭丢弃；失败保留草稿；本地新增条目');
