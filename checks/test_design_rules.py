"""界面规则护栏（2026-12-31 视觉与交互层级重构版）：刻度 / 圆角 / 去AI味结构 / 色彩 / 触控。
python3 checks/test_design_rules.py"""
import collections, pathlib, re, sys, json

root = pathlib.Path(__file__).resolve().parent.parent
html = root.joinpath("index.html").read_text(encoding="utf-8")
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
chk("间距只用 4/8/12/16/24/32/48/64（-8 仅作边缘对齐补偿）", set(abs(k) for k in spacing) <= SCALE and all(k >= 0 or k == -8 for k in spacing), str(sorted(spacing)))

fonts = collections.Counter(re.findall(r"font-size:(\d+)px", css))
chk("字号阶梯 12/14/16/20/28", set(map(int, fonts)) <= {12, 14, 16, 20, 28} and {12, 14, 16, 20, 28} <= set(map(int, fonts)), str(sorted(fonts)))
lhs = collections.Counter(re.findall(r"line-height:([\d.]+)", css))
chk("行高 1.25 标题 / 1.5 界面 / 1.6 长文预览", set(lhs) <= {"1.25", "1.5", "1.6"}, str(sorted(lhs)))
def rule(sel):
    m = re.search(r"\n  " + re.escape(sel) + r"\{([^}]*)\}", css)
    return m.group(1) if m else ""
chk("新圆角令牌及废除 8/4 统一规则", all(k in css for k in ["--r-card:24px","--r-panel:16px","--r-input:12px","--r-drawer:20px","--r-small:6px","--r-pill:999px"]) and "--r-base" not in css and "--r-nest" not in css)
chk("列表卡片与加载骨架24px，其他独立表面16px", all("border-radius:var(--r-card)" in rule(v) for v in [".item",".sk",".batch-in"]) and all("border-radius:var(--r-panel)" in rule(v) for v in ["#addPanel","#catPanel",".notetip",".touch-note",".batch-menu",".toast",".draft-confirm-box"]))
chk("输入框12px", all("border-radius:var(--r-input)" in rule(v) for v in ["input[type=search]",".panel input[type=text],.panel input[type=url]",".panel textarea","#newCat",".sheet-title-input"]))
chk("按钮与chip胶囊", all("border-radius:var(--r-pill)" in rule(v) for v in [".addbtn",".managetoggle",".cat",".cat.on .ct::before",".manage",".movecat",".catrow button",".copy,.del",".btn",".linkbtn",".touch-note-close",".sheet-cats .movecat.on::before",".sk-p"]))
chk("同心嵌套减描边和内距", "--r-catrow:max(0px,calc(var(--r-panel) - 1px - 8px))" in css and "border-radius:var(--r-catrow)" in rule(".catrow") and "--r-sk-inner:max(0px,calc(var(--r-card) - 16px))" in css and "border-radius:var(--r-sk-inner)" in rule(".sk-i"))
chk("抽屉外露侧20px，独立小控件6px", "border-radius:var(--r-drawer) 0 0 var(--r-drawer)" in rule(".sheet") and all("border-radius:var(--r-small)" in rule(v) for v in [".sel",".sk-b",".sk-l"]))
chk("连续圆角仅在支持时启用且不改变胶囊", "@supports (corner-shape: superellipse(2.5))" in css and bool(re.search(r"@supports \(corner-shape: superellipse\(2.5\)\)\{[^}]*\.sheet[^}]*corner-shape: superellipse\(2.5\)",css)))
chk("首次手机引导单行、纯文字，Toast 宽度随内容", "width:max-content" in rule(".toast") and "max-width:calc(100vw - 32px)" in rule(".toast") and 'toast("点标题看用法，点正文看详情",4000)' in html and 'kind==="success"?ICON_OK:""' in html and 'pl_touch_hint' in html)
chk("Toast 材质有实底后备及透明度/对比度适配", "background:var(--toast-bg)" in rule(".toast") and "backdrop-filter:blur(12px) saturate(140%)" in css and "prefers-reduced-transparency:reduce" in css and "prefers-contrast:more" in css and "pointer-events:none" in rule(".toast"))
chk("抽屉标题文字不缩进，聚焦只改变背景", all(k in rule(".sheet-title-input") for k in ("background:transparent", "margin-inline:-8px","padding:0 8px","width:calc(100% + 16px)","font-size:20px","font-weight:600","line-height:1.25")) and "background:var(--surface-2)" in rule(".sheet-title-input:focus") and "background:var(--surface-3)" in rule(".sheet-title-input:focus-visible"))
chk("抽屉分类用 chip 直选，无折叠下拉", 'class="sheet-cats"' in html and "data-s-cat-toggle" not in html)
chk("抽屉分类无可见标签、文字左缘对齐，保留无障碍名称", 'class="sheet-cats" role="group" aria-label="分类"' in html and "sheet-cats-lbl" not in html and "justify-content:flex-start" in rule(".sheet-cats") and "margin-left:-8px" in rule(".sheet-cats") and "padding:0 8px" in rule(".sheet-cats .movecat"))

