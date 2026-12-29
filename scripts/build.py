#!/usr/bin/env python3
"""prompts/<分类>/<id>.md 为源头，生成 prompts.json。改 prompt 先改 md，再跑本脚本。

每条四块：人话标题（title）、原文（## 原文，优先展示、复制默认复制它）、
人话版（## 人话版，折叠展示、可单独复制）、来源（source_author + source_url，
没链接的 source_url 留空、只标作者）。
board: mine=我的收藏 / daily=每日收集。daily 入库前按作用去重：
作用相同只留表达最清楚的一条，其余来源合并标注进保留条目的 source_author。
"""
import json,os,re,glob
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=[]
for f in sorted(glob.glob(root+"/prompts/*/*.md")):
    t=open(f).read(); fm,body=t.split("---",2)[1],t.split("---",2)[2]
    g=lambda k:(re.search(rf"^{k}: (.*)$",fm,re.M) or [None,""])[1].strip()
    note=re.search(r"^> (.+)$",body,re.M).group(1)
    if "## 原文" in body:
        content=body.split("## 原文",1)[1].split("## 人话版",1)[0].strip()
        plain=body.split("## 人话版",1)[1].strip() if "## 人话版" in body else ""
    else:
        content=body.split("## Prompt",1)[1].strip(); plain=""
    vars_=[(lambda m:(m.group(1).strip(),(m.group(2) or "").strip()))(re.match(r"\s*- ([^（]+)(?:（(.+)）)?",l)) for l in fm.splitlines() if l.startswith("  - ")]
    out.append(dict(id=g("id"),title=g("title"),category=g("category"),board=g("board") or "mine",
        source_author=g("source_author"),source_url=g("source_url"),
        tags=[x.strip() for x in g("tags").strip("[]").split(",") if x.strip()],
        version=g("version"),updated=g("updated"),when=g("when"),not_when=g("not_when"),
        failure=g("failure"),variables=[{"name":v,"hint":h} for v,h in vars_],
        note=note,content=content,plain=plain))
old=[p["id"] for p in json.load(open(root+"/prompts.json"))] if os.path.exists(root+"/prompts.json") else []
out.sort(key=lambda p: old.index(p["id"]) if p["id"] in old else 999)
json.dump(out,open(root+"/prompts.json","w"),ensure_ascii=False,indent=2)
print(len(out),"prompts")
