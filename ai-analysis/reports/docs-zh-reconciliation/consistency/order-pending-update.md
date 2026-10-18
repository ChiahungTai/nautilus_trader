# consistency 六維單檔檢查：concepts/events/order_pending_update.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_pending_update.md` | **評分**: 95/100

檢查基準：全文完整讀取（43 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_pending_update.md`（32 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−5，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_pending_update 明細（與 pending_cancel 同構：hunk1 正文 C、hunk2 欄位 A）與 C 段重譯要點三條逐項獨立複核（未抄 receipt 結論）；欄位表 3 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 EN 源檔（account_id 瑕疵）取證；跨頁對照 events/index.md 轉移表（:66）與 order_updated.md／order_modify_rejected.md（收束路徑）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `83a3bc9081e620361d15d69df6b30cc32b749df7`（同行式）：`git hash-object docs/concepts/events/order_pending_update.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊觸發句掃描 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | hunk1 正文 C：與 pending_cancel 同款重譯（`ModifyOrder` request 版） | PASS | ZH 12 行「記錄系統已將一個 `ModifyOrder` 請求送往交易 venue，且正在等待確認（acknowledgement）」＝EN "records that the system has sent a `ModifyOrder` request to the trading venue and awaits acknowledgement"；`ExecutionEngine` 套用三步俱在 |
| 2 | hunk2 欄位 A（`venue‑assigned`→`venue-assigned`，零編輯） | PASS | 3 列與 EN 逐列對應；U+2011 掃描 0 命中 |
| 3 | 譯註第二條（account_id 原文一致性瑕疵）保留 | PASS | 譯註 2「同 `OrderPendingCancel` 的原文一致性瑕疵…譯文照原文呈現」＝EN 17 行實況（`AccountId or None`＋Required＋if known）——屬實 |

**跨頁取證**：events/index.md:66 轉移表列 `Accepted -> PendingUpdate`＋`on_order_pending_update`——與本頁 14 行互證一致；譯註 1 收束路徑（`OrderUpdated` 修改生效／`OrderModifyRejected` 被駁回）與兩收束頁定位一致。

### 1. 自洽性 ✅

- 「在途（inflight）過渡」導讀與譯註 1 一致；「請求」貫穿無殘留。
- 與 order_pending_cancel.md 同構句式完全平行（僅命令名/狀態/handler 三處替換）——批次內一致性佳。

### 2. 矛盾性 ✅

- 頁內無矛盾；與 order_updated.md（生效端）、order_modify_rejected.md（駁回端）銜接一致。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（18 行）錨點存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 3/3 列與 EN 逐列對應（程式比對 col0 簽名全等）；EN account_id 瑕疵組合逐字鏡像。
- 典型轉移 `ACCEPTED` -> `PENDING_UPDATE` 逐字；handler 名逐字。

### 6. Signal/Noise ✅

- High Signal：在途過渡語義、收束兩路徑、EN 源檔瑕疵顯性標註。
- Low Noise：譯註 2 條可稽核。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 矛盾（跨頁觀察） | 12（vs order_modify_rejected.md:12） | EN 源頭對 `ModifyOrder` 的指稱跨頁不一致：本頁 EN 用 "request"、order_modify_rejected EN 用 "command"——ZH 兩頁各自忠實跟隨（本頁「請求」、彼頁「命令」），非譯文缺陷；同一命令兩種指稱屬 EN 上游變體，登記 corpus 層觀察項供收線裁決。 |

### 改善建議

1. （🟢 登記）`ModifyOrder` command/request 指稱變體登記 corpus 層觀察項（EN 上游差異，ZH 已逐頁忠實跟隨；如上游統一，兩頁跟隨即可）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——C 類重譯與同構平行落地。無 🔴、無 🟡、1 🟢（EN 上游 command/request 變體登記項）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
