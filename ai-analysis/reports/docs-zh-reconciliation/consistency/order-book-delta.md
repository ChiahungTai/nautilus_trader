# consistency 六維單檔檢查：concepts/data/order_book_delta.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/data/order_book_delta.md` | **評分**: 85/100

檢查基準：全文完整讀取（128 行，非 diff）；對照 EN 原文 `docs/concepts/data/order_book_delta.md`（115 行）；EN drift 形態以 `git diff 2b5a5534e4..55c0e82053`（+19/−19，與 wave-plan 底冊一致）逐 hunk 核對；W1 data 批 receipt（`receipts/w1-data.md`）order_book_delta 列（A=8/C=2）逐項獨立複核；三張表格逐 cell 程式比對＋CJK 欄寬量測；code block 逐位元組 diff（發現 Python 區塊 import 序差異，見 🟡-1）；data 家族 10 頁＋全 68 頁 code block 對照（定位差異的家族孤立性）；殘留掃描（U+2011/NO_ORDER_SIDE/BookAction.CLEAR 舊形/fee/BitMEX）rg 機械執行；譯註宣稱對 `crates/model/src/enums.rs`（RecordFlag docstring）取證；導讀宣稱對 `crates/data/src/engine/book.rs`（BookUpdater）取證。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `76369ee7175784a2d6b2d74e1d9c7175e1c2e985`：`git hash-object docs/concepts/data/order_book_delta.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：Rust 1/1 **逐位元組相同**；Python 1/1 **不相同**——ZH 將 8 行 import 字母序重排（EN 保持 grouped 插入序），語義等值（同一組 import）、位元組差異（詳 🟡-1）。
- 殘留掃描：`NO_ORDER_SIDE` 0 命中；`BookAction.CLEAR`（舊建構指引形）0 命中；`maker_fee`/`taker_fee`/BitMEX/U+2011/NBSP/零寬 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 11 條）；`term_gate.py` 330 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt §逐頁處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C-1 | BookOrder 欄位節整節重譯（side 可空＋None 語義） | PASS | EN diff 確認 `side` 型別 `OrderSide`→`Option<OrderSide>`／Python `OrderSide \| None`；ZH 42 行 `` | `Option<OrderSide>` | `OrderSide \| None` | `` 逐格同；47 行「null／預設委託（order）的邊為 `None`，價格與數量為零，委託（order）ID 亦為零。」＝EN "uses `None` for its side, with zero price, zero size, and zero order ID"——主詞（邊）與三零列舉語序同 EN；殘留掃描 `NO_ORDER_SIDE` 0 命中 |
| C-2 | 行為 clear bullet 改兩語言對稱形 | PASS | 63 行「在 Rust 使用 `OrderBookDelta::clear(...)`、或在 Python 使用 `OrderBookDelta.clear(...)` 建構 clear delta。」＝EN 55-56 新句；舊形（`BookAction.CLEAR`＋null book order 細節）0 殘留 |
| A | Python import 頂層化（5 行深層→頂層） | **PARTIAL** | EN diff 確認 5 行深層 import → 5 行頂層（BookAction/BookOrder/OrderBookDelta/OrderSide/RecordFlag），加上既有 3 行頂層（InstrumentId/Price/Quantity）共 8 行，EN 保持 grouped 插入序；ZH 8 行全頂層、內容集相同，但重排為字母序（見 🟡-1）——內容等值、位元組不同 |
| 附帶 | 導讀 `OrderBookDepth10`→`OrderBookDepth` | PASS | 8 行「[OrderBookDepth]…（快照型）」——W0 改名同步落地 |
| 附帶 | 譯註 import 記述＋「尚未翻譯」更新 | PASS | 127 行譯註 2 記 v2 頂層 import＋EN @ 55c0e82053 已改頂層；128 行譯註 3 連 `index.md#delta-flags-and-event-boundaries`（link_check 驗證錨點存在） |

**碼源取證**：

- 譯註 3 RecordFlag 語義：`crates/model/src/enums.rs:2008` F_LAST docstring "Last message in the book event or packet from the venue for a given `instrument_id`"、`:2012` F_SNAPSHOT "Message sourced from a replay, such as a snapshot server"——與譯註「F_LAST 標記 venue 端同一 `instrument_id` 之 book 事件或封包的最後一則訊息；F_SNAPSHOT 標記來自重放來源（如快照伺服器）的訊息」逐點一致。
- 導讀 BookUpdater：`crates/data/src/engine/book.rs:838` `pub struct BookUpdater`＋docstring "processes incoming order book deltas and maintains…"——導讀增值宣稱「`BookUpdater` 訂閱以在本地維護 book 狀態」有碼源支撐。

### 1. 自洽性 ✅（表格欄寬與 import 序除外）

