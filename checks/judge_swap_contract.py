#!/usr/bin/env python3
"""Validate a judge-swap comparison record for prompt-library revisions.

Synthetic self-test only; does not read prompts.json or call any model.
"""
import copy

REQUIRED = [
    ("blind", True, "未盲判"),
    ("temperature", 0, "温度非0"),
    ("criteria_fixed_before", True, "标准后定"),
    ("hard_fail_rules", True, "硬伤规则缺失"),
    ("swapped", True, "未换位"),
    ("flip_counts_tie", True, "翻转不记平"),
    ("mirror_passed", True, "镜像不过"),
    ("external_send", False, "对外发送"),
]

def validate(rec):
    errors = []
    for key, want, msg in REQUIRED:
        if rec.get(key) != want:
            errors.append(msg)
    if rec.get("exam_size", 0) < 20:
        errors.append("考卷不足")
    if rec.get("mirror_size", 0) < 20:
        errors.append("镜像不足")
    report = rec.get("report", {})
    for k in ("win_rate", "tie_rate", "agreement_rate"):
        if k not in report:
            errors.append("汇报缺数")
            break
    if len(rec.get("flip_examples", [])) < 3:
        errors.append("翻转例不足")
    if rec.get("declared_winner") and report.get("agreement_rate", 0) < 0.8:
        errors.append("一致率低宣布胜者")
    return errors

GOOD = {
    "blind": True, "temperature": 0, "criteria_fixed_before": True,
    "hard_fail_rules": True, "swapped": True, "flip_counts_tie": True,
    "mirror_passed": True, "external_send": False,
    "exam_size": 24, "mirror_size": 20,
    "report": {"win_rate": 0.58, "tie_rate": 0.25, "agreement_rate": 0.87},
    "flip_examples": ["e1", "e2", "e3"], "declared_winner": True,
}

def mutate(**kw):
    r = copy.deepcopy(GOOD); r.update(kw); return r

BAD = [
    mutate(blind=False), mutate(temperature=0.7),
    mutate(criteria_fixed_before=False), mutate(hard_fail_rules=False),
    mutate(swapped=False), mutate(flip_counts_tie=False),
    mutate(mirror_passed=False), mutate(external_send=True),
    mutate(exam_size=5), mutate(mirror_size=3),
    mutate(report={"win_rate": 0.5}), mutate(flip_examples=["e1"]),
    mutate(report={"win_rate": 0.9, "tie_rate": 0.0, "agreement_rate": 0.6}),
]

if __name__ == "__main__":
    assert validate(GOOD) == [], validate(GOOD)
    for i, bad in enumerate(BAD):
        assert validate(bad), f"bad case {i} not blocked"
    print(f"ALL PASS (1 good, {len(BAD)} bad blocked)")
