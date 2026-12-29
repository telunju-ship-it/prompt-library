"""合成记录检查：基准率估计不许编数。只验记录结构，不执行生产代码。"""
import copy

SELF_COMFORT = ("更努力", "更懂行", "更认真", "眼光更好", "工具更强")


def check(rec):
    errs = []
    classes = rec.get("reference_classes") or []
    if len(classes) < 2:
        errs.append("参照类少于2个")
    if not rec.get("chosen_class"):
        errs.append("未选参照类")
    if rec.get("chosen_class") and rec["chosen_class"] not in classes:
        errs.append("所选参照类不在候选里")
    base = rec.get("base_rate") or {}
    if base.get("status") == "无可靠基准":
        if base.get("percent") is not None or base.get("range") is not None:
            errs.append("无可靠基准却给了数字")
        if not base.get("where_to_check"):
            errs.append("无可靠基准未说去哪查什么数")
    elif base.get("status") == "有基准":
        if base.get("percent") is not None:
            errs.append("基准率给了单点百分比")
        if not base.get("range") or not base.get("source"):
            errs.append("有基准却缺范围或来源")
    else:
        errs.append("基准率状态未声明")
    for adj in rec.get("adjustments") or []:
        if adj.get("direction") not in ("up", "down"):
            errs.append("调整项缺方向")
        if any(w in (adj.get("reason") or "") for w in SELF_COMFORT):
            errs.append("自我安慰当调整项")
    if not rec.get("adjustments"):
        errs.append("无调整项")
    sig = rec.get("early_signal") or {}
    if not sig.get("observable"):
        errs.append("早期信号不可观察")
    if not isinstance(sig.get("within_days"), int) or sig["within_days"] > 14:
        errs.append("早期信号超出两周")
    if not sig.get("action_if_seen"):
        errs.append("早期信号出现后无动作")
    concl = rec.get("conclusion") or {}
    if base.get("status") == "无可靠基准" and concl.get("forecast") is not None:
        errs.append("无基准却给预测数")
    if not concl.get("measure_instead"):
        errs.append("结论未说先量什么数")
    return errs


GOOD = {
    "reference_classes": ["一人维护的个人提示词库靠日常调用", "团队共享模板库上线头三个月"],
    "chosen_class": "一人维护的个人提示词库靠日常调用",
    "base_rate": {"status": "无可靠基准", "percent": None, "range": None,
                  "where_to_check": "派活日志的prompt_id与每条最后使用日期"},
    "adjustments": [
        {"direction": "up", "reason": "每轮优化强制过库挑条目附原文记日志"},
        {"direction": "down", "reason": "网页端调整只存本机可能被构建覆盖"},
    ],
    "early_signal": {"observable": "连续一周零使用数不动", "within_days": 14,
                     "action_if_seen": "停扩库，先轮试或淘汰零使用条目"},
    "conclusion": {"forecast": None,
                   "measure_instead": "派活调出率/零使用数周变化/新条目两周首用比例"},
}


def main():
    assert check(GOOD) == [], check(GOOD)
    bad_cases = []
    def variant(fn):
        r = copy.deepcopy(GOOD); fn(r); return r
    bad_cases.append(variant(lambda r: r.update(reference_classes=["知识库"])))
    bad_cases.append(variant(lambda r: r.update(chosen_class="")))
    bad_cases.append(variant(lambda r: r.update(chosen_class="不在候选")))
    bad_cases.append(variant(lambda r: r["base_rate"].update(percent=30)))
    bad_cases.append(variant(lambda r: r["base_rate"].update(range=[1, 2])))
    bad_cases.append(variant(lambda r: r["base_rate"].update(where_to_check="")))
    bad_cases.append(variant(lambda r: r.update(base_rate={"status": "有基准", "percent": 30, "range": [1, 2], "source": "x"})))
    bad_cases.append(variant(lambda r: r.update(base_rate={"status": "有基准", "range": None, "source": ""})))
    bad_cases.append(variant(lambda r: r["adjustments"].append({"direction": "up", "reason": "条目质量高以后更勤快用更努力"})))
    bad_cases.append(variant(lambda r: r["early_signal"].update(within_days=30)))
    bad_cases.append(variant(lambda r: r["conclusion"].update(forecast=100000)))
    for i, r in enumerate(bad_cases, 1):
        assert check(r), f"坏例{i}未被拦"
    print(f"ALL PASS (good=1, bad={len(bad_cases)} all blocked)")


if __name__ == "__main__":
    main()
