#!/usr/bin/env python3
"""Long-doc-first checks (round 174). Text scan only."""
import sys
def scan(readme, handoff):
    fails=[]
    both=readme+handoff
    for tag in ("<document>","<examples>","<instructions>"):
        if tag not in both: fails.append(f"no {tag} layering")
    if "紫色主色" in readme and "黑白灰" in handoff: fails.append("accent conflict: README purple vs HANDOFF b/w")
    if "更新 `prompts.json` 后自动上线" in readme and "不要手改" in readme: fails.append("prompts.json conflict: auto-online vs do-not-edit")
    if "人话版（折叠" in readme and "界面已全局删除" in handoff: fails.append("plain-version conflict")
    if "材料里没有" not in both and "就说没有" not in both: fails.append("no 'say missing' exit")
    if "重查" not in handoff: fails.append("snapshot without recheck instruction")
    return fails
GOOD_R="x <document></document> <examples></examples> <instructions>材料里没有就说没有</instructions>"
GOOD_H="黑白灰 重查 main"
if "--selftest" in sys.argv:
    g=scan(GOOD_R,GOOD_H)
    bad=scan("紫色主色 更新 `prompts.json` 后自动上线 不要手改 人话版（折叠","黑白灰 界面已全局删除")
    print("good FAIL",len(g)); print("bad FAIL",len(bad))
    for x in bad: print(" bad:",x)
    ok=not g and len(bad)>=6
    print("ALL PASS" if ok else "SELFTEST FAILED"); sys.exit(0 if ok else 1)
r=open("README.md",encoding="utf-8").read(); h=open("HANDOFF.md",encoding="utf-8").read()
f=scan(r,h)
for x in f: print("FAIL",x)
print(f"FAIL={len(f)}")
sys.exit(1 if f and "--strict" in sys.argv else 0)
