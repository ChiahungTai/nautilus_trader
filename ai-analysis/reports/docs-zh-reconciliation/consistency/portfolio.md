# consistency 六維單檔檢查：concepts/portfolio.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/portfolio.md` | **評分**: 98/100

檢查基準：全文完整讀取（313 行，非 diff）；對照 EN 原文 `docs/concepts/portfolio.md`（412 行）；工單四項重點逐一機械驗證（權益公式四列表 ↔ Cash/Wallet 估值／保證金估值子節閉環、負價有效性 ↔ 四層價格後備、統計註冊語義 ↔ 自訂統計節呼應、會計語彙 ↔ accounting.md 成稿）；code block 機械全等比對；技術宣稱（import 路徑、四個 `calculate_from_*` 方法、`register_statistic`/`deregister_statistic`）逐項對照 Python 套件與 Rust 原始碼；譯註六項宣稱逐條查證；連結目標逐條解析。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- 對齊 commit `55c0e82053` 存在（`Release Rust crates 0.66.0 and Python package 2.0.0rc7`）。
- EN blob 宣稱 `9909e1c9…` 與實算一致：`git hash-object docs/concepts/portfolio.md` = `9909e1c93fd1eee544feef3a22520fafe22425af`，且 `git cat-file blob 55c0e82053:docs/concepts/portfolio.md | git hash-object --stdin` 同值——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- **code block 3/3 全等複核**：機械抽取兩檔全部 fenced code blocks（各 3 塊：單帳戶 `net_exposures` 範例、多帳戶範例、`TradeCount` 自訂統計範例），含 fence 標記逐塊 diff = 0——譯文未改動任何程式碼。
- 殘留掃描：`TODO|TBD|FIXME|待補|待譯|占位` 0 命中。

### 1. 自洽性 ✅

- **權益公式四列表 ↔ 子節閉環（工單重點 1）**：
  - Row 1「部位（position）標記價值，**受下方餘額例外約束**」（115）→ `#### Cash 與 Wallet 估值`（122）給出兩條件排除規則（餘額已持有該資產＋成本貨幣不同於基準貨幣；反向商品與未入帳資產保留）→ 124「`equity()` 與快照對每個非反向（inverse）基準資產只計一次」收口——表格宣稱的「例外」確有下文定義。
  - Row 3「帶號權利金（premium）標記價值＋**其餘部位（position）**的未實現損益（PnL）」（117）→ `#### 保證金估值`（130）「以權利金（premium）計價的金融商品（instrument）……其帶號標記價值代表資產或負債。期貨與永續合約……使用未實現損益（PnL）管線」——「帶號權利金標記」與「其餘部位走未實現 PnL」兩半均有落點。
  - Row 4「回報保證金→所有未平倉未實現 PnL」（118）↔ 128「回報帳戶使用 venue 餘額」＋ note（132-134）「venue 總計未正規化……回報帳戶的權益可能不同於 venue 權益」——語義閉合。
- **導讀宣稱逐一成立**（9）：「八個支援 `target_currency`」＝正文四對方法（23-26）＋「這八個方法」（28）；「權益公式按帳戶類型分四路」＝四列表；「四層價格後備」＝141-146 四項。
- **統計註冊語義跨節呼應（工單重點 3）**：Python 查詢邊界「唯讀門面……統計註冊是例外，因為它配置的是分析而非投資組合（portfolio）狀態」（213）↔ `register_statistic()` 加入統計／`deregister_statistic()` 移除（229、256）↔ 自訂統計節方法表第 4 列「僅 `PortfolioAnalyzer`」（242）↔ 正文「相對基準（benchmark）的結果來自 `PortfolioAnalyzer.get_performance_stats_returns_vs_benchmark()`」（235）↔ 「獨立的 `PortfolioAnalyzer` 保有自己的註冊，它們不會到達 `Portfolio`」（229）——註冊所有權與輸入類別分工全鏈一致。
- 語彙全篇統一（glossary 括注形 73 處）：投資組合（portfolio）／部位（position）／金融商品（instrument）／曝險（exposure）／損益（PnL）／基準貨幣（base currency）／成本貨幣（cost currency）／名目金額（notional）＝glossary 58-60、90-92、200；標記價格（mark price）＝glossary 93；逐日盯市（mark-to-market）＝glossary 223（明言不用「按市值評價」）；權利金／反向＝glossary 370。
- `stale_instruments`／`stale_currencies`／`unpriced_instruments` 三欄位在 152、166-170、195 三處用法一致；「缺價追蹤」節名（186）↔ 正文「追蹤器」↔ EN "Missing-price tracking"/"tracker" 映射穩定。

### 2. 矛盾性 ✅

