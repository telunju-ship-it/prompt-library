#!/usr/bin/env python3
"""RUNBOOK 契约：手册必须能让毫无上下文的新会话启动并验证 Prompt 库。

检查对象：仓库根目录 RUNBOOK.md（存在时）+ 合成坏例（逐项删改好手册必须变红）。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    ("本地启动命令", "python3 -m http.server"),
    ("端口", "18765"),
    ("file 协议警告", "file://"),
    ("build 漂移检查", "scripts/build.py --check"),
    ("no drift 成功标志", "no drift"),
    ("守卫检查", "checks/test_index_guards.py"),
    ("设计检查", "checks/test_design_rules.py"),
    ("ALL PASS 成功标志", "ALL PASS"),
    ("HTTP 200 验证", "200"),
    ("md 源头", "prompts/<分类>/<id>.md"),
    ("prompts.json 不要手改", "不要手改"),
    ("特先生验收门", "先经特先生验收"),
    ("Pages 状态检查", "pages"),
    ("built 成功标志", "built"),
    ("localStorage 说明", "localStorage"),
    ("Space 双边同步", "prompt-wang-ye"),
    ("失败排查表", "常见失败"),
    ("停止方法", "Ctrl+C"),
    ("环境变量无", "环境变量：无"),
    ("草案状态", "待特先生过目"),
    ("干净会话复验", "干净会话"),
]

FORBIDDEN = [
    ("密钥值样式", re.compile(r"(ghp_|github_pat_|sk-)[A-Za-z0-9]{10,}")),
]


def check(text):
    """返回问题列表；空列表 = 通过。引用 prompt 原文的 > 行豁免同上/照常检查。"""
    problems = []
    for label, needle in REQUIRED:
        if needle not in text:
            problems.append(f"缺{label}: {needle}")
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(">"))
    for word in ("同上", "照常"):
        if word in body:
            problems.append(f"正文含禁用词: {word}")
    for label, pat in FORBIDDEN:
        if pat.search(text):
            problems.append(f"含{label}")
    return problems


def main():
    path = os.path.join(ROOT, "RUNBOOK.md")
    cases = []
    if os.path.exists(path):
        good = open(path, encoding="utf-8").read()
        cases.append(("RUNBOOK.md 本身", good, True))
    else:
        # 合成好例：把所有必需片段拼起来，保证坏例变异有基线
        good = "\n".join(n for _, n in REQUIRED)
        cases.append(("合成好例", good, True))

    # 坏例：逐项删掉每个必需片段，必须变红
    for label, needle in REQUIRED:
        cases.append((f"删{label}", good.replace(needle, "已删除"), False))
    cases.append(("正文写同上", good + "\n其余同上。", False))
    cases.append(("正文写照常", good + "\n启动照常。", False))
    cases.append(("写真实密钥样式", good + "\nghp_0123456789abcdef", False))

    failed = 0
    for name, text, should_pass in cases:
        problems = check(text)
        ok = (not problems) == should_pass
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f" problems={problems}"))
        if not ok:
            failed += 1
    print(f"\n{len(cases)} 例，{'ALL PASS' if failed == 0 else str(failed) + ' FAIL'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