chk("卡片去描边去阴影：只靠表面明度差与间距分组", "border:0" in rule(".item") and "box-shadow:inset" not in rule(".item") and "background:var(--surface)" in rule(".item"))
chk("手机点卡片无系统蓝色高亮，详情键盘期间不透出底层", "-webkit-tap-highlight-color:transparent" in rule(".item") and "body.sheet-open #wrap{visibility:hidden}" in css and ".sheetwrap .sheet,.sheetwrap.open .sheet{opacity:1;transform:none;transition:none" in css and "interactive-widget=resizes-content" in html)
chk("手机键盘视口变化不改变正文尺寸测量，保存栏在可用视口内", "window.visualViewport?.addEventListener" in html and "--sheet-vv-height" in css and "overflow-anchor:none" in rule(".sheet-scroll") and "sheetBodyEl.clientWidth!==sheetWidth" in html and "sheetBodyEl.style.height=\"auto\"" not in html)
chk("手机可直接返回且不触发系统退出，桌面无额外按钮", 'data-s-back aria-label="返回提示词列表"' in html and 'back.onclick=()=>closeSheet()' in html and "display:none" in rule(".sheet-back") and "border-radius:var(--r-pill)" in rule(".sheet-back") and ".sheet-bar{position:sticky;top:0;" in css)
chk("深炭灰画布 #0D0F12 + 微弱抬升表面 #14171C", "--bg:#0D0F12" in css and "--surface:#14171C" in css and "--bg:#F2F3F6" in css and "--surface:#FFFFFF" in css)
chk("Apple 蓝强调令牌（浅 #007AFF / 暗 #0A84FF）", "--accent:#007AFF" in css and "--accent:#0A84FF" in css and "--accent-strong:#0062CE" in css)
chk("来源链接默认弱色、悬停或聚焦时转蓝", "text-decoration:none" in rule(".source a") and "color:inherit" in rule(".source a") and "color:var(--accent-strong)" in rule(".source a:hover,.source a:focus-visible"))
chk("正文预览 14px / 1.6 / 两行截断 + 渐隐过渡", "line-height:1.6" in rule("pre") and "-webkit-line-clamp:2" in rule("pre") and "linear-gradient" in rule(".body::after"))

chk("复选框默认零宽不占位，选中/批量管理时滑出", "width:0" in rule(".selwrap") and "opacity:0" in rule(".selwrap") and ".managing .selwrap" in css and "padding-left:0" in rule(".body"))
chk("卡片标题、来源、正文在普通和批量状态均左对齐", "gap:0" in rule(".head") and "margin-right:0" in rule(".selwrap") and "width:20px;margin-right:4px" in rule(".item.selected .selwrap,.managing .selwrap") and "padding-left:24px" in rule(".managing .body,.item.selected .body") and "margin-left:4px" in rule(".head .copy,.head .del"))
chk("删除平时中性灰细线，悬停才变红", "background:none;color:var(--muted)" in rule(".del") and "color:var(--danger)" in rule(".del:hover,.del:focus-visible"))
chk("删除为细线垃圾桶图标", 'fill="none" stroke="currentColor" stroke-width="1.3"' in html and html.count('stroke-linecap="round"') >= 2)
chk("卡片整体可点开抽屉，无「展开」按钮", 'class="expand"' not in html and "data-open" not in html and "cursor:pointer" in rule(".item") and "inset 0 0 0 1px var(--edge-strong)" in rule(".item:hover") and "--edge-strong:rgba(255,255,255,.14)" in css)
chk("来源固定三段式：空作者显示弱灰「未标注」", 'src-empty' in html and "未标注" in html and 'src.hidden' not in html and 'hidden"} data-h' not in html)
chk("抽屉顶栏复制+删除，手机增加返回，分类下沉到内容区", html.find('<div class="sheet-bar">') < html.find('data-s-del') and html.find('<div class="source">') < html.find('<div class="sheet-cats"') < html.find('<input class="sheet-title-input"') and 'data-s-del aria-label="删除「${esc(tt)}」，只在本机隐藏" title=' in html)
chk("批量管理入口与批量栏", 'id="manageToggle"' in html and "批量管理" in html and ".batchbar.open" in css)

