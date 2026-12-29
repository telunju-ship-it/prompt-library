---
id: daily-acceptance-check
title: 给能跑的验收检查
category: 开发
board: daily
source_author: Boris Cherny
source_url: https://snowan.github.io/kuma-blog/library/ai/claude-code/boris-cherny-cc-tips/
tags: []
version: 1.0
updated: 2026-12-29
when: Claude Code / Cursor / Codex 做功能、改 bug、调界面时。
not_when:
failure:
variables:
---

# 给能跑的验收检查

> Claude Code / Cursor / Codex 做功能、改 bug、调界面时。

## 原文

实现 [功能]。完成标准不是「写完代码」，而是下面检查全部通过：
1. 运行 [测试命令 / 构建命令]，失败就定位原因并修复，重复直到通过；
2. [界面任务] 启动页面截图，和 [参考图/设计稿] 对比，列出差异并逐项修掉；
3. 最后汇报时贴出检查的实际输出证据，不要只说「已完成」。
如果检查本身写错了，先说明理由再改检查，不要为了变绿而删测试。

## 人话版

每个任务给一个能跑的验收检查，不要只说做完告诉我：跑什么命令/打开什么页面、看到什么算过、什么算不过。做完贴实际输出，不过就继续修到过或停下说明。
