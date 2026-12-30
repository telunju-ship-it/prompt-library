# Prompt 库 RUNBOOK（草案，待特先生过目 + 干净会话照手册复验后合并）

> 本轮 prompt 原文（Prompt 库 daily-runbook「启动方法教一次写成手册」）：
> 这一次不做功能，只学一件事：这个项目怎么启动、怎么确认它真的能用。
> 1. 自己摸索：启动命令、要先起的依赖服务、端口、环境变量从哪读（只写变量名，不许把密钥值写进任何文件）、启动成功的标志是什么；
> 2. 实际启动一次，并做一次最小验证：[打开首页/调一个接口/跑一条核心流程]，贴出实际输出或截图证据，不要只说「应该可以」；
> 3. 把全过程写成仓库里的 RUNBOOK.md（或项目技能文件）：一步一条命令、每步的预期结果、常见失败长什么样、怎么排查；写给一个毫无上下文的新会话看，不许写「同上」「照常」；
> 4. 最后新开一个干净会话，只给它这份手册，让它照着启动并验证，把结果贴给我——照手册跑不通的地方，当场改手册，不要口头补充。
> 手册先给我过目，我确认后再提交进仓库。

状态标记：【实测】= 2026-12-30 本地实际跑过并有输出；【文本核实】= 读代码/README 确认，未真跑；【待真机验证】= 需特先生过目或干净会话复验。

## 这是什么

- 静态网页，无后端、无数据库、无构建框架。`index.html` 打开后 `fetch("prompts.json?v="+Date.now())` 拉数据渲染【文本核实 index.html:298】。
- 线上：GitHub Pages，`main` 分支根目录发布，地址 https://telunju-ship-it.github.io/prompt-library/ 【实测 gh api pages：source main /，status built】。
- 还有一份 Muse 侧边 Space `prompt-wang-ye` 与本仓同步，更新两边一起改【文本核实，仓内 README 未写，见失败表】。

## 前置

- Python 3（只用标准库 `http.server` 和 `scripts/build.py`，零第三方依赖）【实测】。
- 环境变量：无。密钥：无。发布靠本机 `gh` 已登录的 GitHub 账号，不写任何 token 进文件【文本核实】。
- 端口：本地自选空闲端口即可，下例用 18765；线上由 GitHub Pages 托管，无端口概念。

## 本地启动（一步一条）

1. 进仓库根目录：`cd prompt-library`。预期：能看到 `index.html`、`prompts.json`、`scripts/build.py`。
2. 启动静态服务：`python3 -m http.server 18765`。预期：终端打印 `Serving HTTP on ... port 18765`，进程常驻不退出。
   - 不要双击用 `file://` 打开 `index.html`：页面要 `fetch prompts.json`，file 协议下会被浏览器拦截，列表空白且报加载失败【文本核实】。
3. 浏览器打开 `http://127.0.0.1:18765/index.html`。预期：标题「Prompt 库」，两板块「我的收藏 / 每日收集」有条目，不是空白页、不是「加载失败」。
4. 停止：在启动服务的终端按 Ctrl+C。预期：进程退出，18765 不再响应。

## 最小验证（启动成功的标志，三条全过才算）

在仓库根目录依次跑，贴实际输出，不要只说应该可以：

1. `python3 scripts/build.py --check` → 预期输出 `62 prompts, no drift`，退出码 0【实测 2026-12-30】。条数变了以 `prompts/` 下 md 文件数为准，但输出必须含 `no drift`。
2. `python3 checks/test_index_guards.py` → 预期末行 `ALL PASS`，退出码 0【实测】。
3. `python3 checks/test_design_rules.py` → 预期末行 `ALL PASS`，退出码 0【实测】。
4. 接口级验证：`curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:18765/index.html` → 预期 `200`【实测】；`curl -s http://127.0.0.1:18765/prompts.json` 解析后条数应与 build 输出一致（2026-12-30 实测 62 条：我的收藏 21 + 每日收集 41）。

## 改内容再上线（顺序不许反）

1. 新 prompt 先经特先生验收，未验收不入库【文本核实 TEMPLATE.md】。
2. 改源头：编辑 `prompts/<分类>/<id>.md`（一条一文件）。`prompts.json` 是生成物，不要手改——手改会被下次 build 覆盖，且 build --check 会报漂移。
   - 注意 README 顶部写「新提示词更新 prompts.json 后自动上线」，与正文「prompts.json 不要手改」矛盾；以本手册为准：改 md 源头【文本核实，待合并时顺手修 README 顶部】。
3. 重新生成：`python3 scripts/build.py` → 预期打印条数，如 `62 prompts`。
4. 跑上面三条验证，全过才提交。
5. 提交并推 `main`；GitHub Pages 自动重新发布。查发布状态：`gh api repos/telunju-ship-it/prompt-library/pages --jq .status` → 预期 `built`【实测】。
6. 打开线上地址确认新条目可见、复制出来是干净原文。`prompts.json` 带时间戳参数防缓存，但 `index.html` 本身可能被浏览器缓存，看不到改动先强制刷新。
7. 同步 Muse 侧边 Space `prompt-wang-ye`，两边一起更新【待真机验证：Space 侧不在本仓，干净会话需另行确认】。

## 本机浏览器数据（别误判没上线）

- 页面内改的标题/分类/板块、星标、新增条目存在本机浏览器 localStorage（键 `stars`、`pl_overrides`、`pl_custom`）【文本核实 index.html:147-149】，不进仓库、不跨设备。
- 换浏览器/清缓存后这些修改消失是正常现象，不是上线失败；要长期保留必须改 md 源头再走上线流程。

## 常见失败长什么样、怎么排查

| 现象 | 原因 | 排查 |
|---|---|---|
| 打开 index.html 空白或「加载失败」 | 用 file:// 打开，或服务没起，或 prompts.json 缺失 | 先起 http.server 再用 http://127.0.0.1:18765 打开；curl prompts.json 看是否 200 |
| build --check 报「漂移」并退出码 1 | 手改了 prompts.json，或改了 md 没重新 build | 改 md 源头后跑 `python3 scripts/build.py` 重新生成，再跑 --check |
| 本地改了线上看不到 | 没推 main、Pages 还在构建、或 index.html 被缓存 | 查 pages status 是否 built；强制刷新；确认提交在 main 上 |
| 页面里改的标题换台电脑没了 | 修改只在 localStorage | 按上线流程改 md 源头 |
| git status 一堆 checks/*.png 未跟踪 | 仓库无 .gitignore，截图产物散落 | 不要顺手提交截图；合并本手册时考虑补 .gitignore【文本核实】 |
| 只更新了 GitHub、侧边页还是旧的 | 漏同步 Space prompt-wang-ye | 两边一起更新后再验收 |

## 合并前置（prompt 第 4 步，未做完不许合并）

- [ ] 特先生过目本手册。
- [ ] 新开干净会话，只给本手册，照着本地启动 + 三条验证 + 一次改 md 上线演练，贴实际输出；跑不通处当场改手册。
