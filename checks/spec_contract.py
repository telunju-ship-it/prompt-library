#!/usr/bin/env python3
"""SPEC.md 契约检查：必需章节齐全、待澄清不少于 8 项、不含肯定式保证话术。"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
REQUIRED = ["用户与旅程","已确认需求","现状差距","验收场景","明确不做","待澄清","收敛检查",
            "正常","空","出错","我的收藏","每日收集","复制只复制原文"]
FORBIDDEN = ["保证可用","保证上线","基本完成","应该没问题"]
def check(text):
    errs=[]
    for r in REQUIRED:
        if r not in text: errs.append(f"缺必需片段: {r}")
    sec = text.split("## 待澄清",1)[-1].split("## ",1)[0] if "## 待澄清" in text else ""
    n = sec.count("[待澄清：")
    if n < 8: errs.append(f"待澄清只有 {n} 项，至少 8 项")
    body = "\n".join(l for l in text.splitlines() if not l.startswith(">"))
    for f in FORBIDDEN:
        if f in body: errs.append(f"含禁用话术: {f}")
    return errs
def main():
    text=(ROOT/"SPEC.md").read_text(encoding="utf-8")
    cases=[("本身",text,True)]
    for r in REQUIRED:
        cases.append((f"删{r}",text.replace(r,"X"),False))
    cases.append(("清空待澄清",re.sub(r"\[待澄清：[^\]]*\]","已定",text),False))
    cases.append(("加保证话术",text+"\n保证可用。",False))
    bad=0
    for name,t,want_pass in cases:
        ok = not check(t)
        if ok!=want_pass:
            bad+=1; print(f"FAIL {name}: 期望{'过' if want_pass else '红'}实际{'过' if ok else '红'} {check(t)}")
    print(f"{len(cases)} cases, {'ALL PASS' if bad==0 else str(bad)+' FAIL'}")
    return 1 if bad else 0
if __name__=="__main__": sys.exit(main())
