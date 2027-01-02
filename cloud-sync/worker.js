const core=promptSyncCore();
const MAX_STATE=800000;
const encoder=new TextEncoder();
const json=(d,status=200)=>new Response(JSON.stringify(d),{status,headers:{"content-type":"application/json; charset=utf-8","cache-control":"private, no-store","x-content-type-options":"nosniff"}});
const empty=()=>({revision:0,data:core.defaults(),updatedAt:null});
async function latest(db,owner){
 const r=await db.prepare("SELECT revision,data,created_at FROM prompt_sync_versions WHERE owner=? ORDER BY revision DESC LIMIT 1").bind(owner).first();
 return r?{revision:r.revision,data:JSON.parse(r.data),updatedAt:r.created_at}:empty();
}
async function saveOps(db,owner,ops,force){
 for(let tries=0;tries<5;tries++){
   const now=await latest(db,owner);
   const marks=ops.map(()=>"?").join(",");
   const known=await db.prepare("SELECT op_id FROM prompt_sync_ops WHERE owner=? AND op_id IN ("+marks+")").bind(owner,...ops.map(x=>x.id)).all();
   const seen=new Set(known.results.map(x=>x.op_id)),remaining=ops.filter(x=>!seen.has(x.id));
   if(!remaining.length)return json({...now,ack:ops.map(x=>x.id)});
   const merged=core.apply(now.data,remaining,force);
   if(merged.conflicts.length&&!force)return json({error:"conflict",conflicts:merged.conflicts},409);
   const data=JSON.stringify(merged.data);
   if(encoder.encode(data).length>MAX_STATE)return json({error:"library_too_large"},413);
   const id=crypto.randomUUID(),rev=now.revision+1;
   const statements=[db.prepare("INSERT INTO prompt_sync_versions(owner,revision,request_id,data) SELECT ?,?,?,? WHERE COALESCE((SELECT MAX(revision) FROM prompt_sync_versions WHERE owner=?),0)=?").bind(owner,rev,id,data,owner,now.revision),
    ...remaining.map(op=>db.prepare("INSERT INTO prompt_sync_ops(owner,op_id,revision) SELECT ?,?,? WHERE EXISTS (SELECT 1 FROM prompt_sync_versions WHERE owner=? AND revision=? AND request_id=?)").bind(owner,op.id,rev,owner,rev,id))];
   try{
     const results=await db.batch(statements);
     if(results[0].meta.changes===1){
       const committed=await latest(db,owner);
       return json({...committed,ack:ops.map(x=>x.id),resolved:merged.conflicts.length});
     }
   }catch(e){if(tries===4)throw e}
 }
 return json({error:"retry_later"},503);
}
function validOps(ops){return Array.isArray(ops)&&ops.length>=1&&ops.length<=40&&new Set(ops.map(x=>x.id)).size===ops.length&&ops.every(o=>o&&typeof o.id==="string"&&/^[a-zA-Z0-9_-]{10,100}$/.test(o.id)&&core.validValue(o.key,o.before)&&core.validValue(o.key,o.after));}
const STATIC_TYPES={".html":"text/html; charset=utf-8",".js":"text/javascript; charset=utf-8",".json":"application/json; charset=utf-8",".png":"image/png",".woff2":"font/woff2"};
function asset(path){const b=ASSETS[path];if(!b)return new Response("Not found",{status:404});const bytes=Uint8Array.from(atob(b),c=>c.charCodeAt(0));const ext=path.slice(path.lastIndexOf("."));return new Response(bytes,{headers:{"content-type":STATIC_TYPES[ext]||"application/octet-stream","cache-control":"private, no-store","x-content-type-options":"nosniff"}})}
export default {async fetch(req,env){
 try{
  const u=new URL(req.url),p=u.pathname,owner=req.headers.get("oai-authenticated-user-id");
  if(p==="/api/health"&&req.method==="GET"){
    // Private site dispatch authorizes service access, health never returns user records.
    await env.DB.prepare("SELECT 1 AS ready FROM prompt_sync_versions LIMIT 1").all();
    return json({ok:true,version:"cloud-sync-v1",storage:"d1"});
  }
  if(p==="/api/sync"){
    if(!owner)return json({error:"sign_in_required"},401);
    if(req.method==="GET")return json(await latest(env.DB,owner));
    if(req.method!=="POST")return json({error:"method"},405);
    if(req.headers.get("origin")!==u.origin||!req.headers.get("content-type")?.startsWith("application/json"))return json({error:"forbidden"},403);
    const body=await req.text();if(encoder.encode(body).length>2500000)return json({error:"too_large"},413);
    let x;try{x=JSON.parse(body)}catch{return json({error:"invalid_json"},400)}
    if(!x||typeof x!=="object"||!validOps(x.ops)||("force" in x&&typeof x.force!=="boolean"))return json({error:"invalid_ops"},400);
    return await saveOps(env.DB,owner,x.ops,x.force===true);
  }
  if(req.method!=="GET"&&req.method!=="HEAD")return new Response("Method not allowed",{status:405});
  if(p==="/prompts.json"){
    try{
      const res=await fetch("https://telunju-ship-it.github.io/prompt-library/prompts.json",{signal:AbortSignal.timeout(2500),headers:{"accept":"application/json"}});
      if(res.ok){const data=await res.json();if(Array.isArray(data)&&data.length>0&&data.length<10000&&data.every(r=>typeof r.id==="string"&&typeof r.title==="string"&&typeof r.content==="string"))return new Response(JSON.stringify(data),{headers:{"content-type":"application/json; charset=utf-8","cache-control":"private, no-store","x-prompt-source":"github"}})}
    }catch{}
    const r=asset("/prompts.json");r.headers.set("x-prompt-source","bundled");return r;
  }
  return asset(p==="/" ? "/index.html" : p);
 }catch(e){return json({error:"storage_unavailable"},503)}
}};
