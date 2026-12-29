---
id: daily-long-doc-first
title: 长文档在前问题在后
category: 开发
board: daily
source_author: marktis.com
source_url: https://marktis.com/blog/how-to-write-better-claude-prompts/
tags: []
version: 1.0
updated: 2026-12-29
when: 把长文章、会议纪要、用户反馈、竞品资料丢给 Claude / ChatGPT 分析时。
not_when:
failure:
variables:
---

# 长文档在前问题在后

> 把长文章、会议纪要、用户反馈、竞品资料丢给 Claude / ChatGPT 分析时。

## 原文

<document>
[把长材料粘贴在这里，多个文档就分多个 document 标签，并注明来源]
</document>

<examples>
<example>[一个你满意的输出样本]</example>
<example>[第二个，风格略有不同]</example>
</examples>

<instructions>
基于上面的材料回答：[你的问题]。
先引用材料里相关的原句，再给出结论；材料里没有的，就说没有，不要编。
输出格式按 examples 的样子来。
</instructions>

## 人话版

给 AI 长材料时：材料放前面，问题放最后，再给3个例子说明我要的格式。材料太长先让它复述要点确认读懂，再回答。答错先查是材料没给够还是问题没问清。