- **負價/零價有效性 ↔ 價格後備（工單重點 2）**：允許負價清單（期貨、選擇權、期貨價差與選擇權價差、現貨商品（spot commodity））＋排除非權利金（premium）反向（inverse）商品（名目除以價格）＋報價側 ≤0 需伴隨非零量（150）＝EN 178-182 逐條對齊；與四層後備鏈「否則 `Portfolio` 會跳過該價格，轉向下一個來源」（150 末句）銜接無衝突；「若**四層**都取不到」（152）計數與 141-146 四項吻合。`use_mark_prices` 預設宣稱三處一致（80「啟用時」、143「=true（預設）」；EN 86/171 同構）。
- fail-closed 分工無矛盾：單值回 `None`／`realized_pnls` 等三方法拋 `RuntimeError`／`net_exposures` 回 `None`（66-68）↔ 引言「以整體為單位失敗，絕不回傳部分結果」（70-72）↔ 淨部位為零時全範圍查詢回 `{}`（72）。
- 權益 fail-loud 雙路（107：未知帳戶回 `{}`、已知帳戶估值失敗拋 `RuntimeError`）與貨幣轉換節的單值/集合分工屬不同方法群，無交叉矛盾。
- 譯註 311 宣稱查證屬實：accounting.md `### 投資組合（portfolio）層級查詢`（accounting.md:196）確以「權益公式、價格後備鏈、基準貨幣（base currency）轉換行為與僅警告一次的缺價追蹤器，見 [Portfolio 指南]」（accounting.md:221）指回本頁——兩頁分工宣稱雙向成立（accounting.md:124 亦指回）。
- 譯註 312 會計語彙宣稱逐項命中（工單重點 4，見第 5 維展開）。

### 3. 順序 ✅

- 章節與 EN 1:1 且順序一致：Currency conversion（Supported conversions → Single account → Multi-account → Calculation failures → Conversion price types → Exposure aggregation → Price overrides）→ Equity and mark-to-market（方法表 → Equity formula（`####` Cash and Wallet valuation、`####` Margin valuation）→ Price fallback → Base currency conversion → Snapshot valuation metadata → Automatic equity curve → Missing-price tracking → Venue and account scope → Python query boundary）→ Portfolio statistics（Custom statistics）→ Returns: position vs portfolio（Multi-currency accounts → Multi-account calculation）→ Related guides。EN 全部標題在譯文均存在、無跳級（`####` 均巢於 `###` 之下）。
- corpus 模板節（導讀／正文／譯註）位置與 sibling 一致；譯註→相關指南順序同 strategies.md 式（譯註位於相關指南之後）。
- 標題序微偏離 corpus 主流（見 🟢-2）：`# Portfolio（投資組合）` EN 在前，26 個 sibling 中 24 個用「中文（EN）」（快取（Cache）、訊息匯流排（Message Bus）等元件頁皆然），僅 Order Book（純 EN）與本頁例外。

### 4. 自包含 ✅

- 全部本地連結目標存在（逐項 `ls` 驗證）：`ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/concepts/portfolio.md`、`docs/concepts/accounting.md`、`docs/concepts/positions.md`、`docs/concepts/reports.md`、`docs/concepts/visualization.md`。
- accounting 連結（128）指向 `../../../docs/concepts/accounting.md`＝corpus 慣例（accounting.md:124/221/354 同式互指 EN 原文），非斷鏈。
- `:::` admonition 4 組成對（warning 74-76／note 132-134／tip 199-201／warning 264-266）＝EN 4 組 1:1。
- API 參考連結改寫（227，全檔唯一一條）為完整 `https://nautilustrader.io/docs/python-api-latest/analysis.html`，譯註 309 明文宣示理由（站內相對前綴在譯文位置無法解析）＋承繼 execution.md／strategies.md 慣例——strategies.md 譯註 988 同宣稱，跨頁一致。

### 5. 精準度 ✅

逐項對照原始碼驗證，全部吻合：

