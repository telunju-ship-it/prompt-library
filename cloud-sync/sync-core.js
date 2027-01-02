/* Shared between browser and Worker. No filesystem, credentials or DOM. */
function promptSyncCore(){
  const keys=["pl_overrides","pl_custom","pl_cats","pl_rename","pl_delcats","stars"];
  const defaults=()=>({pl_overrides:{},pl_custom:[],pl_cats:[],pl_rename:{},pl_delcats:[],stars:[]});
  const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const safe=x=>typeof x==="string"&&x.length<=512&&!["__proto__","prototype","constructor"].includes(x);
  const fields=new Set(["title","content","category","board","source_author","source_url","plain","note","when","not_when","failure","id","updated","version"]);
  const strings=x=>Array.isArray(x)&&x.every(safe);
  const patch=x=>object(x)&&Object.entries(x).every(([k,v])=>safe(k)&&(fields.has(k)?typeof v==="string":k==="deleted"?typeof v==="boolean":["tags","variables"].includes(k)?Array.isArray(v)&&v.every(t=>typeof t==="string"):false));
  function valid(d){
    return object(d)&&Object.keys(d).length===keys.length&&keys.every(k=>Object.hasOwn(d,k))&&
      object(d.pl_overrides)&&Object.entries(d.pl_overrides).every(([k,v])=>safe(k)&&patch(v)&&!Object.hasOwn(v,"id"))&&
      Array.isArray(d.pl_custom)&&d.pl_custom.every(v=>patch(v)&&safe(v.id)&&v.id.startsWith("local-")&&typeof v.title==="string"&&typeof v.content==="string"&&typeof v.category==="string"&&["mine","daily"].includes(v.board))&&new Set(d.pl_custom.map(v=>v.id)).size===d.pl_custom.length&&
      ["pl_cats","pl_delcats","stars"].every(k=>strings(d[k]))&&object(d.pl_rename)&&Object.entries(d.pl_rename).every(([k,v])=>safe(k)&&safe(v));
  }
  function canonical(v){
    if(v===undefined)return undefined;
    if(Array.isArray(v))return v.map(canonical);
    if(object(v))return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));
    return v;
  }
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  const clone=x=>JSON.parse(JSON.stringify(x));
  const validValue=(k,v)=>keys.includes(k)&&valid({...defaults(),[k]:v});
  const own=(o,k)=>object(o)&&Object.hasOwn(o,k)?o[k]:undefined;
  function merge(base,local,current,path,conflicts,force){
    if(same(local,base))return current;
    if(same(current,base)||same(local,current))return local;
    if(object(local)&&object(current)&&(object(base)||base===undefined)){
      const out={};
      for(const k of new Set([...Object.keys(base||{}),...Object.keys(local),...Object.keys(current)])){
        if(!safe(k))throw Error("unsafe path");
        const v=merge(own(base,k),own(local,k),own(current,k),path.concat(k),conflicts,force);
        if(v!==undefined)out[k]=v;
      }
      return out;
    }
    conflicts.push(path.join("/"));
    return force?local:current;
  }
  function keyed(k,v){if(k==="pl_custom")return Object.fromEntries(v.map(x=>[x.id,x]));if(["pl_cats","pl_delcats","stars"].includes(k))return Object.fromEntries(v.map(x=>[x,true]));return v}
  function unkeyed(k,v,local,current){
    if(!Array.isArray(local))return v;
    const ids=[...new Set([...(k==="pl_custom"?local.map(x=>x.id):local),...(k==="pl_custom"?current.map(x=>x.id):current),...Object.keys(v)])].filter(x=>Object.hasOwn(v,x));
    return k==="pl_custom"?ids.map(id=>v[id]):ids;
  }
  function apply(state,ops,force=false){
    const result=clone(state),conflicts=[];
    for(const op of ops){
      const k=op.key;
      if(!validValue(k,op.before)||!validValue(k,op.after))throw Error("invalid record");
      const now=result[k],value=merge(keyed(k,op.before),keyed(k,op.after),keyed(k,now),[k],conflicts,force);
      result[k]=unkeyed(k,value,op.after,now);
    }
    if(!valid(result))throw Error("invalid state");
    return {data:result,conflicts:[...new Set(conflicts)]};
  }
  return {keys,defaults,valid,validValue,same,clone,apply};
}
