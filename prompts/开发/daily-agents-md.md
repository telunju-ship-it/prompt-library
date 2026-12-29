---
id: daily-agents-md
title: 一份规则文件通吃三家
category: 开发
board: daily
source_author: Mars Peakul
source_url: https://dev.to/mars_peakul/one-agentsmd-to-rule-claude-code-cursor-and-codex-3jmi
tags: []
version: 1.0
updated: 2026-12-29
when: 同一个项目在 Claude Code、Cursor、Codex 之间来回切换，规则文件越攒越多、互相打架时。
not_when:
failure:
variables:
---

# 一份规则文件通吃三家

> 同一个项目在 Claude Code、Cursor、Codex 之间来回切换，规则文件越攒越多、互相打架时。

## 原文

帮我把这个项目的 AI 规则收敛成单一事实源，先出方案给我确认再改文件：
1. 盘点现有的 CLAUDE.md、.cursor/rules、AGENTS.md、Copilot 指令，
   列出互相矛盾和重复的条目；
2. 新建/重写根目录 AGENTS.md，只放所有工具都需要的：
   项目一句话、包管理器（写明禁用其他）、目录布局、
   常用命令（安装 / 单文件测试 / lint+类型 / 构建，写确切命令）、
   约定（每条带一句为什么）、工作协议（先列要改的文件、最小改动、
   需求含糊先问不猜、不碰密钥文件、破坏性命令先经我同意）、
   完成定义清单；
3. CLAUDE.md 瘦身到只剩 `@AGENTS.md` 一行导入 + Claude 专属事项；
   .cursor/rules 只留一条 alwaysApply 的核心规则指向 AGENTS.md，
   其余按文件类型用 globs 触发；
4. 删掉能从代码直接看出来的、过时的条目，告诉我删了什么。
目标：以后改规则只改一个地方。控制在约 200 行内。

## 人话版

项目规则只维护一份 AGENTS.md，其他工具的规则文件只留一行指向它。重复的规则合并，冲突的列出来问我。改完检查三家工具读到的规则一致。
