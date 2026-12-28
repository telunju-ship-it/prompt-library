# 先想想怎么会搞砸 · Prompt 库

> prompt 原文（Prompt 库 pre-mortem）：假设这个项目已经搞砸了，提前写一篇复盘：最可能死在哪几步、当时我们忽略了什么信号、如果重来会先做什么。写完后，把预防动作列成清单，按重要程度排。

假设半年后打开 Prompt 库页面是空白/缺条目，复盘最可能的死法：

1. **一篇 md 写错，整库构建崩且不报哪篇**（最可能）。`scripts/build.py` 对格式零容错：缺 `> 备注` 行 → `re.search(...).group(1)` AttributeError；缺 `## Prompt` → IndexError；frontmatter 分隔不对 → 直接崩。报错只有 traceback 行号，新加的 prompt 是哪篇写错要人肉二分。忽略的信号：build.py 16 行全是裸假设，没有一处带文件名的报错。
2. **改了 md 没跑 build.py，线上还是旧的**。页面只读 prompts.json，md 是源头但没有自动构建；改完 md 直接 push，页面纹丝不动，看起来像「没生效」，容易误判成缓存问题反复刷。反过来手改 prompts.json，下次跑 build.py 被无声覆盖。
3. **id 重复/分类与文件夹不一致，页面悄悄错位**。build.py 不查重复 id（星标、变量保存都按 id 记，两条同 id 会串）；category 写错文件夹名，条目出现在错误分类下，没人报错。
4. **新 prompt 永远排最后且顺序不稳**。排序按旧 prompts.json 的 id 顺序，新 id 统一 999，同为 999 的多条靠 glob 顺序；想置顶只能手改 json 顺序，下次构建又被冲掉一部分。
5. **构建中途崩，prompts.json 被截断**。`json.dump` 直接写目标文件，写一半崩/断电，json 损坏，页面 fetch 解析失败整页空白（历史护栏已加报错提示，但库本身没了）。

## 预防清单（按重要程度）

1. ✅ 本轮落地：`checks/test_build_input.py` 构建前逐篇验 build.py 的全部假设（frontmatter/备注行/Prompt 标题/正文非空/重复 id/分类=文件夹/json 与 md 一致），报错带文件名。改 prompt 后先跑它再跑 build.py。
2. 待定：build.py 写 prompts.json 改临时文件+原子替换，崩了不截断旧 json（改生产脚本，待确认后做）。
3. 待定：push 前自动跑检查+构建（CI 或本地钩子），消掉「改 md 没构建」；启用前须特先生确认。
4. 待定：新 prompt 排序给显式 order 字段，代替 999 兜底（方向性，待定）。
