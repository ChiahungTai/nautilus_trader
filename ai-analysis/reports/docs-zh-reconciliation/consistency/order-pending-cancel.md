# consistency 六維單檔檢查：concepts/events/order_pending_cancel.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_pending_cancel.md` | **評分**: 96/100

檢查基準：全文完整讀取（43 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_pending_cancel.md`（32 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−5，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_pending_cancel 明細（hunk1 正文 C 全段重譯、hunk2 欄位 A）與 C 段重譯要點三條（command→request／fires 句刪除／acknowledgement 英式拼法）逐項獨立複核（未抄 receipt 結論）；欄位表 3 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 EN 源檔（account_id 一致性瑕疵）取證；跨頁對照 events/index.md 轉移表（:67）與 order_canceled.md／order_cancel_rejected.md（收束路徑）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `18b2b651531bf1b1ea8e95a1d40dc13de09e9b50`（同行式）：`git hash-object docs/concepts/events/order_pending_cancel.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中；舊「命令」指稱（`CancelOrder` 語境）掃描 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | hunk1 正文 C：command→request 詞形跟隨；「It fires when…」句已刪；acknowledgement 英式拼法跟隨 | PASS | ZH 12 行「記錄系統已將一個 `CancelOrder` **請求**送往交易 venue，且正在等待確認（acknowledgement）」＝EN "records that the system has sent a `CancelOrder` request to the trading venue and awaits acknowledgement"；舊觸發句掃描 0 命中（無多譯）；`acknowledgement` 拼法＝EN 原文 |
| 2 | hunk2 欄位 A：`venue‑assigned`→`venue-assigned`（零編輯） | PASS | 3 列與 EN 逐列對應；U+2011 掃描 0 命中 |
| 3 | 譯註保留：account_id 原文一致性瑕疵註 | PASS | 譯註 2「`account_id` 型別為 `AccountId or None`、說明為『若已知』，但必填欄標為必填——譯文照原文忠實呈現」＝EN 17 行實況（型別 or-None＋Required＋if known 並存）——EN 源檔瑕疵逐字屬實，忠實鏡像＋顯性標註為正確處置 |

**跨頁取證**：events/index.md:67 轉移表列 `Accepted -> PendingCancel`＋`on_order_pending_cancel`——與本頁 14 行互證一致；譯註 1 收束路徑（`OrderCanceled` 或取消被駁回（rejected））與 order_canceled.md／order_cancel_rejected.md 定位一致。

### 1. 自洽性 ✅

- 「在途（inflight）過渡」語義導讀（8）與譯註 1 一致；「請求」用詞貫穿（12 行、譯註 1）無「命令」殘留。
- 「等待確認（acknowledgement）」正文與譯註同形。

### 2. 矛盾性 ✅

- 頁內無矛盾；與 order_canceled.md（收束端）、order_cancel_rejected.md（駁回端）三方銜接一致。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（18 行）錨點存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 3/3 列與 EN 逐列對應（程式比對 col0 簽名全等）；EN 的 account_id 瑕疵組合（`AccountId` 或 `None`＋必填＋若已知）三欄逐字鏡像未「修正」——忠實原則正確落地。
- 典型轉移 `ACCEPTED` -> `PENDING_CANCEL` 逐字；handler 名逐字。

### 6. Signal/Noise ✅

- High Signal：在途過渡語義、收束兩路徑、EN 源檔 account_id 瑕疵的顯性標註（防止讀者誤判譯文出錯）。
- Low Noise：譯註 2 條可稽核；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——command→request 重譯、fires 句刪除、acknowledgement 拼法三要點落地，EN 源檔瑕疵忠實鏡像＋譯註顯性標註。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
