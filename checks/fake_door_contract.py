"""Fake-door contract check (synthetic records only)."""
def judge(a_clicks, a_days, b_clicks, b_days, min_days=7, min_uses=3):
    # clicks are deduplicated per day already; rates = click-days / use-days
    if a_days < min_days or b_days < min_days or (a_days + b_days) < min_uses:
        return "insufficient"
    ra, rb = a_clicks / a_days, b_clicks / b_days
    if ra < 0.20 and rb < 0.20:
        return "abandon_both"
    if ra >= 0.50 and rb < 0.20:
        return "build_a"
    if rb >= 0.50 and ra < 0.20:
        return "build_b"
    if ra >= 0.50 and rb >= 0.50:
        return "build_higher_first"
    return "retest_wording_once"

def validate_plan(p):
    bad = []
    if p.get("collects_money"): bad.append("collects_money")
    if p.get("collects_email"): bad.append("collects_email")
    if p.get("fake_testimonials"): bad.append("fake_testimonials")
    if p.get("threshold_changed_after_data"): bad.append("threshold_changed_after_data")
    if p.get("sends_externally"): bad.append("sends_externally")
    if not p.get("honest_on_click"): bad.append("not_honest")
    if not p.get("dedup_same_day"): bad.append("no_dedup")
    return bad

if __name__ == "__main__":
    cases = [
        ((0,7,1,7), "abandon_both"),
        ((5,7,0,7), "build_a"),
        ((0,7,6,7), "build_b"),
        ((5,7,4,7), "build_higher_first"),
        ((2,7,2,7), "retest_wording_once"),
        ((3,3,3,3), "insufficient"),
    ]
    for args, want in cases:
        got = judge(*args)
        assert got == want, (args, got, want)
    good = {"honest_on_click": True, "dedup_same_day": True}
    assert validate_plan(good) == []
    for key in ["collects_money","collects_email","fake_testimonials",
                "threshold_changed_after_data","sends_externally"]:
        p = dict(good); p[key] = True
        assert validate_plan(p), key
    assert validate_plan({"honest_on_click": False, "dedup_same_day": True})
    assert validate_plan({"honest_on_click": True, "dedup_same_day": False})
    print("ALL PASS")
