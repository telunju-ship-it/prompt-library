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
vm.runInContext(section('const SEARCH_KEYWORDS=','// 备注分段')+'\nglobalThis.searchAPI={searchScore,SEARCH_KEYWORDS};',search);
const {searchScore,SEARCH_KEYWORDS}=search.searchAPI;
const byId=id=>prompts.find(p=>p.id===id);
assert.ok(searchScore(byId('idea-unclear'),'需求不清')>0,'说法不同也应找到需求澄清');
assert.ok(searchScore(byId('idea-unclear'),'需求 不 清')>0,'输入空格不妨碍查找');
assert.ok(searchScore(byId('daily-fake-door'),'验证需求')>0,'每日收集也能用日常说法搜索');
assert.ok(searchScore(byId('idea-unclear'),'点子说不清')>searchScore(byId('idea-unclear'),'需求不清'),'标题直接命中应排在同义词之前');
assert.equal(searchScore({id:'local',title:'天气',content:'今天晴朗'},'需求不清'),0,'无关条目不能被同义词误召回');
assert.ok(searchScore({id:'local',title:'新增',content:'原文',when:'梳理会议纪要'},'会议纪要')>0,'新条目的用途字段应可搜索');
for(const id of Object.keys(SEARCH_KEYWORDS))assert.ok(byId(id),`关键词对应的提示词不存在：${id}`);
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
function fixture(){
  const disk=Object.create(null),messages=[],buttons=['规则','开发','个人'].map(cat=>({
    dataset:{cat},classList:classes(),attributes:{},setAttribute(k,v){this.attributes[k]=v}
  }));
  const title={value:''},body={value:'',scrollHeight:240,style:{}},saveButton={},copyButton={},deleteButton={};
  const nodes={'[data-s-title]':title,'[data-s-body]':body,'[data-s-save]':saveButton,'[data-s-copy]':copyButton,'[data-s-del]':deleteButton};
  const w={classList:classes(),dataset:{},offsetWidth:480,innerHTML:'',setAttribute(){},querySelector:s=>nodes[s],querySelectorAll:s=>s==='[data-s-cat]'?buttons:[]};
  const context=vm.createContext({
    $:id=>id==='sheetwrap'?w:null,esc:s=>String(s),srcHTML:()=>'',catsOf:()=>buttons.map(b=>b.dataset.cat),
    document:{activeElement:null,body:{classList:classes()},contains:()=>false},
    sheetDraft:null,sheetId:'',sheetBodyEl:null,sheetTimer:0,lastFocus:null,custom:[],overrides:{},
    localStorage:{getItem:key=>disk[key]??null},save(key,val){if(context.failSave)throw Error('storage full');disk[key]=JSON.stringify(val)},
    toast:t=>messages.push(t),render:()=>{},setTimeout:()=>0,clearTimeout:()=>{},copyText:()=>{},confirm:()=>false
  });
  vm.runInContext(section('function autoGrow(){','function setOverride('),context);
  return {context,disk,messages,buttons,title,body,saveButton,w};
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
  f.w.onclick({target:{closest:()=>null}});assert.ok(!f.w.classList.contains('open'));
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
console.log('PASS 搜索别名与排序；分类、标题、正文统一保存；关闭丢弃；失败保留草稿；本地新增条目');
