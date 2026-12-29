#!/usr/bin/env python3
"""Stop-condition contract for Prompt Library ops (synthetic records only).

Rule source: STOP_CONDITION.md (daily-stop-condition). A verdict record is
valid only if success wording is reserved for all_passed, counts add up,
stuck items are named with reasons, retries are capped and carry the
previous failure reason, and save/copy/load passed their code checks.
"""
import copy
import sys

VERDICTS = {"all_passed", "partial", "all_stuck", "empty"}
OPS = {"save", "move", "delete", "collect", "copy", "load"}
MAX_RETRIES = 3
REQUIRED_CHECKS = {
    "save": {"persisted", "readback_match"},
    "move": {"persisted", "readback_match"},
    "delete": {"persisted", "readback_match"},
    "collect": {"persisted", "readback_match"},
    "copy": {"clipboard_ok", "no_placeholder_left"},
    "load": {"http_ok", "json_array", "fields_ok"},
}


def validate(rec):
    errs = []
    if rec.get("op") not in OPS:
        errs.append("op not in enum")
    verdict = rec.get("verdict")
    if verdict not in VERDICTS:
        errs.append("verdict not in enum")
    total, passed, stuck = rec.get("total"), rec.get("passed"), rec.get("stuck")
    if not all(isinstance(x, int) and x >= 0 for x in (total, passed, stuck)):
        errs.append("counts must be non-negative ints")
        return errs
    if passed + stuck != total:
        errs.append("passed+stuck != total")
    if total == 0 and verdict != "empty":
        errs.append("empty op must verdict empty")
    if verdict == "all_passed" and not (total > 0 and stuck == 0):
        errs.append("all_passed requires total>0 and stuck==0")
    if verdict == "partial" and not (passed > 0 and stuck > 0):
        errs.append("partial requires passed>0 and stuck>0")
    if verdict == "all_stuck" and not (total > 0 and passed == 0):
        errs.append("all_stuck requires passed==0")
    if rec.get("success_wording") and verdict != "all_passed":
        errs.append("success wording only for all_passed")
    named = rec.get("stuck_items") or []
    if len(named) != stuck:
        errs.append("stuck items must be named one by one")
    for it in named:
        if not it.get("id") or not it.get("reason"):
            errs.append("stuck item needs id and reason")
    retries = rec.get("retries") or []
    if len(retries) > MAX_RETRIES:
        errs.append("retries over cap")
    for r in retries:
        if not r.get("prev_reason"):
            errs.append("retry must carry previous failure reason")
    if stuck and not rec.get("handed_to_human"):
        errs.append("stuck items must be handed to human, not skipped")
    checks = rec.get("checks") or {}
    if verdict == "all_passed":
        for name in REQUIRED_CHECKS.get(rec.get("op"), set()):
            if checks.get(name) is not True:
                errs.append(f"all_passed requires check {name}=True")
    return errs


GOOD = {
    "op": "move", "verdict": "all_passed", "total": 3, "passed": 3, "stuck": 0,
    "success_wording": True, "stuck_items": [], "retries": [],
    "handed_to_human": False,
    "checks": {"persisted": True, "readback_match": True},
}
GOOD_PARTIAL = {
    "op": "delete", "verdict": "partial", "total": 3, "passed": 2, "stuck": 1,
    "success_wording": False,
    "stuck_items": [{"id": "p9", "reason": "QuotaExceededError"}],
    "retries": [{"prev_reason": "QuotaExceededError"}],
    "handed_to_human": True, "checks": {"persisted": True},
}
GOOD_EMPTY = {
    "op": "move", "verdict": "empty", "total": 0, "passed": 0, "stuck": 0,
    "success_wording": False, "stuck_items": [], "retries": [],
    "handed_to_human": False, "checks": {},
}


def bad(mut):
    rec = copy.deepcopy(GOOD_PARTIAL)
    mut(rec)
    return rec


BAD_CASES = [
    ("verdict not enum", bad(lambda r: r.update(verdict="done"))),
    ("partial success wording", bad(lambda r: r.update(success_wording=True))),
    ("counts not adding", bad(lambda r: r.update(total=4))),
    ("stuck not named", bad(lambda r: r.update(stuck_items=[]))),
    ("stuck no reason", bad(lambda r: r.update(stuck_items=[{"id": "p9"}]))),
    ("retries over cap", bad(lambda r: r.update(
        retries=[{"prev_reason": "x"}] * 4))),
    ("retry no prev reason", bad(lambda r: r.update(retries=[{}]))),
    ("stuck silently skipped", bad(lambda r: r.update(handed_to_human=False))),
    ("empty reported success", {**copy.deepcopy(GOOD_EMPTY),
                                "verdict": "all_passed", "success_wording": True}),
    ("save without readback", {**copy.deepcopy(GOOD), "op": "save",
                               "checks": {"persisted": True}}),
    ("copy placeholder left", {**copy.deepcopy(GOOD), "op": "copy",
                               "checks": {"clipboard_ok": True,
                                          "no_placeholder_left": False}}),
    ("load malformed as passed", {**copy.deepcopy(GOOD), "op": "load",
                                  "checks": {"http_ok": True,
                                             "json_array": False,
                                             "fields_ok": True}}),
    ("all_stuck with passes", bad(lambda r: r.update(verdict="all_stuck"))),
]


def main():
    failed = 0
    for name, rec in [("good move", GOOD), ("good partial", GOOD_PARTIAL),
                      ("good empty", GOOD_EMPTY)]:
        errs = validate(rec)
        print(("PASS " if not errs else "FAIL ") + name, errs or "")
        failed += bool(errs)
    for name, rec in BAD_CASES:
        errs = validate(rec)
        print(("PASS " if errs else "FAIL ") + "rejects: " + name,
              "" if errs else "(accepted!)")
        failed += not errs
    print("ALL PASS" if not failed else f"{failed} FAILURES")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
