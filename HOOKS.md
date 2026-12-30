# Hook 分类表（草案，未装配）

> Prompt 原文（daily-hook-rules）：盘点我现在的规则文件（CLAUDE.md / AGENTS.md / .cursor/rules）和最近几次会话里它犯的错，按「需要什么时候成立」分类给我看：1. 一直成立的背景约定 → 留在规则文件，每条补一句为什么；2. 只在某类任务用到的流程 → 建议做成技能（SKILL.md），描述写「什么时候用」而不是「它是什么」；3. 必须每次无例外成立、且能用脚本判定的 → 做成 Hook，例如：编辑后自动格式化、拦截对 [生成目录/锁文件/密钥] 的写入、提交前查密钥和 .env、改了 [关键文件] 后跑快速测试。先列分类表和每个 Hook 打算在什么时机跑、失败时拦不拦，我确认后再写配置；写完各造一个违规场景验证它真的拦得住，把验证输出贴给我。不要把需要判断力的事硬做成 Hook。

## 现状（2026-12-30 实读 main a991361）

- 无 AGENTS.md / CLAUDE.md，规矩散在 README.md 与 HANDOFF.md；无任何 hook；无 .github/workflows CI；无 .gitignore。
- 已有检查但靠手动跑：`scripts/build.py --check`（md 与 prompts.json 漂移）、`checks/test_design_rules.py`、`checks/test_index_guards.py`。改 index.html 或 prompts/ 时无机制自动触发。
- 仓库是公开仓（GitHub Pages 发布），误提交密钥文件即公开，拦截价值高于私有仓。
- 本地工作区已有未跟踪截图堆在 checks/ 下，无 .gitignore 时 `git add .` 会把它们一并提交。

## 1. 背景约定（留规则文件，建议新建 AGENTS.md 承接 HANDOFF 要点）

| 规矩 | 为什么 |
|---|---|
| 两板块、分类规则/开发/个人，特先生改过的位置不擅自改回 | 他从移动/删除里教分类，改回等于抹掉他的决定 |
| 原文优先、复制只复制原文；人话版数据保留不删 | 复制干净是这个库的核心用途 |
| 来源只标作者+链接，搬运标原作者 | 标错来源他已当场纠正过一次 |
| 整体黑白灰、界面七条数字 | 他定死的界面口径，不靠每次提醒 |
| 两边同步（GitHub Pages + 侧边 Space），推后打开线上页确认 | 只改一边、只看本地都出过不一致 |

## 2. 流程（做清单/技能，不做 Hook）

- 新收集入库：先经特先生验收 → 按作用去重 → 写 md → build → 两边同步 → 线上直查。验收与去重都要判断力，脚本判不了。
- 界面改动验收：桌面 + 390px 截图、间距/字号/颜色清单、18 条自检。截图判读靠人/模型。
- 每日收集：进「每日收集」板块按作用去重，不只进文档。

## 3. Hook 候选（脚本可判定，确认后再装）

| 编号 | 时机 | 判定 | 失败 |
|---|---|---|---|
| H1 | pre-commit | prompts.json 单独暂存（无 prompts/*.md、无 scripts/build.py）= 手改生成文件 | 拦下，提示改 md 后重跑 build |
| H2 | pre-commit | prompts/*.md 有增删改但 prompts.json 未暂存 = 漂移 | 拦下，提示跑 scripts/build.py 并一并暂存 |
| H3 | pre-commit | 暂存含 .env*（.env.example 除外）、*.key、*.pem、credentials*、*secret*、id_rsa* | 拦下，只报文件名不报内容（公开仓） |
| H4 | pre-commit | index.html 变更 | 只提醒跑 design/index 两检查 + 390px 截图，不拦（检查本身可另接 CI 拦） |
| H5 | pre-commit | 新增 prompts/*.md | 只提醒「新条目须先验收」，不拦（验收是判断，不是脚本能判的） |

判定逻辑草案在 `checks/hook_contract.py`（合成暂存清单 14 例，本地实跑 ALL PASS），装配时把它接到 pre-commit 即可，不另写一套。

## 装配前验证剧本（确认后逐个造违规）

1. 只改 prompts.json 提交 → 应被 H1 拦；改 md+重跑 build 后提交 → 放行。
2. 只改一条 md 提交 → 应被 H2 拦；补暂存 prompts.json → 放行。
3. 暂存一个假 .env → 应被 H3 拦且输出不含文件内容；.env.example → 放行。
4. 改 index.html 提交 → 只出 H4 提醒、能提交。
5. 新增一条 md（带 prompts.json）→ 只出 H5 提醒、能提交。

## 不做

- 不把验收、去重、来源归属、界面好看与否做成 Hook（需要判断力）。
- 未经确认不装 hook、不加 CI、不改生产行为；本文件与契约只在独立分支。
