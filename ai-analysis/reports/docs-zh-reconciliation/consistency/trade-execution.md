# 文檔品質檢查報告 — trade-execution.md（concepts/backtesting）

**檔案**: `ai-analysis/docs-zh/concepts/backtesting/trade-execution.md`（245 行，working tree 未 commit 版本）
**基準**: EN `docs/concepts/backtesting/trade-execution.md`（233 行，blob `567c25b4c06207caf052d2592e0122d9f2b0225d`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔＋R5 獨立對照（gate 第 7 項）
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 4；機械驗證全綠，R5 六項全 pass）

## 檢查基準

whole-document 逐段對照（非僅 diff hunk）：EN 233 行全讀、ZH 245 行全讀、HEAD 舊版 176 行全讀（殘留掃描的舊形判定基準）。跨頁對照：`execution-flow.md`（結算點/命令時序）、`fill-prices-and-matching.md`（消耗語義）、`order_book.md`（book 語彙）。術語對照 `ai-analysis/glossary.md`。crates 取證見 R5-6。

## 第 0 節：對齊宣稱機械驗證

| 宣稱 | 驗證 | 結果 |
| --- | --- | --- |
| 檔頭 EN blob `567c25b4c06207caf052d2592e0122d9f2b0225d` | `git hash-object docs/concepts/backtesting/trade-execution.md` → `567c25b4c06207caf052d2592e0122d9f2b0225d` | **相等** → EN 新鮮 |
| 對齊 ref `55c0e82053` | `git rev-parse 55c0e82053:docs/concepts/backtesting/trade-execution.md` → 同 blob | **ref == worktree 逐字相同** |
| EN 檔乾淨 | `git status --porcelain docs/concepts/backtesting/trade-execution.md` → 無輸出 | **乾淨** |
| ZH 檔狀態 | `git status --porcelain` → ` M ai-analysis/docs-zh/concepts/backtesting/trade-execution.md`（未 commit，工單宣告的正常狀態） | 符合預期 |
| 變更量（receipt §8：97 insertions／29 deletions） | `git diff --stat HEAD -- <ZH 檔>` → 97 insertions／29 deletions | **相符** |

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| code blocks byte diff | 自寫腳本（`.agent-tmp/te_compare.py`）抽取兩檔 fenced blocks 逐一 byte 比對 | **3/3 IDENTICAL**（python/python；589/589、429/429、637/637 bytes）——復驗 writer「3/3 IDENTICAL」宣稱屬實；含 `MakerTakerFeeModel`、`Decimal("0.001")`、`Money.from_str("10_000 USDT")` 逐位元組 |
| inline code token | 同腳本：EN 全部 `` `token` `` 在 ZH 搜尋 | **18/18，missing none**（`trade_execution`、`queue_position`、`liquidity_consumption`、`min(order.leaves_qty, trade.size)`、`F_SNAPSHOT`、`F_LAST`、`BookDepth`、`LastPrice`、`NO_AGGRESSOR`、`SandboxExecutionClientConfig` 等） |
| 數字 | 同腳本：EN 數字 literal 在 ZH 搜尋 | **13/13，missing none**（100_000、10_000、0.001、100.00、100.05、100/50/80/20/30/10 單位例） |
| 標題對位 | 同腳本：`^#{2,4} `（略過 code fence 與導讀/正文/譯註包裹層） | **11/11 H2/H3 同序同級**；`Sandbox 配置`（ZH L147）＝EN `Sandbox configuration`（EN L140）插位正確（Queue position tracking 首個 H3） |
| directive 序列 | 同腳本：`:::` 行 | **1/1 同序同位**：`:::warning[未知的主動方（aggressor side）]`（ZH L234）＝`:::warning[Unknown aggressor side]`（EN L229），閉合 `:::` 成對 |
| 重複括注 artifact | 同腳本：`（X）（X）` 圖式全掃 | **0 hits**——HEAD 4 處（「（order）（order）」×3：aggressor/Combining/Limitations＋「（top of book）（top of book）」×1）全清，receipt §6 宣稱復驗屬實 |
| 舊語義殘留 | `rg`＋腳本：本檔掃 HEAD 舊形 | **全 0 命中**：intro 舊句「不讓它們觸發撮合」／「不觸發撮合」、單段停用行為舊形（「不會執行委託」「維護工作」「追蹤停損的觸發」）、aggressor 舊兩具體例句形（「提供證據，而不是」）、舊 blockquote（`A trade with aggressor side`）、「只是資料」、「檔位」——均 0；「觸發撮合」唯一 1 筆＝L12 正向句（＝EN "trigger matching by default"），屬 EN 現行語義 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（312 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1830 links all resolve） |
| 相對路徑 | `ls` 逐一 | `ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/concepts/backtesting/trade-execution.md` 皆存在（`../../../`×2、`../../../../`×1 解析正確）；譯註指名的 `fill-prices-and-matching.md`、`fill-models.md` 存在 |
| 對外 URL | 全頁掃 | **0 個**（無外連，免 curl） |
| glossary 收詞 | `rg "budget\|rebase\|重定基準\|預算" glossary.md` | exit 1＝**未收**——receipt §3「新術語待辦」屬實；本頁 trade budget／rebase 各 3 處全括注補償 |

