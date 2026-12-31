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
chk("圆角字面量只留计算值3px（其余走令牌/0）", set(radii) == {"3"}, str(sorted(radii)))
chk("圆角令牌：基准8 / 嵌套4，无旧×0.6公式", "--r-base:8px" in css and "--r-nest:4px" in css and "--r-outer" not in css and "--r-inner" not in css and "*0.6" not in css)
def rule(sel):
    m = re.search(r"\n  " + re.escape(sel) + r"\{([^}]*)\}", css)
    return m.group(1) if m else ""
chk("圆角：画布级控件/浮层用基准8px", all("border-radius:var(--r-base)" in rule(s) for s in [".addbtn", ".cat", ".manage", ".cat-menu", ".item", "#catPanel", ".notetip", ".toast", "input[type=search]"]))
chk("圆角：嵌套控件用4px", all("border-radius:var(--r-nest)" in rule(s) for s in [".copy,.del", ".catrow", "#newCat", ".btn", ".panel textarea", ".cat-drop", ".board .n", ".panel input[type=text],.panel input[type=url]"]))
chk("圆角：菜单项=8−1−4=3、行内按钮=4−4=0", "border-radius:3px" in rule(".cat-menu button") and "border-radius:0" in rule(".catrow button"))
chk("分类栏左缘=内容左缘（无负外边距）", "margin:12px 0 8px" in rule(".cats") and "height:30px" in rule(".cat") and "padding:0 8px" in rule(".cat"))
chk("按钮输入框≥44px", "button{min-height:44px}" in css and css.count("height:44px") >= 8)
chk("按钮可见焦点环", ":focus-visible{outline:1px solid var(--blue)" in css)
chk("输入框聚焦不凸显（无outline/边框不变色）", "input:focus-visible,textarea:focus-visible,select:focus-visible{outline:none}" in css and "focus-visible{border-color" not in css.replace(" ", ""))
cats_rule = re.search(r"\n  \.cats\{([^}]*)\}", css)
chk("分类栏无整行背景与边框", bool(cats_rule) and "background:none" in cats_rule.group(1) and "border:0" in cats_rule.group(1))
catrow_rule = re.search(r"\.catrow\{([^}]*)\}", css)
chk("分类面板每行带背景框", bool(catrow_rule) and "background:var(--row-bg)" in catrow_rule.group(1))
chk("面板浮层投影与行 hover（Linear 深色层次）", "box-shadow:var(--panel-shadow)" in css and "--panel-shadow:0 2px 32px rgba(0,0,0,.25)" in css and "--row-hover:rgba(255,255,255,.09)" in css)
chk("入口文案为编辑分类", '<button class="manage" id="catToggle"><span class="ct">编辑分类</span></button>' in html)
chk("内容宽≤1200px", "max-width:1200px" in css)
chk("640以下单列", bool(re.search(r"@media\(max-width:640px\)\{#list\{grid-template-columns:minmax\(0,1fr\)", css)))
chk("动效：ease-out/ease-in-out 令牌 + 减弱动效全局瞬时", "--ease-out:cubic-bezier(.23,1,.32,1)" in css and "--ease-in-out:cubic-bezier(.77,0,.175,1)" in css and "prefers-reduced-motion:reduce" in css and "transition-duration:.01ms!important" in css)
chk("动效：可反复开关的浮层用 transition（无 slidein keyframes，无 transition:all）", "@keyframes slidein" not in css and ".sheetwrap.open" in css and "transition:all" not in css.replace(" ", ""))
chk("动效：预留滚动条槽防宽度跳", "scrollbar-gutter:stable" in css)
chk("新建行：同高32/按钮自适应宽+柔和底+500字重/输入框描边加强", "height:32px" in rule("#newCat") and "height:32px" in rule("#catPanel .btn") and "width:auto" in rule("#catPanel .btn") and "background:var(--soft)" in rule("#catPanel .btn") and "font-weight:500" in rule("#catPanel .btn") and "color-mix(in srgb,var(--muted) 55%,var(--edge))" in rule("#newCat") and "top:-7px;bottom:-7px" in rule("#catPanel .btn::after"))
chk("详情面板：悬浮保存栏不随滚动 + 底部留白64 + 按钮44", "position:absolute" in rule(".sheet-savebar") and "pointer-events:none" in rule(".sheet-savebar") and "padding:16px 16px 64px" in rule(".sheet-scroll") and "height:44px" in rule(".sheet-save") and "pointer-events:auto" in rule(".sheet-save"))
colors = sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}", css)))
print("颜色清单", " ".join(colors))
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
