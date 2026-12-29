---
id: daily-quiz-me
title: 提交前让AI当考官拷问我
category: 个人
board: daily
source_author: Boris Cherny
source_url: https://github.com/life-itself/wayintoai/blob/HEAD/ref/boris-cherny-claude-code-tips.md
tags: []
version: 1.0
updated: 2026-12-29
when: Claude Code / Cursor / Codex 改完一版功能、准备提交或上线前；也适合检验自己是不是真懂了刚写
not_when:
failure:
variables:
---

# 提交前让AI当考官拷问我

> Claude Code / Cursor / Codex 改完一版功能、准备提交或上线前；也适合检验自己是不是真懂了刚写的代码。

## 原文

这次改动先不要提交。请你当考官拷问我：
1. 一次只问一个问题，专问这次改动里最容易出事的地方：
   边界情况、失败时怎么办、影响了哪些旧行为、为什么选这个实现而不是更简单的那个；
2. 我答得含糊或答错，就追问并指出错在哪，不要替我圆场；
3. 全部过关后，再「证明给我看」：对比改动前后的实际行为
   （跑测试 / 对比 main 与当前分支的输出 / 截图），贴出证据；
4. 有一题我过不了，就把那处列为待修项，先修再提交。

## 人话版

提交/发布前你当考官拷问我：这个改动改了什么、最容易坏在哪、怎么验证、回滚怎么办。我答不上来的标出来，那就是没准备好的地方。过关才算完。
