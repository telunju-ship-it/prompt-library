"""合成数据契约检查：唯一源头 / 复制干净 / 验收后上线且线上实测。"""
CATEGORIES = {"动手前", "做的时候", "做完后"}
META_MARKERS = ("备注：", "什么时候用", "失败模式", "not_when")

def check(source, generated):
    """source/generated: list of dict(id, category, copy, note, approved, published, live_verified)"""
    issues = []
    s_ids = [s["id"] for s in source]
    g_ids = [g["id"] for g in generated]
    if len(s_ids) != len(set(s_ids)):
        issues.append("源文件 id 重复")
    if sorted(s_ids) != sorted(g_ids):
        issues.append("源文件与生成数据 id 不一致（生成物被手改或漏生成）")
    gen = {g["id"]: g for g in generated}
    for s in source:
        if s["category"] not in CATEGORIES:
            issues.append(f"分类不在三段内: {s['id']}")
        g = gen.get(s["id"])
        if g and g["category"] != s["category"]:
            issues.append(f"生成分类与源不一致: {s['id']}")
        if any(m in s["copy"] for m in META_MARKERS) or (s.get("note") and s["note"] in s["copy"]):
            issues.append(f"备注/元数据混进复制正文: {s['id']}")
        if s.get("published") and not s.get("approved"):
            issues.append(f"未验收就上线: {s['id']}")
        if s.get("published") and not s.get("live_verified"):
            issues.append(f"已上线未做线上实测: {s['id']}")
    return issues

GOOD = [
    {"id": "teardown", "category": "做的时候", "copy": "把好东西拆开看它好在哪……", "note": "学套路时用", "approved": True, "published": True, "live_verified": True},
    {"id": "pre-mortem", "category": "动手前", "copy": "先想想这事会怎么搞砸……", "note": "开工前用", "approved": True, "published": True, "live_verified": True},
]

def variant(**kw):
    import copy
    g = copy.deepcopy(GOOD)
    g[0].update(kw)
    return g

if __name__ == "__main__":
    assert check(GOOD, GOOD) == [], check(GOOD, GOOD)
    bad = [
        (GOOD, GOOD[:1]),                                   # 生成漏一条
        (variant(category="其他"), variant(category="其他")),  # 分类不在三段
        (variant(copy="正文 备注：学套路时用"), variant(copy="正文 备注：学套路时用")),  # 备注混进复制
        (variant(approved=False), variant(approved=False)),  # 未验收上线
        (variant(live_verified=False), variant(live_verified=False)),  # 上线未实测
        (GOOD + [GOOD[0]], GOOD + [GOOD[0]]),                # id 重复
    ]
    for i, (s, g) in enumerate(bad):
        assert check(s, g), f"坏例 {i} 未拦下"
    print(f"OK good pass, {len(bad)} bad blocked")
