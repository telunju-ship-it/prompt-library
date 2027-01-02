import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('../index.html',import.meta.url),'utf8');
function section(a,b){return html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)))}
const disk=new Map(),storage={getItem:k=>disk.get(k)??null,removeItem:k=>disk.delete(k),setItem:(k,v)=>disk.set(k,v)};
const ctx=vm.createContext({localStorage:storage,load:(k,d)=>JSON.parse(storage.getItem(k)??'null')??d,save:(k,v)=>storage.setItem(k,JSON.stringify(v))});
vm.runInContext(section('const BACKUP_KEYS=','function exportBackup()'),ctx);
const data={pl_overrides:{one:{title:'本机标题',deleted:true}},pl_custom:[{id:'local-123',title:'新增',content:'原文',category:'个人',board:'mine',tags:[],variables:[]}],pl_cats:['个人'],pl_rename:{规则:'个人'},pl_delcats:[],stars:['one']};
const doc={format:'prompt-library-backup',version:1,data};
storage.setItem('unrelated','keep');
assert.ok(ctx.validBackup(doc));assert.ok(ctx.restoreBackup(doc));assert.deepEqual(JSON.parse(storage.getItem('pl_custom')),data.pl_custom);
assert.deepEqual(JSON.parse(JSON.stringify(ctx.backupSnapshot())),data);
assert.equal(storage.getItem('unrelated'),'keep');
const before=[...disk.entries()].sort();
for(const bad of [{...doc,version:2},{...doc,data:{...data,pl_custom:[null]}},{...doc,data:{...data,pl_overrides:JSON.parse('{"__proto__":{"title":"bad"}}')}}]){
 assert.equal(ctx.restoreBackup(bad),false);assert.deepEqual([...disk.entries()].sort(),before);
}
const realSet=storage.setItem;let fail=true;
storage.setItem=(k,v)=>{if(fail&&k==='pl_cats'){fail=false;throw Error('quota')}realSet(k,v)};
assert.equal(ctx.restoreBackup({...doc,data:{...data,pl_cats:['开发']}}),false);assert.deepEqual([...disk.entries()].sort(),before);
// Actual history and note functions together, including reopening after manual close.
let index=0,entries=[{}],queue=[],listeners={},panel={hidden:true},title={textContent:'测试',parentElement:{querySelector:()=>({innerHTML:'<p>用法</p>'})}};
const history={get state(){return entries[index]},pushState(s){entries.splice(index+1);entries.push(s);index++},back(){if(index>0)queue.push(entries[--index])}};
const nodes={touchNote:panel,touchNoteTitle:{},touchNoteBody:{},touchNoteClose:{focus(){}}};
const nav=vm.createContext({window:{history,addEventListener:(n,f)=>listeners[n]=f},$:k=>nodes[k],setTimeout:()=>0,clearTimeout:()=>{},openSheet:()=>{},closeSheet:()=>{}});
vm.runInContext(section('const SHEET_HISTORY_KEY=','function autoGrow()')+section('function closeTouchNote(','$("touchNoteClose").addEventListener'),nav);
const flush=()=>{while(queue.length)listeners.popstate({state:queue.shift()})};
nav.showTouchNote(title);assert.equal(index,1);assert.equal(panel.hidden,false);
history.back();flush();assert.equal(index,0);assert.equal(panel.hidden,true);
nav.showTouchNote(title);nav.closeTouchNote();nav.showTouchNote(title);flush();assert.equal(index,1);assert.equal(panel.hidden,false);
nav.closeTouchNote();flush();assert.equal(index,0);assert.equal(panel.hidden,true);
console.log('PASS 备份范围、校验、失败回滚、说明系统返回和连续开关');
