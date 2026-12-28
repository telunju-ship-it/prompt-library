#!/usr/bin/env python3
"""构建输入护栏：scripts/build.py 对 md 格式零容错，一篇写错整库构建崩且不报哪篇。
本检查在构建前逐篇验同一批假设，报错带文件名。用法: python3 checks/test_build_input.py [root]"""
import glob, json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs, ids = [], {}
for f in sorted(glob.glob(os.path.join(root, "prompts/*/*.md"))):
    rel = os.path.relpath(f, root); t = open(f).read()
    parts = t.split("---", 2)
    if len(parts) < 3:
        errs.append(f"{rel}: 缺 frontmatter 分隔 ---"); continue
    fm, body = parts[1], parts[2]
    g = lambda k: (re.search(rf"^{k}: (.+)$", fm, re.M) or [None, ""])[1].strip()
    for k in ("id", "title", "category"):
        if not g(k): errs.append(f"{rel}: frontmatter 缺 {k}")
    if g("id") in ids: errs.append(f"{rel}: id 与 {ids[g('id')]} 重复 ({g('id')})")
    ids[g("id")] = rel
    folder = os.path.basename(os.path.dirname(f))
    if g("category") and g("category") != folder:
        errs.append(f"{rel}: category={g('category')} 与文件夹 {folder} 不一致，页面分类会错位")
    if not re.search(r"^> (.+)$", body, re.M): errs.append(f"{rel}: 缺 > 备注行，build.py 会 AttributeError 崩整库")
    if "## Prompt" not in body: errs.append(f"{rel}: 缺 ## Prompt 标题，build.py 会 IndexError 崩整库")
    elif not body.split("## Prompt", 1)[1].strip(): errs.append(f"{rel}: ## Prompt 正文为空，复制出去是空的")
pj = os.path.join(root, "prompts.json")
if os.path.exists(pj):
    jids = [p["id"] for p in json.load(open(pj))]
    if set(jids) != set(ids):
        errs.append(f"prompts.json 与 md 不一致: json独有={sorted(set(jids)-set(ids))} md独有={sorted(set(ids)-set(jids))}（改了 md 没跑 build.py，或手改了 json）")
    if len(jids) != len(set(jids)): errs.append("prompts.json 内 id 重复")
for e in errs: print("FAIL", e)
print(f"{'FAIL' if errs else 'OK'}: {len(ids)} 篇 md, {len(errs)} 个问题")
sys.exit(1 if errs else 0)
