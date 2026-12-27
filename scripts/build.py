#!/usr/bin/env python3
"""prompts/<分类>/<id>.md 为源头，生成 prompts.json。改 prompt 先改 md，再跑本脚本。"""
import json,os,re,glob
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=[]
for f in sorted(glob.glob(root+"/prompts/*/*.md")):
    t=open(f).read(); fm,body=t.split("---",2)[1],t.split("---",2)[2]
    g=lambda k:(re.search(rf"^{k}: (.+)$",fm,re.M) or [None,""])[1]
    note=re.search(r"^> (.+)$",body,re.M).group(1)
    content=body.split("## Prompt",1)[1].strip()
    vars_=[(lambda m:(m.group(1).strip(),(m.group(2) or "").strip()))(re.match(r"\s*- ([^（]+)(?:（(.+)）)?",l)) for l in fm.splitlines() if l.startswith("  - ")]
    out.append(dict(id=g("id"),title=g("title"),category=g("category"),tags=[x.strip() for x in g("tags").strip("[]").split(",")],version=g("version"),updated=g("updated"),when=g("when"),not_when=g("not_when"),failure=g("failure"),variables=[{"name":v,"hint":h} for v,h in vars_],note=note,content=content))
old=[p["id"] for p in json.load(open(root+"/prompts.json"))] if os.path.exists(root+"/prompts.json") else []
out.sort(key=lambda p: old.index(p["id"]) if p["id"] in old else 999)
json.dump(out,open(root+"/prompts.json","w"),ensure_ascii=False,indent=2)
print(len(out),"prompts")