## 檢查結果

### 1. 自洽性 ✅

- **層級語彙貫穿一致**：全頁 8 處「層級」（book 層級 L71/118/197、兩側層級 L61、新層級 L212、價位層級 L49）零變體；「檔位」0 命中。與同群 `fill-prices-and-matching.md`（層級 11 處）一致；與 glossary C 表 L403「檔位（book level）」及 `order_book.md`（檔位 8 處）的 corpus 分歧為已知項，記 🟢-1 備裁決。
- **trade budget／rebase 詞形一致**：「L1 trade 預算（trade budget）」3 處（L8 導讀、L80 正文、L244 譯註）、「重定基準（rebase）」3 處（L8、L199、L202）全括注，正文與譯註語義互相印證（耗盡不退回 book 流動性＝L82 與 L244 同義複述）。
- **maker/taker、顯示量（displayed size）、佇列位置（queue position）、掛單（resting order）**：glossary B 詞族（L139/141/142/143）用法統一；「掛著的 BUY/SELL 委託（order）」為 EN "resting BUY/SELL orders" 的描述性變體，與 B 詞「掛單（resting order）」並存（EN 自身兩式），term_gate 綠，記 🟢-2。
- **L1/L2/L3 標識一致**：`BookType.L1_MBP`／`L2_MBP` code 形態、「L1 資料」「L2 或 L3 資料」語式全頁統一。

### 2. 矛盾性 ✅

- **停用行為兩分支互斥正確**（ZH L46-51＝EN L34-39）：L1 分支「更新 book、跳過撮合與維護」與 L2/L3 分支「推進 `LastPrice`、觸發 `LastPrice` 停損單、執行維護」條件（book 類型）與後果未互換；intro「不視為**普通**掛單的執行流動性」限定詞在位，與 L2/L3 仍可觸發停損單不矛盾（停損單非普通掛單）。crates 佐證：`crates/execution/src/matching_engine/mod.rs:2386-2402` `if !self.config.trade_execution` 內 L1 路徑 set_bid/ask_raw from book 後 return，else 路徑 `iterate_with_mode(..., OrderMatchMode::LastPriceStopTriggers)`——兩分支後果與文檔逐義對應。
- **Fill determination 分支完備**：L1（trade 量優先、maker 限價、taker 兩條件）、L2/L3（交叉層級、限價後備）、量上限 `min(...)`、`liquidity_consumption` True/False 兩值、L1 預算段——窮盡 EN 全部分支，無混用（L1「即使 book 含該價仍用 trade 量」與 L2/L3「對交叉層級成交」相反取徑各自在位）。
- **頁內其他**：Trade-driven matching（暫態移動）與 Matching-state restoration（迭代後還原）銜接一致；Aggressor 三 bullets（對側可成交）與末句否定概括（同側無證據）互補不矛盾；譯註 L243 對兩分支的複述與正文一致。
- **跨頁**：`fill-prices-and-matching.md` L164-167（trade 驅動成交共享量、L2/L3 觸發 trade 已消耗顯示深度）與本頁 L77-78、L119-120 語義一致；`execution-flow.md` 結算點（settlement point）語彙與本頁「撮合輪與結算輪」（matching and settlement passes）相容（同一主迴圈三階段的不同切面，非衝突）；`order_book.md` 語彙分歧見 🟢-1。未發現任何跨頁矛盾。

### 3. 順序（對照 EN）✅

正文 11 個 H2/H3 與 EN 完全同序同級（機械比對）：Trade-driven matching→Fill determination→Matching-state restoration→Aggressor sides→Combining book and trade data→Queue position tracking→**Sandbox configuration**→Queue lifecycle→Book changes→L1 queue tracking→Limitations。EN 新增的 `Sandbox configuration` 節插位正確（Queue position tracking 首個 H3，ZH L147＝EN L140）。`:::` warning directive 1 組同序同位（Limitations 之後、文末）。導讀/正文/譯註為 corpus 包裹層，非偏差。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等且 ref==worktree（新鮮）；本頁 3 個相對連結（EN 原文、glossary、目錄）目標全存在；譯註指名的 fill-prices-and-matching／fill-models 兩頁存在（純文字指名非連結，無錨點需求）；本頁無對外 URL、無同頁錨點；corpus link_check 1830 連結全解析。

