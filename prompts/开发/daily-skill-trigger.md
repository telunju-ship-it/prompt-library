---
id: daily-skill-trigger
title: 技能说明是触发器不是说明书
category: 开发
board: daily
source_author: Skill Authoring Guide
source_url: https://gist.github.com/lipex360x/3a1a662525e88a3e856b7fda02ab8ce3
tags: []
version: 1.0
updated: 2026-12-29
when: 自己写 Claude Code / Cursor 技能（SKILL.md），或装了技能却发现它「从来不用」时。
not_when:
failure:
variables:
---

# 技能说明是触发器不是说明书

> 自己写 Claude Code / Cursor 技能（SKILL.md），或装了技能却发现它「从来不用」时。

## 原文

帮我写/改这个技能的 SKILL.md，先只打磨 frontmatter 的 description：
技能干什么：[一句话，含具体产出]
用户会怎么开口：[列 3–5 种真实说法，包括不提技能名的那种]
容易误触发的相邻场景：[列 2–3 个，并写明这类不要用]
要求：
1. description 按「做什么（具体产出）+ Use when（触发说法、文件类型、场景）
   + 不要用于（负触发）」写，第三人称，不超过 1024 字符；
2. 正文写成流程：要收集的输入、编号步骤（带判断标准）、
   确切的输出格式、质量清单、一个完整例子；控制在 500 行内，
   长参考拆到 references/ 并写清「什么情况下读哪个文件」；
3. 机械步骤（格式校验、改尺寸、查字段）配脚本，不要让模型手做；
4. 最后给我 5 条应该触发 + 3 条不该触发的测试请求，
   我在新会话逐条验证：漏触发就补触发说法，误触发就加负触发。

## 人话版

写技能时，description 写清什么时候该触发、什么时候不该，带上用户会说的原话关键词，不要写成功能说明书。正文只写步骤和边界。写完拿几个该触发和不该触发的例子自测。