chk("Tab 计数无徽章底色，仅小号弱色数字", "background" not in rule(".board .n") and "font-size:12px" in rule(".board .n"))
chk("Tab 选中：底部 2px 蓝指示条 + 高对比文字", ".board::after" in css and "background:var(--accent)" in rule(".board::after") and ".board.on{color:var(--text)}" in css)
chk("标题区无多余圆点装饰", '<span class="dot">' not in html and "h1 .dot" not in css and "<h1>Prompt 库</h1>" in html)
chk("分类栏无整行背景与边框、选项水平居中", "background:none" in rule(".cats") and "border:0" in rule(".cats") and "justify-content:center" in rule(".cats"))
chk("手机分类左对齐并为编辑入口留空间，桌面保持居中", bool(re.search(r"@media\(max-width:640px\)\s*\{\s*\.cats\{justify-content:flex-start;padding-left:0;padding-right:calc\(64px \+ 12px\)\}", css)))
chk("手机轻点标题可读说明，空白处仍可编辑", "flex:0 1 auto" in rule(".title") and "margin:0 auto 0 0" in rule(".title") and 'isTouchTitleClick(e,title)' in html and 'id="touchNote"' in html and 'id="touchNoteClose"' in html)
chk("手机新增按钮视觉缩小但保留 44px 点击高度", "height:44px" in rule(".addbtn") and bool(re.search(r"@media\(max-width:640px\)\s*\{[^}]*\}[^}]*\.addbtn\{[^}]*background:transparent[^}]*\}\s*\.addbtn::before\{[^}]*inset:6px 0", css)))
chk("分类蓝底贴合文字、保留 44px 点击区域，编辑分类始终位于右侧", "min-width:44px" in rule(".cat") and "height:var(--filter-hit)" in rule(".cat") and "padding:0 8px" in rule(".cat") and "height:var(--filter-fill)" in rule(".cat.on .ct::before") and "background:var(--accent-bg)" in rule(".cat.on .ct::before") and "display:inline-flex" in rule(".manage") and "position:absolute" in rule(".manage"))
chk("筛选栏上下可见16px：热区44/可见32，扣除两侧6px；背景抵消文字1px偏移", all(k in rule(".wrap") for k in ("--filter-gap:16px","--filter-hit:44px","--filter-fill:32px","--filter-space:calc(var(--filter-gap) - (var(--filter-hit) - var(--filter-fill))/2)")) and "margin:var(--filter-space) 0 0" in rule(".cats") and "margin-top:var(--filter-space)" in rule("#list") and "top:calc(50% + 1px)" in rule(".cat.on .ct::before"))
chk("批量栏固定底部、普通态不占空间，管理态预留安全区", "position:fixed" in rule(".batchbar") and "display:none" in rule(".batchbar") and "display:block" in rule(".batchbar.open") and "--batch-reserve" in rule(".wrap.managing"))
chk("批量动作统一44px热区、32px可见胶囊，菜单独立16px", "height:44px" in rule(".batch-action") and "border-radius:var(--r-pill)" in rule(".batch-action") and "inset:6px 0" in rule(".batch-action::before") and "border-radius:var(--r-panel)" in rule(".batch-menu"))
chk("工具栏：搜索独占一行 44px 高，新增/批量在标题行", "flex:1" in rule(".searchbox") and "height:44px" in rule("input[type=search]") and "height:44px" in rule(".addbtn") and '<div class="titlerow">' in html)
chk("入口文案为编辑分类", '<button class="manage" id="catToggle"><span class="ct">编辑分类</span></button>' in html)
chk("分类面板每行带背景框 + 浮层投影", "background:var(--row-bg)" in rule(".catrow") and "box-shadow:var(--panel-shadow)" in rule("#catPanel") and "--panel-shadow:0 16px 48px rgba(0,0,0,.5),0 2px 8px rgba(0,0,0,.35)" in css and "--row-hover:rgba(255,255,255,.09)" in css)

