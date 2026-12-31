/* 导出本机数据；导入前预览，合并时保留现有值，不执行备份中的删除。 */
(()=>{
  const keys=["pl_overrides","pl_custom","pl_cats","pl_rename","pl_delcats","stars"];
  const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const validId=x=>typeof x==="string"&&x.length>0&&x.length<=256&&!['__proto__','prototype','constructor'].includes(x);
  const strings=["title","content","category","board","source_author","source_url","when","not_when","failure","note","plain","version","updated","guide_when","guide_how"];
  let prepared=null;

  function read(k,fallback){
    const raw=localStorage.getItem(k);if(raw===null)return fallback;
    try{return JSON.parse(raw)}catch(e){throw new Error("本机数据有异常，请先保留原始备份")}
  }
  function state(){
    const s={overrides:read("pl_overrides",{}),custom:read("pl_custom",[]),cats:read("pl_cats",[]),rename:read("pl_rename",{}),delcats:read("pl_delcats",[]),stars:read("stars",[])};
    if(!obj(s.overrides)||!obj(s.rename)||![s.custom,s.cats,s.delcats,s.stars].every(Array.isArray))throw new Error("本机数据格式异常，请先保留原始备份");
    if(s.custom.some(p=>!obj(p)||!validId(p.id))||Object.entries(s.overrides).some(([id,v])=>!validId(id)||!obj(v))||Object.entries(s.rename).some(([k,v])=>!validId(k)||typeof v!=="string")||s.cats.some(x=>typeof x!=="string")||s.delcats.some(x=>typeof x!=="string")||s.stars.some(x=>!validId(x)))throw new Error("本机数据格式异常，请先保留原始备份");
    return s;
  }
  function fingerprint(){return JSON.stringify(keys.map(k=>localStorage.getItem(k)))}
  function download(data){
    const blob=new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");
    a.href=url;a.download="prompt-library-backup-"+new Date().toISOString().slice(0,10)+".json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  function cleanFields(p){
    const out={};
    for(const k of strings)if(typeof p[k]==="string")out[k]=p[k];
    if(Array.isArray(p.tags))out.tags=p.tags.filter(x=>typeof x==="string");
    if(Array.isArray(p.variables))out.variables=p.variables.filter(obj).map(x=>({name:String(x.name||""),hint:String(x.hint||"")}));
    return out;
  }
  function cleanItem(p){
    if(!obj(p)||!validId(p.id)||typeof p.title!=="string"||typeof p.content!=="string")throw new Error("备份里有不完整的提示词，未导入");
    if(p.board!==undefined&&!["mine","daily"].includes(p.board))throw new Error("备份里的板块格式异常，未导入");
    return {id:p.id,board:"mine",category:"未分类",...cleanFields(p)};
  }
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const empty=v=>v===undefined||v===null||v===""||(Array.isArray(v)&&v.length===0);
  function buildPlan(doc){
    if(!obj(doc)||doc.format!=="prompt-library-backup"||doc.version!==1||!obj(doc.data))throw new Error("这不是可识别的提示词库备份");
    const d=doc.data;if(!obj(d.overrides)||!obj(d.rename)||![d.custom,d.cats,d.delcats,d.stars,d.catalog].every(Array.isArray))throw new Error("备份内容不完整，未导入");
    if(d.custom.length+d.catalog.length>10000||Object.keys(d.overrides).length>10000)throw new Error("备份条目过多，未导入");
    const current=state(),next={overrides:{...current.overrides},custom:current.custom.map(p=>({...p})),cats:[...current.cats],rename:{...current.rename},delcats:[...current.delcats],stars:[...current.stars]};
    const base=new Map(prompts.map(p=>[p.id,p])),local=new Map(next.custom.map(p=>[p.id,p])),added=new Set(),restored=new Set(),conflicts=new Set(),missing=new Set();
    const skippedDeletes=new Set(d.delcats.map(c=>"分类："+String(c))),categoryChanges=[],starChanges=[];
    const title=id=>local.get(id)?.title||base.get(id)?.title||id;
    function addItem(raw,fromCatalog){
      if(raw?.deleted||d.overrides[raw?.id]?.deleted){skippedDeletes.add("条目："+String(raw?.id));return}
      const item=cleanItem(raw),id=item.id,existing=local.get(id)||base.get(id);
      if(existing){
        if(!fromCatalog&&local.has(id)){
          let changed=false;
          for(const [k,v] of Object.entries(cleanFields(item))){
            if(empty(v))continue;
            if(empty(existing[k])){existing[k]=v;changed=true}
            else if(!same(existing[k],v))conflicts.add(id);
          }
          if(changed)restored.add(id);
        }else if(!fromCatalog&&!same(cleanFields(existing),cleanFields(item)))conflicts.add(id);
        return;
      }
      if(fromCatalog&&obj(raw._backupGuide)){
        const g=raw._backupGuide;
        if(typeof g.how==="string"&&g.how&&!/怎么用[:：]/.test(item.note||""))item.note="什么时候用："+(item.note||g.when||item.when||"用途待补充")+" 怎么用："+g.how;
      }
      next.custom.push(item);local.set(id,item);added.add(id);
    }
    d.custom.forEach(x=>addItem(x,false));
    d.catalog.forEach(x=>addItem(x,true));
    for(const [id,value] of Object.entries(d.overrides)){
      if(!validId(id)||!obj(value))throw new Error("备份里的编辑记录格式异常，未导入");
      if(value.deleted)skippedDeletes.add("条目："+id);
      const fields=cleanFields(value);if(!Object.keys(fields).length)continue;
      if(!base.has(id)&&!local.has(id)){missing.add(id);continue}
      if(local.has(id)){
        const item=local.get(id);let changed=false;
        for(const [k,v] of Object.entries(fields)){
          if(added.has(id)||empty(item[k])){item[k]=v;changed=true}
          else if(!same(item[k],v))conflicts.add(id);
        }
        if(changed&&!added.has(id))restored.add(id);
      }else{
        const dest={...(next.overrides[id]||{})};let changed=false;
        for(const [k,v] of Object.entries(fields)){
          if(!own(dest,k)){dest[k]=v;changed=true}
          else if(!same(dest[k],v))conflicts.add(id);
        }
        if(changed){next.overrides[id]=dest;restored.add(id)}
      }
    }
    for(const c of d.cats){if(typeof c!=="string")throw new Error("备份里的分类格式异常，未导入");if(!next.cats.includes(c)){next.cats.push(c);categoryChanges.push("新增分类："+c)}}
    for(const [k,v] of Object.entries(d.rename)){
      if(!validId(k)||typeof v!=="string")throw new Error("备份里的分类记录格式异常，未导入");
      if(!own(next.rename,k)){next.rename[k]=v;categoryChanges.push("分类改名："+k+" → "+v)}else if(next.rename[k]!==v)conflicts.add("分类："+k);
    }
    for(const id of d.stars){if(!validId(id))throw new Error("备份里的收藏记录格式异常，未导入");if((base.has(id)||local.has(id))&&!next.stars.includes(id)){next.stars.push(id);starChanges.push("新增收藏："+title(id))}}
    return {next,added:[...added].map(title),restored:[...restored].map(title),conflicts:[...conflicts].map(title),missing:[...missing],skippedDeletes:skippedDeletes.size,categoryChanges,starChanges};
  }
  function showPreview(doc,name){
    const plan=buildPlan(doc),box=$("backupPreview");box.replaceChildren();box.hidden=false;
    const intro=document.createElement("p");intro.textContent="备份预览："+name;box.append(intro);
    const summary=document.createElement("p");summary.textContent=`新增 ${plan.added.length} 条 · 补回编辑 ${plan.restored.length} 条 · 冲突 ${plan.conflicts.length} 条 · 新增分类记录 ${plan.categoryChanges.length} 项 · 新增收藏 ${plan.starChanges.length} 条`;box.append(summary);
    const hint=document.createElement("p");hint.textContent="冲突时保留本机现有内容；备份中的删除记录不会自动执行。";box.append(hint);
    const lines=[...plan.added.map(x=>"新增："+x),...plan.restored.map(x=>"补回编辑："+x),...plan.conflicts.map(x=>"冲突，保留本机："+x),...plan.missing.map(x=>"找不到原条目，未导入："+x),...plan.categoryChanges,...plan.starChanges];
    if(lines.length){const ul=document.createElement("ul");lines.forEach(x=>{const li=document.createElement("li");li.textContent=x;ul.append(li)});box.append(ul)}
    if(plan.skippedDeletes){const p=document.createElement("p");p.textContent=`已跳过 ${plan.skippedDeletes} 条删除记录。`;box.append(p)}
    const apply=document.createElement("button");apply.className="btn";apply.textContent="合并导入";apply.onclick=applyPrepared;box.append(apply);
    prepared={doc,name,plan,fingerprint:fingerprint()};
  }
  function applyPrepared(){
    if(!prepared)return;
    if(fingerprint()!==prepared.fingerprint){try{showPreview(prepared.doc,prepared.name);toast("本机内容已变化，请重新检查预览")}catch(e){toast(e.message)}return}
    const s=prepared.plan.next,values=[s.overrides,s.custom,s.cats,s.rename,s.delcats,s.stars].map(JSON.stringify),before=keys.map(k=>localStorage.getItem(k));
    try{
      keys.forEach((k,i)=>localStorage.setItem(k,values[i]));
      keys.forEach((k,i)=>{if(localStorage.getItem(k)!==values[i])throw new Error("verify")});
    }catch(e){
      let rolledBack=true;try{keys.forEach(k=>localStorage.removeItem(k));keys.forEach((k,i)=>{if(before[i]!==null)localStorage.setItem(k,before[i])})}catch(_){rolledBack=false}
      toast(rolledBack?"导入失败，本机内容未改变":"导入中断，请保留备份并刷新检查");return;
    }
    overrides=s.overrides;custom=s.custom;customCats=s.cats;renameMap=s.rename;deletedCats=new Set(s.delcats);stars=new Set(s.stars);
    selected.clear();catListDirty=true;prepared=null;$("backupPreview").hidden=true;$("backupPreview").replaceChildren();render({motion:"instant"});toast("备份已合并");
  }
  $("backupToggle").onclick=()=>{
    const open=$("backupPanel").classList.toggle("open");$("backupToggle").setAttribute("aria-expanded",String(open));
    if(open){$("addPanel").classList.remove("open");$("addToggle").setAttribute("aria-expanded","false")}
  };
  $("backupExport").onclick=()=>{
    try{
      if(!prompts.length)throw new Error("提示词正在加载，请稍后再试");
      const s=state(),catalog=prompts.map(p=>({...p,_backupGuide:guides[p.id]||null}));
      download({format:"prompt-library-backup",version:1,exportedAt:new Date().toISOString(),data:{...s,catalog},raw_storage:Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]))});toast("备份已导出");
    }catch(e){
      if(e.message.includes("本机数据")){download({format:"prompt-library-raw-backup",version:1,exportedAt:new Date().toISOString(),raw_storage:Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]))});toast("已导出原始数据，请勿清除浏览器数据")}
      else toast(e.message||"导出失败");
    }
  };
  $("backupImport").onclick=()=>$("backupFile").click();
  $("backupFile").onchange=async e=>{
    const file=e.target.files?.[0];e.target.value="";if(!file)return;
    prepared=null;$("backupPreview").hidden=true;$("backupPreview").replaceChildren();
    try{if(file.size>5*1024*1024)throw new Error("备份文件超过 5 MB，未导入");if(!prompts.length)throw new Error("提示词正在加载，请稍后再试");showPreview(JSON.parse(await file.text()),file.name)}
    catch(err){const box=$("backupPreview");box.hidden=false;box.textContent=err instanceof SyntaxError?"备份文件无法读取，未导入":(err.message||"无法读取备份，未导入")}
  };
})();
