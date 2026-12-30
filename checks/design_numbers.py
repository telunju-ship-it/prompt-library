"""界面数字扫描：列全部间距/字号/行高/圆角/颜色并按界面七条判越界。

用法:
  python3 checks/design_numbers.py [index.html]   # 报告模式，退出码 0
  python3 checks/design_numbers.py --strict        # 有越界退出码 1
  python3 checks/design_numbers.py --selftest      # 合成好/坏样本自检
纯标准库，只读文本，不执行页面代码。
"""
import collections
import pathlib
import re
import sys

SCALE = {0, 4, 8, 12, 16, 24, 32, 48, 64}
FONTS = {14, 16, 20, 28}
LHS = {"1.5", "1.25"}


def scan(html):
    m = re.search(r"<style>(.*?)</style>", html, re.S)
    css = re.sub(r"/\*.*?\*/", "", m.group(1) if m else "", flags=re.S)
    inline = " ".join(re.findall(r'style="([^"]*)"', html))
    both = css + " " + inline
    spacing = collections.Counter()
    for val in re.findall(r"(?:margin|padding|gap)(?:-[a-z]+)?:([^;}]+)", both):
        for n in re.findall(r"(-?\d+)px", val):
            spacing[int(n)] += 1
    fonts = collections.Counter(int(n) for n in re.findall(r"font-size:(\d+)px", both))
    lhs = collections.Counter(re.findall(r"line-height:([\d.]+)", both))
    radii = collections.Counter(re.findall(r"border-radius:([^;}]+)", both))
    colors = sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}", both)))
    rgba = sorted(set(re.findall(r"rgba\([^)]+\)", both)))
    issues = []
    for v in sorted(spacing):
        if abs(v) not in SCALE:
            issues.append(f"间距 {v}px 不在刻度内 x{spacing[v]}")
    for v in sorted(fonts):
        if v not in FONTS:
            issues.append(f"字号 {v}px 不在 14/16/20/28 内 x{fonts[v]}")
    for v in sorted(lhs):
        if v not in LHS:
            issues.append(f"行高 {v} 不是 1.5/1.25 x{lhs[v]}")
    for v in sorted(radii):
        if v.strip() not in ("8px",):
            issues.append(f"圆角 {v.strip()} 不是 8px x{radii[v]}")
    if "max-width:1200px" not in both:
        issues.append("缺内容宽上限 1200px")
    if not re.search(r"@media\(max-width:640px\)", css):
        issues.append("缺 640px 以下单列断点")
    if ":focus-visible" not in css:
        issues.append("缺可见焦点环 :focus-visible")
    return {
        "spacing": dict(sorted(spacing.items())),
        "fonts": dict(sorted(fonts.items())),
        "line_heights": dict(sorted(lhs.items())),
        "radii": dict(sorted(radii.items())),
        "colors": colors,
        "rgba": rgba,
        "issues": issues,
    }


def report(r):
    print("间距", r["spacing"])
    print("字号", r["fonts"])
    print("行高", r["line_heights"])
    print("圆角", r["radii"])
    print("颜色", " ".join(r["colors"]), " ".join(r["rgba"]))
    for i in r["issues"]:
        print("越界:", i)
    print(f"{len(r['issues'])} 项越界" if r["issues"] else "ALL PASS")


def selftest():
    good = ("<style>body{font-size:16px;line-height:1.5;margin:0}"
            ".wrap{max-width:1200px;padding:16px 12px}"
            "button{min-height:44px;border-radius:8px}"
            ":focus-visible{outline:3px solid #000}"
            "@media(max-width:640px){.wrap{padding:8px}}</style>")
    bad = ("<style>body{font-size:13px;line-height:1.4}"
           ".x{margin:10px;border-radius:0}</style>"
           '<div style="padding:6px;font-size:12px"></div>')
    g, b = scan(good), scan(bad)
    assert not g["issues"], g["issues"]
    # 坏样本须抓到: 间距10/内联6、字号13/内联12、行高1.4、圆角0、缺1200/640/焦点环
    assert len(b["issues"]) >= 9, b["issues"]
    print("selftest ALL PASS (good 0 越界, bad", len(b["issues"]), "项越界)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    path = pathlib.Path(args[0]) if args else (
        pathlib.Path(__file__).resolve().parent.parent / "index.html")
    r = scan(path.read_text(encoding="utf-8"))
    report(r)
    sys.exit(1 if "--strict" in sys.argv and r["issues"] else 0)
