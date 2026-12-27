# Prompt 库

## 👉 [点这里打开 Prompt 库网页](https://telunju-ship-it.github.io/prompt-library/)

手机电脑点开即用，一键复制提示词，不用登录。

---

这个仓库是网页的后台，由 Mu先生 维护：新提示词更新 `prompts.json` 后自动上线。日常使用不用看这里的代码。

## 结构（2026-12-27 重构）

- `prompts/<分类>/<id>.md`：一条一文件，源头。文件头元数据：id/分类/标签/版本/更新/何时用/不用/失败模式/输入变量。
- `prompts.json`：网页数据，由 `python3 scripts/build.py` 从 md 生成，不要手改。
- `snippets/`：共享片段（验收证据、说人话），派活时按需拼进 prompt。
- `TEMPLATE.md`：新增 prompt 模板（新内容仍须特先生验收后入库）。
- 网页：三段分类（动手前/做的时候/做完后）+ 搜索 + 标签筛选 + 星标（存本机）+ 变量填充（填了复制自动带上，`{{变量}}` 占位直接替换）+ i 按钮看元数据。
- 版本历史走 git：`git log --oneline prompts/` 看每条演进。
