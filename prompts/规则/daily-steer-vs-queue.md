---
id: daily-steer-vs-queue
title: 改方向插入，追加排队
category: 规则
board: daily
source_author: OpenAI
source_url: https://www.su8.codes/zh/blog/codex-prompting-tips
tags: []
version: 1.0
updated: 2026-12-29
when: Codex 正在跑长任务，你发现方向偏了，或想顺手加个小要求时。
not_when:
failure:
variables:
---

# 改方向插入，追加排队

> Codex 正在跑长任务，你发现方向偏了，或想顺手加个小要求时。

## 原文

（操作，不用发提示词）
它干活时按 Enter = steer：这条立刻进当前轮。
  用在：方向错了、关键约束漏了、新信息会改变结论。
它干活时按 Tab = queue：这条排到下一轮。
  用在：追加小改、补测试、顺手优化，不影响当前结论。
桌面端默认行为在 Settings > General > Follow-up behavior 改。

（steer 时这样写，一条只说一件事）
停一下，方向改：[新方向]。已经做完的 [部分] 保留，
[要推翻的部分] 不要了。改完先报你打算怎么调整，再继续。

（复盘触发）同一类纠偏出现第二次时发：
这类纠偏我已经发过两次。复盘一下：是首条任务没写清，
还是该写进 AGENTS.md / 做成技能？给出你建议沉淀的那一条原文，
我确认后你再写进去。

## 人话版

它干活时：改方向、补关键信息就立刻插入当前轮；追加小改、补测试就排到下一轮。插入时一条只说一件事：方向改成什么、已做完的保留什么、要推翻什么，先报打算怎么调整再继续。同一类纠偏出现两次，就复盘该不该写进规则文件。
