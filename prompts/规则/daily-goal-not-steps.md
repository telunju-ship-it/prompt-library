---
id: daily-goal-not-steps
title: 说目标，不说步骤
category: 规则
board: daily
source_author: Boris Cherny
source_url: https://www.bnext.com.tw/article/93641/claude-code-boris-cherny-12-tips-projects-verify
tags: []
version: 1.0
updated: 2026-12-29
when: 给 Claude Code / Codex 交办一个它比你更懂内部细节的任务（修不稳定测试、清死代码、压包体积），你忍不
not_when:
failure:
variables:
---

# 说目标，不说步骤

> 给 Claude Code / Codex 交办一个它比你更懂内部细节的任务（修不稳定测试、清死代码、压包体积），你忍不住想一步步指挥时。

## 原文

目标：[一句话结果，例如：找出所有时好时坏的测试的根本原因并修好]
数据源：[去哪找证据，例如：CI 最近两周的失败记录；不要只凭本地跑一次]
标准：[什么算彻底，例如：每个不稳定测试要么修到连续跑 20 次全过，
要么删掉并说明为什么；不许靠加重试、加 sleep 蒙混]
频率/范围：[这次做完即可 / 每周做一次；只动 tests/ 和它直接依赖的代码]
做法你自己定，不用先报计划。但两条规矩：
1. 每个结论贴证据（失败日志、复现命令），不要只报「已修复」；
2. 遇到需要我拍板取舍的（删测试还是改产品行为），停下来问，
   其余自己推进到标准达成再汇报。

## 人话版

交办任务只给四件事：目标（一句话结果）、数据源（去哪找证据）、标准（什么算彻底）、频率/范围。做法你自己定；每个结论贴证据；需要我拍板取舍的停下来问，其余自己推进到标准达成再汇报。
