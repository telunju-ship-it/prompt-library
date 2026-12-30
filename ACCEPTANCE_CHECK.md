# 验收检查规范（Prompt 库）

> prompt 原文（Prompt 库 daily-acceptance-check「给能跑的验收检查」）：
> 实现 [功能]。完成标准不是「写完代码」，而是下面检查全部通过：
> 1. 运行 [测试命令 / 构建命令]，失败就定位原因并修复，重复直到通过；
> 2. [界面任务] 启动页面截图，和 [参考图/设计稿] 对比，列出差异并逐项修掉；
> 3. 最后汇报时贴出检查的实际输出证据，不要只说「已完成」。
> 如果检查本身写错了，先说明理由再改检查，不要为了变绿而删测试。

## 现状实读（main 0142079，2026-12-30）
- 已有能跑的检查：`checks/test_index_guards.py`（整页空白三件套+复制假成功）、`checks/test_design_rules.py`（界面七条），本地实跑均 ALL PASS、退出码 0。做对。
- 缺口：①无 CI，push 后无检查自动跑，跑不跑靠自觉；②README 不提 checks，验收命令只藏在脚本头注释；③`prompts.json` 由 `scripts/build.py` 从 md 生成，但无「重跑 build 后 json 无漂移」检查，手改 json 或改 md 忘构建都不会被拦；④静态检查证明不了线上 GitHub Pages 已更新、条目可见、复制干净——发布后须打开线上页实测，静态全绿不等于已上线；⑤新 prompt 入库须特先生先验收，检查里无此门，自动入库可绕过；⑥汇报无证据格式，「已完成」可无命令/退出码/输出原文。另 README 写「紫色主色」与现行黑白灰不一致，文档不能当证据。

## 规范
验收记录逐项写 command / exit_code / evidence 原文；按改动面定 required（改 index.html 必跑两 checks+线上页截图对比；改 prompts 必跑 build 漂移检查+条数/来源核对；新条目必带本人验收标记）。计数自洽，跳过逐条带原因，删检查先说明检查错在哪。静态全绿不报「已上线」，线上未实测 verdict 至多 pending。契约见 `checks/acceptance_check_contract.py`，合成记录自测：`python3 checks/acceptance_check_contract.py`。
