# consistency 六維單檔檢查：cache.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/cache.md` | **評分**: 97/100

檢查基準：全文完整讀取（ZH 689 行、EN 732 行，非 diff）；對照 EN 原文 `git show 55c0e82053:docs/concepts/cache.md`（基底 `77ca77bd8d` 同時取出供「新增 vs 改名」判別）；28 個 code fence 以抽取腳本＋`diff -r` 逐位元組比對（28/28 相同，exit=0）；H2-H5 標題序列與 `:::` directive 序列以 fence 排除腳本機械比對（36:36、9:9）；5 處 EN echo blockquote 以 whitespace-normalized 子串比對；跨頁對照對象完整讀取——`ai-analysis/docs-zh/concepts/positions.md`（虛擬翻轉路由節）、`concepts/instruments/index.md`、`how_to/run_rust_backtest.md`、`concepts/message_bus.md`（funding gloss 慣例）、glossary 相關條目；語義取證讀 `crates/common/src/cache/mod.rs` 與 `crates/infrastructure/src/redis/` 實作；舊名／舊語義／U+2011 殘留掃描 rg 機械執行（輸出重導檔案再讀）。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `a27a9b1867f05d8daada3206edf3e53efc4caa`：`git hash-object docs/concepts/cache.md` 實算完全一致；`git status --porcelain docs/concepts/cache.md` 空（working tree EN 零變更，exit=0）——對齊以來 EN 零 drift，freshness 宣稱準確（indexed identity 對比，非 HEAD-only）。
- code block：28/28（mermaid×1、rust×3、bash×1、python×23）與 EN@55c0e82053 **逐位元組相同**（抽取後 `diff -r` exit=0、輸出 0 行）——含改名後的 `LiveExecutionEngineConfig` import/constructor、`nautilus database assign-account --account-id <ACCOUNT_ID> --trader-id <TRADER_ID>` bash block、`CacheConfig` 全參數 rust block。
- 舊語義殘留掃描（本檔 0 命中為過，三者皆過）：`rg 'LiveExecEngineConfig'` 0 命中（exit=1；新名 `LiveExecutionEngineConfig` 4 命中＝179/553/556/558，與 EN 4 處＝185/592/598/600 對位）；purge_instrument 舊範圍語義掃描（`每個 per-instrument|所有 per-instrument|不含收盤|不含 instrument close|不會保留已實現`）0 命中（exit=1）——對照舊 EN `77ca77bd8d:517-522` 舊形 "every per-instrument map…instrument status（無 and close、無暫態限定、無尾句）"，本檔 533/682 行均為新語義（暫態＋狀態與收盤＋保持索引尾句）；U+2011（`$'\u2011'`）0 命中（exit=1）。
- receipt（`reports/docs-zh-reconciliation/receipts/cache.md`）§5 機械核對宣稱複驗：`[1, 1_000_000]` 正文 1:1（ZH 91↔EN 92）＋ZH 導讀/譯註複述 2 處；`assign-account` EN=1／ZH=3（8 導讀、214 fence、679 譯註）；`nautilus database init` 正文 1:1（ZH 211↔EN 226）＋譯註 1 處——差額均為 zh 專屬層複述，與 receipt 記載一致。

### R5 獨立對照（receipt §C 類要點逐項複核，禁抄結論、自行對 EN 驗）

