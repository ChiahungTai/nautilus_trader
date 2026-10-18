# consistency 六維單檔檢查：concepts/events/order_modify_rejected.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_modify_rejected.md` | **評分**: 96/100

檢查基準：全文完整讀取（48 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_modify_rejected.md`（40 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−1，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_modify_rejected 明細（hunk1 正文 B 新段、hunk2 欄位 A 連字號）與 B 段翻譯要點（條款（terms）／待決的取消先例）逐項獨立複核（未抄 receipt 結論）；欄位表 4 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 order_cancel_rejected.md（同族分工）取證；跨頁對照 events/index.md 轉移表（:69）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `658321c376fb8596cb41100c2c98b0658741e9c3`（同行式）：`git hash-object docs/concepts/events/order_modify_rejected.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | hunk1 正文 B：新段——`SUBMITTED`／`ACCEPTED`／`TRIGGERED`／`PARTIALLY_FILLED` 下駁回保留狀態與條款（含 `OrderUpdated` 已套用的修改）；`PENDING_CANCEL` 下保留待決的取消 | PASS | ZH 16 行「在 `SUBMITTED`、`ACCEPTED`、`TRIGGERED` 與 `PARTIALLY_FILLED` 狀態下，駁回（rejected）會保留委託（order）的狀態與條款，包括已由 `OrderUpdated` 套用過的任何修改；在 `PENDING_CANCEL` 狀態下，則保留待決的取消。」＝EN 10-12 逐句；四狀態列舉連接詞「與」＝EN "and"（receipt 要點③） |
| 2 | hunk2 欄位 A：`venue‑assigned`（U+2011）→`venue-assigned` | PASS | 4 列與 EN 逐列對應；U+2011 掃描 0 命中 |
| 3 | B 段詞形先例：條款（terms）沿 accounting.md:81；待決的取消沿 orders/index.md | PASS | 「狀態與條款」「待決的取消」用語落地；無「等待中的取消」變體 |

**跨頁取證**：events/index.md:69 轉移表列 `PendingUpdate -> 先前狀態`＋`on_order_modify_rejected`——與本頁 14 行互證一致；譯註 2 與 order_cancel_rejected.md（`CancelOrder` 請求被駁回）同族分工宣稱成立——兩頁分別對應 `ModifyOrder` 命令／`CancelOrder` 請求的否決，與各頁 EN 指稱（本頁 EN 用 command、彼頁用 request）逐頁跟隨。

### 1. 自洽性 ✅

- 「駁回（rejected）」＝venue 端語境貫穿正文（12、14、16 行）；導讀「`ModifyOrder` 命令被否決」與正文「一個 `ModifyOrder` 命令被駁回（rejected）」同向（本頁 EN 指稱為 command，譯「命令」正確跟隨）。
- 「待決的取消」與 orders/index.md「尚有修改或取消請求待決」詞幹一致。

### 2. 矛盾性 ✅

- 頁內無矛盾；「回到先前狀態（例如 `ACCEPTED`），修改未生效」（導讀 8 行）與譯註 1「駁回不改變既有狀態」同向；B 新段「保留…包括已由 `OrderUpdated` 套用過的任何修改」與 order_updated.md 契約（修改套用語義）銜接一致。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；B 新段位置＝EN（典型轉移之後、Fields 之前）；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（20 行）錨點存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 4/4 列欄位名、型別、必填/預設與 EN 逐列對應（程式比對 col0 簽名全等）；`reason` 列「委託（order）更新被駁回（rejected）的原因」＝EN "The order update rejection reason"。
- B 段四狀態＋條件結構逐字；「包括已由 `OrderUpdated` 套用過的任何修改」限定未漏。

### 6. Signal/Noise ✅

- High Signal：駁回保留語義（狀態/條款/已套用修改/待決取消四要點）、與 CancelRejected 的命令族分工。
- Low Noise：譯註 2 條可稽核；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——B 新段（保留語義四要點）與詞形先例落地。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
