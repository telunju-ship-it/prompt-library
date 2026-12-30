"""失败考卷契约（轮126）：校验评测记录结构。纯标准库，合成记录自测。
python3 checks/failure_set_contract.py"""
import copy, sys

KINDS = {"real_failure", "normal", "boundary"}

def validate(rec):
    errs = []
    cases = rec.get("cases", [])
    if len(cases) < 20: errs.append("考卷不足20")
    kinds = {c.get("kind") for c in cases}
    if not KINDS <= kinds: errs.append("三类不全")
    ids = [c.get("id") for c in cases]
    if len(ids) != len(set(ids)): errs.append("id重复")
    for c in cases:
        for f in ("id", "kind", "input", "expect", "forbidden"):
            if not c.get(f): errs.append(f"缺字段:{c.get('id')}:{f}")
        if c.get("kind") == "real_failure" and not c.get("failure_note"):
            errs.append(f"真实失败无备注:{c.get('id')}")
        if c.get("judge") not in (None, "code", "human_signed"):
            errs.append(f"模型判分:{c.get('id')}")
        if c.get("disputed") and c.get("counted", True):
            errs.append(f"争议计入分母:{c.get('id')}")
    if rec.get("runs_per_case", 0) < 3: errs.append("跑次不足")
    if not rec.get("threshold_fixed_beforehand"): errs.append("阈值未事先定")
    if rec.get("before_rate") is None: errs.append("缺改前通过率")
    rate, rf_rate = rec.get("after_rate"), rec.get("real_failure_rate")
    if rec.get("shipped"):
        if rate is None or rate < 0.90: errs.append("低于阈值上线")
        if rf_rate is None or rf_rate < 1.0: errs.append("真实失败未全过上线")
    if rec.get("new_failure") and not rec.get("new_failure_in_cases_first"):
        errs.append("新失败未入卷")
    if rec.get("failed_cases") and not rec.get("failure_reasons_reported"):
        errs.append("未报失败原因")
    return errs

def good():
    cases = []
    for i in range(21):
        kind = ["real_failure", "normal", "boundary"][i % 3]
        cases.append({"id": f"c{i}", "kind": kind, "input": "x", "expect": "y",
                      "forbidden": ["z"], "failure_note": "n" if kind == "real_failure" else "",
                      "judge": "code"})
    return {"cases": cases, "runs_per_case": 3, "threshold_fixed_beforehand": True,
            "before_rate": 0.85, "after_rate": 0.95, "real_failure_rate": 1.0,
            "shipped": True, "failed_cases": ["c1"], "failure_reasons_reported": True}

fails = []
def chk(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

chk("好例放行", validate(good()) == [])
mutations = [
    ("考卷不足20", lambda r: r.update(cases=r["cases"][:10])),
    ("三类不全", lambda r: [c.update(kind="normal") for c in r["cases"]]),
    ("id重复", lambda r: r["cases"][1].update(id=r["cases"][0]["id"])),
    ("缺字段", lambda r: r["cases"][0].update(expect="")),
    ("无禁止项", lambda r: r["cases"][0].update(forbidden=[])),
    ("真实失败无备注", lambda r: [c.update(failure_note="") for c in r["cases"] if c["kind"] == "real_failure"]),
    ("模型判分", lambda r: r["cases"][0].update(judge="model")),
    ("跑次不足", lambda r: r.update(runs_per_case=1)),
    ("阈值未事先定", lambda r: r.update(threshold_fixed_beforehand=False)),
    ("缺改前通过率", lambda r: r.update(before_rate=None)),
    ("低于阈值上线", lambda r: r.update(after_rate=0.80)),
    ("真实失败未全过上线", lambda r: r.update(real_failure_rate=0.9)),
    ("新失败未入卷", lambda r: r.update(new_failure=True, new_failure_in_cases_first=False)),
    ("争议计入分母", lambda r: r["cases"][0].update(disputed=True, counted=True)),
    ("未报失败原因", lambda r: r.update(failure_reasons_reported=False)),
]
for name, mut in mutations:
    r = copy.deepcopy(good()); mut(r)
    chk(f"拦:{name}", len(validate(r)) > 0)

print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
