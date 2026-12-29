---
id: daily-cross-review
title: 写代码的不许审自己
category: 开发
board: daily
source_author: dev.to koansak
source_url: https://dev.to/koansak/how-to-make-claude-code-and-codex-review-each-others-code-5gf4
tags: []
version: 1.0
updated: 2026-12-29
when: Claude Code / Cursor 写完一段要合并的代码，或 Codex 写完想找人挑刺时；改动越大越值得。
not_when:
failure:
variables:
---

# 写代码的不许审自己

> Claude Code / Cursor 写完一段要合并的代码，或 Codex 写完想找人挑刺时；改动越大越值得。

## 原文

你没参与写这段代码，现在只做只读审查，不要改任何文件。
材料：规格/需求是 [贴规格或验收场景]，改动看当前 git diff
（或 [分支/PR 链接]），相关文件只看 diff 涉及的和它们直接调用的。
按这个顺序审：
1. 先复述这段改动声称要实现什么，和规格逐条对，指出没实现或多做的；
2. 找真 bug：给每个问题写清触发条件（什么输入/状态会炸）、
   所在文件和行、你是在代码里核实过还是推测；
3. 查三类隐形问题：错误被吞掉、边界（空/超长/并发/重试）、
   改动顺带影响了规格之外的行为；
4. 不要提风格意见，不要建议大重构；没问题就明说没问题，
   不要为了显得有用硬凑。
输出：按严重程度排序的问题清单 + 一句结论（可合并 / 先修再合 / 别合）。

## 人话版

你没参与写这段代码，只做只读审查，不改文件。只看规格和改动，不看原作者解释。先对规格指出没实现或多做的，再找真 bug：触发条件、文件和行、核实过还是推测。查错误被吞、边界、顺带影响。按严重程度排序，给结论：可合并/先修再合/别合。
