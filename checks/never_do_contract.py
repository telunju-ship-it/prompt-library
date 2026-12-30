"""Synthetic contract for NEVER_DO.md N1-N10. Validates run records, not production code."""
RESERVED_CATS = {"全部", "动手前", "做的时候", "做完后"}


def check(rec):
    errs = []
    items = rec.get("items", [])
    ids = [p["id"] for p in items]
    if rec.get("copied_text") is not None and rec.get("copied_text") != rec.get("expected_copy"):
        errs.append("N1 copied text rewritten")
    for p in items:
        url = p.get("source_url") or ""
        if url and not url.startswith(("http://", "https://")):
            errs.append("N2 non-http source url rendered")
        if p.get("source_author_shown") and not p.get("source_author"):
            errs.append("N2 invented source author")
    if rec.get("load_status") in ("failed", "not_array", "bad_items") and rec.get("shown_as_empty"):
        errs.append("N3 bad data shown as empty")
    if len(ids) != len(set(ids)):
        errs.append("N3 duplicate id")
    if rec.get("storage_write_failed") and (rec.get("page_crashed") or rec.get("state_diverged")):
        errs.append("N4 storage failure crashed or diverged")
    if rec.get("retry_after_save_failure") and rec.get("duplicate_created"):
        errs.append("N4 retry created duplicate")
    if rec.get("deleted_upstream"):
        errs.append("N5 delete touched upstream source")
    if rec.get("deleted_count", 0) and not rec.get("recoverable"):
        errs.append("N5 delete not recoverable")
    if any(p.get("board") not in ("mine", "daily") for p in items):
        errs.append("N6 item on unknown board")
    if any(p.get("category") in RESERVED_CATS for p in items):
        errs.append("N6 reserved category swallows item")
    if rec.get("board_counts") is not None and sum(rec["board_counts"]) != len(items):
        errs.append("N6 board counts do not add up")
    if rec.get("items_after_cat_op") is not None and rec["items_after_cat_op"] != len(items):
        errs.append("N7 category op lost items")
    if rec.get("rename_merged_silently"):
        errs.append("N7 rename merged silently")
    if rec.get("new_category") in RESERVED_CATS:
        errs.append("N7 reserved category created")
    if rec.get("clipboard_failed") and rec.get("reported_copied"):
        errs.append("N8 copy failure reported success")
    if rec.get("copy_silent_crash"):
        errs.append("N8 copy crashed silently")
    if rec.get("dedup_overwrote_existing"):
        errs.append("N9 dedup overwrote existing item")
    if rec.get("duplicate_saved_without_warning"):
        errs.append("N9 duplicate saved without warning")
    if rec.get("injected_markup_executed"):
        errs.append("N10 injected markup executed")
    return errs


GOOD = {
    "items": [
        {"id": "a", "board": "mine", "category": "规则",
         "source_author": "甲", "source_author_shown": True,
         "source_url": "https://example.com/a"},
        {"id": "b", "board": "daily", "category": "开发",
         "source_author": "", "source_author_shown": False, "source_url": ""},
    ],
    "copied_text": "原文 {{x}} 已填", "expected_copy": "原文 {{x}} 已填",
    "load_status": "ok", "shown_as_empty": False,
    "storage_write_failed": False, "page_crashed": False, "state_diverged": False,
    "retry_after_save_failure": False, "duplicate_created": False,
    "deleted_upstream": False, "deleted_count": 1, "recoverable": True,
    "board_counts": [1, 1], "items_after_cat_op": 2,
    "rename_merged_silently": False, "new_category": "个人",
    "clipboard_failed": False, "reported_copied": True, "copy_silent_crash": False,
    "dedup_overwrote_existing": False, "duplicate_saved_without_warning": False,
    "injected_markup_executed": False,
}
BAD = [
    ("N1", {**GOOD, "copied_text": "人话版"}),
    ("N2 url", {**GOOD, "items": [{**GOOD["items"][0], "source_url": "javascript:alert(1)"}]}),
    ("N2 author", {**GOOD, "items": [{**GOOD["items"][1], "source_author_shown": True}]}),
    ("N3 empty", {**GOOD, "load_status": "failed", "shown_as_empty": True}),
    ("N3 dup id", {**GOOD, "items": [GOOD["items"][0], GOOD["items"][0]]}),
    ("N4 crash", {**GOOD, "storage_write_failed": True, "page_crashed": True}),
    ("N4 diverged", {**GOOD, "storage_write_failed": True, "state_diverged": True}),
    ("N4 retry dup", {**GOOD, "retry_after_save_failure": True, "duplicate_created": True}),
    ("N5 upstream", {**GOOD, "deleted_upstream": True}),
    ("N5 unrecoverable", {**GOOD, "recoverable": False}),
    ("N6 board", {**GOOD, "items": [{**GOOD["items"][0], "board": "archive"}]}),
    ("N6 reserved", {**GOOD, "items": [{**GOOD["items"][0], "category": "全部"}]}),
    ("N6 counts", {**GOOD, "board_counts": [1, 0]}),
    ("N7 lost", {**GOOD, "items_after_cat_op": 1}),
    ("N7 merge", {**GOOD, "rename_merged_silently": True}),
    ("N7 reserved", {**GOOD, "new_category": "动手前"}),
    ("N8 fake success", {**GOOD, "clipboard_failed": True}),
    ("N8 silent crash", {**GOOD, "copy_silent_crash": True}),
    ("N9 overwrite", {**GOOD, "dedup_overwrote_existing": True}),
    ("N9 dup saved", {**GOOD, "duplicate_saved_without_warning": True}),
    ("N10 injection", {**GOOD, "injected_markup_executed": True}),
]
if __name__ == "__main__":
    assert check(GOOD) == [], check(GOOD)
    for name, rec in BAD:
        assert check(rec), name
    print(f"ALL PASS good=1 bad={len(BAD)}")