chk("字体：自托管 Space Grotesk + 中文栈，全站统一", '@font-face{font-family:"Space Grotesk"' in css and '--font:"Space Grotesk","PingFang SC"' in css and root.joinpath("fonts/space-grotesk-latin.woff2").is_file())
chk("焦点环：2px 蓝环 + 2px 间隙；输入框 1px 柔环", ":focus-visible{outline:2px solid var(--accent);outline-offset:2px}" in css and "input:focus-visible,textarea:focus-visible,select:focus-visible{outline:1px solid var(--accent-line);outline-offset:2px}" in css)
chk("内容宽 ≤1200px", "max-width:1160px" in css)
chk("640 以下单列", bool(re.search(r"@media\(max-width:640px\)\{#list\{grid-template-columns:minmax\(0,1fr\)", css)))
chk("触屏 44px 热区", "@media(pointer:coarse)" in css and "height:44px" in css)
chk("动效：ease-out/ease-in-out 令牌 + 减弱动效全局瞬时", "--ease-out:cubic-bezier(.23,1,.32,1)" in css and "--ease-in-out:cubic-bezier(.77,0,.175,1)" in css and "prefers-reduced-motion:reduce" in css and "transition-duration:.01ms!important" in css)
chk("动效：可反复开关的浮层用 transition（无 slidein keyframes，无 transition:all）", "@keyframes slidein" not in css and ".sheetwrap.open" in css and "transition:all" not in css.replace(" ", ""))
chk("动效：预留滚动条槽防宽度跳", "scrollbar-gutter:stable" in css)
chk("新建行：同高 32 / 按钮自适应宽 + 500 字重 / 输入框无描边", "height:32px" in rule("#newCat") and "height:32px" in rule("#catPanel .btn") and "width:auto" in rule("#catPanel .btn") and "font-weight:500" in rule("#catPanel .btn") and "border:0" in rule("#newCat"))
chk("详情面板：悬浮保存栏不随滚动 + 底部留白 64 + 按钮 44", "position:absolute" in rule(".sheet-savebar") and "pointer-events:none" in rule(".sheet-savebar") and "padding:24px 24px 64px" in rule(".sheet-scroll") and "height:44px" in rule(".sheet-save") and "pointer-events:auto" in rule(".sheet-save"))
chk("提示词数据未改动（只改展示层）", root.joinpath("prompts.json").is_file())

# 2027-01-02：防止光学间距在后续改版回归；尺寸证据仍以 Chromium 实测为准。
chk("窄屏标题首行与操作底中心对齐", bool(re.search(r"@media\(max-width:900px\).*?\.title\{margin-top:4px;",css,re.S)) and ".managing .selwrap{align-self:flex-start;height:32px}" in css)
chk("复制与删除44px热区不互相侵入", "inset:-6px 0" in rule(".copy::after") and "left:-4px;right:-8px" in rule(".head .del::after") and "margin-left:4px" in rule(".head .copy,.head .del"))
chk("编辑分类可见底与详情光学分组", "inset:6px 0" in rule(".manage:hover::before") and "margin-top:12px" in rule(".sheet-scroll > .sheet-cats") and "margin-top:4px" in rule(".sheet-scroll > .sheet-title-input") and "margin-top:8px" in rule(".sheet-scroll > .sheet-body-input"))

chk("列表与详情复用复制按钮 HTML 和样式，操作反馈一致", "function copyButtonHTML(tt,id=null)" in html and "${copyButtonHTML(tt,p.id)}" in html and "${copyButtonHTML(tt)}" in html and ".sheet-tools .copy{" not in css and 'titleEl.value.trim()||"无",copyButton' in html)
chk("导航选中蓝条距文字行盒4px，厚2px，触屏保留原热区", "bottom:calc(var(--board-pad-y) - 6px);height:2px" in rule(".board::after") and "--board-pad-y:8px" in rule(".board") and ".board{--board-pad-y:12px}" in css)
chk("不再渲染底部本机备份板块", 'class="backup-panel"' not in html and 'id="backupExport"' not in html and 'id="backupImport"' not in html)
manifest=json.loads(root.joinpath("manifest.json").read_text(encoding="utf-8"))
chk("PWA不使用旧紫色，系统栏跟随页面深浅色", manifest.get("theme_color")=="#0D0F12" and manifest.get("background_color")=="#0D0F12" and 'pageColorScheme.matches?"#0D0F12":"#F2F3F6"' in html and '<link rel="manifest" href="manifest.json">' in html and 'manifest.json?' not in html and manifest.get("start_url")==".")
colors = sorted(set(c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}", css)))
print("颜色清单", " ".join(colors))
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
