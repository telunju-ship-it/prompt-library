import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const root=new URL('../',import.meta.url),html=fs.readFileSync(new URL('index.html',root),'utf8');
const guides=JSON.parse(fs.readFileSync(new URL('usage-guidance.json',root),'utf8'));
const records=JSON.parse(fs.readFileSync(new URL('prompts.json',root),'utf8'));
const code=html.slice(html.indexOf('function usageInfo('),html.indexOf('// 全局统一提示词排版'));
const ctx={guides,guidanceAvailable:true};vm.createContext(ctx);
vm.runInContext(code+'\nglobalThis.discovery={usageInfo,searchable,searchScore};',ctx);
const {usageInfo,searchable,searchScore}=ctx.discovery,byId=id=>records.find(p=>p.id===id);

assert.ok(searchScore(byId('idea-unclear'),searchable('需求不清'))>0,'自然表达应找到相关提示词');
assert.ok(searchScore(byId('daily-fake-door'),searchable('验证需求'))>0,'相关词应找到假门测试');
assert.ok(searchScore(byId('idea-unclear'),searchable('点子说不清'))>searchScore(byId('idea-unclear'),searchable('需求不清')),'标题直接命中排在别名命中之前');
assert.match(usageInfo(byId('idea-unclear')).how,/复制/,'优先保留已有用法');
assert.match(usageInfo(byId('daily-fake-door')).meaning,/尚未上线/,'术语说明应与原文一致');
assert.match(usageInfo(byId('daily-steer-vs-queue')).how,/当前界面/,'操作类内容须提示以当前界面为准');
assert.equal(usageInfo({id:'local-test',title:'新条目',content:'原文'}).when,'用途待补充');
assert.equal(usageInfo({id:'local-test',title:'新条目',content:'原文'}).how,'用法待补充');
const customGuide={...byId('daily-fake-door'),guide_when:'我自己的场景',guide_how:'我自己的用法'};
assert.equal(usageInfo(customGuide).when,'我自己的场景');assert.equal(usageInfo(customGuide).how,'我自己的用法');
const daily=records.filter(p=>p.board==='daily');
assert.ok(daily.some(p=>guides[p.id]?.how),'已有每日条目应能读取用法说明');
for(const id of Object.keys(guides))assert.ok(byId(id),`用法说明指向不存在的条目：${id}`);
console.log('PASS 搜索别名、相关排序、已有备注、术语说明和每日用法');
