"""验收记录契约：合成记录自测。python3 checks/acceptance_check_contract.py"""
import copy, sys

def validate(r):
    errs=[]
    checks=r.get("checks") or []
    if not checks: errs.append("no checks")
    for c in checks:
        if not c.get("command"): errs.append("missing command")
        if "exit_code" not in c: errs.append("missing exit_code")
        if len(str(c.get("evidence","")))<8: errs.append("thin evidence")
        if c.get("required") and c.get("status")!="passed" and r.get("verdict")=="passed": errs.append("required not passed")
        if c.get("status")=="failed" and r.get("verdict")=="passed": errs.append("failed reported passed")
        if c.get("status")=="skipped" and not c.get("skip_reason"): errs.append("skip without reason")
    counts=r.get("counts") or {}
    if counts and counts.get("discovered")!=counts.get("passed",0)+counts.get("failed",0)+counts.get("skipped",0): errs.append("counts mismatch")
    if r.get("verdict") not in ("passed","failed","pending"): errs.append("bad verdict")
    if r.get("change_surface")=="ui" and r.get("verdict")=="passed" and not r.get("screenshot_diff_clean"): errs.append("ui without clean screenshot diff")
    if r.get("change_surface")=="prompts" and r.get("verdict")=="passed" and not r.get("build_drift_clean"): errs.append("prompts without build drift check")
    if r.get("new_entries") and r.get("verdict")=="passed" and not r.get("owner_accepted"): errs.append("new entries without owner acceptance")
    if r.get("claims_live") and not r.get("live_verified"): errs.append("static claimed as live")
    if r.get("removed_checks") and not r.get("removal_reason"): errs.append("removed check without reason")
    return errs

GOOD={"verdict":"passed","change_surface":"ui","screenshot_diff_clean":True,"counts":{"discovered":2,"passed":2,"failed":0,"skipped":0},
 "checks":[{"command":"python3 checks/test_index_guards.py","exit_code":0,"evidence":"ALL PASS","required":True,"status":"passed"},
           {"command":"python3 checks/test_design_rules.py","exit_code":0,"evidence":"ALL PASS","required":True,"status":"passed"}]}
cases=[("good",GOOD,True)]
def bad(name,mut):
    r=copy.deepcopy(GOOD); mut(r); cases.append((name,r,False))
bad("no checks",lambda r:r.update(checks=[]))
bad("thin evidence",lambda r:r["checks"][0].update(evidence="ok"))
bad("no exit_code",lambda r:r["checks"][0].pop("exit_code"))
bad("required skipped passed",lambda r:r["checks"][0].update(status="skipped",skip_reason="x"))
bad("failed passed",lambda r:r["checks"][0].update(status="failed"))
bad("counts mismatch",lambda r:r.update(counts={"discovered":3,"passed":2,"failed":0,"skipped":0}))
bad("skip no reason",lambda r:(r["checks"][0].update(status="skipped"),r.update(verdict="pending")))
bad("bad verdict",lambda r:r.update(verdict="done"))
bad("ui no screenshot",lambda r:r.update(screenshot_diff_clean=False))
bad("prompts no drift",lambda r:r.update(change_surface="prompts",build_drift_clean=False))
bad("new no owner",lambda r:r.update(new_entries=1,owner_accepted=False))
bad("static as live",lambda r:r.update(claims_live=True,live_verified=False))
bad("removed no reason",lambda r:r.update(removed_checks=1))
fails=0
for name,r,should_pass in cases:
    ok=not validate(r)
    print(("PASS " if ok==should_pass else "FAIL ")+name, validate(r) or "")
    fails+= ok!=should_pass
print("ALL PASS" if not fails else f"{fails} FAIL"); sys.exit(1 if fails else 0)
