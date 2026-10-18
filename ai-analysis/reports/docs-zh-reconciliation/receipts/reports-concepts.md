# Receipt：concepts/reports.md（W2a 單頁）

> 工單：docs-zh 對齊——單頁 · 2026-10-18
> 對照組：`docs/concepts/reports.md` @ `1c9513641e` → `55c0e82053`（`git diff 1c9513641e..55c0e82053`，53 insertions／56 deletions，共 109 行 drift）
> 譯文：`ai-analysis/docs-zh/concepts/reports.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: cc6e611baca2bf9353ede39fca940a432bd560da`

## 1. 逐節分類與處置（以頁面節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。本頁無 B 類（無新節）。

| # | 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 正文 intro（This guide explains…） | C（輕） | 重譯：句構由「類別提供的功能＋報表如何用於」改為「報表如何支援投資組合（portfolio）分析、損益（PnL）會計與回測執行後分析」三並列 |
| 2 | 總覽 | A | Every→Each 同義；zh「每個方法」涵蓋；金句 blockquote 引文同步 Every→Each |
| 3 | 可用報表 intro | C（輕） | 重譯：「提供數個靜態方法產生報表／回傳具特定欄位與索引的 DataFrame 便於分析」→「提供靜態方法回傳 DataFrame／每份報表各有自己的欄位與索引供分析使用」 |
| 4 | 委託（order）報表 | A | 「**Returns…:**」去粗體（zh 同步去粗體）；表內 U+2011→ASCII 連字符（zh 譯文無連字符，零影響） |
| 5 | 委託（order）成交（fill）報表 | C | 重譯節內兩句：加粗 **one row per order**（zh「**每筆委託（order）一列**」）；描述句由「…but filtered to…only. Note that…for easier analysis」重構為三謂語單句（zh 隨新句構重譯，`filled_qty > 0` 條件逐字保留）；「**Returns…:**」去粗體 |
| 6 | 成交（fill）報表 | A | 加粗 **one row per fill**；「**Returns…:**」去粗體；`; the report drops`→`. The report drops`（zh「；」→「。」）；U+2011 零影響 |
| 7 | 部位（position）報表 | C（輕） | 重譯尾段：EN 拆句（", so use"→". Use"；`; the report drops`→". The report drops"），zh 因果連詞「因此」隨之移除；金句 blockquote 引文同步拆句（引用範圍維持原跨度，至 "live positions."）；「**Returns…:**」去粗體 |
| 8 | 帳戶報表 | C | 表格 `account_type` 例舉值 **SPOT→CASH**（例舉值變更＝C 級）＋e.g.→for example（zh「如」→「例如」）；尾句`;`→`.`（zh 同步）；「**Returns…:**」去粗體；表宽重排零語義影響 |
| 9 | 損益（PnL）會計考量 intro | C | 重譯：「需要審慎考量多項因素」→「取決於部位（position）計算、幣別與快照」 |
| 10 | 基於部位（position）的損益（PnL） | C | **warning 整段重譯（本頁最高風險點）**：舊「PnL 計算取決於 OMS 類型；NETTING 快照保留歷史 PnL／HEDGING 不使用快照（唯一 ID 且永不重開）」→新「已平倉部位（position）以同一 ID 重開（reopen）時快照保留歷史損益（PnL），兩種 OMS 皆適用；**請在報表中納入快照**；重開（reopen）與翻轉（flip）行為見 Position snapshotting」——HEDGING 否定敘述全撤，與 positions.md 對齊後的新語義一致（positions receipt #13 同源變更）；OMS 全稱首現仍落在本 warning；bullet 群 EN 無 diff 沿用 |
| 11 | 多幣別會計 | A | `;see`→`. See`（zh「；見」→「。見」）；U+2011 零影響 |
| 12 | 快照考量 | A | every→each 同義（zh「每個」涵蓋），零改動 |
| 13 | 回測執行後分析／存取回測結果 | A | EN 無 diff，沿用 |
| 14 | 投資組合（portfolio）統計 | C | 重譯：**「恰好歸屬一個類別，由它消費的輸入決定」→「計入所有它有實作計算的類別」＋新句「自訂統計量可計入多個類別」**（唯一性否定→多重貢獻，語義反轉）；金句 blockquote 引文同步換新 |
| 15 | 視覺化 | A | via→through 同義（zh「透過」涵蓋）；安裝命令加 `--pre`（逐字同步） |
| 16 | 報表產生模式（即時交易（live trading）／績效分析） | A | EN 無 diff，沿用 |
| 17 | 與其他元件整合 | A | EN 無 diff，沿用 |
| 18 | 相關指南 | A | EN 無 diff，沿用 |
| 19 | （zh 專屬）導讀／譯註 | — | 導讀括注「`NETTING`／`HEDGING` OMS 的差異」隨 warning 語義更新為「同一 ID 重開（reopen）時快照保留歷史損益（PnL），兩種 OMS 皆適用」；譯註列舉值清單 `SPOT`→`CASH` |

