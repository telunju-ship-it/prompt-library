# Prompt 库界面规则

> 每次修改 UI 都必须把新决定写进本文件，避免下次再犯。与 `HANDOFF.md` 冲突时以本文件为准。

## 圆角公式（2026-12-31 定死）

- **内圆角 = 外圆角 × 0.6**（外 8px → 内 4.8px）。
- 实现：`--r-outer:8px; --r-inner:calc(var(--r-outer)*0.6)`；禁止写死其他圆角值。
- 外圆角 8px：卡片 `.item`、搜索框、面板输入/文本域、`#newCat`、分类管理小浮窗 `#catPanel`、备注 tooltip `.notetip`、Toast `.toast`。
- 内圆角 4.8px：所有按钮（`.addbtn` / `.btn` / `.copy` / `.del`）、浮层分类按钮 `.cat-drop`、折叠菜单 `.cat-menu` 及其菜单项、分类选中块 `.cat`、分类管理行 `.catrow` 及其按钮、板块数字角标 `.board .n`。
- 分类筛选栏 `.cats` 自身无背景、无边框、无圆角，不再作为容器套外圆角。
- 新增控件先判断是外层容器还是内层控件，再套 `--r-outer` 或 `--r-inner`。

## 焦点（2026-12-31 定死）

- **输入框/文本域聚焦不凸显**：全局 `input:focus-visible,textarea:focus-visible,select:focus-visible{outline:none}`，且不设 `:focus-visible{border-color:…}`（去掉暗色下白色焦点框与亮色下黑框），搜索框、新增面板、浮层标题/内文、分类输入框一律如此。
- 按钮等非输入控件保留键盘焦点环 `:focus-visible{outline:1px solid var(--blue);outline-offset:1px}`，不再用 `3px solid var(--accent)`（暗色下即白框）。

## 配色与删除按钮

- 中性单色（shadcn 令牌）：浅 `#f5f5f5` 画布 / `#ffffff` 卡 / `#e5e5e5` 发丝边 / `#171717` 主操作 / `#6b6b6b` 弱字；暗 `#000000` / `#171717` / `#2e2e2e` / `#fafafa` / `#e5e5e5` / `#a3a3a3`。文字对比度逐对 ≥4.5:1。
- 选中蓝（高饱和低透明度）：浅 `--blue:#0066d6`（加深文字以满足 ≥4.5:1）/ `--blue-bg:rgba(0,122,255,.12)`，暗 `--blue:#0091ff` / `--blue-bg:rgba(0,145,255,.16)`；仅用于分类筛选选中态 `.cat.on` 与当前板块数字角标 `.board.on .n`，不铺满营销色块。
- 删除按钮**低不透明度红底 + 红字**，不要高饱和实心红底：浅 `--danger-bg:rgba(215,0,21,.1)`、暗 `rgba(255,66,69,.1)`（红字在混合底色上对比度 ≥4.5:1）；hover 背景不变、加 1px `var(--danger)` 红边，不抖动；文字 `--danger`；保留 `confirm` 与 `aria-label`。批量删除 `.btn.danger` 同规则。

## 卡片结构

- 三模块独立固定高度：标题板块 `.head` 32px / 名称链接板块 `.source` 21px / 提示词板块 `pre` 42px（2 行截断出省略号），模块间距 4px。
- 卡片等高由最小卡自然高度决定：`.item{height:var(--card-h,auto)}`，`fitCards()` 在 `render()` 与 `resize` 时测量写入；宽度随双列 / 640 以下单列自适应。
- 三板块始终渲染，缺值统一填「无」；标题、来源、正文统一左对齐（`.body` 缩进 = 复选框热区 24px + `.head` gap 4px = 28px）。
- 卡片四周内边距 12px 等距；复选框 16×16 与「复制」14px 字视觉体量统一，`.selwrap` 热区 24×24；复制/删除同高 24px、`padding:0 4px` 紧贴文字、四边内距对称；按钮与标题 24px 行盒同中线。
- 不设信息图标按钮；备注 tooltip 改为鼠标悬停或键盘聚焦标题 `.title` 时显示，左边缘与标题对齐（`left:28px`）。

## 顶部与筛选栏

- 板块筛选 `.boards`：字号 20px、字重 600、间距 16px，与下方 14px 分类筛选拉开层级；计数用角标 `.board .n`（14px 等宽数字、弱灰底，当前板块改蓝字蓝底），不用普通同行小字。
- 分类筛选 `.cats`：**去掉整行背景与边框**，选项直接落在页面背景上；`gap:0`、容器左右 `-8px` 抵消选中块内距，让首尾文字与页面栅格对齐。
- 分类选项 `.cat` 与右侧入口 `.manage`（文案「编辑分类」）统一 `14px / 1.5`、`padding:8px`（四边等距 8px，宽高随文字自适应）、`height:auto;min-height:0`（不受全局 44px 撑高）；所有选项同 padding，切换选中只换底色、文字不跳动。
- 选中态 `.cat.on` 用高饱和低透明度蓝（`--blue` + `--blue-bg`）贴合文字的背景框，字重/字号不变。
- 「编辑分类」展开 200px 下拉小浮窗 `#catPanel`（保留 `--surface` 背景 + 发丝边 + `--panel-shadow` 浮层投影，相对 `.wrap` 定位 `right:12px`），信息左对齐、操作右对齐，不铺全宽；**点击面板外任意处或 `Escape` 关闭**。
- 分类栏与面板内按钮键盘焦点环用 1px `--blue` + `outline-offset:2px`（参考 Linear focus-visible），输入框仍不显示焦点框。

