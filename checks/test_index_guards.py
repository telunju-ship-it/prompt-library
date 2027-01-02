"""历史故障护栏（第10轮连锁审查实测风险）：整页空白三件套 + 复制假成功。
静态断言 index.html，纯标准库：python3 checks/test_index_guards.py"""
import pathlib, sys
html = pathlib.Path(__file__).resolve().parent.parent.joinpath("index.html").read_text(encoding="utf-8")
fails = []
def chk(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

# 1 esc 必须转义引号，且标题/分类/id/标签不得未转义直拼 innerHTML
chk("esc 转义双引号", '&quot;' in html)
for raw in ["${p.title}", "${p.category}", 'data-id="${p.id}"', 'data-c="${c}"', 'data-tg="${t}"', 'data-tg2="${t}"']:
    chk(f"无未转义直拼 {raw}", raw not in html)
# 2 星标 localStorage 损坏不得崩整页
chk("stars 解析有 try 兜底", "try{stars=newSet" in html.replace(" ", ""))
# 3 fetch 失败不得无声空白
chk("fetch 有 catch 报错", ".catch(" in html and "加载失败" in html)
chk("fetch 查 r.ok", "r.ok" in html)
# 4 复制兜底失败不得报已复制
chk("execCommand 返回值被检查", "document.execCommand(\"copy\")" in html and "ok=" in html.replace(" ", ""))
chk("复制失败有明示", "复制失败" in html)
# 5 详情面板：草稿保存、悬浮保存按钮、失败不误报、点遮罩才关闭
chk("详情面板：标题正文和分类进入草稿，不逐字落盘", "sheetDraft={title:tt,content:raw,category:p.category}" in html and "titleEl.oninput" in html and "sheetDraft.title=titleEl.value" in html and "sheetDraft.category=b.dataset.cat" in html)
chk("详情面板：正文原样写入文本域（不经 formatPrompt）", "bodyEl.value=raw" in html and 'raw=p.content||"无"' in html)
chk("详情面板：悬浮按钮统一提交标题、正文和分类", 'data-s-save>保存</button>' in html and "function saveSheet" in html and "{title,content,category:sheetDraft.category}" in html and 'toast("保存成功",2200,"success")' in html)
chk("详情面板：保存失败有提示且回读校验", "保存失败" in html and "function commitOverride" in html and "localStorage.getItem(key)" in html)
chk("详情面板：只有点面板外侧遮罩才关闭", 'if(!e.target.closest(".sheet"))closeSheet()' in html)
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
