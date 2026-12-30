# 并行隔离：Prompt 库

> prompt 原文（Prompt 库 daily-parallel-isolate「并行先隔离，别抢文件」）：
> （先在终端操作，不用发提示词）git worktree add -b agent/[任务名] ../[项目]-[任务名]，每个任务一份；把 .env 等未入库但运行必需的文件拷进新目录，依赖在新目录里装一遍；每个副本指定不同端口。
> （然后在每个目录里各开一个 AI，只给它这一份简报）你只做 [这一个任务]，只在当前目录和当前分支工作。边界：不碰 [相邻模块/其他任务负责的文件]；开发服务器用端口 [端口]，不要连其他端口的服务来验证。完成标准：[可跑的检查] 通过，并贴出实际输出；最后用 git diff 总结你改了什么，不要自己合并到主分支，合并由我来。如果发现必须改边界外的文件，停下来说清为什么，不要顺手改。

审查对象：main a991361（2026-12-31 只读文本，未执行仓库代码、未改生产行为）。
检查脚本：checks/parallel_isolation.py（--selftest 合成好/坏样本 ALL PASS；对 main 实扫 1 FAIL + 3 WARN，--strict 退出码 1）。

## 隔离底子（做对的）

- 纯静态站：无服务器、无端口、无数据库、无 .env/密钥，worktree 副本开箱即一份完整状态，不存在连错服务。
- prompts/ 一条 prompt 一个 md 文件（按分类分目录）：并行各加各的条目时改的是不同文件，天然不冲突。
- scripts/build.py --check 漂移检查：md 源与 prompts.json 不一致直接拦截，防手改 json 被静默回滚。

## 真缺口

1. **push main 即上线（FAIL）**：无 CI、无暂存环境，GitHub Pages 直接发布 main。并行线只要有一条直推 main，未验收内容立刻上线（新 prompt 还须先经特先生验收）。规矩：并行线只推独立分支，合并+上线只由合并者一人做。
2. **prompts.json 是冲突热点（WARN）**：它是 build 生成的单文件，且 build 排序依赖旧 prompts.json 的条目顺序（build.py 中 old.index）。两条并行分支各加一条 prompt、各自 build，prompts.json 必冲突，合并后顺序还不稳。规矩：并行分支只改 prompts/<分类>/<id>.md，不提交重建的 prompts.json；合并者合完 md 后统一 build 一次并跑 --check。
3. **index.html 单文件全包（WARN）**：313 行含全部 UI+JS。两条界面线并行必改同一文件。规矩：界面线同一时间只开一条，或开工前按区块（样式/渲染/交互）在简报里划死边界，越界停下说明。
4. **localStorage 固定键名（WARN）**：stars / pl_overrides / pl_custom / pl_cats / pl_delcats / pl_rename 六个键写死。同源（同域名同端口）打开的预览与正式站共用星标和改名——拿正式域名预览验证会污染特先生的使用状态；反过来，他在浏览器里改的标题/分类只存本机，任何并行 AI 都看不见，学分类只能靠他本人同步。规矩：预览换端口或用无痕窗口；浏览器侧改动以他同步为准，不许 AI 猜。
5. **三份副本、两边同步靠人**：本地源 ~/workspace/prompt-library、GitHub Pages、Muse 侧边 Space prompt-wang-ye 是三份状态。并行线只更新一边就分叉（已有先例：我的收藏 GitHub 侧 21 条、侧边 20 条）。规矩：两边同步只由合并者收尾做，并行线不碰侧边 Space。
6. **未合并分支积压**：33 条 codex/opt-* 分支未合并。并行再开新线前先看积压清单，同一文件已被积压分支改过的，新线要么基于它、要么等合并，别再叠一条同改 index.html/prompts.json 的分支。

## 并行简报模板（每条线一份）

```
你只做 [任务]，只在当前 worktree 和分支 codex/opt-[任务]-[日期] 工作。
边界：只改 [文件/目录]；不碰 index.html（除非本线就是界面线）、不重建 prompts.json、不推 main、不动侧边 Space。
加 prompt 只写 prompts/<分类>/<id>.md；新收集条目未经验收只进分支、不上线。
预览换端口或无痕窗口，不用正式域名验证。
完成标准：贴出检查实际输出（build --check / checks/ 下脚本）；git diff 总结改了什么；不自己合并。
必须改边界外文件时停下说明，不要顺手改。
```

## 待确认（不擅自定）

- prompts.json 改为「合并者统一重建」后，并行分支的线上预览看不到新条目（json 未更新）——是否接受，或给预览加 ?src=md 直读模式。
- 33 条未合并 opt 分支的合并顺序（此前按轮 50 顺序），合并前是否先关掉已被后续轮次覆盖的分支。
