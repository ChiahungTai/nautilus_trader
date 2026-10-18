# consistency 六維單檔檢查：concepts/visualization.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/visualization.md` | **評分**: 98/100

檢查基準：全文完整讀取（629 行，非 diff）；對照 EN 原文 `docs/concepts/visualization.md`（633 行）；工單六維逐項檢查＋機械驗證（EN blob 宣稱 vs 實算、code block 逐塊 byte diff、舊語義殘留掃描：帳戶報告重建／backward compatibility 舊措辭／stale blockquote）＋R5-lite 三項獨立對照（幣別過濾來源反轉方向、自訂統計 `Portfolio.register_stat()` 接線語義與 `#custom-statistics` 錨點、配置參數數字）；與 `ai-analysis/docs-zh/concepts/portfolio.md` 權益語彙互證；術語對照 `ai-analysis/glossary.md`。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 對齊 commit `55c0e82053` 存在（`git cat-file -t` = commit）。
- EN blob 宣稱 `0119b179…` 與實算一致：`git hash-object docs/concepts/visualization.md` = `0119b179abcd31781d8bef974121de559da5c419`，且 `git show 55c0e82053:docs/concepts/visualization.md | git hash-object --stdin` 同值——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- `git status --porcelain docs/concepts/visualization.md` 無輸出——EN 檔乾淨（ZH 頁未 commit 屬預期狀態）。
- **code block 18/18 全等複核**：機械抽取兩檔全部 fenced code blocks（各 18 塊：bash 安裝命令 1＋Python 範例 17），含 fence 標記逐塊 diff = 0——譯文未改動任何程式碼，`--pre`、`Currency.from_str("USD")` 等均在 byte 全等塊內。
- 殘留掃描：`TODO|TBD|FIXME|待補|待譯|占位` 0 命中。

### 1. 自洽性 ✅

- **tearsheet 語彙**：全篇行文一律單數 `tearsheet`（`rg "[Tt]earsheets"` 0 命中；初步計數出現的 9 個「TearsheetS」經精查為 case-insensitive regex 命中 `TearsheetStatsTableChart` 的 `S`，非複數用法）；標題 `## Tearsheet` 與行文一致（EN 標題為複數，見 🟢-2）。
- **主題（theme）**：`主題` 全篇統一（主題系統 21、主題名稱 317、選擇主題 239、自訂主題 248、`theme="nautilus_dark"` 語境 109/244/274），無「題材／樣式集」等競爭譯法。
- **渲染器（renderer）**：`渲染器` 兩處（381、447）統一指 tearsheet renderer，與 `register_chart`（獨立函式）的對比表述一致。
- **圖表（chart）**：`圖表` 全篇統一；「圖表登錄表（registry）」首現括注（19）並於 157、330 複用同形。
- **自訂統計**：37「統計量」、503 標題「自訂統計整合」、509「註冊的統計」——概念指涉一致（`統計量` vs `統計` 微差見 🟢-3）。
- **導讀宣稱逐一成立**（9）：「九種內建圖表」＝可用圖表表 9 列（145-155）；「三部分」＝總覽三 bullets（19-21）；「兩種註冊層級（`register_chart` 與 `register_tearsheet_chart`）」＝自訂圖表節兩小節；「（另可透過 Kaleido 匯出靜態圖片）」＝23 與 note 內容一致。
- 括注形與 glossary 相符：K 線（candlestick）／熱力圖（heatmap）＝glossary 221-222 逐字。

### 2. 矛盾性 ✅

