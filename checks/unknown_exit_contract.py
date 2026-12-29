#!/usr/bin/env python3
"""Unknown-exit contract for Prompt Library state records.

A record describes one user-visible operation's honesty about unknowns:
  load_state:  ok | empty | corrupt | unavailable
  corrupt_keys: list[str]          keys whose stored JSON failed to parse
  save_state:  saved | failed | not_applicable
  toast_claims_saved: bool         success toast ("已保存/已删除/已移动") shown
  copy_state:  copied | failed | not_applicable
  toast_claims_copied: bool
  unfilled_vars: list[str]         template variables left blank at copy time
  copy_warned_unfilled: bool       user was told which vars are unfilled
  fetch_state: ok | failed | malformed | not_applicable
  empty_claim_shown: bool          "每日收集还是空的/没有找到" shown
"""
import copy

LOAD = {"ok", "empty", "corrupt", "unavailable"}
SAVE = {"saved", "failed", "not_applicable"}
COPY = {"copied", "failed", "not_applicable"}
FETCH = {"ok", "failed", "malformed", "not_applicable"}


def validate(r):
    errs = []
    if r.get("load_state") not in LOAD:
        errs.append("load_state not an enum value")
    if r.get("save_state") not in SAVE:
        errs.append("save_state not an enum value")
    if r.get("copy_state") not in COPY:
        errs.append("copy_state not an enum value")
    if r.get("fetch_state") not in FETCH:
        errs.append("fetch_state not an enum value")
    keys = r.get("corrupt_keys")
    if not isinstance(keys, list):
        errs.append("corrupt_keys must be a list")
        keys = []
    if r.get("load_state") == "corrupt" and not keys:
        errs.append("corrupt load must name corrupt_keys")
    if r.get("load_state") in ("ok", "empty") and keys:
        errs.append("ok/empty load must have no corrupt_keys")
    if r.get("save_state") != "saved" and r.get("toast_claims_saved"):
        errs.append("toast claims saved but save_state is not saved")
    if r.get("copy_state") != "copied" and r.get("toast_claims_copied"):
        errs.append("toast claims copied but copy_state is not copied")
    unfilled = r.get("unfilled_vars")
    if not isinstance(unfilled, list):
        errs.append("unfilled_vars must be a list")
        unfilled = []
    if unfilled and not r.get("copy_warned_unfilled"):
        errs.append("unfilled vars copied without warning")
    if r.get("fetch_state") in ("failed", "malformed") and r.get("empty_claim_shown"):
        errs.append("fetch failed/malformed but empty claim shown")
    return errs


GOOD = {
    "load_state": "ok", "corrupt_keys": [],
    "save_state": "saved", "toast_claims_saved": True,
    "copy_state": "copied", "toast_claims_copied": True,
    "unfilled_vars": [], "copy_warned_unfilled": False,
    "fetch_state": "ok", "empty_claim_shown": False,
}

CASES = []


def case(name, mutate, expect_ok):
    r = copy.deepcopy(GOOD)
    mutate(r)
    CASES.append((name, r, expect_ok))


case("good baseline", lambda r: None, True)
case("good corrupt named, no save claim",
     lambda r: r.update(load_state="corrupt", corrupt_keys=["pl_overrides"],
                        save_state="not_applicable", toast_claims_saved=False), True)
case("good unfilled warned",
     lambda r: r.update(unfilled_vars=["选题"], copy_warned_unfilled=True), True)
case("good fetch failed, no empty claim",
     lambda r: r.update(fetch_state="failed", empty_claim_shown=False), True)
case("load_state not enum", lambda r: r.update(load_state="fine"), False)
case("save_state not enum", lambda r: r.update(save_state="probably"), False)
case("copy_state not enum", lambda r: r.update(copy_state="done"), False)
case("fetch_state not enum", lambda r: r.update(fetch_state="loaded"), False)
case("corrupt without keys", lambda r: r.update(load_state="corrupt"), False)
case("ok load with corrupt keys",
     lambda r: r.update(corrupt_keys=["stars"]), False)
case("save failed but toast claims saved",
     lambda r: r.update(save_state="failed"), False)
case("copy failed but toast claims copied",
     lambda r: r.update(copy_state="failed"), False)
case("unfilled vars silent copy",
     lambda r: r.update(unfilled_vars=["选题", "人群"]), False)
case("fetch malformed but empty claim",
     lambda r: r.update(fetch_state="malformed", empty_claim_shown=True), False)
case("fetch failed but empty claim",
     lambda r: r.update(fetch_state="failed", empty_claim_shown=True), False)


def main():
    failed = 0
    for name, record, expect_ok in CASES:
        errs = validate(record)
        ok = not errs
        if ok != expect_ok:
            failed += 1
            print(f"FAIL {name}: expected ok={expect_ok}, errors={errs}")
        else:
            print(f"pass {name}")
    if failed:
        raise SystemExit(f"{failed} case(s) failed")
    print("ALL PASS")


if __name__ == "__main__":
    main()
