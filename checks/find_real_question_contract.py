"""Prompt 库真问题验收契约（合成记录检查，不碰真实数据）。

好例放行；坏例全拦：无真问题/无症状/缺层/派活未附 prompt 原文/
只转述未附原文/复制混入备注/新条目未验收就上线/零使用未减少还报进展/
执行方自报验收。
"""
import copy


def validate(rec):
    errs = []
    if not rec.get("real_question"):
        errs.append("no real_question")
    if not rec.get("symptom"):
        errs.append("no symptom")
    layers = rec.get("layers") or {}
    for name in ("connectivity", "data", "purpose"):
        layer = layers.get(name) or {}
        if not layer.get("evidence") or not layer.get("timestamp"):
            errs.append(f"layer {name} missing evidence/timestamp")
        if layer.get("verifier") == rec.get("executor"):
            errs.append(f"layer {name} self-reported by executor")
    dispatch = rec.get("dispatch") or {}
    if not dispatch.get("prompt_id"):
        errs.append("dispatch missing prompt_id")
    if not dispatch.get("original_attached"):
        errs.append("dispatch did not attach prompt original (paraphrase only)")
    if not dispatch.get("target_ai"):
        errs.append("dispatch missing target_ai")
    if not dispatch.get("outcome"):
        errs.append("dispatch missing outcome")
    copy_check = rec.get("copy_check") or {}
    if copy_check.get("note_leaked"):
        errs.append("copied text leaked note/metadata")
    if not copy_check.get("online_verified"):
        errs.append("online page not verified after publish")
    for item in rec.get("new_items") or []:
        if item.get("published") and not item.get("owner_approved"):
            errs.append(f"{item.get('id')} published without owner approval")
    zero = rec.get("zero_use") or {}
    if zero.get("after", 0) >= zero.get("before", 0) and rec.get("claims_progress"):
        errs.append("zero-use not reduced but progress claimed")
    return errs


GOOD = {
    "real_question": "怎样证明派活那一刻对口 prompt 真被调出来并附了原文？",
    "symptom": "条目在库里不等于派活调得出来",
    "executor": "dispatcher",
    "layers": {
        "connectivity": {"evidence": "library reachable, ids match", "timestamp": "2026-12-29T12:00:00+08:00", "verifier": "receiver"},
        "data": {"evidence": "copy is clean body only", "timestamp": "2026-12-29T12:00:00+08:00", "verifier": "receiver"},
        "purpose": {"evidence": "dispatch log shows prompt id attached", "timestamp": "2026-12-29T12:00:00+08:00", "verifier": "receiver"},
    },
    "dispatch": {"prompt_id": "find-real-question", "original_attached": True, "target_ai": "local", "outcome": "branch pushed"},
    "copy_check": {"note_leaked": False, "online_verified": True},
    "new_items": [{"id": "x", "published": True, "owner_approved": True}],
    "zero_use": {"before": 7, "after": 6},
    "claims_progress": True,
}


def bad(mutate):
    rec = copy.deepcopy(GOOD)
    mutate(rec)
    return rec


CASES = [
    ("good", GOOD, True),
    ("no real_question", bad(lambda r: r.update(real_question="")), False),
    ("no symptom", bad(lambda r: r.update(symptom="")), False),
    ("missing layer", bad(lambda r: r["layers"].pop("purpose")), False),
    ("no prompt_id", bad(lambda r: r["dispatch"].update(prompt_id="")), False),
    ("paraphrase only", bad(lambda r: r["dispatch"].update(original_attached=False)), False),
    ("note leaked", bad(lambda r: r["copy_check"].update(note_leaked=True)), False),
    ("online not verified", bad(lambda r: r["copy_check"].update(online_verified=False)), False),
    ("published without approval", bad(lambda r: r["new_items"][0].update(owner_approved=False)), False),
    ("zero-use not reduced", bad(lambda r: r["zero_use"].update(after=7)), False),
    ("self-reported", bad(lambda r: r["layers"]["purpose"].update(verifier="dispatcher")), False),
]

if __name__ == "__main__":
    failed = 0
    for name, rec, should_pass in CASES:
        errs = validate(rec)
        ok = (not errs) == should_pass
        print(f"{'PASS' if ok else 'FAIL'} {name}: {errs}")
        failed += 0 if ok else 1
    print("ALL PASS" if not failed else f"{failed} FAILED")
    raise SystemExit(1 if failed else 0)
