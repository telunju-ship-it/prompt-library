---
id: daily-parallel-isolate
title: 并行先隔离，别抢文件
category: 开发
board: daily
source_author: tennnis.no / Boris Cherny
source_url: https://tennnis.no/blog/run-multiple-ai-coding-agents
tags: []
version: 1.0
updated: 2026-12-29
when: 同时让 Codex、Cursor 等几个 AI 改同一个项目，或同一工具开几个会话并行推进不同功能时。
not_when:
failure:
variables:
---

# 并行先隔离，别抢文件

> 同时让 Codex、Cursor 等几个 AI 改同一个项目，或同一工具开几个会话并行推进不同功能时。

## 原文

（先在终端操作，不用发提示词）
git worktree add -b agent/[任务名] ../[项目]-[任务名]   # 每个任务一份
# 把 .env 等未入库但运行必需的文件拷进新目录，依赖在新目录里装一遍
# 每个副本指定不同端口，例如 PORT=3001 / 3002

（然后在每个目录里各开一个 AI，只给它这一份简报）
你只做 [这一个任务]，只在当前目录和当前分支工作。
边界：不碰 [相邻模块/其他任务负责的文件]；开发服务器用端口 [端口]，
不要连其他端口的服务来验证。
完成标准：[可跑的检查] 通过，并贴出实际输出；
最后用 git diff 总结你改了什么，不要自己合并到主分支，合并由我来。
如果发现必须改边界外的文件，停下来说清为什么，不要顺手改。

## 人话版

几个 AI 并行改同一项目时，每个任务一份独立目录和分支（worktree），配置另拷、端口分开。每个 AI 只做一个任务、只在当前目录工作，不碰相邻模块；完成贴检查输出和改动总结，不自己合并。必须改边界外文件时停下说明。
