# 线性走读：Prompt 库（打开页面到复制一条）

> prompt 原文（Prompt 库 daily-linear-walkthrough「让新会话把代码讲回来」）：
> 你没写过这个项目，现在给我做一次线性走读，只读，不改文件。
> 范围：[目录/功能]，从用户入口（[路由/命令/页面]）开始，
> 顺着一次完整请求的路径走，不要按字母序罗列文件。
> 每一站讲清四件事：
> 1. 这个文件负责什么，一句话；
> 2. 数据进来长什么样、出去长什么样（贴真实的字段/示例，不要编）；
> 3. 它做了什么决定、有什么副作用（写库、发请求、改状态）；
> 4. 这里最可能出什么错，出错时用户看到什么。
> 能跑命令验证的就跑（启动、请求、跑单个测试），把真实输出贴出来作证；
> 讲不清或代码和注释/文档对不上的地方，单独标 [存疑]，不要替作者圆。
> 最后给我：整条链路的一张文字流程图 + [存疑] 清单 +
> 「如果要改 [我下一步想改的东西]，动哪几个文件、有什么连带影响」。

范围：telunju-ship-it/prompt-library main a991361，顺一次完整使用走：入库源头
prompts/<分类>/<id>.md → scripts/build.py 生成 prompts.json → 打开 index.html
拉数据 → 合并本机改动 → 渲染/筛选/搜索 → 填变量复制 → 编辑/移动/删除/新增。
只 plain 读文本，未执行仓库生产代码，未碰线上数据。本轮实测数据：62 条
（我的收藏 21 / 每日收集 41；开发 34 / 个人 20 / 规则 8），id 无重复，
62 条 plain 均非空，16 条带 variables，source_url 为 https 56 / http 1 / 空 5。

## 第 1 站 入库源头 prompts/<分类>/<id>.md + scripts/build.py

- 负责什么：md 是源头，build.py 把全部 md 解析成 prompts.json，`--check`
  只比对不写文件、漂移就 exit 1 拦截。
- 数据进出：进 frontmatter（id/title/category/board/source_author/source_url/
  tags/version/updated/when/not_when/failure/variables）+ 正文 `> note`、
  `## 原文`、`## 人话版`；出 JSON 数组，每条字段与 frontmatter 一一对应，
  content=原文段、plain=人话版段、note=`> ` 行。排序按旧 prompts.json 的
  id 顺序，新条目排最后（999）。
- 决定与副作用：无 `--check` 时直接覆写 prompts.json 并打印条数；有
  `--check` 时逐 id 报漂移字段。daily 去重不在 build 里做，靠入库前人工/
  流程（docstring 写明），build 不查重复 id、不查 board/category 取值。
- 最可能出错：某条 md 缺 `> note` 行时 `re.search(...).group(1)` 直接
  AttributeError 崩，报错不指文件名；原文里出现 `## 人话版` 字样会被
  当分隔符截断；frontmatter 值含冒号空格靠 `^k: (.*)$` 整行取，没问题，
  但缺字段一律落空字符串不报错，坏条目静默入库。

## 第 2 站 打开页面拉数据 index.html 末尾 fetch

- 负责什么：页面骨架（标题/板块/搜索/新增面板/分类/列表容器）是静态
  HTML，数据靠一行 fetch 拉 prompts.json。
- 数据进出：进 `prompts.json?v=<Date.now()>`；出全局 `prompts` 数组后
  调 render()。失败（非 2xx 或 JSON 解析错）列表区显示「加载失败，刷新」，
  不装空库。
- 决定与副作用：每次打开都带时间戳绕缓存，永远拉最新，也永远不吃缓存；
  无重试、无离线兜底，断网就是加载失败页。
- 最可能出错：prompts.json 写坏整页只剩一句加载失败，控制台外无细节；
  file:// 直接打开时 fetch 本地文件会被浏览器拦，同样落加载失败。

## 第 3 站 合并本机改动 localStorage 六个键

- 负责什么：线上数据只读，本机改动全存 localStorage：stars（星标）、
  pl_overrides（对线上条目的改标题/分类/板块/删除标记）、pl_custom
  （本机新增条目）、pl_cats（本机分类）、pl_rename（分类改名映射）、
  pl_delcats（已删分类）。