- None 語義家族貫通：BookOrder `side` 可空（欄位型別 `Option<OrderSide>`）→ null/default 句主詞＝「邊為 `None`」——與 order_updated.md「`Price` 或 `None`」、instruments 表 `Option<…>`/`… \| None` 同一 None 語義場，無第二種說法。
- 「詮釋資料（metadata）」（31、62 行）與 corpus 慣例（crypto_perpetual 等 instruments 頁同形）一致；「清除／重置」用詞單一。
- EN 引句 blockquote（22 行）為 corpus 既有裝置（四家族 47 頁 59 處 rg 統計）——記錄該句 EN 本輪全稱化（Nautilus→NautilusTrader）前的原文對照，放置於譯文段落之後，與 trailing/ffi 等頁用法一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：行為 bullet 2「`CLEAR` delta 會重置 book 狀態，並使用 null book order」vs C-2 bullet「用 `clear(...)` 建構」——前者講 delta 語義、後者講建構 API，兩層並存＝EN 同構。
- 跨頁 order_book_deltas.md：本頁定義單筆 delta、該頁定義批次包裹＋F_LAST 連結句——互補零矛盾（receipt 宣稱同群句式沿用的「See [Delta flags and event boundaries]」連結句兩頁同形）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（10）、Fields→欄位（24）、BookOrder fields→BookOrder 欄位（36）、BookAction variants→BookAction 變體（49）、Behavior→行為（58）、Example→範例（65）、Related guides→相關指南（118）。
- L1/L2/L3 三 bullet 次序＝EN（L3→L2→L1 遞減）；BookAction 表 Add→Update→Delete→Clear 次序＝EN。
- ZH 增設節位置與 data 家族模板一致：導讀（6）、譯註（124，倒數第二 H2）；:::（本頁無 admonition）；相關指南 3 條 1:1。

### 4. 自包含 ✅

- 11 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 2 條——`index.md#delta-flags-and-event-boundaries`（62、128 行）存在於 EN 目標頁標題集；對外 URL 1 條（122 行 `https://nautilustrader.io/docs/python-api-latest/model/data.html`）——EN 站內絕對路徑 `/docs/...` 的既定改寫慣例，譯註 1 明載（同 execution.md／strategies.md 慣例）。
- 導讀 cross-link `order_book_deltas.md`／`order_book_depth.md`／`index.md` 全存在；code block 自包含。

### 5. 精準度 ✅（import 序與欄寬除外）

- 欄位表 7/7、BookOrder 表 4/4、BookAction 表 4/4 列與 EN 逐列對應；`RecordFlag` 位元欄位、`u64` 序號、值 `1`/`2`/`3`/`4` 逐字。
- 範例數值（`2500.10`/`3.5`/`12_345`/`42`/`1_000_000_000`/`1_000_000_100`）經 Rust 區塊逐位元組比對覆核；Python 區塊除 import 序外其餘逐字。
- 譯註三條宣稱全真（碼源取證見上）；「BookOrder 等原經 `model.data`／`model.enums` 深層路徑 import」＝EN diff 舊路徑屬實。

### 6. Signal/Noise ✅

- High Signal 充分：null/default book order 的 None 語義、clear delta 的兩語言建構 API、F_LAST/F_SNAPSHOT 事件邊界語義（譯註 3 碼源級展開為 corpus 增值）、L1/L2/L3 對應 book 型別。
- Low Noise：表格機械保留；EN blockquote 為家族裝置非冗餘；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準（code 逐字性） | 93-100 | Python code block import 序與 EN 不一致：EN 保持 grouped 插入序（InstrumentId, Price, Quantity, BookAction, BookOrder, OrderBookDelta, OrderSide, RecordFlag——深層→頂層改寫時保留原分組位置），ZH 重排為字母序（BookAction…RecordFlag）。import 集合相同、語義等值，但違反 corpus「code block 逐位元組鏡像 EN」標準（68 頁程式對照：65 頁 identical；同款差異僅 data 家族 3 頁——order_book_delta、order_book_deltas、trade_tick；order_book_depth receipt 明載「Python import 非 Alphabetical 序照原文保留」為家族慣例）。 |
| 🟡 | 自洽（表格欄寬） | 26-34、40-45、51-56 | 三張表共 10 單格溢出（程式量測）：欄位表 28 行 col0 `` `instrument_id` `` 15>14、30 行 col4 44>40、31 行 col4 53>40；BookOrder 表 45 行 col0 `` `order_id` `` 10>9、col3 33>29；BookAction 表 54-56 行 col0 `` `BookAction::Update` `` 等 20>17（三列）、54/55 行 col3 33>32。EN 側表格經 prettier 對齊，ZH 換譯後未重排。 |
| 🟢 | 自洽（跨頁） | 93-100（vs order_book_deltas.md、trade_tick.md） | 同款 import 字母序重排為 data 家族 3 頁共通行為（見 🟡-1 家族對照）——建議三頁一併回復 EN 序，避免家族內兩種標準。 |

### 改善建議

1. （🟡 應修）Python code block import 8 行回復 EN grouped 插入序（機械貼回，零語義風險）；同款修復建議涵蓋 order_book_deltas.md 與 trade_tick.md（家族一併處理）。
2. （🟡 應修，可交格式工單）三張表以最長格重排（欄位表 col0 ≥15/col4 ≥53、BookOrder 表 col0 ≥10/col3 ≥33、BookAction 表 col0 ≥20/col3 ≥33），機械可做、不涉文字變更。
3. （🟢 登記）EN 引句 blockquote 裝置（corpus 47 頁 59 處）建議在 docs 慣例頁明文化，避免後續波次誤判為冗餘。

### 結論

六維全數通過，但精準度帶 1 項實質偏差：Python code block import 序字母化——本抽樣 7 頁 14 個 code block 中唯一非逐位元組鏡像者（data 家族 3 頁共伴）。無 🔴、2 🟡（import 序；表格欄寬 10 格）、1 🟢。對齊宣稱三方機械驗證成立；殘留掃描全零（含 `NO_ORDER_SIDE` 舊常數）；corpus 雙 gate 全綠（本頁 0 findings）。R5 五項 PASS＋1 PARTIAL（import 內容等值、序差異）；C-1/C-2 語義重譯正確，RecordFlag/BookUpdater 兩處碼源取證成立。可過 gate，惟 🟡-1 建議與家族共伴頁一併派工修復。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
