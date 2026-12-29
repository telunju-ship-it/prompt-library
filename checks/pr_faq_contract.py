# PR/FAQ gate contract: synthetic records only, no production code executed.
BANNED = ["赋能", "一站式", "颠覆", "革命性"]
def check(r):
    errs = []
    if not r.get("benefit_one_line"): errs.append("收益说不清")
    if r.get("fabricated_quote"): errs.append("编造评价")
    if any(w in r.get("press_release","") for w in BANNED): errs.append("空话词")
    for k in ("customer","current_workaround","channel","price","evidence"):
        if not r.get(k): errs.append(f"已知事实未填:{k}")
    if r.get("evidence") == "没有" and r.get("claims_proven"): errs.append("无证据冒充")
    if len(r.get("customer_faq", [])) < 5: errs.append("客户FAQ缺五问")
    if r.get("unanswered_without_marker"): errs.append("答不上不标待验证")
    if not r.get("explicit_not_do"): errs.append("内部FAQ缺明确不做")
    if not r.get("need_evidence"): errs.append("内部FAQ缺刚需证据")
    weak = r.get("weakest_three", [])
    if len(weak) < 3 or any(not w.get("verify_in_week") for w in weak): errs.append("最弱说法不足或无查证法")
    if r.get("features_for_imaginary_customer"): errs.append("按假想客户加功能")
    if r.get("external_send"): errs.append("对外发送")
    if r.get("unreviewed_publish"): errs.append("未验收就上线")
    return errs

GOOD = dict(benefit_one_line="打开就是我的收藏，一键复制原文进派活指令",
  fabricated_quote=False, press_release="首屏我的收藏优先，复制只出干净正文",
  customer="特先生本人", current_workaround="靠记忆转述", channel="GitHub Pages+Space",
  price="自用不收费", evidence="62条已收录，零使用仍存在", claims_proven=False,
  customer_faq=["价格","比现有好在哪","做不到什么","切换成本","停用怎么办"],
  unanswered_without_marker=False, explicit_not_do=["未验收上线","只更新一边","覆盖网页调整"],
  need_evidence="一周派活附原文>=3次且零使用下降",
  weakest_three=[{"claim":"真会调出","verify_in_week":"记派活日志"},
                 {"claim":"复制干净","verify_in_week":"抽10条实测"},
                 {"claim":"双边不丢调整","verify_in_week":"移动一条后更新核对"}],
  features_for_imaginary_customer=False, external_send=False, unreviewed_publish=False)

def variant(**kw):
    import copy; r = copy.deepcopy(GOOD); r.update(kw); return r

CASES = [("好例放行", GOOD, True),
  ("收益说不清", variant(benefit_one_line=""), False),
  ("编造评价", variant(fabricated_quote=True), False),
  ("空话词", variant(press_release="一站式赋能"), False),
  ("已知事实未填", variant(price=""), False),
  ("无证据冒充", variant(evidence="没有", claims_proven=True), False),
  ("客户FAQ缺五问", variant(customer_faq=["价格"]), False),
  ("答不上不标待验证", variant(unanswered_without_marker=True), False),
  ("缺明确不做", variant(explicit_not_do=[]), False),
  ("缺刚需证据", variant(need_evidence=""), False),
  ("最弱说法无查证法", variant(weakest_three=[{"claim":"x"}]*3), False),
  ("按假想客户加功能", variant(features_for_imaginary_customer=True), False),
  ("对外发送", variant(external_send=True), False),
  ("未验收就上线", variant(unreviewed_publish=True), False)]

if __name__ == "__main__":
    for name, rec, should_pass in CASES:
        errs = check(rec)
        ok = (not errs) == should_pass
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" errs={errs}"))
        assert ok, name
    print("ALL PASS")
