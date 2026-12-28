"""派活记录契约检查：阶段分诊 + 检查单 + id 索书号。合成数据自检，不读真实库。"""
PHASES = {"动手前", "做的时候", "做完后"}

def check(record, library):
    """library: {prompt_id: {"category": str, "variables": [str]}}; 返回问题列表，空=放行。"""
    problems = []
    phase = record.get("phase")
    if phase not in PHASES:
        problems.append(f"阶段不对: {phase!r}")
    pid = record.get("prompt_id")
    entry = library.get(pid)
    if entry is None:
        problems.append(f"prompt id 不在库里: {pid!r}")
    elif phase in PHASES and entry["category"] != phase:
        problems.append(f"阶段错位: {pid} 属 {entry['category']}，记录写 {phase}")
    if not record.get("原文已附"):
        problems.append("没附 prompt 原文")
    if entry is not None:
        filled = set(record.get("变量已填") or [])
        missing = [v for v in entry["variables"] if v not in filled]
        if missing:
            problems.append(f"变量没填: {missing}")
    if not record.get("执行AI"):
        problems.append("没记执行 AI")
    return problems

if __name__ == "__main__":
    lib = {"cross-industry": {"category": "动手前", "variables": ["我的问题"]},
           "root-cause": {"category": "做的时候", "variables": []}}
    good = {"phase": "动手前", "prompt_id": "cross-industry", "原文已附": True,
            "变量已填": ["我的问题"], "执行AI": "Mu先生本地"}
    assert check(good, lib) == [], check(good, lib)
    bads = [
        {**good, "prompt_id": "nope"},
        {**good, "phase": "做完后"},
        {**good, "原文已附": False},
        {**good, "变量已填": []},
        {**good, "执行AI": ""},
    ]
    for b in bads:
        assert check(b, lib), b
    print("ALL PASS: 好例放行，5 类坏例全拦")