### 5. 內容精準度 ✅

- **3/3 code blocks 與 EN 逐位元組一致**（589/429/637 bytes；含新增 `Decimal` import、`MakerTakerFeeModel(maker_rate, taker_rate)`、sandbox `Venue("BINANCE")`＋`liquidity_consumption=True`）。
- **數字 13/13 零缺失**：100_000 USD、10_000 USDT、0/0.001 費率、100.00→100.05 例、佇列例 100/50/80→20/30→10。
- **API 名逐字**：`BacktestVenueConfig`、`SandboxExecutionClientConfig`、`OmsType.NETTING`、`AccountType.CASH`/`MARGIN`、`BookType.L1_MBP`/`L2_MBP`、`LastPrice`、`GTD`、`LIMIT`、`BBO`、`F_SNAPSHOT`、`F_LAST`、`BookDepth`——18 token 機械比對 none missing。
- **C 類語義要點無窄化**：「不視為**普通**掛單的執行流動性」（L18，ordinary 限定詞在位）；「**已啟用的** GTD 到期」（L51，enabled 非「啟用」動作）；L1 預算「一旦耗盡，L1 的成交（fill）**不會退回**使用 book 流動性」（L82，否定詞在位）；例子「**在 L2 或 L3 資料下**」限定（L84）。

### 6. Signal/Noise Ratio ✅

High signal 充分且落地：停用行為兩分支、L1 top-of-book 更新語義、fill 判定 L1/L2-L3 分支＋L1 預算、還原三基準、aggressor 否定概括、快照重定基準（rebase）與 `F_SNAPSHOT`/`F_LAST` 批次、sandbox 配置——全與 EN 對位。 導讀已補「停用行為／L1 預算／sandbox 配置／快照 rebase」四要點；譯註 4 條皆為決策記錄（分支分裂、NO_AGGRESSOR 樂觀偏差含 EN 遷入 warning 記事、三控制正交含 L1 預算關係）。L15-16 intro EN 引文塊為 corpus 既有慣例（HEAD L15-16 已存在、order-book 報告同構先例）；aggressor 節舊 EN 引文塊已隨原句刪除（殘留 0）。

## R5 獨立對照（receipt §C 要點逐項對 EN 複核，不抄 receipt 結論）

| # | 要點 | 對 EN 驗證 | 結果 |
| --- | --- | --- | --- |
| R5-1 | intro：`trade_execution=False`＝「不視為普通掛單的執行流動性」 | ZH L18-19＝EN L6-7：「而不把它們視為**普通**掛單（resting order）的執行流動性」——ordinary 限定詞在位；舊句「不讓它們觸發撮合」0 殘留 | **pass** |
| R5-2 | 停用行為 L1 與 L2/L3 兩分支不可互換 | ZH L46-51＝EN L34-39：L1「更新 L1 book，但跳過撮合與維護＋稍後 quote/bar 驅動」；L2/L3「推進 `LastPrice`＋對所有觸發類型執行追蹤停損維護＋可觸發 `LastPrice` 停損單（stop order）對既有 book 流動性成交（fill）＋不撮合掛著限價＋不觸發其他觸發類型停損＋執行**已啟用的** GTD 與金融商品（instrument）到期檢查」——條件（book 類型）與後果均未互換；crates 佐證 `matching_engine/mod.rs:2386-2402` 兩分支實碼對應 | **pass** |
| R5-3 | Trade-driven matching：L1 更新 top-of-book 兩側層級、L2/L3 不變 | ZH L61-62＝EN L49-50：「L1 trade 會把模擬的最佳報價層（top of book）**兩側層級**，更新為該 trade 的價格與數量。L2 與 L3 的深度 book 保持不變。只有撮合核心的暫態 bid、ask 與 last 價格…移動」 | **pass** |
| R5-4 | Fill determination 整節（L1/L2-L3 分支、maker/taker 限價規則、L1 trade budget 新段、例子限 L2/L3） | ZH L68-85＝EN L56-75：L1 用 trade 量（即使 book 含該價）＋maker 以限價成交＋taker 滿足限價用 trade 價/不滿足保留限價後備三條件俱全；L2/L3 交叉層級＋未表達時限價後備；上限 `min(order.leaves_qty, trade.size)` 逐字；`liquidity_consumption` 兩 bullets；**L1 trade 預算段**四要件（每筆新預算含同價同量連續 trade、兩側限價成交、跨撮合輪與結算輪、耗盡不退回 book 流動性）；例子限定「在 L2 或 L3 資料下」 | **pass** |
| R5-5 | Aggressor sides 末句＋舊例/舊 blockquote 零殘留 | ZH L107＝EN L99：「已知的主動方（aggressor side），不為**同側**的被動（passive）委託（order）提供證據」；舊兩具體例句形（「提供證據，而不是」）與舊 blockquote（`A trade with aggressor side`）掃描 0 命中 | **pass** |
| R5-6 | crates 取證 | ①`crates/execution/src/matching_engine/config.rs:33` `pub trade_execution: bool`（旗標實存）；②`crates/execution/src/matching_engine/mod.rs:2386` `if !self.config.trade_execution`——L1_MBP 分支自 book 回填 bid/ask 後 return（＝文檔「跳過撮合與維護」），else 分支 `iterate_with_mode(..., OrderMatchMode::LastPriceStopTriggers)`（＝文檔「推進 LastPrice＋觸發 LastPrice 停損＋維護」），doc comment L2340-2347 與 EN 文檔段落逐義對應；③`crates/adapters/sandbox/src/python/config.rs:41` pyo3 signature 含 `trade_execution=true, queue_position=false, liquidity_consumption=false`（sandbox 旗標與預設實存） | **pass** |