**1. Database configuration —— PASS（全部子項）**
- **instrument closes＝新增持久化類別（非改名）**：舊 EN `77ca77bd8d:127` 可恢復清單為 "general data, currencies, instruments, accounts, orders, and positions"（六項、無 closes、無獨立段落）；新 EN `55c0e82053:128-129` 插入 "instrument closes" 為 instruments 之後、accounts 之前的獨立成員，並新增獨立段（132-133）。ZH 123 行清單「一般資料、幣別、金融商品（instrument）、金融商品（instrument）收盤、帳戶、委託（order）與部位（position）」七項逐位對應、收盤為獨立項未併入商品——新增類別語義正確落地。
- **兩條件缺一不可**：ZH 127「**只要配置了**後備儲存（backing）資料庫，金融商品（instrument）收盤**就會持久化**」＝EN "persist **whenever** a backing database is configured"（非「啟動時」）；「`save_market_data` **不會約束**它們」＝"does not gate"（否定閘控，非反義的「不持久化」）；理由子句「恢復用的快照，而不是有界的市場資料歷史」在句。codebase 互證：`crates/common/src/cache/mod.rs:2299-2301` `add_instrument_close` 僅以 `if let Some(database)` 判定持久化、**無** `save_market_data` 檢查；對照同檔 `:2315-2318` `add_quote` 需 `self.config.save_market_data &&` 才寫入——兩條件與實作行為精確同構。
- **Postgres 兩清單成員逐項**：隔離清單 ZH 206「屬於自己的委託（order）、部位（position）、快照與帳戶」＋「以 trader 為鍵」＋「兩個 trader 可以重用相同的 client order 或 position ID」＝EN 218-219 四成員（orders/positions/snapshots/accounts）逐項；共用清單 ZH 208「幣別、金融商品（instrument）、金融商品（instrument）收盤、市場資料與一般資料」＝EN 221 五成員逐項；`flush_on_start` 只刪該 trader 資料列（207↔220）。互證：`crates/infrastructure/src/redis/queries.rs:302-304` 將 `GENERAL|CURRENCIES|INSTRUMENTS|INSTRUMENT_CLOSES|SYNTHETICS` 與 `ACCOUNTS|ORDERS|POSITIONS|SNAPSHOTS` 分列兩個 collection 處理群組，成員劃分與文件清單同構。
- **遷移順序**：ZH 211「**先**執行 `nautilus database init`，**再**將每個帳戶指派給其所屬的 trader」＝EN 226 "Run `nautilus database init`, then assign each account to its trader"；bash 命令逐位元組同（fence 08）。warning 前因（舊帳戶事件無所屬 trader、連線失敗、阻擋所有節點、錯誤列出受影響帳戶）四要素齊（211↔EN 224-226）。

**2. Targeted purges —— PASS（全部子項）**
- **刪除範圍雙限定詞**：ZH 533「及其**暫態** per-instrument map」＝EN 558 "its **transient** per-instrument maps"（非舊形 "every"）；清單內「金融商品（instrument）**狀態與收盤**」＝EN 559 "instrument status **and close**"。其餘成員（order book、quote、trade、標記/指數/資金費率價格、greeks、引用該商品的 bar）逐項對 EN 558-560。
- **新尾句**：ZH 533「已快取的委託（order）與部位（position）會保持索引，**直到被另行清除（purge）**，以保留歷史查詢與已實現損益（PnL）」＝EN 562-563 "remain indexed **until purged separately**, preserving historical queries and realized PnL"——未譯成「永久保留」，行為變更（商品清除不再清歷史）如實表達。codebase 互證：`crates/common/src/cache/mod.rs:1960-1975` `purge_instrument_inner` 移除範圍含 `instrument_statuses.remove`（1969）**與** `instrument_closes.remove`（1970）＝「狀態與收盤」；books/quotes/trades/prices/greeks/bars 全清，而 `self.orders`／`self.positions` 及其索引**不在移除清單**＝「保持索引」。
- **非終態六詞逐字**：ZH 533「initialized、submitted、accepted、emulated、released 與 inflight」＝EN 561-562 逐詞同序。codebase 互證：`mod.rs:1933-1945` 非終態 order guard＋`:1947-1958` 非 closed position guard（skip 行為）。

**3. Bar access `ts_event` 去重三 bullet＋Bulk purges HEDGING warning —— PASS**
- 三 bullet（ZH 250-252↔EN 267-272）逐點：時間 bar 同 `ts_event` 取代（較晚資料勝出）＋重疊請求重複不累積；非時間 bar（Renko 磚／成交量 bar）同戳全留＋含重疊請求重新交付者；內部請求聚合插入有序位置＋快取是唯一交付路徑。前導句（248「**每個 bar 型別內最新在前**」加粗＝EN 264 newest-first bold）、較新加入／較舊跳過但交付（248↔264-265）、quote/trade 同戳累積句（254↔274）全在。
- HEDGING warning（ZH 547-549↔EN 585-588）：保留 `HEDGING` 虛擬翻轉（virtual flip）已關閉來源部位（position）、期間條件（其委託（order）仍可能收到成交（fill））、後果兩支（移除路由所需歷史／引擎可能拒絕成交（fill））逐要素對位。

