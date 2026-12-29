---
id: daily-spec-first
title: 先写规格，未知不许偷偷定
category: 开发
board: daily
source_author: GitHub / Suryanshti777
source_url: https://blog.github.com/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/
tags: []
version: 1.0
updated: 2026-12-29
when: 做一个要花半天以上的新功能 / 新产品时；小改动不用，杀鸡别用牛刀。
not_when:
failure:
variables:
---

# 先写规格，未知不许偷偷定

> 做一个要花半天以上的新功能 / 新产品时；小改动不用，杀鸡别用牛刀。

## 原文

这个功能先别写代码，按三步走，每步等我确认再下一步：
第 1 步 写规格 spec.md，只写 what 和 why，不写技术方案：
- 用户是谁、他走完的完整旅程、成功长什么样
- 验收场景：给定 [条件]，当 [操作]，则 [结果]，至少覆盖正常、空、出错三种
- 明确不做什么；我没说清的地方一律标 [待澄清：问题]，不许自己假设
第 2 步 我答完待澄清项后，再写 plan.md：技术选型和理由、数据结构、
接口、风险；和规格冲突的地方先指出，不要默默改规格。
第 3 步 拆 tasks.md：按用户故事分组、标依赖和可并行的，
每条任务带自己的验证命令。全部做完后做收敛检查：
逐条对规格验收场景，缺失或不一致的列成新任务，不要口头说「基本完成」。
功能描述：[一句话说清做什么、给谁]

## 人话版

动手前先写规格：要什么、为什么、验收标准、明确不做什么。未知项列出来问我，不许自己偷偷决定。规格我确认后再写代码，做的过程中规格要改先告诉我改哪条、为什么。
