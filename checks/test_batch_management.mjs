import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('../index.html',import.meta.url),'utf8');
const section=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b));
const storage=new Map();
const defaultCustom=[{id:'local-one',category:'个人'}],defaultOverrides={one:{title:'原名'}};
const context=vm.createContext({
  custom:defaultCustom,overrides:defaultOverrides,catsOf:()=>['规则','开发','个人'],
  localStorage:{getItem:k=>storage.get(k)??null},
  save:(k,v)=>storage.set(k,JSON.stringify(v))
});
vm.runInContext(section('function commitBatch(items,patch){','function setOverride(id,patch)'),context);
vm.runInContext(section('function batchTargets(items){','function closeBatchMenu'),context);
assert.deepEqual(Array.from(context.batchTargets([{category:'个人'}])),['规则','开发']);
assert.deepEqual(Array.from(context.batchTargets([{category:'个人'},{category:'规则'}])),['规则','开发','个人']);
assert.equal(context.commitBatch([{id:'local-one'},{id:'one'}],{category:'开发'}),true);
assert.equal(context.custom[0].category,'开发');assert.equal(context.overrides.one.category,'开发');assert.equal(context.overrides.one.title,'原名');
const saved=[...storage];
context.save=(k,v)=>{if(k==='pl_overrides')throw Error('quota');storage.set(k,JSON.stringify(v))};
assert.equal(context.commitBatch([{id:'local-one'},{id:'one'}],{deleted:true}),false);
assert.deepEqual([...storage],saved);assert.equal(context.custom[0].deleted,undefined);assert.equal(context.overrides.one.deleted,undefined);
assert.ok(html.includes('for(const id of selected)if(!visible.has(id))selected.delete(id)'));
assert.ok(html.includes('if(!sel.length)return;')&&html.includes('if(c!==undefined&&batchTargets(sel).includes(c))'));
console.log('PASS 批量目标无预选、混合数据写入、失败回滚、过滤范围防误操作');
