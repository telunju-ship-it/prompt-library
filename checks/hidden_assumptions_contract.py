"""Synthetic contract: prompt-library progress claim needs receiver evidence."""
def check(r):
    errs=[]
    if not r.get("decision"): errs.append("no decision")
    flips=r.get("flip_assumptions") or []
    if len(flips)<4: errs.append("flip assumptions insufficient")
    if any(not f.get("evidence") for f in flips): errs.append("missing evidence")
    if r.get("evidence_source")!="receiver": errs.append("executor self-report")
    if r.get("unapproved_published"): errs.append("published before approval")
    if r.get("copy_polluted"): errs.append("copy polluted")
    if r.get("one_side_only"): errs.append("only one side updated")
    if r.get("user_edits_overwritten"): errs.append("user edits overwritten")
    if r.get("zero_use_not_decreasing"): errs.append("zero-use not decreasing")
    if r.get("source_misattributed"): errs.append("source misattributed")
    return errs
GOOD={"decision":"expand library","evidence_source":"receiver",
 "flip_assumptions":[{"id":f"A{i}","evidence":"receiver"} for i in range(1,7)]}
BAD=[{**GOOD,"decision":""},{**GOOD,"flip_assumptions":GOOD["flip_assumptions"][:2]},
 {**GOOD,"flip_assumptions":[{"id":"A1"}]*6},{**GOOD,"evidence_source":"executor"},
 {**GOOD,"unapproved_published":True},{**GOOD,"copy_polluted":True},
 {**GOOD,"one_side_only":True},{**GOOD,"user_edits_overwritten":True},
 {**GOOD,"zero_use_not_decreasing":True},{**GOOD,"source_misattributed":True}]
if __name__=="__main__":
    assert check(GOOD)==[], check(GOOD)
    for b in BAD: assert check(b), b
    print("ALL PASS", len(BAD), "bad cases blocked")