- **code block 3/3 與 EN 逐字全等**（機械 diff 0）。
- 算例（273）：「100,000 美元帳戶獲利 900 美元，當天約回報 0.9%」＝EN 370-371；900/100000 = 0.9%，算術正確，「約」忠實映射 "roughly"。
- API 名逐字：方法表五簽名（`mark_values(venue, account_id)` 等）＝EN；預設集 `WinRate`/`ProfitFactor`/`SharpeRatio`/`LongRatio`（227）；`stats_pnls`/`stats_returns`/`stats_general`/`returns_series`/`run_analysis=true`/`PORTFOLIO PERFORMANCE`（231）；config 預設值宣稱（`convert_to_account_base_currency=true`、`use_mark_prices=true`、`equity_curve=true`、`bar_updates=true`、`calculate_account_state=true`）與 EN 全等。
- 對照原始碼：`from nautilus_trader.analysis import PortfolioStatistic`——套件存在於 `python/nautilus_trader/analysis/`，類別定義 `statistic.py:29`；方法表四列 `calculate_from_returns`/`calculate_from_realized_pnls`/`calculate_from_positions`/`calculate_from_returns_with_benchmark` 全部存在（`statistic.py:64/80/96/112`），且 `calculate_from_realized_pnls(self, realized_pnls: list[float]) -> float | None` 與 code sample 簽名逐字一致；`Portfolio.register_statistic`/`deregister_statistic` 存在（`crates/portfolio/src/portfolio.rs:2228/2236`）。
- **譯註 312 會計語彙宣稱逐項命中 accounting.md 成稿（工單重點 4）**：計算保證金（accounting.md:135、241）／回報保證金（241）／鎖定餘額（32、59、120）／「在該 venue 底下恰好發行一個帳戶」（accounting.md:203 vs 本頁 207 近逐字同構）——四項全部一致，無同義異形。
- 譯註 313「頂層 import、無 v1 `nautilus_trader.(model|common).` 殘留」由 code block 3/3 全等直接成立（EN 範例即頂層 import）。
- 譯註 310「MTM 保留」屬實：EN 117/119/207 用 "MTM"，譯文 99/101/164 對應保留。

### 6. Signal/Noise ✅

- 譯註（306-313）為本頁最高 signal 區塊：記錄元件名/泛指雙用法規則、連結改寫理由與慣例承繼、MTM 保留理由、與 accounting.md 的分工邊界、語彙對齊宣稱（六項中五項經本次機械查證屬實）、import 無 v1 殘留宣稱——可驗證且已驗證，正是 encoder-philosophy 定義的 high signal。
- 導讀（9）提供全頁結構索引與跨頁分工（accounting／positions／visualization/reports），corpus 模板節。
- EN 金句 blockquote（70、275）＝corpus「金句 blockquote」慣例（strategies 報告同判）；70 行為「升格金句＋隨行全譯」變體（positions.md:16 同式），275 行為「原文引言保留」式（strategies.md:74 同式）——兩式細節見 🟢-1。
- API 表／方法群／config 清單為 EN 參考文件固有內容的忠實翻譯，非譯文引入的 noise。

### 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | S-N／自洽 | 275 | EN 引言「Portfolio returns require…」未附中文翻譯，而同檔 70 行另一引言採「EN 引言＋隨行中文」雙語式——同檔兩式並存。內容已於 292 行（多貨幣帳戶節，EN 源頭即重複該句）完整翻出，無資訊損失；兩式在 corpus 皆有先例（strategies.md 純保留式／positions.md:16 雙語式），僅為檔內模式不一 |
| 🟢 | 順序 | 1 | 標題「Portfolio（投資組合）」EN 在前，偏離 24/26 sibling「中文（EN）」主流（元件頁如快取（Cache）、訊息匯流排（Message Bus）皆中文在前）；譯註 308 元件名保留規則可辯護（解釋拉丁字母保留，未交代語序選擇） |
| 🟢 | 精準度 | 256 | 「`Portfolio.deregister_statistic()` 依名稱移除一個統計」忠實映射 EN 與 Rust docstring 語義（"Removes the statistic matching `statistic` by name"，`portfolio.rs:2235`），但實際簽名收 `&Statistic` 實例（`portfolio.rs:2236`）而非名稱字串——讀者可能誤讀為傳名稱；屬 EN 源頭表述，非譯文引入 |

無 🔴、無 🟡。

### 改善建議

1. 275 行 EN 引言後補一行中文翻譯（同 70-72 式），或統一全檔為純保留式並在譯註宣示——消除同檔兩式並存。
2. 標題改「投資組合（Portfolio）」對齊 corpus 主流，或在譯註 308 補一句語序選擇理由。
3. upstream 回饋：EN `deregister_statistic` 描述可考慮明示「傳入統計實例、按名稱匹配」，消除「by name」的傳參歧義。

### 結論

工單四項重點全數通過：權益公式四列表與 Cash/Wallet 估值、保證金估值子節閉環自洽（重點 1）；負價/零價有效性與四層價格後備規則一致無衝突（重點 2）；統計註冊新語義與自訂統計節（方法表＋code sample＋warning）跨節呼應（重點 3）；會計語彙與 accounting.md 成稿逐項一致（重點 4）。對齊宣稱（commit＋blob）零 drift，code block 3/3 逐字全等，譯註宣稱查證屬實。僅餘 3 個 🟢 級微幅改善項。