**R5 彙總：6/6 項全 pass**。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 語彙分歧（已知，備裁決） | 全頁 vs glossary L403、order_book.md | 「層級」與 glossary C 表「檔位（book level）」及 order_book.md（檔位 8 處）分歧——本頁依回測群（fill-prices-and-matching 11 處＋本頁 8 處）同群慣例用「層級」，頁內用形一致；維持 receipt §3 模板反饋，待 glossary owner 裁決 corpus 統一向。無動作 |
| 🟢 | 詞形變體（合規） | L57-58/L103/L116 vs L8/L13/L18 | "resting order" 兩式並存：B 詞「掛單（resting order）」於首現/導讀，描述式「掛著的 BUY/SELL 委託（order）」於列點——EN 自身 resting orders/resting BUY orders 兩式，term_gate 綠。無動作 |
| 🟢 | 譯註措辭歧義（輕微） | L241（譯註 bullet 1） | 「方向不匹配的 trade 不觸發對側成交（fill）」的「對側」讀向略歧（易誤讀為「不成交對側」）；語義上與新 EN 末句（同側無證據）相容，且係自 HEAD 舊譯註精簡保留（已刪「只是資料」舊 echo）。可選改善見建議 2 |
| 🟢 | EN 原句指代歧義（忠實鏡像，上游層面） | L150 vs crates | 「預設保持關閉」＝EN "defaults stay off"——crates 實況 `trade_execution=true` 為 sandbox pyo3 預設，「保持關閉」實指新暴露的 `queue_position`/`liquidity_consumption`（＝false）；ZH 忠實鏡像 EN 指代，非譯 defect，列供上游澄清參考 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （可選）L241 譯註改寫為「同側的 trade 不為該側掛單提供成交（fill）證據」之類明確指向，消除「對側」歧義；單點編輯，本檢查唯讀不代改。
3. （看板）🟢-1 層級/檔位 corpus 裁決維持 receipt §3 反饋管道；本頁無動作。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告一檔；未修改任何頁面、glossary、README；未 commit。檢查用暫存輸出（`.agent-tmp/`：比對腳本、輸出重導、ZH HEAD 快照）已清理（僅清本工單所建檔案，並行工單暫存未動）；working tree 其他頁的並行未提交變更未檢查未觸碰。EN blob 驗證為當前值（ref `55c0e82053` == worktree == 檔頭宣稱，三相一致），若上游 `docs/concepts/backtesting/trade-execution.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋：blob 三方一致、code block 逐位元組（3/3）、inline token 18/18、數字 13/13、標題 11/11 與 directive 對位、重複括注與舊語義殘留全掃（含 work order 指名的三類舊形）、term_gate/link_check 兩 corpus gate、相對路徑解析、glossary 收詞查證、crates 三點取證；R5 六項全部直接對 EN 原文（及 crates 實碼）複核，未引用 receipt 結論作為證據。回測引擎執行期行為（L1/L2-L3 分支實跑）未執行——屬測試套件範疇，本檢查以文檔對 EN 的一致性＋crates 原始碼靜態取證為界。
