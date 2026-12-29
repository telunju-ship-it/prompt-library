# 给不知道留出口，别让它编（Prompt 库）

> 派活 prompt 原文（Prompt 库 daily-unknown-exit）：
> 帮我设计 [抽取/分类任务] 的结构化输出，先给我 schema 和理由，我确认再写调用代码：
> 输入长这样：[贴 2–3 条真实样本，含一条信息不全的]
> 要抽的字段：[字段清单，标出哪些是拿来做分支判断的]
> 要求：
> 1. 用服务商的严格结构化输出（JSON Schema / strict），不要只在提示词里喊「输出 JSON」；
> 2. 做分支判断的字段一律枚举，枚举值短而固定；
> 3. 可能缺失的字段类型写成可空（如 ["string","null"]），
>    并在 description 里写清「输入里没有就填 null，不许推测」；
> 4. schema 保持小而扁平，每个字段一句 description 说清口径和格式；
> 5. 代码侧再校验一层业务规则：[例如金额>0、日期不晚于今天]，
>    校验失败和模型拒答、输出截断都要有明确的兜底分支，不要直接崩；
> 6. 给我 10 条测试输入（含信息不全、类别模糊的），跑完贴结果，
>    重点看它有没有在该填 null 的地方编值。

本轮只读实读 main（0142079）index.html，未改生产行为、未新增条目、未上线。

## 已经做对的

- 复制失败有明确出口：`copyText`（index.html:145）clipboard 失败走 execCommand 兜底，
  仍失败 toast「复制失败，请手动选中复制」，不冒充已复制。
- prompts.json 加载失败有明确出口：fetch 非 ok / 解析失败走 catch（index.html:295），
  显示「加载失败（…），刷新重试」，不冒充空库。

## 未知被吞掉的三处

1. **本机数据损坏静默变空**：`load()`（index.html:140）JSON.parse 失败直接返回默认值，
   stars 同样（:142）。pl_overrides / pl_custom / pl_cats / pl_rename / pl_delcats / stars
   任一损坏，界面与「从没改过」完全一样：移动、删除、收藏、自建条目无声消失，
   用户无从知道是数据坏了还是自己记错；下一次 save 还会把默认值写回，损坏现场被覆盖。
2. **保存没落盘仍报「已保存」**：`save()`（index.html:141）setItem 无 try。
   配额满 / 隐私模式 / 存储被禁用时抛错，调用方 toast「已保存/已删除/已移动」
   在 save 之后（:174、:218、:223、:241、:292）——抛错则 toast 不出、界面不刷新，
   用户只看到「点了没反应」；内存里状态已改、刷新后回退，前后不一致且无任何提示。
3. **变量没填就复制占位符**：`filled()`（index.html:149）变量为空直接跳过，
   `{{变量}}` 原样留在复制文本里，toast 照样报「已复制」（:212）。
   占位符被粘给 AI 后才暴露，属于「不知道」被当成成品发出去。

另：fetch 拿到合法 JSON 但不是数组 / 条目缺字段时无校验（:295 直接 `prompts=d;render()`），
render 崩或空列表与「每日收集还是空的」（:209）同形，分不清真空还是数据坏了。

## 规范（合并实现时照此）

状态一律枚举，不许用空值冒充：

- `load_state`: `ok | empty | corrupt | unavailable`
  - corrupt 时必须列出 `corrupt_keys`（哪个 key 坏了），界面明示「本机数据损坏：<keys>，
    已按默认显示，原数据未覆盖」；corrupt 的 key 在用户确认前不许 save 写回。
  - ok / empty 时 `corrupt_keys` 必须为空。
- `save_state`: `saved | failed`
  - save 捕获异常返回 failed；failed 时 toast 只许报「没保存上（本机存储不可用），
    刷新后会回退」，不许出现「已保存/已删除/已移动」类成功文案，内存状态要么回滚要么标脏。
- `copy_state`: `copied | failed`（现有实现已符合，保留）
  - 变量未填：`unfilled_vars` 非空时，复制前必须明示「还有 N 个变量没填：<names>」，
    用户确认后才复制，或复制文本里保留占位符并在 toast 里点名；不许静默报「已复制」。
- `fetch_state`: `ok | failed | malformed`
  - malformed（非数组 / 条目缺 id/title/content）与 failed 同等对待：显示加载失败，
    不许显示「每日收集还是空的 / 没有找到」这类真空文案。

## 契约检查

`checks/unknown_exit_contract.py`：合成记录校验上述规则，好例放行、坏例全拦，本地实跑。
实现合并前，先让真实状态记录过这份契约。
