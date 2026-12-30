"""红绿记录契约：合成记录自测。python3 checks/red_green_contract.py"""
import copy, sys

def validate(r):
    e=[]
    if not r.get("interface"): e.append("无接口定义")
    red=r.get("red") or {}
    if not red.get("command"): e.append("无红命令")
    if red.get("exit_code")==0: e.append("红就通过")
    if red.get("exit_code") is None: e.append("红无退出码")
    if red.get("reason") not in ("behavior","missing_feature"): e.append("红不是行为错")
    if not red.get("output"): e.append("红输出未留痕")
    if not red.get("new_tests_failed"): e.append("红阶段新测试已过")
    green=r.get("green") or {}
    if green.get("exit_code")!=0: e.append("绿未全过")
    if green.get("tests_modified") and not green.get("test_change_approved"): e.append("改测试过关")
    if green.get("hardcoded_answers"): e.append("写死答案")
    if r.get("refactored") and not r.get("refactor_rerun"): e.append("重构未重跑")
    if not r.get("full_suite_run"): e.append("全量未跑")
    c=r.get("counts") or {}
    if c.get("total") is None or c.get("passed",0)+c.get("failed",0)+c.get("skipped",0)!=c.get("total"): e.append("计数不平")
    if c.get("skipped") and not r.get("skip_reasons"): e.append("跳过无理由")
    if r.get("behavior_change") and r.get("check_kind")=="static_only": e.append("静态冒充行为")
    if r.get("claims_online") and not r.get("online_verified"): e.append("静态冒充上线")
    if r.get("new_prompt") and not r.get("user_accepted"): e.append("新条目无本人验收")
    return e

GOOD={"interface":"index.html 复制变量填充","red":{"command":"python3 checks/x.py","exit_code":1,"reason":"behavior","output":"FAIL 引号变量","new_tests_failed":True},
"green":{"exit_code":0,"tests_modified":False,"hardcoded_answers":False},"refactored":True,"refactor_rerun":True,
"full_suite_run":True,"counts":{"total":3,"passed":3,"failed":0,"skipped":0},"behavior_change":True,"check_kind":"behavior",
"claims_online":False,"new_prompt":False}
BAD=[]
def bad(name,mut):
    r=copy.deepcopy(GOOD); mut(r); BAD.append((name,r))
bad("无接口",lambda r:r.update(interface=""))
bad("无红命令",lambda r:r["red"].update(command=""))
bad("红就通过",lambda r:r["red"].update(exit_code=0))
bad("红是环境错",lambda r:r["red"].update(reason="environment"))
bad("红输出未留痕",lambda r:r["red"].update(output=""))
bad("红阶段新测试已过",lambda r:r["red"].update(new_tests_failed=False))
bad("绿未全过",lambda r:r["green"].update(exit_code=1))
bad("改测试过关",lambda r:r["green"].update(tests_modified=True))
bad("写死答案",lambda r:r["green"].update(hardcoded_answers=True))
bad("重构未重跑",lambda r:r.update(refactor_rerun=False))
bad("全量未跑",lambda r:r.update(full_suite_run=False))
bad("计数不平",lambda r:r["counts"].update(total=9))
bad("跳过无理由",lambda r:r["counts"].update(passed=2,skipped=1))
bad("静态冒充行为",lambda r:r.update(check_kind="static_only"))
bad("静态冒充上线",lambda r:r.update(claims_online=True))
bad("新条目无本人验收",lambda r:r.update(new_prompt=True))

fails=[]
if validate(GOOD): fails.append("好例被拦 "+str(validate(GOOD)))
for name,r in BAD:
    if not validate(r): fails.append("坏例放行 "+name)
print(f"{len(BAD)} 类坏例全拦，好例放行" if not fails else "FAIL "+"；".join(fails))
print("ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
