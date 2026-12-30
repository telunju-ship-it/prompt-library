# AGENTS.md 收敛方案（先确认，再改文件）

prompt 原文（Prompt 库 daily-agents-md「一份规则文件通吃三家」）：
「帮我把这个项目的 AI 规则收敛成单一事实源，先出方案给我确认再改文件：
1. 盘点现有的 CLAUDE.md、.cursor/rules、AGENTS.md、Copilot 指令，列出互相矛盾和重复的条目；
2. 新建/重写根目录 AGENTS.md，只放所有工具都需要的：项目一句话、包管理器（写明禁用其他）、目录布局、常用命令（安装 / 单文件测试 / lint+类型 / 构建，写确切命令）、约定（每条带一句为什么）、工作协议（先列要改的文件、最小改动、需求含糊先问不猜、不碰密钥文件、破坏性命令先经我同意）、完成定义清单；
3. CLAUDE.md 瘦身到只剩 `@AGENTS.md` 一行导入 + Claude 专属事项；.cursor/rules 只留一条 alwaysApply 的核心规则指向 AGENTS.md，其余按文件类型用 globs 触发；
4. 删掉能从代码直接看出来的、过时的条目，告诉我删了什么。
目标：以后改规则只改一个地方。控制在约 200 行内。」

盘点范围：main a991361 全仓树、README.md、HANDOFF.md、TEMPLATE.md、scripts/build.py 头部、checks/ 两文件、authors-fix.md / HISTORY_GUARDS.md / daily-collected.md 头部。只读文本，未执行仓库代码，未改任何现有文件。

## 现状：一个规则文件都没有，规矩散在四处

- 无 AGENTS.md / CLAUDE.md / .cursor/rules / Copilot 指令。Claude 账号已封、Cursor/Copilot 没在用，不建死桩；只建一份 AGENTS.md 给 Codex 和以后任何 AI。
- 真规矩散在：HANDOFF.md（目标/数据/界面/验收/工作方式，55 行）、README.md（结构说明）、TEMPLATE.md（条目格式）、scripts/build.py docstring（生成与去重口径）。另有 authors-fix.md（来源归属细则）、HISTORY_GUARDS.md（护栏说明）两个专题文件。
- HANDOFF.md 还混了状态快照（条数、最新提交、待办），快照会过期，和长期规则住一起迟早误导接手的人。

## 矛盾与重复（六处）

1. **主色打架**：README 说「紫色主色」，HANDOFF 定死黑白灰、蓝 #0091FF 表主操作、紫色是明确例外。README 是旧口径没跟上。
2. **人话版打架**：README/TEMPLATE/build.py 都说人话版折叠展示、可单独复制；HANDOFF 说人话版界面已全局删除、只保留数据。接手 AI 照 README 改会把已删界面加回来。
3. **分类打架**：README 说分类可自己新建/改名/删除、自定义分类；HANDOFF 说分类只有规则/开发/个人三类。页面能力与入库口径没分开写。
4. **改哪边打架**：README/build.py 说 prompts.json 不要手改、md 是源头；HANDOFF 说「改 prompts.json 必须同步 md 源」——方向反着写，只改 json 会被 build 静默回滚这条只有 HANDOFF 提了。
5. **入库门槛只在一处**：新 prompt 先经特先生验收再上线，只写在 HANDOFF 和 TEMPLATE 一句括号里；README 只说更新后自动上线，看 README 的 AI 会直接推。
6. **重复三写**：每日收集按作用去重、来源只标作者+链接、原文优先复制原文，各在 README/TEMPLATE/build.py/HANDOFF 重复出现，改一处漏三处（矛盾 1、2 就是这么来的）。

## 收敛草案：根目录 AGENTS.md（约 70 行，确认后落文件）

- 项目一句话：Prompt 库两边保留（GitHub Pages + Muse 侧边 Space）、同步维护，任何设备点开即复制；本地源 ~/workspace/prompt-library/。
- 红线（原样保留，不许 AI 自行放宽）：新收集 prompt 写入前先经特先生验收，他发来的默认收录；来源只标作者+链接，搬运标原作者、不许标成特先生写的；每日收集进「每日收集」板块按作用去重；特先生改过的标题/分类位置不擅自改回；花钱/删东西/改方向先问他。
- 工具链写死：无包管理器、零依赖，纯 Python 3 标准库 + 静态 HTML；禁止引入 npm/pip 依赖（为什么：GitHub Pages 直出、任何机器 clone 完就能跑）。
- 目录：prompts/<分类>/<id>.md 是唯一源头；prompts.json 由脚本生成不手改；index.html 网页；checks/ 护栏；snippets/ 共享片段；TEMPLATE.md 条目模板。
- 确切命令：构建 `python3 scripts/build.py`；漂移检查 `python3 scripts/build.py --check`；护栏 `python3 checks/test_index_guards.py`、`python3 checks/test_design_rules.py`。无 lint/类型/构建步骤，写明没有。
- 约定（每条带为什么）：改条目先改 md 再 build（只改 json 会被静默回滚）；分类入库只有规则/开发/个人（页面内自定义只存本机浏览器，不回写源头）；原文优先展示、复制只复制原文、人话版只存数据不展示（界面已删，别加回来）；界面黑白灰蓝 accent、界面七条数字（间距/字号/圆角/44px/390 不横滚）——数值只住 AGENTS.md，README 改指针；来源归属细则指针 authors-fix.md，护栏来历指针 HISTORY_GUARDS.md，不复制正文。
- 工作协议：先列要改的文件、最小改动、需求含糊先问不猜、不碰密钥、破坏性命令先经同意；改完两边同步。
- 完成定义：build --check 无漂移、两 checks 全过、桌面+390px 截图无横滚无大空白、推 GitHub 后打开线上页确认新版可见（Pages 有缓存）、汇报带活链接+间距/字号/颜色清单、18 条自检报没做到的。

## 删什么 / 留什么

- HANDOFF.md 状态快照段（条数/提交/待办）移出规则文件，过期即删；长期规则并入 AGENTS.md 后 HANDOFF 只留一行指针或删除——删文件需特先生点头，本方案先不删。
- README 只留给人看的入口与结构概览，规则句改成「规矩见 AGENTS.md」指针，顺手修矛盾 1、2、3 的旧口径。
- TEMPLATE.md、build.py docstring 保留格式说明，删与 AGENTS.md 重复的去重/来源句，改指针。
- 能从代码看出来的（字段清单、生成逻辑）不进 AGENTS.md。

## 待确认（确认前不落文件）

1. AGENTS.md 草案约 70 行的范围可以吗，还是要把界面七条全文也塞进去（会到约 110 行）？
2. HANDOFF.md 并入后删除，还是保留一行指针？
3. README 旧口径（紫色主色/人话版折叠/自定义分类）按 HANDOFF 现行口径直接改，确认？
4. 分类口径按「入库三类、页面自定义只存本机」写死，确认？
