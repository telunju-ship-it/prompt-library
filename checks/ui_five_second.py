#!/usr/bin/env python3
"""Prompt 库五秒评审静态检查：扫 index.html，FAIL=伤首屏目的项，WARN=待核实/低优先。
用法: python3 checks/ui_five_second.py [index.html] [--strict] | --selftest"""
import re, sys

def check(html):
    fails, warns = [], []
    if 'board="mine"' not in html: fails.append("默认板块不是我的收藏")
    if re.search(r'\.del\{[^}]*width:44px', html) and 'data-del' in html:
        fails.append("删除与复制同为44方块并排卡头，主操作被分权")
    m = re.search(r'\.title\{[^}]*font-size:(\d+)px', html)
    if m and int(m.group(1)) <= 16: fails.append(f"卡片标题{m.group(1)}px与正文同号，扫读层级弱")
    m = re.search(r'\.noteicon\{[^}]*width:(\d+)px', html)
    if m and int(m.group(1)) < 44: fails.append(f"备注图标热区宽{m.group(1)}px<44")
    if re.search(r'\.sel\{width:24px', html): warns.append("每卡常驻24px复选框，批量低频占首位")
    sizes = set(re.findall(r'font-size:(\d+)px', html))
    bad = sizes - {"14", "16", "20", "28"}
    if bad: fails.append(f"字号出七条刻度: {sorted(bad)}")
    if 'data-copy' not in html: fails.append("无复制按钮")
    return fails, warns

GOOD = 'board="mine" .title{font-size:20px} .noteicon{width:44px} data-copy font-size:14px'
BAD = 'board="daily" .del{width:44px} data-del .title{font-size:16px} .noteicon{width:24px} .sel{width:24px} font-size:13px'

if "--selftest" in sys.argv:
    f, w = check(GOOD); assert not f, f
    f, w = check(BAD); assert len(f) == 6 and len(w) == 1, (f, w)
    print("ALL PASS (good FAIL=0, bad FAIL=6 WARN=1)"); sys.exit(0)

path = next((a for a in sys.argv[1:] if not a.startswith("-")), "index.html")
fails, warns = check(open(path, encoding="utf-8").read())
for x in fails: print("FAIL", x)
for x in warns: print("WARN", x)
print(f"FAIL={len(fails)} WARN={len(warns)}")
sys.exit(1 if fails and "--strict" in sys.argv else 0)
