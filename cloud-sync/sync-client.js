/* Durable per-operation outbox and one-server-per-account sync. */
function createPromptCloudSync({snapshot,apply,busy,status}){
 const core=promptSyncCore(),prefix="pl_cloud_pending_v1_",marker="pl_cloud_initialized_v1",revkey="pl_cloud_revision_v1";
 const copy=core.clone, defaults=core.defaults();
 let shadow=copy(snapshot()),running=false,again=false,timer=null,seq=0,conflict=false,remoteRev=0,started=false,lastState=null;
 function operations(){
  const rows=[];
  for(let i=0;i<localStorage.length;i++){
   const key=localStorage.key(i);if(!key?.startsWith(prefix))continue;
   try{const o=JSON.parse(localStorage.getItem(key));if(o?.id&&key===prefix+o.id&&core.validValue(o.key,o.before)&&core.validValue(o.key,o.after))rows.push(o)}catch{}
  }
  return rows.sort((a,b)=>a.order-b.order||a.id.localeCompare(b.id));
 }
 function add(k,before,after){
  if(core.same(before,after))return null;
  if(!core.validValue(k,before)||!core.validValue(k,after))throw Error("invalid sync change");
  const id=crypto.randomUUID(),order=seq=Math.max(seq+1,Date.now()*1000);
  const op={id,order,key:k,before:copy(before),after:copy(after)};
  localStorage.setItem(prefix+id,JSON.stringify(op));
  return op;
 }
 function state(kind,detail=""){status(kind,detail,operations().length)}
 function schedule(delay=250){
  if(!started)return;
  clearTimeout(timer);timer=setTimeout(()=>flush(false),delay);
 }
 function save(k,v){
  const raw=JSON.stringify(v);
  if(!core.keys.includes(k)){localStorage.setItem(k,raw);return}
  let op;
  try{
   op=add(k,shadow[k],v);
   localStorage.setItem(k,raw);
   shadow[k]=copy(v);
  }catch(e){if(op)try{localStorage.removeItem(prefix+op.id)}catch{};state("error","本机存储不足，未保存");throw e}
  if(op){state(conflict?"conflict":"pending");schedule()}
 }
 function seed(data){
  if(!core.valid(data))throw Error("invalid backup");
  let added=[];
  try{for(const k of core.keys){const op=add(k,defaults[k],data[k]);if(op)added.push(op)}}
  catch(e){for(const o of added)try{localStorage.removeItem(prefix+o.id)}catch{};throw e}
  return added;
 }
 function importSnapshot(data){
  // Do not replace another device's state. Queue the imported changes for a guarded merge.
  const ids=seed(data).map(o=>o.id);state("pending");schedule(0);return ids;
 }
 function install(s){
  if(!s||typeof s.revision!=="number"||!core.valid(s.data))throw Error("invalid cloud response");
  const highest=Math.max(remoteRev,Number(localStorage.getItem(revkey)||0));
  if(s.revision<highest)return false;
  if(operations().length||busy())return false;
  if(!core.same(shadow,s.data)){
   const previous=core.keys.map(k=>localStorage.getItem(k));
   try{
    for(const k of core.keys)localStorage.setItem(k,JSON.stringify(s.data[k]));
    shadow=copy(s.data);
    apply(s.data);
   }catch(e){for(let i=0;i<core.keys.length;i++)try{previous[i]===null?localStorage.removeItem(core.keys[i]):localStorage.setItem(core.keys[i],previous[i])}catch{};throw e}
  }
  remoteRev=s.revision;localStorage.setItem(revkey,String(s.revision));
  state("saved",s.updatedAt||"");return true;
 }
 async function flush(force=false){
  if(!started)return;
  if(running){again=true;return}
  if(conflict&&!force){state("conflict");return}
  running=true;again=false;
  try{
   let ops=operations().slice(0,40);
   if(ops.length){
    state("syncing");
    const res=await fetch("/api/sync",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({ops,force}),cache:"no-store"});
    const s=await res.json().catch(()=>({}));
    if(res.status===409){conflict=true;state("conflict",String(s.conflicts?.length||1));return}
    if(!res.ok)throw Error("sync "+res.status);
    const ack=new Set(s.ack||[]);
    if(!core.valid(s.data)||!ops.every(o=>ack.has(o.id)))throw Error("incomplete acknowledgement");
    // Only delete entries confirmed durable by server; retries retain the same IDs.
    for(const o of ops)localStorage.removeItem(prefix+o.id);
    conflict=false;lastState=s;
    if(operations().length){state("pending");again=true}
    else if(!install(s)){state("saved",s.updatedAt||"");again=true}
   }else{
    if(busy())return;
    const res=await fetch("/api/sync",{cache:"no-store"});
    if(!res.ok)throw Error("read "+res.status);
    const s=await res.json();lastState=s;
    if(operations().length){again=true;return}
    if(!install(s)&&!busy())again=true;
   }
  }catch(e){state("offline","网络或登录暂不可用，修改留在本机")}
  finally{running=false;if(again)schedule(busy()?2000:100)}
 }
 function start(){
  try{
   if(!localStorage.getItem(marker)){
    // Existing modifications on this very origin are imported once; never replay a stale cache later.
    if(operations().length===0)seed(shadow);
    localStorage.setItem(marker,"1");
   }
   started=true;state("pending");schedule(0);
   window.addEventListener("online",()=>schedule(0));
   window.addEventListener("focus",()=>schedule(0));
   window.addEventListener("storage",e=>{if(e.key&&e.key.startsWith(prefix))schedule(100)});
   document.addEventListener("visibilitychange",()=>{if(!document.hidden)schedule(0)});
   setInterval(()=>{if(!document.hidden)schedule(0)},10000);
  }catch(e){state("error","本机存储不可用，暂未开启同步")}
 }
 function resolve(){if(!conflict)return;if(confirm("将冲突字段以本机修改为准？旧云端版本会保留在历史记录，其他设备的非冲突修改不会覆盖。")){conflict=false;flush(true)}}
 return {save,start,flush:()=>{conflict=false;flush(false)},resolve,importSnapshot,operations};
}