## 分类管理面板

- 面板紧凑：`width:200px;padding:8px`，无多余标题/标签（输入框用 `placeholder` + `aria-label`「新分类名」）。
- 每个分类一行 `.catrow`：`min-height:32px`、行间距 4px、带 `var(--row-bg)` 背景框（内圆角 4.8px），分类名 `.nm` 14px/500 左对齐，右侧「改名」「删除」14px/400 同行右对齐。
- 面板内按钮统一 `14px/1.5`、`height:32px`、`padding:0 8px`、`min-height:0`，hover 用 `var(--row-hover)` + 文字 `var(--text)`；按钮之间 `gap:4px` 点击范围不重叠；`@media(pointer:coarse)` 下提升到 44px 便于触屏点中。
- 新建行：顶部 1px 分隔线（`margin-top:8px;padding-top:8px`），`#newCat` 与「新建」按钮同高 32px、14px 字号，`gap:4px` 对齐。

## Linear 参考取舍（2026-12-31，仅用于分类栏与分类管理面板）

参考 `linear.app-DESIGN.md` 的「深色层次 / 文字 / 间距」，只取适合工具界面的部分：

- **采用**：
  - 深色层次：浮层投影 `--panel-shadow`（浅 `0 2px 16px rgba(0,0,0,.08)` / 暗 `0 2px 32px rgba(0,0,0,.25)`，取自 Linear floating-panel）；行背景框暗色用 soft glass `--row-bg:rgba(255,255,255,.05)`（略亮于面板，替代纯黑凹槽）、hover `--row-hover:rgba(255,255,255,.09)`（对应 Linear 次级 pill hover `#191a1b` 的克制提亮）；浅色仍用 `--bg` / `--soft`。
  - 文字层级：分类名 14px/500 对操作 14px/400 弱字（对应 Linear item-title 510 对 small 400，字号保持同一级 14px）。
  - 间距：面板内距 8px、行高 32px、控件 32px（对应 Linear 8px 组间距与 32px 紧凑动作高度）；行间距保留更紧的 4px 以满足「缩小面板」。
  - 焦点：1px 实线 + 2px offset（仅 `.cats` 与 `#catPanel` 内按钮）。
- **不采用（与项目规范冲突，以项目规范为准）**：
  - 12px 面板圆角 / 9999px 胶囊按钮 / 0.5px 边 → 与圆角公式「外 8 / 内 4.8」及 1px 发丝边冲突；仍是 8px 浮窗 + 4.8px 内控件。
  - 13px/15px 字号、Inter 字体、weight 510、负字距 → 与字号刻度 14/16/20/28 及中文系统字体栈冲突；统一 14px/1.5。
  - 官网 `#08090a` / `#0f1011` 新色值 → 与 shadcn 中性令牌（`#000000` / `#171717` / `#2e2e2e`）冲突；不新增全局色值，只在面板作用域加半透明行底与投影。
  - 大标题、宣传区、acid-lime 证明卡、胶囊 CTA、按压缩放 → 属官网营销语言，日常工具界面不引入。

## 浮层（点开即编辑）

- 点击正文打开右侧浮层（480px，窄屏全宽）；顶部集中 `[复制][删除][分类]` 三枚同尺寸按钮（44×24px、内圆角 4.8px），**不设 × 关闭按钮**、不设底部操作栏。
- 点开即可编辑**仅限标题和内文**：标题 `<input>`、内文 `<textarea>`，`oninput` 静默写 `setOverride` 并同步卡片 DOM，不重建浮层、不丢焦点；无独立编辑按钮、无星标、无移出/收藏。
- 分类筛选为点选折叠小菜单（`.cat-drop` + `.cat-menu`）；点击任意非操作处或 `Escape` 关闭回折叠页。

## 排版与文案

- 全局 `formatPrompt()` 统一分段：已分段规整空行/首尾空格；未分段按 `。！？；` 断句，6–24 字标题性冒号另起段；只插入换行、不改一字，**复制只复制原文**。
- 来源只显示作者名；有链接时作者名本身即 `<a target="_blank" rel="noopener">` 跳转原文，不显示「原文」二字，无作者/链接填「无」。
- 排版统一在展示层做，不改 `prompts.json` / `prompts/` 源；若改源必须同步 md 并跑 `scripts/build.py --check`，无漂移才算完。

## 护栏与验收

- `python checks/test_design_rules.py` 与 `python checks/test_index_guards.py` 必须 ALL PASS；`python scripts/build.py --check` 必须 `62 prompts, no drift`；JS 语法检查通过。
- 刻度：间距 4/8/12/16/24/32/48/64；字号 14/16/20/28；行高 1.5/1.25；圆角只按本文件公式；输入框与全局按钮 ≥44px（例外：卡片内 24px 紧凑按钮、分类筛选 `.cat`/`.manage` 37px、分类管理浮窗内 32px 控件——触屏自动升至 44px）。
- 验收须覆盖桌面与 390px 暗/浅色：无横滚、等高、三模块对齐、复制原文一致、浮层编辑与关闭、删除确认。