- **幣別過濾來源反轉句（工單重點，R5-lite 1）**：136「這類圖表衍生自投資組合（portfolio）權益快照、後備至帳戶報告，且混合幣別帳戶若未過濾即無法建立」＝EN 133-135 "derived from portfolio equity snapshots, falling back to account reports, and cannot be built for mixed-currency accounts without a filter"——**方向正確**：主來源＝portfolio 權益快照、後備＝帳戶報告。舊語義「帳戶報告重建」全檔 0 命中（`rg "帳戶報告重建|重建"`）。跨頁互證：EN portfolio.md 386-387 "Python tearsheets can also fall back to account reports" ↔ ZH portfolio.md:286「Python tearsheet 也可以退回帳戶報告」——兩頁宣稱相容；權益語彙一致（ZH portfolio.md 全篇用「權益」14 處，與本頁「權益快照／權益峰值」同詞根）。
- **自訂統計整合（工單重點，R5-lite 2）**：508-509「以 `Portfolio.register_statistic()` 註冊的統計無需額外接線即可送達 tearsheet。參見[自訂統計](../../../docs/concepts/portfolio.md#custom-statistics)」＝EN 514-516；錨點存在：EN portfolio.md:312 `### Custom statistics` → GitHub anchor `#custom-statistics` 解析成立（該節正是 `register_statistic`/`deregister_statistic` 文檔所在，語義閉環）。
- **配置參數數字（工單重點，R5-lite 3）**：325-326「預設的 8 個圖表採用 4x2 網格與高度 `[0.50, 0.22, 0.16, 0.12]`」＝EN 328-329 逐字（`rg "4x2|0\.50, 0\.22, 0\.16, 0\.12|8 個圖表"` 命中於 325-326，數字無改寫）。
- 「9 種內建」vs「預設 8 個」非矛盾：兩檔同構（表格列 9 個內建圖表；`bars_with_fills` 需明示 `bar_type` 故不入預設集——614 的圖表物件帶參數說明與之呼應），EN 源頭即如此區分。
- 相容性措辭：277-278「保持了與表格專屬顏色出現前即已註冊主題的**相容性**」＝EN 280-281 "preserve compatibility"——用「相容性」，「向後相容／回溯相容/backward」全檔 0 命中（工單殘留掃描第 2 項通過）。
- `BacktestResult` 路徑語義無矛盾：138-139「`currency` 會過濾損益（PnL）統計與帳戶餘額；結果內儲存的報酬序列**保持不變**」＝EN 137-138，與 134（`None` 時各幣別分列）互補不衝突。

### 3. 順序 ✅

- 機械抽取兩檔標題序比對：EN 正文節（Overview → Tearsheets（Quick start → Backtest result input → Customization → Currency filtering）→ Available charts（Run information table → Performance statistics table → Equity curve → Monthly and yearly returns）→ Themes（Selecting a theme → Custom themes）→ Configuration（Configuration parameters）→ Custom charts（Registering a custom chart → Tearsheet integration）→ Offline analysis → Best practices（Chart selection → Theme usage → Performance considerations → Custom statistics integration）→ API levels（High-level → Low-level → Standalone chart functions（#### Price bars with fills））→ Related guides）與 ZH 一一對應、順序一致、無跳級（`####` 巢於 `###` 之下）。
- `:::` directive 序列機械比對相同：`:::note`（Overview 節內）→ `:::warning`（Backtest result input 節內），各含成對關閉 `:::`——兩檔 4 條 directive 逐條同序。
- corpus 模板節（導讀／正文／譯註）位置與 sibling 一致（導讀、正文置於總覽前；譯註位於相關指南之前）——同 portfolio.md 式。
- 標題形微偏離：EN `## Tearsheets`（複數）→ ZH `## Tearsheet`（單數），見 🟢-2。

### 4. 自包含 ✅

- 全部本地連結目標存在（逐項 `ls` 驗證）：`ai-analysis/glossary.md`、`ai-analysis/README.md`（檔頭 `../../glossary.md`／`../../README.md` 自 `ai-analysis/docs-zh/concepts/` 解析）、`docs/concepts/visualization.md`（檔頭原文指涉）、`docs/concepts/reports.md`、`docs/concepts/portfolio.md`、`docs/concepts/backtesting/`（目錄含 index.md）、`docs/concepts/backtesting/apis-and-runs.md`。
- 跨頁錨點：`portfolio.md#custom-statistics`（EN portfolio.md:312 `### Custom statistics`）與 `apis-and-runs.md#high-level-api`（:91 `## High-level API`）皆存在。
- 對外 URL：`rg "http"` 0 命中（本頁無外連，無「API 參考」改寫需求——617「完整清單請見 API 參考」為 EN 627 同式的純文字指涉，兩檔皆未附 URL）。
- 同頁錨點：本頁未使用（無 TOC），無需驗證。
- EN 原文連結慣例與 sibling 一致：reports.md:9/469、positions.md:466 同以 `../../../docs/concepts/...` 指回 EN 原文——非斷鏈、非孤立做法。

### 5. 精準度 ✅

- **code block 18/18 與 EN 逐字全等**（機械 byte diff = 0）——含 bash 安裝命令（`uv pip install --pre "nautilus_trader[visualization]"`）、`Currency.from_str("USD")` 註解行、`register_tearsheet_chart(renderer=...)` 完整簽名、`create_bars_with_fills` 三段範例。
- inline code span 機械比對：EN 98 處（unique 75）全數存在於 ZH 且次數不少；ZH 多出的 16 處全數位於導讀（2 處檔頭宣稱）與譯註（14 處），正文 API 名零改寫：`Portfolio.register_statistic()`（508）、`create_tearsheet_from_stats()`（511、540）、`register_chart`／`register_tearsheet_chart`／`get_chart()`／`list_charts()`（374-389）、`TearsheetBarsWithFillsChart(bar_type=...)`（614）、`stats_pnls`/`stats_returns`/`stats_general`、`GridLayout`、`dispose_on_completion=False` 皆與 EN 逐字。
- 配置表預設值全等：`"plotly_white"`、`None`、自動產生、`True`、`"Benchmark"`、`1500`（314-323 ↔ EN 317-326）；主題表四列、圖表表九列名稱（`run_info`…`bars_with_fills`）逐字。
- 表格結構機械比對：兩檔各 3 表、列數 [10, 5, 9]（含分隔行計數）完全一致；bullets EN 26 / ZH 29（差 3＝譯註三條，屬 corpus 模板）。
- 譯註 621 歷史宣稱查證屬實：`git log -S "model.currencies"`／`-S "analysis.tearsheet"` 顯示深層 import 曾存在於早期版本（4233cc1d80、571c4f576e 等）並於 f6fa306705 "Refine visualization concept documentation" 移除——現行 EN（＝55c0e82053 blob）僅餘頂層 import，譯註陳述與 git 史一致。

### 6. Signal/Noise ✅

- 導讀（9）提供全頁結構索引（九種圖表、兩種註冊層級、三部分架構）與跨頁分工（Reports／Backtesting／Portfolio），corpus 模板節；「等」字帶過 distribution／rolling_sharpe 與 9 列表格計數相符。
- 譯註（619-623）三條全部可驗證且本次已驗證：(1) 頂層 import 宣稱＝code block 18/18 全等＋git -S 史證；(2) `compounding=False` 語義摘要＝EN 206-213 逐句對照成立（「加總而非複利」「權益比例建倉會膨脹後期」兩要點俱在）；(3) 基準序列按原樣繪製＝EN 201-202。屬 high signal。
- 重複括注（candlestick 3 處、benchmark 4 處、drawdown 2 處）為 corpus 每現必注慣例，非譯文引入的 noise；表格／參數清單為 EN 參考文件固有內容的忠實翻譯。
- 語域微差見 🟢-3（渲染/繪製、統計/統計量、後備至/退回），均語義零漂移。

### 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | S-N／自洽 | 21, 381 | `主題`（theme）與 `渲染器`（renderer）全檔無首現英文括注——本頁其餘領域詞（registry／drawdown／equity curve／candlestick／heatmap／benchmark 等）皆有括注形。glossary 將主題／渲染器列為 B 類碰撞詞（glossary:392，advisory、標題行豁免 glossary:12），故非違規，僅括注密度不一 |
| 🟢 | 順序 | 35 | EN `## Tearsheets`（複數）→ ZH `## Tearsheet`（單數）；ZH 行文本以單數為主（EN 行文亦多單數），僅標題形與 EN 原字有差，節內語義（「tearsheet 是一份…績效報告」37）自洽 |
| 🟢 | 精準度 | 37, 330, 447；136 | 語域微差三處：(a) 37「統計量」vs 他處「統計」譯 statistics；(b) 330 以「繪製」譯 EN "render"（333）而 447 以「渲染」譯 "renders"（453）——EN 自身 render/draw 交替，ZH 兩動詞並用；(c) 136「後備至帳戶報告」vs portfolio.md:286「退回帳戶報告」譯 "fall back"——跨頁動詞異形，方向語義一致 |

無 🔴、無 🟡。

### 改善建議

1. 21 行「主題系統」首現補「主題（theme）」、381 行「渲染器」首現補「（renderer）」，與本頁其餘括注密度對齊（glossary 碰撞詞 advisory，可自行斟酌）。
2. 35 行標題可改 `## Tearsheet` 保持現狀（建議）或 `## Tearsheet（Tearsheets）` 標注 EN 原字；若 corpus 未強制，維持單數即可，建議在譯註補一句標題單複數選擇理由。
3. 統一 "fall back" 動詞用語（後備至／退回二擇一）可留待 corpus 級術語表決策，單頁不改亦無損語義。

### 結論

工單六維全數通過。機械驗證全綠：EN blob 宣稱與實算一致且對齊 commit 零 drift、code block 18/18 byte 全等、三項舊語義殘留掃描（帳戶報告重建／backward compatibility 舊措辭／月報酬節尾與 tearsheet 整合節尾 blockquote）均 0 命中。R5-lite 三項獨立對照全數 pass：(1) 幣別過濾來源反轉方向正確（portfolio 權益快查＋後備帳戶報告，與 portfolio.md 互證一致）；(2) `Portfolio.register_statistic()` 無需額外接線語義忠實、`portfolio.md#custom-statistics` 錨點存在；(3) 配置參數數字（8 圖表／4x2／`[0.50, 0.22, 0.16, 0.12]`）逐字相符。僅餘 3 個 🟢 級微幅改善項（括注密度、標題單複數、語域微差），無任何語義漂移或資訊損失。

### 機械驗證證據表

| # | 命令 | 結果 | 判定 |
|---|------|------|------|
| 1 | `git hash-object docs/concepts/visualization.md` | `0119b179abcd31781d8bef974121de559da5c419` ＝ ZH 檔頭宣稱（行 4） | PASS |
| 2 | `git show 55c0e82053:docs/concepts/visualization.md \| git hash-object --stdin` | 同 hash——對齊 commit 與工作樹 EN 零 drift | PASS |
| 3 | `git cat-file -t 55c0e82053` | `commit` | PASS |
| 4 | `git status --porcelain docs/concepts/visualization.md` | 無輸出（EN 乾淨；ZH 未 commit 屬預期） | PASS |
| 5 | Python 抽取 fenced blocks＋逐塊 diff | EN 18 塊 / ZH 18 塊 / 18 全等（byte-exact，含 fence 標記） | PASS |
| 6 | Python 抽取 `:::` directive 序列 | 兩檔皆 `[':::note', ':::', ':::warning', ':::']` | PASS |
| 7 | Python 抽取標題序 | EN 44 / ZH 47（差＝導讀、正文、譯註三個 corpus 模板節）；其餘逐節同序 1:1 | PASS |
| 8 | Python 比對 inline code spans | EN 98 處全在 ZH；ZH 多 16 處全位於導讀／譯註 | PASS |
| 9 | Python 表格／bullets 統計 | 兩檔 3 表、列數 [10,5,9] 一致；bullets 26 vs 29（+3＝譯註） | PASS |
| 10 | `rg -n "帳戶報告重建\|重建" <ZH>` | 0 命中（exit 1＝掃描通過） | PASS |
| 11 | `rg -n "向後相容\|回溯相容\|backward" <ZH>` | 0 命中（頁用「相容性」277） | PASS |
| 12 | `rg -n "^>" <ZH>` | 僅行 3-5 檔頭 blockquote；月報酬節（迄 226）與 tearsheet 整合節（迄 448）尾無殘留 | PASS |
| 13 | `rg -n "TODO\|TBD\|FIXME\|待補\|待譯\|占位" <ZH>` | 0 命中 | PASS |
| 14 | `rg -n "^#{1,4} " docs/concepts/portfolio.md` | `### Custom statistics` 在 :312 → `#custom-statistics` 錨點存在 | PASS |
| 15 | `rg -n "^#{1,4} .*[Hh]igh-[Ll]evel" docs/concepts/backtesting/apis-and-runs.md` | `## High-level API` 在 :91 → `#high-level-api` 錨點存在 | PASS |
| 16 | `ls` 七個連結目標 | glossary.md、README.md、reports.md、portfolio.md、backtesting/index.md、apis-and-runs.md、visualization.md 全存在 | PASS |
| 17 | `rg -n "http" <ZH>` | 0 命中（無對外 URL） | PASS |
| 18 | `rg -n "[Tt]earsheets" <ZH>` | 0 命中（行文一律單數） | PASS |
| 19 | `rg -n "4x2\|0\\.50, 0\\.22, 0\\.16, 0\\.12\|8 個圖表" <ZH>` | 命中 325-326，數字與 EN 328-329 逐字 | PASS |
| 20 | `git log -S "model.currencies" / -S "analysis.tearsheet" -- docs/concepts/visualization.md` | 深層 import 曾存在、於 f6fa306705 移除——譯註 621 歷史宣稱屬實 | PASS |

> **READ-ONLY 聲明**：本檢查僅讀取工作樹與 git 歷史，未修改任何頁面、glossary、README 或其他檔案；唯一寫入為本報告檔自身。working tree 其他頁面的並行未提交變更未檢查、未觸碰。
