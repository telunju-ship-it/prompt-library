import assert from 'node:assert/strict';
import fs from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const root=path.resolve(new URL('..',import.meta.url).pathname);
const worker=(await import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(root+'/dist/server/index.js')).toString('base64'))).default;
export function database(filename=':memory:'){
 const sql=new DatabaseSync(filename);sql.exec(fs.readFileSync(root+'/drizzle/0000_sync.sql','utf8').replace('--> statement-breakpoint',''));
 const db={prepare(q){return {bind(...params){const stmt=sql.prepare(q);return {first:async()=>stmt.get(...params)||null,all:async()=>({results:stmt.all(...params)}),run:()=>({meta:{changes:Number(stmt.run(...params).changes)}})}}}},async batch(stmts){sql.exec('BEGIN IMMEDIATE');try{const out=stmts.map(s=>s.run());sql.exec('COMMIT');return out}catch(e){sql.exec('ROLLBACK');throw e}}};
 // health query has no bind parameters
 const raw=db.prepare.bind(db);db.prepare=q=>{const st=raw(q);return {...st,all:()=>st.bind().all(),first:()=>st.bind().first()}};
 return {db,sql};
}
export {worker};
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve(new URL(import.meta.url).pathname)){
 const {db,sql}=database();
 const request=(method,owner='owner',body,origin='https://site.test')=>worker.fetch(new Request('https://site.test/api/sync',{method,headers:{...(owner?{'oai-authenticated-user-id':owner}:{}),'content-type':'application/json',origin},...(body?{body:JSON.stringify(body)}:{})}),{DB:db});
 const get=async(owner='owner')=>(await request('GET',owner)).json();
 const send=async(ops,force=false,owner='owner')=>request('POST',owner,{ops,force});
 const op=(id,key,before,after)=>({id:'operation-'+id,key,before,after});
 assert.equal((await request('GET',null)).status,401);
 assert.equal((await request('POST','owner',{ops:[op('a','pl_overrides',{}, {one:{title:'a'}})]},'https://evil.test')).status,403);
 const a=op('a','pl_overrides',{}, {one:{title:'A'}}),b=op('b','pl_overrides',{}, {two:{title:'B'}});let r=await Promise.all([send([a]),send([b])]);assert.ok(r.every(x=>x.status===200));assert.deepEqual((await get()).data.pl_overrides,{one:{title:'A'},two:{title:'B'}});
 const initial=(await get()).revision;assert.equal((await (await send([a,b])).json()).revision,initial,'idempotent replay');console.log('PASS anonymous/origin rejection, concurrent different records, idempotent replay');
 const t=op('c','pl_overrides',{one:{title:'A'},two:{title:'B'}},{one:{title:'C'},two:{title:'B'}}),d=op('d','pl_overrides',{one:{title:'A'},two:{title:'B'}},{one:{title:'A',content:'D'},two:{title:'B'}});
 r=await Promise.all([send([t]),send([d])]);assert.ok(r.every(x=>x.ok));assert.deepEqual((await get()).data.pl_overrides.one,{title:'C',content:'D'});console.log('PASS concurrent different fields');
 const e=op('e','pl_overrides',{one:{title:'C',content:'D'}},{one:{title:'E',content:'D'}}),f=op('f','pl_overrides',{one:{title:'C',content:'D'}},{one:{title:'F',content:'D'}});
 assert.equal((await send([e])).status,200);assert.equal((await send([f])).status,409);assert.equal((await get()).data.pl_overrides.one.title,'E');let q=await send([f],true);assert.equal(q.status,200);assert.equal((await get()).data.pl_overrides.one.title,'F');assert.ok(sql.prepare("SELECT data FROM prompt_sync_versions").all().some(x=>JSON.parse(x.data).pl_overrides.one?.title==='E'));console.log('PASS same-field conflict preserved, explicit resolve, old revision retained');
 const x={id:'local-x',title:'X',content:'X',category:'规则',board:'mine',tags:[],variables:[]},y={...x,id:'local-y',title:'Y'};
 r=await Promise.all([send([op('x','pl_custom',[],[x])]),send([op('y','pl_custom',[],[y])])]);assert.ok(r.every(x=>x.ok));assert.equal((await get()).data.pl_custom.length,2);
 assert.equal((await send([op('cat','pl_cats',[],['自定义']),op('rename','pl_rename',{}, {'规则':'新规则'})])).status,200);
 assert.equal((await send([op('delete','pl_overrides',{one:{title:'F',content:'D'}},{one:{title:'F',content:'D',deleted:true}})])).status,200);assert.equal((await get()).data.pl_overrides.one.deleted,true);
 const other=await get('other');assert.equal(other.revision,0);assert.equal(other.data.pl_custom.length,0);
 assert.equal((await request('POST','owner',{ops:[{id:'bad-operation',key:'pl_overrides',before:{},after:JSON.parse('{"__proto__":{"title":"bad"}}')}]})).status,400);
 console.log('PASS create/category/delete, account isolation, unsafe key rejected');
 console.log('PASS', (await get()).revision, 'stored revisions,',sql.prepare('SELECT COUNT(*) AS n FROM prompt_sync_ops').get().n,'durable operation IDs');
}
