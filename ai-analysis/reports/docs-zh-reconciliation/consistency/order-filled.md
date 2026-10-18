# consistency 六維單檔檢查：concepts/events/order_filled.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_filled.md` | **評分**: 93/100

檢查基準：全文完整讀取（63 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_filled.md`（52 行）；EN drift 形態以 `git diff e0493f10cd..55c0e82053`（+8/−2，與 receipt 對齊區間一致；`b3fab0b184..55c0e82053` 同為 +8/−2——兩 baseline 對本路徑等價）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）order_filled 節（正文 B＝price restatement 兩段、欄位 A、譯註維護）逐項獨立複核（未抄 receipt 結論）；欄位表 13 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md（C 表 restatement）、MIGRATION_V2.md（`avg_px` Decimal）、crates/model（型別定義）、execution/index 與 policies 詞形取證；跨頁對照 events/index.md 轉移表（:73）與 order_fill_voided.md（重述/作廢分工）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `b59c21ca0b9133f92e6ed5a8294fba6665b23b1c`：`git hash-object docs/concepts/events/order_filled.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，5 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**4 單格溢出**（27/37/39 行 col0 16>15；37 行 col3 79>71——cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 12 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文 B：price restatement 兩段——同 `trade_id`＋新 `last_px`＝**價格重述（price restatement）**；重述會計價格、不套用數量/狀態/投資組合經濟數字；累加 handler 須跳過重述（`order.events` 同 `trade_id` 異 `event_id` 偵測） | PASS | ZH 17 行「帶著委託（order）上既有的 `trade_id`、但以新的 `last_px` 送達時，是**價格重述（price restatement）**」＝EN 9-10；「重述該交易的會計價格，不套用任何數量、狀態變更或投資組合（portfolio）經濟數字」＝EN "restates the trade's accounting price and applies no quantity, status change, or portfolio economics"；19 行偵測句＝EN 12-13 逐點（同 `trade_id`、異 `event_id`、較早 `OrderFilled`、`order.events`） |
| 2 | 詞形沿 execution/index（:469）與 policies（:44-45）成稿 | PASS | 「價格重述（price restatement）」首現括注＋次段「重述（restatement）」縮形；「投資組合（portfolio）經濟數字」詞形落地；glossary.md:449 C 表「restatement / price restatement｜重述／價格重述（execution 語境）」實存——receipt 詞形宣稱成立 |
| 3 | 欄位 A（`venue_order_id`／`info` 連字號正規化，ZH 零編輯） | PASS | 13 列與 EN 逐列對應（程式比對 col0 簽名全等）；「venue（交易場所）指派的…」「venue 或 adapter 專屬…」涵蓋兩種 EN 形態 |
| 4 | 譯註維護：重述詞彙註＋Events 索引上線註記 | PASS | 譯註 2（重述/作廢分工）與 order_fill_voided.md「更正數量而非價格」互證成立；譯註 3「ZH 譯本已上線」與 events/index.md 已對齊現狀一致 |

**碼源／跨頁取證**：

- 導讀宣稱「`OrderFilled` 定義在 model crate（`crates/model`）」：`rg "pub struct OrderFilled"` 命中 `crates/model/src/events/order/filled.rs`——成立。
- 譯註 1 宣稱 v2 `avg_px` 為 `Decimal`：`MIGRATION_V2.md:480`「`Order.avg_px` and `Order.slippage` are `decimal.Decimal`; v1 exposed `float`」——逐字成立。
- events/index.md:73 轉移表列 `Accepted -> Filled/PartiallyFilled`＋`on_order_filled`——與本頁 15 行互證一致。

### 1. 自洽性 ✅

- 「成交（fill）」語境貫穿；`last_px`「不是平均價」限定（34 行）與譯註 1（`avg_px` 不可混用）互證；重述詞形首現括注＋縮形用法頁內一致。
- 導讀「驅動部位（position）生命週期事件的引擎」與 events/index.md:95「`ExecutionEngine` 處理每個 `OrderFilled`…發出對應的生命週期事件」同向。

### 2. 矛盾性 ✅

- 頁內無矛盾；重述（改價不改量）與 `OrderFillVoided`（更正數量）分工（譯註 2）兩頁互補；「來自 live 執行、對帳與模擬撮合的成交共同驅動部位生命週期」（13 行）與 EN 同句無擴張。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；重述兩段位置＝EN（典型轉移之後、Fields 之前）；相關指南 3 條 1:1。

### 4. 自包含 ✅

- 12 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `events/index.md#common-python-order-event-fields`（23 行）存在；execution/index、execution/policies、positions 連結實存；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 13/13 列欄位名、型別、必填/預設與 EN 逐列對應；`commission`「（若有申報）」＝"if reported"；`liquidity_side` 列舉 `MAKER`、`TAKER`、`NO_LIQUIDITY_SIDE` 逐字；`dict[str, str]` 或 `None` 型別字串逐字。
- 重述偵測條件三元組（同 `trade_id`／異 `event_id`／較早事件）零漂移。

### 6. Signal/Noise ✅

- High Signal：價格重述契約（handler 須跳過）、`last_px` vs 平均價陷阱、重述/作廢雙機制分工。
- Low Noise：譯註 3 條皆有 glossary／MIGRATION／跨頁取證。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（排版） | 39 | `reconciliation` 列說明「此事件是否於 對帳（reconciliation）期間產生」——「於」「對帳」間多一個半形空格；sibling 頁同列皆為「是否於對帳（…）期間產生」無空格。內容語義正確，排版殘留。 |
| 🟢 | 精準（表格欄寬） | 27、37、39 | col0 16>15（`venue_order_id`／`liquidity_side`／`reconciliation` code span）＋37 行 col3 79>71——CJK/字元顯示寬度溢出，cosmetic；內容與 EN 逐列一致。 |

### 改善建議

1. （🟢）39 行刪「於 對帳」間多餘半形空格，與 sibling 頁同列對齊。
2. （🟢 可選）表格欄寬對齊（cosmetic）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 四項全 PASS——price restatement 兩段、詞形沿成稿、欄位正規化、譯註維護全部落地，且 `avg_px` Decimal 與 model crate 定義兩處譯註宣稱碼源核實成立。無 🔴、無 🟡、2 🟢（半形空格＋欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
