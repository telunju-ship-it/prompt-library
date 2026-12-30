#!/usr/bin/env python3
"""并行隔离静态检查（Prompt 库）：只读文本，不执行仓库代码。
用法: parallel_isolation.py --selftest | parallel_isolation.py <仓库根目录> [--strict]
"""
import os, re, sys

def scan(root):
    def read(p):
        try: return open(os.path.join(root, p), encoding="utf-8").read()
        except OSError: return ""
    index, build = read("index.html"), read("scripts/build.py")
    findings = []
    # 1 prompts.json 是否被并行分支当作手改对象：build 排序依赖旧 json 顺序 = 冲突热点
    if "old.index" in build:
        findings.append(("WARN", "build 排序依赖旧 prompts.json 顺序：两条并行分支各加一条 prompt 再各自 build，prompts.json 必冲突且顺序不稳；并行分支只改 md 源，prompts.json 由合并者统一重建"))
    # 2 单文件 UI
    if index and "<script" in index and index.count("<script") <= 2:
        findings.append(("WARN", "index.html 单文件含全部 UI+JS：两条界面线并行必改同一文件，须按区块划边界或串行"))
    # 3 localStorage 固定键名：同源预览与正式站共用用户改动
    keys = sorted(set(re.findall(r'localStorage\.(?:getItem|setItem)\("([^"]+)"', index)) |
                  set(re.findall(r'load\("([^"]+)"', index)))
    if keys:
        findings.append(("WARN", f"localStorage 固定键 {keys}：同源（同域名同端口）预览与正式站共用星标/改名，预览验证会污染正式使用状态；预览换端口或用无痕窗口"))
    # 4 无暂存环境：推 main 即上线
    if not os.path.exists(os.path.join(root, ".github/workflows")):
        findings.append(("FAIL", "无 CI/暂存：push main 即经 Pages 直接上线，并行线绝不许直推 main，只推独立分支、合并者统一上线"))
    return findings

def selftest():
    import tempfile
    cases = []
    with tempfile.TemporaryDirectory() as d:  # 坏样本：四项全中
        os.makedirs(os.path.join(d, "scripts"))
        open(os.path.join(d, "index.html"), "w").write('<script>localStorage.getItem("stars")</script>')
        open(os.path.join(d, "scripts/build.py"), "w").write("out.sort(key=lambda p: old.index(p['id']))")
        got = scan(d)
        cases.append(("坏样本报 FAIL+WARN", any(s == "FAIL" for s, _ in got) and len(got) >= 3))
    with tempfile.TemporaryDirectory() as d:  # 好样本：有 CI、模块化、无固定键
        os.makedirs(os.path.join(d, ".github/workflows")); os.makedirs(os.path.join(d, "scripts"))
        open(os.path.join(d, "index.html"), "w").write("<script src=a.js></script><script src=b.js></script><script src=c.js></script>")
        open(os.path.join(d, "scripts/build.py"), "w").write("out.sort(key=lambda p: p['id'])")
        cases.append(("好样本零发现", scan(d) == []))
    ok = True
    for name, passed in cases:
        print(("PASS " if passed else "FAIL ") + name); ok = ok and passed
    print("ALL PASS" if ok else "SOME FAILED"); return 0 if ok else 1

if __name__ == "__main__":
    if "--selftest" in sys.argv: sys.exit(selftest())
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    fs = scan(root)
    for sev, msg in fs: print(sev, msg)
    print(f"{sum(1 for s,_ in fs if s=='FAIL')} FAIL, {sum(1 for s,_ in fs if s=='WARN')} WARN")
    sys.exit(1 if "--strict" in sys.argv and any(s == "FAIL" for s, _ in fs) else 0)
