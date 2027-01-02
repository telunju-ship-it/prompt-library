# AGENTS.md — Prompt 库

本文件是所有 AI（ChatGPT / Codex / Claude / 任意 agent）进入本仓库后必须先读的规则。规则冲突时：特先生当次指令 > 本文件 > `DESIGN_RULES.md` > `HANDOFF.md`；但界面具体数值与已拍板样式以 `DESIGN_RULES.md` 为准，本文件只管工作流程，不覆盖它的数值。

## 0. 先读什么（顺序）

1. 本文件 `AGENTS.md`
2. `DESIGN_RULES.md`（界面规则与已拍板决定，每次改 UI 前必读）
3. `HANDOFF.md`（项目交接与当前状态）
4. `README.md`

## 1. 界面任务强制先用 apple-design skill（不可跳过）

凡涉及界面、交互、动效的任务（改页面、改组件、改动画、评审界面都算），动手写代码之前必须先用 apple-design skill，不许凭印象做「苹果风格」：

- 动效与手感用 Emil Kowalski 的 apple-design：环境里装了就显式调用，没装就打开并完整读完它的 SKILL.md 原文再动手：https://github.com/emilkowalski/skills/blob/main/skills/apple-design/SKILL.md
- 布局、交互、可读性规范参考 dickwu 的 apple-design-skill（苹果 HIG）：https://github.com/dickwu/apple-design-skill
- 读完先列出本次任务适用的规则（不超过 10 条），再开始写代码；只看简介、只报 skill 名字不算用过。
- 与 `DESIGN_RULES.md` 冲突时以 `DESIGN_RULES.md` 为准，并在汇报里指出冲突点，不许默默按 skill 改掉已拍板样式。
- 做完必须逐条自检汇报：每条适用规则 → 对应改了哪个文件/哪段代码 → 是否做到；没做到的明确写没做到和原因。不许只说「已按 apple-design 优化」。
- 纯数据任务（新增/整理条目）不触发本条，但不得顺手改界面。

## 2. 数据与发布纪律

- 改 `prompts.json` 必须同步 `prompts/` 下的 Markdown 源，并跑 `python3 scripts/build.py --check` 通过后才能提交。
- 助手收集的新条目先经特先生验收再上线；特先生发来的默认收录。来源只标作者+链接，搬运标原作者，不标特先生。
- 每次修改都推到 GitHub，推完打开线上页确认可见、复制干净，再汇报；只说已推送不算验收。
- 网页版改标题/分类只存本机浏览器；长期数据以仓库源文件为准，不要把本机状态当已发布。

## 3. 汇报格式（固定）

- 目标：
- 改动文件：
- apple-design 适用规则与逐条自检：（界面任务必填，纯数据任务写「不涉及」）
- 验证方式 / 结果：
- 风险与遗留：