**4. crates/ 語義取證（一點，見上）**：`crates/common/src/cache/mod.rs:2296-2305`（`add_instrument_close`：`if let Some(database) = &self.database { database.add_instrument_close(&close)?; }`——無 `save_market_data` gate）對照 `:2315-2318`（`add_quote`：`if self.config.save_market_data && let Some(database)`）——EN 132-133／ZH 127 兩條件的實作層證據。

### 1. 自洽性 ✅

- **快取配置語彙**：`後備儲存（backing）`全形 B-pair 13 處用名單一（18、123、127、129、131、179、202、204、220、633、641 等），無「後端儲存／資料庫後端」等異形（rg 掃描僅 EN echo blockquote 命中英文原文，屬慣例）；`CacheConfig` 參數名（tick_capacity/bar_capacity/flush_on_start/buffer_interval_ms/save_market_data 等）prose 與 code 兩處一致。
- **清除（purge）家族**：定點清除（purge）／批次清除（purge）／即時交易（live trading）中的自動清除（purge）三節標題與正文語彙貫穿；六個 purge API 名（purge_order/purge_position/purge_instrument/purge_closed_orders/purge_closed_positions/purge_account_events）逐字無變體；guard 語義（活躍即拒絕／非終態即跳過）三方法各自表述且互相呼應（529「實體仍活躍時，每個方法都會拒絕」總起）。
- **容量範圍**：`[1, 1_000_000]` 三處（8 導讀、91 正文、678 譯註）字面一致且逐字對 EN 92；「每序列獨立、非合併總量」在 tip（91）、note（118）、譯註（678）三層口徑統一；預設 10,000（prose 91）與 rust block `tick_capacity: 10_000`／`bar_capacity: 10_000`（fence）一致；python 範例的 5_000 為自訂值非預設，與 EN 同構無矛盾。
- **instrument closes 新類別**：正文全形「金融商品（instrument）收盤」3 處（123、127、208）位置與清單成員關係一致（見 R5-1）；glossary.md:446 收錄形式完全同形。
- **三清單互斥性**（見第 2 節細判）：隔離清單 {委託（order）、部位（position）、快照、帳戶} ∩ 共用清單 {幣別、商品、商品收盤、市場資料、一般資料} ＝ ∅。

### 2. 矛盾性 ✅

- **三清單互斥性甄別**：①可恢復紀錄清單（123，七項）vs ②Postgres trader 隔離清單（206，四項）vs ③跨 trader 共用清單（208，五項）——②③互斥完備（②為 per-trader 讀寫域，③為全域共用域）；③含「市場資料」而①不含，由 123 行明說「啟動不會恢復有界的市場資料歷史」＋127 理由子句（恢復快照 vs 有界歷史）封閉解釋，非矛盾（EN 129-133 同構）；②含「快照」而①以「部位（position）」統攝——快照隨部位持久化語義，EN 218-221 同構鏡像。
- **bulk vs targeted 範圍**：定點＝單實體＋guard（529-533）；批次＝時間清掃＋buffer/lookback（541-545）；自動排程**僅**批次三方法（553-566 的六個 interval 參數）＋note 明說商品清除無自動迴圈（570-572）——分工互斥無重疊；`purge_account_events` 的 `0`＝全清（545↔EN 583）與前兩方法的 buffer 語義平行。
- **load_cache vs flush_on_start**（179）：恢復／清空為互斥配置二擇一，EN 184-189 同構，非矛盾。
- **跨頁（positions.md 虛擬翻轉）**：本頁 548「保留該翻轉已關閉的來源部位（position）……移除後續成交（fill）路由所需的歷史，並可能使引擎拒絕這些成交（fill）」與 positions.md:185「引擎從保留的委託（order）與部位（position）歷史推導目的地……當該歷史不完整或不明確時，引擎會拒絕成交（fill）」同一機制的兩面（保留建議↔缺失後果），互證不矛盾；positions.md:183「虛擬部位（position）翻轉（virtual flip）……在快取中保留原始已關閉部位（position）」與本頁 warning 前提（來源部位在快取中已關閉）銜接一致；兩頁共用 glossary:448「虛擬翻轉（virtual flip）」。
- **跨頁（instruments/index.md 收盤）**：EN `docs/concepts/instruments/index.md` `rg -i close` 0 命中——該頁無收盤敘述，無矛盾面；ZH 該頁 226/230 的商品快取查找敘述（提交委託（order）前中央快取必須已有商品定義）與本頁 536 purge warning（清除他件依賴的商品→查找失敗）互補同向。
- **跨頁（backtesting 頁）**：concepts 無 backtesting 頁（fd 僅 `how_to/run_rust_backtest.md`，該頁 `rg '快取|Cache'` 0 命中）——無快取語義接觸面，無矛盾可生；`CacheConfig` 全 corpus 僅 cache.md（EN/ZH）與 configure_live_trading.md（EN）提及，後者 purge 語彙與本頁出自同源。