統計：A 10 節（#2、4、6、11、12、13、15、16、17、18）｜B 0 節｜C 8 節（#1、3、5、7、8、9、10、14，其中 #1/3/5/7 為句構級輕重譯）。EN 全域 U+2011 連字符清理（4 處）不影響 zh 譯文（zh 原用 ASCII 或譯文中無該字符，實測 `rg \u2011` 零命中）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#10 warning（最高風險）**：① HEDGING 舊否定句「不使用快照、唯一 ID 且永不重開」必須整句移除——新語義兩種 OMS 皆適用，殘留任何「HEDGING 不用快照」表述即與 positions.md 新頁矛盾；② 條件是「**closed position** 以**同一 ID** 重開」——漏譯 "closed" 或 "under the same ID" 會把未平倉部位也納入；③ "Include snapshots" EN 加粗是指令強調，zh 須保留 **加粗**；尾句連結是新增（`#position-snapshotting`），「翻轉（flip）」沿 positions.md 詞對家族（glossary C 表 flip case 翻轉情境）。
- **#14 統計類別**：① 「恰好一個類別」的唯一性語義已撤——譯「恰好歸屬一個」即回歸舊義錯誤；② "contributes to the categories for which it implements a calculation" 是「有實作計算的每個類別都計入」，非「輸入決定歸屬」（舊機制描述已刪）；③ 新句「A custom statistic can contribute to more than one category」是對自訂統計量的明確許可，不可併入前句弱化。
- **#8 帳戶報表**：① 例舉值 **SPOT→CASH** 是 API 列舉變更非筆誤——`AccountType` 語義沿上游更新，逐字核對；② e.g.→for example 對應 zh「如」→「例如」（機械）；③ 表格僅重排欄寬，其餘儲存格逐字未動，勿順手改譯。
- **#5 委託（order）成交（fill）報表**：① 條件 `filled_qty > 0` 逐字保留（條件句）；② "filtered to executed orders" 是過濾不是排序；③ "one row per order" 加粗是指示重點，zh 粗體落在「每筆委託（order）一列」整段括注內。
- **#1/#3/#9 輕重譯**：① #1 三並列（投資組合（portfolio）分析／損益（PnL）會計／回測執行後分析）順序不可倒；② #3「各有自己的欄位與索引」勿譯回「特定欄位」（specific 已刪）；③ #9「取決於部位（position）計算、幣別與快照」三因子對應下文三小節，勿加「審慎考量」舊框架。
- **#7 部位（position）報表尾段**：① EN 拆句後 "so"（因此）移除——zh 因果連詞須跟著刪，否則原文沒有的因果殘留；② 「丟棄欄位清單」四個欄位名逐字保留；③ blockquote 引文與正文拆句同步，引用範圍維持原跨度。

## 3. 新術語待辦（glossary 未收；本頁首現已括注，禁自改 glossary）

**無**。本輪 diff 引入的用詞均已有詞對：重開（reopen）（B 表）、翻轉（flip）（C 表 flip case 翻轉情境家族，positions.md 先例括注）、快照／歸檔週期／帳戶狀態（C 表自然化）、CASH／MARGIN（列舉值保留原文）。

## 4. 待分流清單

**無**。EN 刪除的語句均屬語義替換而非移頁，已驗證去處：`git grep -n "snapshots are not used" 55c0e82053 -- docs/`、`"appears in exactly one category"`、`"never reopened"` 三者零命中——HEDGING 快照否定句與統計唯一性句是隨 positions.md 語義演進（見 positions receipt #13）與統計歸類機制變更的直接刪除，非移往他頁，譯文隨 C 類重譯移除，不入待分流。

## 5. 未涵蓋變更

**零**。53+/56− diff 的每個 hunk 均已逐節處置（§1 表 #1–#18 全覆蓋）；EN 新增句（warning 連結句、自訂統計量句、`--pre` 旗標）全數落地；無略過、無「只改 hash」段。

## 6. 驗證節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1830 link(s) all resolve`，exit=0（corpus 全綠，含本頁 warning 新增連結 `#position-snapshotting`）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，本頁 0 findings 硬要求達成）。
- 逐字核對：`uv pip install --pre "nautilus_trader[visualization]"`、`CASH、MARGIN`、`filled_qty > 0`、四個丟棄欄位名、`stats_*` 統計鍵——與 EN @55c0e82053 一致；`rg \u2011` 本頁零命中。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有大量並行修改（`git status --short`：`docs-zh/concepts/` 下 actors、adapters、architecture、backtesting/*、cache、continuous_futures、custom_data、events/index、instruments/index、options、order_book、orders/*、positions、rust、visualization、developer_guide/* 等約 20 檔，加 `ai-analysis/glossary.md`、`ai-analysis/scripts/term_gate.py`、`test_term_gate.py` 與多份 receipts/consistency 未追蹤檔）——本工單開始前即存在，皆非本工單所動。本工單僅改 `ai-analysis/docs-zh/concepts/reports.md`（開始時乾淨、無並行觸碰）＋本 receipt。§6 兩 gate 在此並行樹上實跑：link_check 1830 links 全綠、term_gate 312 B-pairs 0 findings——term_gate.py 與 glossary.md 當時的並行版本即為實跑版本，計數隨並行落地演進，以實跑為準。

## 8. 模板反饋

無新反饋。單頁 109 行 drift 全流程順暢；「EN 刪句是否有去處」沿用 `git grep <句子片段> <ref> -- docs/` 判定（本頁 §4 三句零命中）。
