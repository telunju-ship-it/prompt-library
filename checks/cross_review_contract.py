#!/usr/bin/env python3
"""交叉审查记录契约检查（合成记录，不碰真实数据）。

规矩源自 Prompt 库 daily-cross-review「写代码的不许审自己」：
只读审查、只看规格与 diff、问题须带触发条件与文件行、标明核实/推测、
查错误被吞/边界/规格外影响、不提风格意见、结论三选一。
"""
import copy

CONCLUSIONS = ("可合并", "先修再合", "别合")
SEVERITIES = ("高", "中", "低")


def validate(rec):
    errs = []
    if not rec.get("branch"):
        errs.append("缺被审分支")
    if rec.get("ahead") is None or rec.get("behind") is None:
        errs.append("缺 ahead/behind")
    if not rec.get("spec_checked"):
        errs.append("没对规格逐条核")
    if not rec.get("swallowed_error_checked"):
        errs.append("没查错误被吞")
    if rec.get("modified_reviewed_files"):
        errs.append("审查改了被审文件")
    if rec.get("style_opinions"):
        errs.append("提了风格意见")
    for i, issue in enumerate(rec.get("issues", []), 1):
        if issue.get("severity") not in SEVERITIES:
            errs.append(f"问题{i}缺严重程度")
        if not issue.get("trigger"):
            errs.append(f"问题{i}缺触发条件")
        if not issue.get("location"):
            errs.append(f"问题{i}缺文件和行")
        if issue.get("basis") not in ("核实", "推测"):
            errs.append(f"问题{i}没标核实/推测")
    conclusion = rec.get("conclusion")
    if conclusion not in CONCLUSIONS:
        errs.append("结论非三选一")
    if (rec.get("behind") or 0) > 0 and conclusion == "可合并":
        errs.append("落后 main 还报可合并")
    if not rec.get("issues") and conclusion != "可合并":
        errs.append("无问题不给可合并")
    if rec.get("issues") and conclusion == "可合并":
        errs.append("有问题还报可合并")
    return errs


GOOD = {
    "branch": "codex/opt-rootcause-20261228",
    "ahead": 3,
    "behind": 15,
    "spec_checked": True,
    "swallowed_error_checked": True,
    "modified_reviewed_files": False,
    "style_opinions": False,
    "issues": [
        {"severity": "高", "trigger": "直接 merge 落后 15 的分支", "location": "index.html filled",
         "basis": "核实"},
        {"severity": "中", "trigger": "换写法拼选择器绕过静态断言", "location": "checks/test_filled_selector.py",
         "basis": "推测"},
    ],
    "conclusion": "先修再合",
}


def bad_cases():
    cases = {}

    def variant(name, mutate):
        rec = copy.deepcopy(GOOD)
        mutate(rec)
        cases[name] = rec

    variant("缺分支", lambda r: r.update(branch=""))
    variant("缺 ahead/behind", lambda r: r.update(ahead=None))
    variant("没对规格", lambda r: r.update(spec_checked=False))
    variant("问题缺触发", lambda r: r["issues"][0].update(trigger=""))
    variant("没标核实推测", lambda r: r["issues"][0].update(basis=""))
    variant("风格意见", lambda r: r.update(style_opinions=True))
    variant("改被审文件", lambda r: r.update(modified_reviewed_files=True))
    variant("结论非三选一", lambda r: r.update(conclusion="差不多能合"))
    variant("落后还报可合并", lambda r: r.update(behind=2, issues=[], conclusion="可合并"))
    variant("无问题不给可合并", lambda r: r.update(issues=[], conclusion="先修再合"))
    return cases


if __name__ == "__main__":
    assert validate(GOOD) == [], validate(GOOD)
    print("好例放行 OK")
    for name, rec in bad_cases().items():
        errs = validate(rec)
        assert errs, f"坏例未拦：{name}"
        print(f"坏例拦截 OK：{name} -> {errs[0]}")
    print("ALL PASS")