- 数据进出：load(k,d) 解析失败回落默认值；eff(p) 把 override 叠到线上
  条目上，旧分类名（动手前/做的时候/做完后）的 override 被忽略、改走
  renameMap；all() = 线上 + custom 叠加后滤掉 deleted。
- 决定与副作用：删除只是本机标 deleted，不动线上源，换浏览器/清存储
  就全回来；save() 无 try/catch，配额满或隐私模式写失败会抛错中断
  当前操作，内存与存储从此不一致。
- 最可能出错：load 只防 JSON 解析坏、不防类型坏，合法 JSON 但类型错
  （如 pl_custom 存成对象）会在 all() 展开时整页崩；overrides 里指向
  已下线 id 的孤儿记录无提示、无清理。

## 第 4 站 渲染与筛选 render()

- 负责什么：一次 render 重画板块计数、分类行、批量条、卡片列表，
  并给每个按钮重新绑 onclick；状态只有 board/cat/tag/selected/varVals。
- 数据进出：进 all() + 搜索框 q；筛选 board 相等、category 相等（或
  全部）、tag 命中、q 在 title+category+tags+note+content+source_author
  拼接串里子串命中；出卡片 HTML，全部字段过 esc() 五字符转义。
- 决定与副作用：整表 innerHTML 重建，变量输入框的值靠 varVals 在
  oninput 时存下、重渲染回填；展开状态不保留，render 后全收起；
  selected 跨板块/分类保留，但批量条只数当前筛选内已选，别的板块
  选了多少看不见。
- 最可能出错：board 不是 mine/daily 的条目两边都不显示、无声消失；
  source_url 只转义不验 scheme，`javascript:`/`data:` 链接能渲染成
  可点链接（新增表单 type=url 也不拦 javascript:，浏览器校验只管
  格式）；搜索不查 plain 和 source_url，搜人话版词搜不到。

## 第 5 站 填变量与复制 filled() + copyText()

- 负责什么：卡片上 variables 渲染成输入框，复制时把填写值拼进原文。
- 数据进出：进 p.content + 各变量输入值；content 里有 `{{变量名}}`
  就替换，没有的变量值以「变量名：值」追加到文末；空值变量整条跳过，
  `{{变量名}}` 原样留在复制结果里。
- 决定与副作用：复制先走 navigator.clipboard，失败降级 textarea+
  execCommand，两路都失败 toast「复制失败」，不报假成功；复制的永远
  是原文（加变量填充），plain 人话版页面上不展示、也不能单独复制。
- 最可能出错：变量名含双引号时 filled() 里
  `querySelector('[data-var="..."]')` 选择器拼坏抛错，点复制无反应
  无提示；build.py docstring 写「人话版折叠展示、可单独复制」，与
  index.html 现状对不上（62 条 plain 数据齐全但界面不用）。

## 第 6 站 编辑/移动/星标/删除 setOverride()

- 负责什么：卡片上的分类按钮、收藏（daily→mine）、星标、编辑面板
  （标题/分类/板块）、删除，全部落本机存储后整表 render。
- 数据进出：进 id + patch；custom 条目直接改 pl_custom，线上条目写
  pl_overrides[id] 叠加；删除先 confirm，文案明说「本机不再显示」。
- 决定与副作用：编辑面板不能改正文/作者/链接，本机改不了原文；
  删除无撤销、无回收站，误删只能清 localStorage，连带丢全部本机
  改动；星标只存 id 集合，不参与筛选排序，星标了也找不到入口看。
- 最可能出错：两条 id 相同（见第 8 站）时 byId 只找第一条，编辑/
  删除/复制全串到同一条；分类改名撞已有分类名时静默合并，两类
  条目混在一起无提示。

## 第 7 站 分类管理 renderCatList() + 新增分类

- 负责什么：分类行来自条目 category 集合 + pl_cats，固定序
  规则/开发/个人在前、其余按出现序；改名逐条 setOverride 并写
  renameMap，删分类把条目移「未分类」并记 pl_delcats。
- 数据进出：进分类名；改名/删除都遍历 all() 逐条写 override，
  一次操作写 N 次 localStorage。
- 决定与副作用：删分类不删条目；「未分类」自动建；保留名
  （全部/动手前/做的时候/做完后）新建时不拦，建了「全部」会与
  筛选哨兵同名，点它等于看全部、该分类条目永远筛不出来。
