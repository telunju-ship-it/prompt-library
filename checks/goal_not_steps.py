#!/usr/bin/env python3
"""交办记录契约检查：四栏齐全、目标不是步骤、数据源带证据、标准量化、带停问清单。
用法: python3 goal_not_steps.py --selftest | 记录.md
记录格式: 含「目标：」「数据源：」「标准：」「频率/范围：」「停问」五处标记的文本。"""
import re, sys
STEP_WORDS = ("先跑", "然后", "第一步", "执行命令", "打开文件改")
def check(text):
    errs = []
    for k in ("目标：", "数据源：", "标准：", "频率/范围："):
        if k not in text: errs.append(f"缺{k}")
    if "停问" not in text: errs.append("缺停问清单")
    m = re.search(r"目标：(.+)", text)
    if m and any(w in m.group(1) for w in STEP_WORDS): errs.append("目标写成步骤")
    m = re.search(r"数据源：(.+)", text)
    if m and not re.search(r"HEAD|直查|条数|日志|记录|实测|核查", m.group(1)): errs.append("数据源无证据来源")
    m = re.search(r"标准：(.+)", text)
    if m and not re.search(r"\d|退出码|逐字|相等|无漂移|可见", m.group(1)): errs.append("标准无量化判定")
    if re.search(r"(已完成|已上线|已同步)", text) and not re.search(r"退出码|直查|截图|证据", text):
        errs.append("有结论无证据")
    return errs
GOOD = "目标：新收集条目两边可见可复制\n数据源：GitHub main HEAD 与线上页直查、两边条数核查\n标准：build --check 退出码 0，复制与原文逐字相等\n频率/范围：每日一次，只动 prompts/ 源头\n停问：未验收不入库"
BAD = {
 "缺栏": "目标：改好\n数据源：直查记录\n标准：退出码 0\n停问：x",
 "目标写成步骤": GOOD.replace("新收集条目两边可见可复制", "先跑 build 然后推上去"),
 "数据源无证据": GOOD.replace("GitHub main HEAD 与线上页直查、两边条数核查", "凭印象"),
 "标准无量化": GOOD.replace("build --check 退出码 0，复制与原文逐字相等", "差不多就行"),
 "缺停问": GOOD.replace("停问：未验收不入库", "备注：无"),
 "有结论无证据": "目标：上线\n数据源：条数记录\n标准：两边条数相等\n频率/范围：一次\n停问：x\n已上线",
}
if __name__ == "__main__":
    if "--selftest" in sys.argv:
        assert check(GOOD) == [], check(GOOD)
        for name, bad in BAD.items():
            assert check(bad), f"坏例未拦: {name}"
        print(f"ALL PASS (好例放行, {len(BAD)} 类坏例全拦)"); sys.exit(0)
    text = open(sys.argv[1], encoding="utf-8").read()
    errs = check(text)
    print("\n".join(errs) if errs else "OK")
    sys.exit(1 if errs else 0)