### 3. 順序 ✅

- EN 全部 36 個內容標題（H1＋H2×5＋H3×13＋H4×15＋H5×6 依 fence 排除腳本枚舉）在本頁 **1:1 且順序完全一致**（機械比對 36:36，逐位對照含層級）：# Cache→# 快取（Cache）、How caching works→快取的運作方式、Basic example→基本範例、Configuration→配置、Configuration options→配置選項、Database configuration→資料庫配置、Using the cache→使用快取、Accessing market data→存取市場資料、Bar access→bar 存取、Quote ticks→quote tick、Trade ticks→trade tick、Order book→order book、Price access→價格存取、Bar types→bar 型別、Simple example→簡單範例、Trading objects→交易物件、Orders→委託（order）（三 H5）、Positions→部位（position）（三 H5）、Accounts→帳戶、Instruments→金融商品（instrument）、Purging cached data→清除（purge）快取資料、Targeted/Bulk/Automatic purges→定點／批次／即時交易（live trading）中的自動清除（purge）、Custom data→自訂資料、Basic storage and retrieval→基本儲存與取回、Best practices→最佳實務與常見問題、Cache vs. portfolio／Cache vs. strategy variables→快取與 Portfolio 的使用區別／快取與 strategy 變數、Related guides→相關指南。無跳級、無缺漏。
- `:::` directive 序列 9:9 pairwise 全同（paste 比對 exit=0）：tip→note→warning→warning→warning→warning→warning→note→warning（EN 89/119/184/223/235/565/585/616/638 ↔ ZH 90/117/178/210/219/535/547/570/588）。
- ZH 增設節位置與 sibling 頁模板一致：導讀（6）、正文（10）、譯註（676，倒數第二 H2）。

### 4. 自包含 ✅

- 相對路徑全數解析：檔頭 `../../glossary.md`／`../../README.md`（→ `ai-analysis/glossary.md`／`ai-analysis/README.md`，自 `concepts/` 上兩層，實存驗證）；正文與相關指南全部指向 `../../../docs/...` EN 路徑（concepts/architecture.md、concepts/message_bus.md、how_to/configure_live_trading.md、concepts/data/、concepts/strategies.md、concepts/reports.md），逐一 ls 實存。
- 錨點 3 條目標實存：`#data-flow-life-of-a-quote-tick`（→ EN architecture.md:168 `#### Data flow: life of a quote tick`）、`#environment-contexts`（→ architecture.md:148）、`#cache-database-configuration`（→ configure_live_trading.md:95）。
- corpus link gate 重跑：`link_check.py` → `[OK] 1823 link(s) all resolve`，exit=0（與 receipt §6 記載計數一致）。
- 對外 URL：本頁 0 條（全部連結為 repo 相對路徑），無完整性風險面。
- 讀者無需外部資訊即可理解：三清單、兩條件、purge 範圍、遷移順序均在本頁或明確連結的 EN 頁閉環。

### 5. 精準度 ✅

