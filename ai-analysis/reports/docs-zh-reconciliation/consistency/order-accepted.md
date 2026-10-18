# consistency 六維單檔檢查：concepts/events/order_accepted.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_accepted.md` | **評分**: 96/100

檢查基準：全文完整讀取（46 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_accepted.md`（34 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−5，與 receipt 宣稱一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_accepted 列（A=1/C=1）逐項獨立複核（未抄 receipt 結論）；欄位表 3 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 order_denied.md／order_rejected.md（分工對照組）取證；跨頁對照 events/index.md 轉移表（:63）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `90cdb8276d784bae03e23990f7535fdc80945fc4`：`git hash-object docs/concepts/events/order_accepted.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——working tree＝對齊 ref＝宣稱 hash 三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 正文 C：首段重譯——records＋acknowledgement 摺入主句；acknowledgement 對象＝「已收到且有效」命題（非「已被接受」舊語義）；FIX `NEW` OrdStatus 逐字保留 | PASS | ZH 13 行「`OrderAccepted` 記錄交易 venue 對委託（order）「已收到且有效」的確認（acknowledgement），通常對應 FIX 的 `NEW` OrdStatus」＝EN "records the trading venue's acknowledgement that an order is received and valid (often a FIX `NEW` OrdStatus)"；無舊「在…時觸發」句式殘留；`NEW` 逐字 |
| 2 | 欄位 A：U+2011→ASCII（EN 內部正規化，譯文零編輯） | PASS | ZH 欄位表 3 列（`venue_order_id`／`account_id`／`reconciliation`）與 EN 逐列對應，全頁 U+2011 掃描 0 命中 |

**跨頁取證**：events/index.md:63 轉移表列 `Submitted -> Accepted`＋`on_order_accepted`——與本頁 15 行「典型轉移：`SUBMITTED` -> `ACCEPTED`。處理器（handler）：`on_order_accepted`」互證一致。

### 1. 自洽性 ✅

- 「確認（acknowledgement）」首現括注（13 行）＋英式拼法跟隨原文；頁內單一譯名。
- 譯註 2 三分宣稱（`OrderDenied`＝拒絕（denied）系統端／`OrderRejected`＝駁回（rejected）venue 端／本頁＝venue 正面確認）與兩對照頁實際用語一致（order_denied.md:45、order_rejected.md:8），分工成立。

### 2. 矛盾性 ✅

- 頁內無矛盾；譯註 1「接受≠任何成交（fill）——成交由 `OrderFilled` 表達」與 order_filled.md 定位互補，無語義重疊。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；ZH 增設節（導讀 7、譯註 43）位置＝sibling 模板；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `events/index.md#common-python-order-event-fields`（19 行）存在於 EN 目標頁標題集；檔頭相對路徑實存；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 3/3 列欄位名、型別、必填/預設與 EN 逐列對應（程式比對 col0 簽名全等）；`reconciliation` 列「是否於對帳（reconciliation）期間產生」＝EN "If generated during reconciliation"。
- `ExecutionEngine` 套用→`Cache`→`MessageBus` 發布三步與 EN 主句逐一對應。

### 6. Signal/Noise ✅

- High Signal：venue「已收到且有效」命題語義、FIX `NEW` 對應、三分放行/否決地圖（譯註 2）。
- Low Noise：譯註 2 條皆有獨立對照頁取證；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 兩項全 PASS——acknowledgement 命題語義重譯與欄位正規化落地。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
