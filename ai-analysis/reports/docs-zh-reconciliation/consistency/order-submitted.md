# consistency 六維單檔檢查：concepts/events/order_submitted.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_submitted.md` | **評分**: 92/100

檢查基準：全文完整讀取（40 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_submitted.md`（30 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+3/−4，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_submitted 明細（hunk1 正文 C 全段重譯、導讀拼法跟隨）逐項獨立複核（未抄 receipt 結論）；欄位表 1 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對本頁導讀/相關指南實文取證；跨頁對照 events/index.md 轉移表（:62）與 order_denied.md（提交前攔截分工）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `e74ed93264f31b831dcd913bb624373717b7874d`（同行式）：`git hash-object docs/concepts/events/order_submitted.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**1 單格溢出**（22 行 col0 12>11，`account_id` code span，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊「represents an order having been submitted」句式與 `acknowledgment` 美式拼法掃描 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 6 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | hunk1 正文 C：「represents…having been submitted」＋fires 句 →「records that the system has sent an order…and awaits acknowledgement」全段重譯 | PASS | ZH 12 行「`OrderSubmitted` 記錄系統已將一張委託（order）送往交易 venue，且正在等待確認（acknowledgement）。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。」＝EN 3-5 行逐句；舊 fires 句掃描 0 命中 |
| 2 | 導讀拼法跟隨（`acknowledgment`→`acknowledgement`，英式拼法註記跟隨） | PASS | 導讀 8 行「正等待確認（acknowledgement）」＝英式拼法；全頁 `acknowledgment` 美式拼法掃描 0 命中 |

**跨頁取證**：events/index.md:62 轉移表列 `Initialized/Released -> Submitted`＋`on_order_submitted`——與本頁 14 行「`INITIALIZED` / `RELEASED` -> `SUBMITTED`」互證一致（斜線密合形同形）；導讀「本地風控若在提交前擋下，則連本事件都不會出現（改發 `OrderDenied`）」與 order_denied.md 定位（本地否決、從未送達 venue）一致。

### 1. 自洽性 ✅

- 「在途（inflight）階段」導讀語義與正文「等待確認（acknowledgement）」同向；「之後非 `OrderAccepted` 即 `OrderRejected`」與兩收束頁定位一致。
- 譯註 1「本頁是 events/ 群最短的一頁（僅 `account_id` 一個專屬欄位）」與欄位表實況（1 列）一致。

### 2. 矛盾性 ✅

- 頁內無矛盾；與 order_accepted.md／order_rejected.md（收束兩端）、order_denied.md（前置攔截）銜接一致。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 6 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（18 行）錨點存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 1/1 列（`account_id`｜`AccountId`｜必填｜與該委託（order）關聯的帳戶）與 EN 逐字。
- 典型轉移雙來源狀態（`INITIALIZED` / `RELEASED`）逐字；handler 名逐字。

### 6. Signal/Noise ✅

- High Signal：在途語義、雙來源轉移（本地新單與 emulated 釋出皆匯入）、收束分岔。
- Low Noise：譯註 1 條簡潔——唯指引宣稱有鬆散處（見 🟢）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（譯註指引） | 40 | 譯註「其餘語意…見**導讀所引的** execution 與 orders 索引」——實查導讀（8 行）無任何連結（僅口語提及 `OrderDenied`），orders 索引連結在相關指南（36 行）、execution 索引本頁全文未連。指引指向不存在的錨定（「導讀所引」），讀者依此找路會落空；建議改「見相關指南所引的 Orders 索引」或補連結。 |
| 🟢 | 精準（表格欄寬） | 22 | col0 顯示寬 12>11（`account_id` code span）——cosmetic。 |

### 改善建議

1. （🟢）譯註 40 行指引改指向實際存在的引用位置（相關指南 36 行 Orders 連結），或刪「導讀所引的 execution」表述。
2. （🟢 可選）22 行欄寬對齊（cosmetic）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零（含拼法跟隨）；corpus 雙 gate 全綠（本頁 0 findings）。R5 兩項全 PASS——C 類重譯與拼法跟隨落地。無 🔴、無 🟡、2 🟢（譯註指引鬆散＋欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