- **code block 逐位元組**：28/28 相同（第 0 節）；bash 命令 `nautilus database assign-account --account-id <ACCOUNT_ID> --trader-id <TRADER_ID>` 與 prose `nautilus database init`（211↔EN 226）逐字。
- **數字**：`[1, 1_000_000]` 正文 1:1 逐字；10,000（prose 91↔EN 90）／10_000、5_000（fence）／`BINANCE-001`（504↔EN 525）／buffer 60、interval 15（fence）全同；bar 容量 tip 的「至多」＝EN "up to"。
- **API/config 名**：prose 側 `LiveNodeBuilder.with_cache_database_factory`（182↔EN 191）、`RedisCacheConfig`／`PostgresCacheConfig`（129、202↔EN 136、212-214）、`nautilus_trader.infrastructure`（202↔EN 214）、`load_state`／`save_state`（202↔EN 213）、`LiveExecutionEngineConfig.load_cache`／`CacheConfig.flush_on_start`／`CacheConfig.buffer_interval_ms`（179、220↔EN 185、187、237）、`account_for_venue`／`account_id`（504↔EN 525）逐一逐字對 EN；fence 內參數名由逐位元組比對覆蓋。
- **非終態六詞**（533↔EN 561-562）逐字（R5-2）。
- **EN echo blockquote ×5**（24-25、125、133-135、229、628）：whitespace-normalized 全文子串比對 **5/5 MATCH**——含 EN 加粗（**when the engine processes an event**／**most recent entry sits at index 0**）與新段落 echo（Startup does not restore…／A backing is a recovery mechanism…），echo 已隨 EN 更新，receipt §1 各節「echo 同步」宣稱複驗屬實。
- **譯註宣稱逐條核實**：678 容量（三處正文依據在）、679 backing（清單/兩條件/隔離與共用清單/遷移順序各依據在）、680 bar 去重（250-252）、681 venue 查找（504）、682 purge_instrument（533、548、570）、683 v1 import 殘留——機械驗證本頁全部 import 為兩段淺層（`from nautilus_trader.config/common/infrastructure/live/model/trading import ...`＋`import json`），無 `nautilus_trader.<pkg>.<module>` 深層 import，宣稱屬實。
- 導讀（8）六個新增主題宣稱（容量範圍、Postgres trader 範圍＋assign-account 遷移、bar `ts_event` 去重、venue 唯一查找、HEDGING 保留、load_cache/flush_on_start 對比）逐一有正文對應段落，無虛指。

### 6. Signal/Noise ✅

- High Signal 充分：本頁承載不可從 API 簽名推得的行為契約——restore 範圍的排除項（有界歷史/執行中行程）、instrument closes 的持久化條件與不受 `save_market_data` 約束的原因、Postgres 兩清單與 ID 重用語義、遷移 fail-closed（連線失敗阻擋全部節點）、purge guard 與「保持索引」行為變更、bar 去重三路徑、venue 查找唯一性、dispose 沖刷緩衝——全為 high signal，譯文未稀釋。
- 導讀一段完成全頁定位且與節構逐項映射（見第 5 節）；「單一讀取面」為忠實 synthesis（EN "central in-memory store…use it to read"），無過度引申。
- Low Noise 控制良好：code block 為 EN 逐字鏡像（diff exit=0）；EN echo ×5 為 corpus 成文慣例（positions.md 17/214-216/427-428 同款）；譯註六條皆可稽核且本檔逐一核實屬實；無重複段落、無空洞修飾。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法、無 `@` transclusion。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（頁內字面） | 533、536、571、679、682 | 正文首次提及用全形「金融商品（instrument）」後，同段落續以「商品」縮略（536「商品查找」、571「丟棄商品」、533「引用該商品的 bar」）；譯註 679「商品／商品收盤」、682「商品狀態與收盤」同。EN 側每處皆 "instrument"。term_gate 綠（商品非 B-pair），縮略均在全形錨點同段之後，語義無差；登記為字面統一可選項。 |
| 🟢 | 精準（譯註 digest） | 682 | 譯註 purge_instrument 條的刪除清單 digest「（訂簿、quote、trade、bar 歷史、商品狀態與收盤等）」以「等」省略 mark/index/funding 價格與 greeks——兩個 load-bearing 新要素（暫態、狀態與收盤）俱在，省略項正文 533 完整；digest 精確度可接受，僅登記。 |
| 🟢 | 自洽（跨頁字面） | 533 | 「資金費率（funding / funding rate）價格」gloss 較 EN 該句的 "funding" 多含 rate 變體——與 corpus 既有慣例逐字同形（message_bus.md:369、actors.md:418/432；glossary.md:147 合併條目），非本頁新造，無需動。 |

