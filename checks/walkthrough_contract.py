#!/usr/bin/env python3
"""契约检查：WALKTHROUGH.md 必须顺一次完整使用走、每站四件事齐、
有文字流程图、[存疑] 清单、下一步改动影响。只读文本，不执行仓库代码。
用法：python3 checks/walkthrough_contract.py [WALKTHROUGH.md 路径]
无参数时查仓库根 WALKTHROUGH.md，并跑合成好/坏例自测。
"""
import re
import sys
from pathlib import Path

LABELS = ["负责什么", "数据进出", "决定与副作用", "最可能出错"]


def check(text):
    errs = []
    if "daily-linear-walkthrough" not in text:
        errs.append("缺 prompt 原文出处 daily-linear-walkthrough")
    stations = re.split(r"^## 第 \d+ 站 ", text, flags=re.M)[1:]
    if len(stations) < 5:
        errs.append(f"站数不足：{len(stations)} < 5")
    for i, st in enumerate(stations, 1):
        body = st.split("\n## ")[0]
        for lab in LABELS:
            if lab not in body:
                errs.append(f"第 {i} 站缺「{lab}」")
    if "## 文字流程图" not in text:
        errs.append("缺文字流程图")
    m = re.search(r"## \[存疑\] 清单(.*?)(?=\n## |\Z)", text, re.S)
    if not m:
        errs.append("缺 [存疑] 清单")
    elif len(re.findall(r"^\d+\. ", m.group(1), re.M)) < 5:
        errs.append("[存疑] 少于 5 条")
    if "如果要改" not in text:
        errs.append("缺下一步改动影响")
    if "未执行仓库生产代码" not in text:
        errs.append("缺只读声明")
    return errs


def station(n):
    return f"## 第 {n} 站 x\n" + "\n".join(f"- {l}：y" for l in LABELS) + "\n"


GOOD = ("daily-linear-walkthrough 未执行仓库生产代码\n"
        + "".join(station(i) for i in range(1, 7))
        + "## 文字流程图\nA-->B\n## [存疑] 清单\n"
        + "".join(f"{i}. q\n" for i in range(1, 7))
        + "## 如果要改下一步\n动 index.html\n")

BAD = {
    "缺 prompt 出处": GOOD.replace("daily-linear-walkthrough", "x"),
    "站数不足": GOOD.replace(station(6), "").replace(station(5), ""),
    "站缺四件事": GOOD.replace("- 数据进出：y\n", "", 1),
    "缺流程图": GOOD.replace("## 文字流程图", "## 图"),
    "存疑太少": GOOD.replace("3. q\n4. q\n5. q\n6. q\n", ""),
    "缺存疑清单": GOOD.replace("## [存疑] 清单", "## 疑问"),
    "缺下一步影响": GOOD.replace("如果要改", "以后再说"),
    "缺只读声明": GOOD.replace("未执行仓库生产代码", "跑过"),
}


def main():
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        text = (Path(__file__).resolve().parent.parent
                / "WALKTHROUGH.md").read_text(encoding="utf-8")
    errs = check(text)
    for e in errs:
        print("FAIL", e)
    if not errs:
        print("WALKTHROUGH.md OK")
    if check(GOOD):
        print("FAIL 合成好例被拦", check(GOOD)); errs.append("good")
    for name, bad in BAD.items():
        if not check(bad):
            print("FAIL 坏例未拦：", name); errs.append(name)
    print("ALL PASS" if not errs else f"{len(errs)} FAIL")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
