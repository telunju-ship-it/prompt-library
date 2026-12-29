---
id: daily-rewind-retry
title: 纠错两次不对就回退重写
category: 规则
board: daily
source_author: Code Syllabus
source_url: https://www.codesyllabus.com/courses/claude/code/claude-code-checkpoints
tags: []
version: 1.0
updated: 2026-12-29
when: Claude Code 改一处你纠一处、越纠越乱，会话里堆满了半成品尝试和互相矛盾的补丁时。
not_when:
failure:
variables:
---

# 纠错两次不对就回退重写

> Claude Code 改一处你纠一处、越纠越乱，会话里堆满了半成品尝试和互相矛盾的补丁时。

## 原文

（先在终端操作，不用发提示词）
1. 输入 /rewind，选「这次错误尝试开始前」的那条提示词；
2. 选 Restore code and conversation（代码和对话一起退）；
   只想退对话保留代码选 Restore conversation，反之选 Restore code；
3. 然后发一句把教训写进去的新提示词，例如：

做 [目标]。先说清两个已知的坑，不要再踩：
- [上次错法一：例如不要改 X 文件，它被 Y 依赖，改了会连带坏 Z]
- [上次错法二：例如不要用 A 库的 B 方法，本项目版本里它不存在]
完成标准是 [可跑的检查]，改完贴出实际输出。
如果发现必须绕开上面某条，先停下来说理由，不要自己绕。

（配套习惯）测试一绿就 commit 一次：检查点管「退回刚才」，
commit 管「退回昨天」，两个一起用才敢放手让它试。

## 人话版

同一处纠正两次还不对，别接着纠。退回这次尝试开始前，代码和对话一起退，然后发一句把教训写进去的新提示词：目标、两个已知坑不要再踩、完成标准。必须绕开坑时先停下说理由。测试一绿就提交一次。
