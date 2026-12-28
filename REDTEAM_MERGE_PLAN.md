# Prompt 库合并方案推翻审查（持续优化轮 50，2026-12-28）

> prompt 原文（Prompt 库 red-team-plan「先把方案推翻一遍」）：先不要执行这个方案。假设它已经失败了，站到反对者那边，用尽办法证明它是错的：哪里会卡住、哪里是我想当然、哪一步最可能翻车。挑完毛病后，给我一个修正版，并说清改了什么、为什么。
>
> 被推翻的方案：「main 之外 8 条分支依次全部合并」。审查基线 main b66a472，gh compare 实测，未执行仓库代码、未合并 main、未上线。

## 实测对账（相对 main b66a472）

| 分支 | ahead/behind | 触碰文件 |
|---|---|---|
| codex/opt-friction-20261228 6aa69fe | 0/3 | 无（已是 main 祖先） |
| codex/opt-history-guards-20261228 61ecce8 | 0/2 | 无（已是 main 祖先） |
| codex/opt-decisions-20261228 3dcc00f | 2/0 | DECISIONS.md |
| codex/opt-premortem-20261228 df9e696 | 1/0 | PREMORTEM.md、checks/test_build_input.py |
| codex/opt-retro-20261228 bf78d9a | 1/0 | RETRO_RULES.md |
| chore/gitignore-20261228 71b86b7 | 1/3 | .gitignore |
| codex/opt-rootcause-20261228 f4c68d7 | 3/2 | index.html、checks/test_filled_selector.py、ROOTCAUSE.md |
| codex/opt-ui-20261227 38c15d3 | 1/4 | index.html |

## 推翻结论：依次全合不成立

1. **两条是空合。** friction 与 history-guards 已被 main 的合并提交 b66a472 包含（ahead 0），再合不产生任何内容，只会让人误以为「都合完了」；正确动作是关闭分支，不是 merge。
2. **两条同改 index.html 且基线都旧。** rootcause 基线 61ecce8（behind 2）、ui 基线 c1f2fe4（behind 4）；main 在此之后已改 index.html（整页空白三件套护栏、变量跨重渲染保留）。整分支依次合必在 index.html 冲突；若图省事选一边覆盖，会无声丢掉护栏或变量保留修复——这是最可能翻车的一步。
3. **合了检查不等于检查在跑。** main 无 .github/workflows，checks/ 下的 test_index_guards.py、以及 premortem/rootcause 带的检查都不会自动执行。依次全合后「有检查兜底」是想当然；不接 CI 或本地合并门禁，检查只是躺在仓库里。
4. **.gitignore 合入不等于密钥安全。** 它只防今后误加，不处理已跟踪文件；本仓是公开仓，合入前仍须扫一遍已跟踪文件名与内容。且它 behind 3，虽文件零重叠可直带，但不能拿它当「已做密钥审计」的证据。
5. **DECISIONS 合入容易被误读为已拍板。** decisions 分支只是清单文档（19 条待选、3 处与已定规矩冲突），合并进 main 不改变任何行为；若后续 AI 把它当已定规矩执行，就会替特先生做决定。合并时须保留「未挑选项前不改代码」的标注，或等他挑完再合。

## 修正版合并顺序

1. 关闭 friction、history-guards 两条已入 main 的分支（不 merge）。
2. 零重叠三条可独立直合：premortem（文档+检查）、retro（文档）、chore/gitignore（合前先扫已跟踪文件有无密钥类文件）；decisions 等特先生挑选项后再合，或合入时在文件头标明待拍板。
3. index.html 两条逐段移植，不整分支合：以 main 为基线，先移植 rootcause 的 dataset 精确匹配（带 test_filled_selector.py），再移植 ui 的三处样式（卡片去描边、分类去胶囊、备注去内嵌框），每步重跑 checks/test_index_guards.py 与 test_filled_selector.py，并真机打开页面确认复制、星标、变量填充不回归。
4. 合并后单独验收：GitHub Pages 线上页打开、复制一条带变量的 prompt、刷新后星标还在；未验标未确认。新 prompt 上线仍走「先验收再写入」规矩，本计划不改变。

## 没查

未真机渲染、未跑仓库检查脚本、未扫已跟踪文件内容（只看了文件名树）、未确认 Pages 部署状态。