### 改善建議

1. （🟢 可選）若後續波次統一「金融商品（instrument）」續提縮略策略（全形 vs 商品），本頁 533/536/571 與譯註 679/682 一併考量；現狀 term_gate 綠、語義無差，不動亦無風險。
2. （🟢 登記）682 digest 的「等」省略與 533 gloss 變體兩項均為 corpus 既有慣例的沿用，隨相關頁波次一併觀察即可，本頁不需單獨處理。

### 結論

六維全數通過；無 🔴、無 🟡、3 🟢（均為字面/digest 層可選項，語義零風險）。R5 四項獨立對照全 PASS：instrument closes 為新增持久化類別（舊 EN 77ca77bd8d 清單無此項、新 EN 插入為獨立成員，ZH 七項清單逐位落地）；兩條件（whenever 配置即持久化＋save_market_data 不 gate）與 `crates/common/src/cache/mod.rs:2299-2301`（無 gate）vs `:2315-2318`（有 gate）實作互證；Postgres 隔離四成員/共用五成員逐項且互斥；遷移順序先 init 再 assign-account、bash 逐位元組。Targeted purges 雙限定詞（暫態＋狀態與收盤）、「保持索引直到另行清除（purge）」新尾句、非終態六詞逐字，與 `mod.rs:1960-1975`（orders/positions 不在移除清單）行為同構。bar 去重三 bullet 與 HEDGING warning 逐要素對位，且與 positions.md 虛擬翻轉路由敘事互證不矛盾。機械基礎紮實：EN blob 宣稱實算一致且 working tree 乾淨（零 drift）、28/28 code fence 逐位元組相同、36:36 標題與 9:9 directive 序列全同、5/5 EN echo 隨新版更新、舊名/舊語義/U+2011 三掃描零命中、link_check 1823 全解析（exit=0）、term_gate 312 B-pairs 0 bare（exit=0）。可過 gate。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/concepts/cache.md` | `a27a9b1867f05d8f8daada3206edf3e53efc4caa`＝宣稱 | 0 |
| 2 | EN working tree 乾淨 | `git status --porcelain docs/concepts/cache.md` | 空輸出 | 0 |
| 3 | code fence 逐位元組 | 抽取腳本＋`diff -r .agent-tmp/fences-en .agent-tmp/fences-zh` | 28:28 全同、diff 輸出 0 行 | 0 |
| 4 | 舊名殘留 | `rg 'LiveExecEngineConfig' <本檔>` | 0 命中 | 1 |
| 5 | 舊 purge 語義殘留 | `rg '每個 per-instrument\|所有 per-instrument\|不含收盤\|不含 instrument close\|不會保留已實現' <本檔>` | 0 命中 | 1 |
| 6 | U+2011 殘留 | `rg -c $'\u2011' <本檔>` | 0 命中 | 1 |
| 7 | corpus 連結 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] 1823 link(s) all resolve` | 0 |
| 8 | corpus 術語 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | `[OK] 312 strict B-pairs, 0 bare occurrences` | 0 |
| 9 | 標題序列 | fence 排除腳本逐位比對 | 36:36 同序同層級 | 0 |
| 10 | directive 序列 | `paste`＋`rg -o '^:::(tip\|note\|warning\|info)'` 兩側 | 9:9 pairwise 全同 | 0 |
| 11 | EN echo blockquote | whitespace-normalized 子串比對腳本 | 5/5 MATCH | 0 |
| 12 | 語義取證（讀碼） | `crates/common/src/cache/mod.rs` 1917-2004、2296-2327；`crates/infrastructure/src/redis/cache.rs`/`queries.rs` | purge 範圍含 statuses+closes、orders/positions 不移除；close 持久化無 save_market_data gate | — |
| 13 | 新增類別判別 | `git show 77ca77bd8d:docs/concepts/cache.md` rg `Restorable records`／`Instrument closes persist` | 舊清單六項無 closes、無獨立段（後者 0 命中） | 1（後者） |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/cache.md` 一檔；未修改任何頁面、glossary、README 或其他檔案。working tree 其他頁面的並行未提交變更未檢查、未觸碰。暫存輸出（EN 舊新版快照、fence 抽取、掃描輸出）位於 `.agent-tmp/`。*
