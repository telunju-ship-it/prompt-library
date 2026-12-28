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
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
