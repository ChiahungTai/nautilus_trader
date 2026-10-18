# consistency 六維單檔檢查：concepts/events/order_expired.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_expired.md` | **評分**: 96/100

檢查基準：全文完整讀取（52 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_expired.md`（41 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+10/−1，與 receipt 宣稱一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_expired 列（B=1；C 級警覺密度高段）與 B 類翻譯對照源（orders/index 同源段）逐項獨立複核（未抄 receipt 結論）；欄位表 3 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 orders/index.md（:143-152 同源段、有效時間節）取證；跨頁對照 events/index.md 轉移表（:72）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `143eb7864aebae19cd20fd0cc646da2fc7eb5a8f`：`git hash-object docs/concepts/events/order_expired.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | B 新段「到期後成交（fill）」：部分成交維持 `EXPIRED`／補足數量改 `FILLED`；最近到期後再成交→記錄並發布下一個 `OrderExpired`；不改狀態與時間戳；下一次成交前後續到期事件被駁回 | PASS | ZH 17-22 行逐句＝EN 9-16 行：雙 bullet（19-20）、條件句（22 行「若在最近一次到期之後又有成交（fill）送達，且委託（order）仍處於 `EXPIRED` 或 `FILLED`」）、「記錄**並發布**」（receipt 要點：EN "and publishes" 不可漏）、「此事件不會改變委託（order）的狀態或時間戳」、「在下一次成交（fill）到來之前，後續的到期事件都會被**駁回（rejected）**」——全部落地 |
| 2 | 欄位 A（U+2011→ASCII） | PASS | 3 列與 EN 逐列對應；U+2011 掃描 0 命中 |
| 3 | 譯註＋1（orders/index 同源對照） | PASS | 譯註 3 宣稱逐字核實：orders/index.md:149-150「該事件會保留在委託（order）的歷史中，執行引擎（execution engine）也會將它發布給 strategy 處理器（handler）」實存；同頁 :145-151 與本頁 19-22 同源段落用語一致（維持/補足/駁回） |

**跨頁取證**：events/index.md:72 轉移表列 `Accepted -> Expired`＋`on_order_expired`——與本頁 15 行互證一致；譯註 1 GTD／`expire_time` 語義指向 orders 索引有效時間（time-in-force）節，目標節實存（corpus link_check 全綠）。

### 1. 自洽性 ✅

- 「到期」語義貫穿；`EXPIRED`／`FILLED` 狀態代碼前後一致；「駁回（rejected）」用於後續到期事件被拒——與家族二分（rejected=駁回）一致。
- 譯註 2「若已知」語境與 order_canceled.md 同款欄位說明一致。

### 2. 矛盾性 ✅

- 頁內無矛盾：「到期後成交仍會更新委託與部位」（17 行）與「部分成交維持 `EXPIRED`」（19 行）為總分結構非衝突；與 orders/index.md:143-152 同源段敘述逐點同向。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；B 新段位置＝EN（典型轉移之後、Fields 之前）；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 9 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（26 行）錨點存在；orders 索引連結（50 行）實存；對外 URL 0 條。

### 5. 精準度 ✅

- B 段四個語義要點（雙 bullet＋條件句＋否定句＋駁回句）逐句對應 EN；「records and publishes」雙動詞未漏譯。
- 欄位表 3/3 列與 EN 逐列對應（程式比對 col0 簽名全等）；GTD／到期時間用語與 orders 索引一致。

### 6. Signal/Noise ✅

- High Signal：到期後成交的狀態行為（維持/轉 `FILLED`）、重到期事件的不變性與駁回條件、GTD 語境。
- Low Noise：譯註 3 條皆可稽核（同源段逐字核實）；無重複解釋。

### 問題清單

無 🔴／🟡／🟢——六維全過、機械檢查全零、譯註宣稱全真。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 全 PASS——B 類高警覺段（到期後成交行為）逐句落地且與 orders/index 同源段互證。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
