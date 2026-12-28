"""根因护栏：变量名不得拼进 CSS 选择器（带引号/括号即抛错、复制静默失败）。
静态断言 index.html，纯标准库：python3 checks/test_filled_selector.py"""
import pathlib, sys
html = pathlib.Path(__file__).resolve().parent.parent.joinpath("index.html").read_text(encoding="utf-8")
fails = []
def chk(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)
chk("变量名不拼进选择器", '[data-var="${' not in html)
chk("按 dataset 精确匹配变量名", "el.dataset.var===v.name" in html)
print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