- 最可能出错：改名到已删分类名会把 pl_delcats 里的记录删掉复活
  该名，旧条目若还挂着旧名映射会一起冒出来；catsOf 每次 render
  全量重算，62 条量级无感，条目上千才会卡。

## 第 8 站 新增条目 addSave + 去重 similarity()

- 负责什么：新增面板保存本机条目；board=daily 时先做作用去重，
  相似度 ≥0.35 不新增、只把来源合并进已有条目的 source_author。
- 数据进出：进标题/原文/作者/链接/板块/分类；出 item
  {id:"local-"+Date.now(), plain:"", tags:[], variables:[], note:""}
  unshift 进 pl_custom，页面切到该板块、分类回全部。
- 决定与副作用：去重只管 daily 新增，mine 新增重复不提醒；相似度
  是标题+原文的二元组 Jaccard 变体（hit/min），阈值 0.35 写死；
  合并来源走 setOverride，改的是本机副本，线上源不变。
- 最可能出错：id 用毫秒时间戳，同毫秒连存两条 id 撞车，后续操作
  串条（第 6 站）；新增条目没有 note/plain/variables，卡片上无备注
  图标、复制就是原文，与线上条目待遇不同但界面不说明。

## 文字流程图

md 源头 ──build.py──> prompts.json ──fetch(?v=时间戳)──> prompts[]
prompts[] + pl_custom ──eff() 叠 pl_overrides/renameMap──> all()
all() ──board/cat/tag/q 筛选──> render() 卡片列表
卡片 ──填变量 filled()──> copyText() ──> 剪贴板（失败明说）
卡片操作（移动/星标/编辑/删除/收藏）──> setOverride()/save()
  ──> localStorage（stars/pl_overrides/pl_custom/pl_cats/
      pl_rename/pl_delcats）──> render() 重画
新增 ──daily 先 similarity() 去重──> pl_custom 或合并来源

## [存疑] 清单

1. plain 人话版 62 条数据齐全、build.py docstring 说折叠展示可单独
   复制，但 index.html 完全不渲染 plain——是已下线没改 docstring，
   还是漏做？与轮 150 记的「人话版折叠 vs 界面已全局删除」互证。
2. source_url 不验 scheme，javascript:/data: 可点；新增表单也不拦。
   线上数据实测只有 http/https/空，本机新增是入口。
3. save() 无 try/catch，写失败抛错中断操作且内存/存储不一致；
   load() 只防解析坏不防类型坏，类型错整页崩。
4. id 唯一性两头都没守：build 不查 md 重复 id，本机新增 id 是毫秒
   时间戳可撞；撞了 byId/override 全串第一条。
5. 删除无撤销/回收站；星标无筛选入口；编辑改不了正文/作者/链接
   ——三个「做了但用不全」的点，是取舍还是没做完未确认。
6. board 非 mine/daily 条目无声消失；分类保留名（全部/旧三类）
   新建不拦，建「全部」后该类筛不出来。
7. 变量名含引号时复制选择器拼坏、点击无反应无提示；变量空值时
   `{{变量名}}` 原样进剪贴板，粘给 AI 才发现没填。
8. build.py 缺 `> note` 行直接崩且不指文件名；原文含 `## 人话版`
   被截断；缺 frontmatter 字段静默落空字符串入库。
9. fetch 每次带时间戳绕缓存，无离线兜底；file:// 打开必落
   「加载失败」，本地双击 index.html 用不了是否预期未确认。
10. selected 跨板块保留但批量条只数当前筛选，跨板块已选不可见，
    批量删除只删当前可见已选，残留选择下次冒出来。

## 如果要改下一步最可能改的：让 plain 人话版能看能复制（或正式下线）

动 index.html render() 卡片区（加 plain 折叠区+复制按钮，复用
copyText）与 filled()（plain 不带变量填充）；数据侧不用动，62 条
plain 已齐。若决定正式下线，则改 scripts/build.py docstring 与
TEMPLATE.md 去掉人话版承诺，prompts.json 的 plain 字段保留兼容
旧数据。连带影响：搜索应否查 plain、卡片高度与展开逻辑、
checks/test_index_guards.py 的断言要同步；本机 custom 条目
plain 为空，界面要对空 plain 不渲染折叠区。
