# 长文档在前问题在后 · Prompt 库（轮 174）

> prompt 原文（Prompt 库 daily-long-doc-first，作者 marktis.com，https://marktis.com/blog/how-to-write-better-claude-prompts/）：
>
> <document>
> [把长材料粘贴在这里，多个文档就分多个 document 标签，并注明来源]
> </document>
> 
> <examples>
> <example>[一个你满意的输出样本]</example>
> <example>[第二个，风格略有不同]</example>
> </examples>
> 
> <instructions>
> 基于上面的材料回答：[你的问题]。
> 先引用材料里相关的原句，再给出结论；材料里没有的，就说没有，不要编。
> 输出格式按 examples 的样子来。
> </instructions>

来源作者 marktis.com，https://marktis.com/blog/how-to-write-better-claude-prompts/ markt...
对象：prompt-library main a991361 的 README.md（21 行）+ HANDOFF.md（55 行）+ TEMPLATE.md（28 行），静态实读，未执行仓库代码、未上线。

## 发现
1. **材料没有分层标签**：README/HANDOFF/TEMPLATE 里 document/examples/instructions 出现 0 次。目标、状态快照、数据规矩、界面规矩、验收、待办混排，接手 AI 问什么全凭派活人临时拼，问题顺序无规范。
2. **同一事实两口径，先引用原句也引不出唯一答案**：README:9「新提示词更新 prompts.json 后自动上线」 vs README:16「prompts.json 由 build.py 从 md 生成，不要手改」+ HANDOFF「只改 json 会被 build 静默回滚」；README:20「紫色主色」 vs HANDOFF「整体黑白灰…第 17 条紫色是例外，特先生定死黑白灰」。整包喂进去，AI 引用哪句都「有依据」。
3. **快照冒充现况**：HANDOFF 状态停在 2026-12-30 15:40、写最新提交 7c63b68，main 现 a991361；文件没写「动手前重查 main/条数/两边分叉」，长材料越完整越容易被当现行数据源（轮 166 同发现）。
4. **没有「材料里没有就说没有」出口**：两份文档都没写查不到时怎么办，接手 AI 容易拿快照数字（62 条、21/41 与 20/42）直接答。
5. **没有输出样本**：验收规矩写了要活链接/截图/清单，但没给一份合格汇报样本，examples 为空，格式靠自由发挥。
6. **重复喂**：两板块/三分类/人话版/来源规矩在 README 与 HANDOFF 各一份且口径不完全一致（README 说人话版折叠可复制，HANDOFF 说界面已全局删除），整包喂双份占上下文还制造冲突。
做对的：HANDOFF 开头「先读完本文件再动手、不要重做不要换方向」是材料优先雏形；界面规矩标「已定死，不要推翻」给了优先序信号。

## 规范（派活喂材料时照此拼）
- 材料在前、问题在后；每份材料用 document 标签包住，标来源文件 + 提交号 + 日期（如 HANDOFF.md@a991361 2026-12-31 实读）。
- 同一事实只喂一份现行口径：界面色以 HANDOFF 黑白灰为准、改数据以 md 源头+build --check 为准，README 冲突句在喂之前先剔除或标注已过期，不让 AI 自己选。
- instructions 必含三句：先引用材料原句再下结论；材料里没有就说没有、不许拿快照数字冒充现况；动手前重查 main 提交号与条数并报证据。
- examples 给一份合格汇报样本（结论+活链接+间距/字号/颜色清单+18 条没做到哪几条）。
- 快照类材料（状态/条数/分叉）单独标「快照，须重查」，与规矩类材料分开喂。

## 待确认（2 项）
1. README 两处冲突句（prompts.json 自动上线、紫色主色）是否直接改掉与 HANDOFF 对齐？改 README 属生产文档变更，等特先生点头。
2. 喂材料规范是否写进 HANDOFF「工作方式」一节，作为接手 AI 的固定拼法？
