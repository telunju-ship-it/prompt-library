---
id: daily-hook-rules
title: 必须执行的规则做成Hook
category: 开发
board: daily
source_author: Sonu Yadav
source_url: https://sonuyadav.in/articles/claude-md-skills-subagents/
tags: []
version: 1.0
updated: 2026-12-29
when: 同一条规矩在提示词里写了又写，AI 还是偶尔忘：改完不格式化、动了不该动的文件、提交前不跑检查。
not_when:
failure:
variables:
---

# 必须执行的规则做成Hook

> 同一条规矩在提示词里写了又写，AI 还是偶尔忘：改完不格式化、动了不该动的文件、提交前不跑检查。

## 原文

盘点我现在的规则文件（CLAUDE.md / AGENTS.md / .cursor/rules）和
最近几次会话里它犯的错，按「需要什么时候成立」分类给我看：
1. 一直成立的背景约定 → 留在规则文件，每条补一句为什么；
2. 只在某类任务用到的流程 → 建议做成技能（SKILL.md），
   描述写「什么时候用」而不是「它是什么」；
3. 必须每次无例外成立、且能用脚本判定的 → 做成 Hook，
   例如：编辑后自动格式化、拦截对 [生成目录/锁文件/密钥] 的写入、
   提交前查密钥和 .env、改了 [关键文件] 后跑快速测试。
先列分类表和每个 Hook 打算在什么时机跑、失败时拦不拦，
我确认后再写配置；写完各造一个违规场景验证它真的拦得住，
把验证输出贴给我。不要把需要判断力的事硬做成 Hook。

## 人话版

写了“必须/永远”的规则不要靠它记住，做成自动 Hook/检查：触发时机、判定条件、失败时拦下并说明。做完故意违反一次，证明真的拦得住。
