"""界面七条护栏：间距/字号/行高/圆角/触控/断点/颜色清单。python3 checks/test_design_rules.py"""
import collections, pathlib, re, sys

html = pathlib.Path(__file__).resolve().parent.parent.joinpath("index.html").read_text(encoding="utf-8")
css = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
fails = []
def chk(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
    if not cond: fails.append(name)

SCALE = {0, 4, 8, 12, 16, 24, 32, 48, 64}
spacing = collections.Counter()
for prop, val in re.findall(r"(margin|padding|gap|row-gap|column-gap)(?:-[a-z]+)?:([^;}]+)", css):
    for n in re.findall(r"(-?\d+)px", val):
        spacing[int(n)] += 1
chk("间距只用4/8/12/16/24/32/48/64", set(abs(k) for k in spacing) <= SCALE, str(sorted(spacing)))

fonts = collections.Counter(re.findall(r"font-size:(\d+)px", css))
chk("字号只用14/16/20/28", set(map(int, fonts)) <= {14, 16, 20, 28}, str(sorted(fonts)))
lhs = collections.Counter(re.findall(r"line-height:([\d.]+)", css))
chk("行高只用1.5正文/1.25标题", set(lhs) <= {"1.5", "1.25"}, str(sorted(lhs)))
radii = collections.Counter(re.findall(r"border-radius:(\d+)px", css))
chk("圆角只用8px", set(radii) == {"8"}, str(sorted(radii)))
chk("按钮输入框≥44px", "button{min-height:44px}" in css and css.count("height:44px") >= 8)
chk("可见焦点环", ":focus-visible{outline:3px solid var(--accent)" in css)
chk("内容宽≤1200px", "max-width:1200px" in css)
chk("640以下单列", bool(re.search(r"@media\(max-width:640px\)\{#list\{grid-template-columns:minmax\(0,1fr\)", css)))
colors = sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}", css)))
print("颜色清单", " ".join(colors))
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
