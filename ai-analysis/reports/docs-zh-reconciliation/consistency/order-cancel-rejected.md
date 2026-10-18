# consistency 六維單檔檢查：concepts/events/order_cancel_rejected.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_cancel_rejected.md` | **評分**: 93/100

檢查基準：全文完整讀取（47 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_cancel_rejected.md`（35 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+3/−4，與 receipt 宣稱一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_cancel_rejected 列（A=1/C=1）逐項獨立複核（未抄 receipt 結論）；欄位表 4 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md（denied/rejected 二分）取證；跨頁對照 events/index.md 轉移表（:70）與 order_canceled.md（成對事件）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `6bf7ac51eb74da34a5a0d0868668fe5b08e89b5b`：`git hash-object docs/concepts/events/order_cancel_rejected.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**2 單格溢出**（23、24 行 col3 顯示寬 43>42，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 6 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文 C：`CancelOrder` 指稱 command→request；「It fires when the venue rejects a cancel request」句已刪（條件語意併入「記錄…的駁回」）；譯註防混淆 | PASS | ZH 13 行「記錄交易 venue 對一個 `CancelOrder` 請求的駁回（rejection）」＝EN "records the trading venue's rejection of a `CancelOrder` request"；舊「fires/觸發」句掃描 0 命中；譯註 47 行（:2）明記 command→request 變更與命令型別名不變的區分 |
| 2 | 欄位 A：U+2011→ASCII | PASS | 4 列與 EN 逐列對應（`reason`／`venue_order_id`／`account_id`／`reconciliation`）；U+2011 掃描 0 命中 |

**跨頁取證**：events/index.md:70 轉移表列 `PendingCancel -> 先前狀態`＋`on_order_cancel_rejected`——與本頁 15 行「典型轉移：`PENDING_CANCEL` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_cancel_rejected`」互證一致；導讀 9 行與 order_canceled.md（取消成功成對）分工敘述兩頁同向。

### 1. 自洽性 ✅

- 「駁回（rejected）」＝venue 端語境貫穿正文（13、15 行）；譯註 1 denied/rejected 二分與 glossary（B 節）及 order_denied.md:45／order_rejected.md:8 一致。
- 「若已知」欄位限定（24、25 行）與 sibling 頁（order_expired:30-31 等）同形。

### 2. 矛盾性 ✅

- 頁內無矛盾；「請求」用詞（13 行）與譯註 2 的 command→request 說明同向；與 order_pending_cancel.md（`CancelOrder` 請求派送）語義銜接無衝突。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；ZH 增設節（導讀 7、譯註 44）位置＝sibling 模板；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 6 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `events/index.md#common-python-order-event-fields`（19 行）存在；檔頭相對路徑實存；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 4/4 列欄位名、型別、必填/預設與 EN 逐列對應（程式比對 col0 簽名全等）；`reason` 列「委託（order）取消被駁回（rejected）的原因」＝EN "The order cancel rejection reason"；`VenueOrderId` 或 `None`／`AccountId` 或 `None`＋`None` 預設逐字。

### 6. Signal/Noise ✅

- High Signal：request（非 command）語義、典型回退轉移、denied/rejected 分工（譯註）。
- Low Noise：譯註 2 條皆可稽核；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（用詞紀律） | 9 | 導讀「venue（交易場所）端**拒絕**取消請求時」以日常動詞「拒絕」描述 venue 端行為，與同句前文「取消駁回（rejected）事件頁」及譯註 1「駁回（rejected）＝venue／拒絕（denied）＝本地」的嚴格分工有張力——建議改「駁回取消請求時」。語義可辨，屬 corpus 自訂導讀的用詞紀律微瑕（term_gate 對 拒絕/駁回 為碰撞詞 skip，機械 gate 不攔）。 |
| 🟢 | 精準（表格欄寬） | 23、24 | col3 顯示寬 43>42（分隔線 42）——CJK 顯示寬度溢出 1，純排版 cosmetic，內容與 EN 逐列一致。 |

### 改善建議

1. （🟢）導讀 9 行「拒絕取消請求」改「駁回取消請求」，與本頁術語二分對齊。
2. （🟢 可選）23、24 行欄寬 +1 對齊（cosmetic）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 兩項全 PASS——command→request 重譯與欄位正規化落地。無 🔴、無 🟡、2 🟢（導讀用詞紀律＋欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
