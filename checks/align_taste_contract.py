# 合成记录检查：好例放行，坏例全拦
def check(r):
    errs=[]
    if r.get("questions",0)>5: errs.append("问题>5")
    if r.get("technical_question"): errs.append("技术题")
    if not r.get("recommended"): errs.append("无推荐")
    if len(r.get("versions",[]))!=3: errs.append("非三版")
    if len(set(r.get("versions",[])))!=3: errs.append("三版雷同")
    if r.get("only_technical_diff"): errs.append("仅技术区别")
    if not r.get("purple"): errs.append("破紫色")
    if r.get("copy_includes_notes"): errs.append("复制混入备注")
    if r.get("publish_without_acceptance"): errs.append("未验收就上线")
    if r.get("chose_for_user"): errs.append("替用户选")
    if not r.get("wait_for_choice"): errs.append("不等拍板")
    return errs

good=dict(questions=1,recommended="A",versions=["收藏优先","收集优先","搜索优先"],purple=True,wait_for_choice=True)
assert check(good)==[], check(good)
bads=[dict(good,questions=6),dict(good,technical_question=True),dict(good,recommended=""),
 dict(good,versions=["a","b"]),dict(good,versions=["a","a","b"]),dict(good,only_technical_diff=True),
 dict(good,purple=False),dict(good,copy_includes_notes=True),dict(good,publish_without_acceptance=True),
 dict(good,chose_for_user=True),dict(good,wait_for_choice=False)]
for b in bads: assert check(b), b
print("ALL PASS (1 good, 11 bad blocked)")
