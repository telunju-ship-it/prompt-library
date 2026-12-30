"""AGENTS 收敛方案契约检查：方案记录必须齐全才许落文件。
合成记录自测：python3 checks/agents_md_contract.py（不读仓库文件）。"""
import sys

REQUIRED = ["inventory", "contradictions", "draft_sections", "deletions",
            "pending_confirmations", "no_dead_stubs"]
SECTIONS = ["项目一句话", "红线", "工具链", "目录", "确切命令", "约定", "工作协议", "完成定义"]

def check(rec):
    errs = []
    for k in REQUIRED:
        if k not in rec: errs.append(f"缺 {k}")
    if errs: return errs
    if not rec["inventory"]: errs.append("盘点为空")
    if len(rec["contradictions"]) < 1: errs.append("矛盾清单为空（没矛盾也要明说）")
    for s in SECTIONS:
        if s not in rec["draft_sections"]: errs.append(f"草案缺章节 {s}")
    if rec.get("draft_lines", 999) > 200: errs.append("草案超 200 行")
    if not rec["deletions"]: errs.append("没写删什么")
    if rec.get("applied_before_confirm"): errs.append("未确认就改了文件")
    if not rec["no_dead_stubs"]: errs.append("给没在用的工具建了死桩")
    return errs

GOOD = dict(inventory=["README.md", "HANDOFF.md"], contradictions=["主色打架"],
            draft_sections=SECTIONS, draft_lines=70, deletions=["状态快照"],
            pending_confirmations=["删 HANDOFF?"], no_dead_stubs=True)
BAD = [
    {k: v for k, v in GOOD.items() if k != "inventory"},
    dict(GOOD, contradictions=[]),
    dict(GOOD, draft_sections=SECTIONS[:-1]),
    dict(GOOD, draft_lines=260),
    dict(GOOD, deletions=[]),
    dict(GOOD, applied_before_confirm=True),
    dict(GOOD, no_dead_stubs=False),
]
fails = 0
if check(GOOD): print("FAIL 好例被拦", check(GOOD)); fails += 1
else: print("PASS 好例放行")
for i, b in enumerate(BAD, 1):
    if check(b): print(f"PASS 坏例{i}被拦")
    else: print(f"FAIL 坏例{i}放行"); fails += 1
print("ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
