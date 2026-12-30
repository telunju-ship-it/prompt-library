"""Synthetic contract for proposed Prompt-library hooks. Not installed as a hook.
Input: list of (status, path), status in A/M/D. Returns (blocks, warns).
Blocks are deterministic rules; judgment calls only warn.
"""
import fnmatch, os

SECRET_PATTERNS = ["*.key", "*.pem", "credentials*", "*secret*", "id_rsa*"]
CATEGORIES = {"规则", "开发", "个人"}

def evaluate(staged):
    blocks, warns = [], []
    paths = [p for _, p in staged]
    md = [p for p in paths if p.startswith("prompts/") and p.endswith(".md")]
    for status, p in staged:
        base = os.path.basename(p)
        if base == ".env" or (base.startswith(".env.") and base != ".env.example"):
            blocks.append(f"H3 secret file staged: {p}")
        elif any(fnmatch.fnmatch(base.lower(), pat) for pat in SECRET_PATTERNS):
            blocks.append(f"H3 secret-like file staged: {p}")
        if status == "A" and p.startswith("prompts/") and p.endswith(".md"):
            warns.append(f"H5 new prompt needs owner acceptance before publish: {p}")
            parts = p.split("/")
            if len(parts) >= 3 and parts[1] not in CATEGORIES:
                warns.append(f"custom category, confirm intentional: {p}")
        if p == "index.html" and status in "AM":
            warns.append("H4 index.html changed: run design/index checks + 390px screenshot")
    if "prompts.json" in paths and not md and "scripts/build.py" not in paths:
        blocks.append("H1 prompts.json staged alone: generated file, edit prompts/*.md then rebuild")
    if md and "prompts.json" not in paths:
        blocks.append("H2 prompts/*.md staged without prompts.json: run scripts/build.py, stage both")
    return blocks, warns

CASES = [
    # (staged, expect_block_substr or None, expect_warn_substr or None)
    ([("M","prompts/开发/root-cause.md"),("M","prompts.json")], None, None),
    ([("M","prompts.json")], "H1", None),
    ([("M","prompts/开发/root-cause.md")], "H2", None),
    ([("D","prompts/开发/root-cause.md")], "H2", None),
    ([("A",".env")], "H3", None),
    ([("A",".env.example")], None, None),
    ([("A","deploy.key")], "H3", None),
    ([("A","credentials.json")], "H3", None),
    ([("A","prompts/开发/new-one.md"),("M","prompts.json")], None, "H5"),
    ([("A","prompts/自定义/new-one.md"),("M","prompts.json")], None, "custom category"),
    ([("M","index.html")], None, "H4"),
    ([("M","README.md")], None, None),
    ([("M","scripts/build.py"),("M","prompts.json")], None, None),
    ([("M","prompts/规则/iron-rules.md"),("M","prompts.json"),("M","index.html")], None, "H4"),
]

if __name__ == "__main__":
    for i,(staged,eb,ew) in enumerate(CASES,1):
        b,w = evaluate(staged)
        assert (any(eb in x for x in b) if eb else not b), (i,b)
        assert (any(ew in x for x in w) if ew else True), (i,w)
        print(f"case {i}: blocks={b} warns={w}")
    print(f"ALL PASS ({len(CASES)} cases)")
