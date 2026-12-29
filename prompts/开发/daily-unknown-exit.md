---
id: daily-unknown-exit
title: 给不知道留出口，别让它编
category: 开发
board: daily
source_author: Jaspero
source_url: http://jaspero.co/blog/reliable-structured-output-from-an-llm
tags: []
version: 1.0
updated: 2026-12-29
when: 让 AI 从聊天记录、评价、单据里抽字段喂给代码，或做分类打标时。
not_when:
failure:
variables:
---

# 给不知道留出口，别让它编

> 让 AI 从聊天记录、评价、单据里抽字段喂给代码，或做分类打标时。

## 原文

帮我设计 [抽取/分类任务] 的结构化输出，先给我 schema 和理由，我确认再写调用代码：
输入长这样：[贴 2–3 条真实样本，含一条信息不全的]
要抽的字段：[字段清单，标出哪些是拿来做分支判断的]
要求：
1. 用服务商的严格结构化输出（JSON Schema / strict），不要只在提示词里喊「输出 JSON」；
2. 做分支判断的字段一律枚举，枚举值短而固定；
3. 可能缺失的字段类型写成可空（如 ["string","null"]），
   并在 description 里写清「输入里没有就填 null，不许推测」；
4. schema 保持小而扁平，每个字段一句 description 说清口径和格式；
5. 代码侧再校验一层业务规则：[例如金额>0、日期不晚于今天]，
   校验失败和模型拒答、输出截断都要有明确的兜底分支，不要直接崩；
6. 给我 10 条测试输入（含信息不全、类别模糊的），跑完贴结果，
   重点看它有没有在该填 null 的地方编值。

## 人话版

结构化输出时，每个字段允许填“不知道/无”，并写清什么情况必须填不知道。不许为了填满而编。输出后自检：哪些字段是猜的，单独列出来。
