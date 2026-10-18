# consistency 六維單檔檢查：concepts/events/order_triggered.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_triggered.md` | **評分**: 94/100

檢查基準：全文完整讀取（42 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_triggered.md`（33 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+2/−2，與 receipt 宣稱一致）逐 hunk 核對；W1 events-B 批 receipt（`receipts/w1-events-b.md`）order_triggered 明細（全頁 A：EN 連字號正規化兩 hunk、zh 零內容編輯僅檔頭）獨立複核；欄位表 3 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md（C 表「觸發價」）取證；跨頁對照 events/index.md 轉移表（:65）與 orders 家族（`TrailingStopLimit` 語境）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `3f82a8affe111fa6037f8f1b93e39172ee527018`（同行式）：`git hash-object docs/concepts/events/order_triggered.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，2 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**0 單格溢出**。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 6 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 全頁 A：hunk1 `limit‑style`（U+2011）→`limit-style`、hunk2 `venue‑assigned`→`venue-assigned`；zh 譯文零編輯、僅檔頭更新 | PASS | EN diff 兩 hunk 均為連字號正規化（語義不變）；ZH 12 行「限價類條件單（conditional order）」／22 行「venue 指派的…」與 EN 對應句核對一致；全頁 U+2011 掃描 0 命中 |

**譯註取證**：譯註 1「『觸發價』為 glossary C 詞（自然化中譯，不加括注）」——glossary.md:430 C 節列「觸發價／trigger price」——宣稱成立；「`TRIGGERED` 不是終態——之後還要等待釋出（release）後的限價委託（limit order）成交（fill）或駁回（rejected）」與 order_released.md（釋出機制）＋orders/index.md 狀態流一致。

**跨頁取證**：events/index.md:65 轉移表列 `Accepted -> Triggered`＋`on_order_triggered`——與本頁 14 行互證一致；三種觸發來源（venue／模擬撮合引擎／對帳）與 order_expired.md 同款列舉結構。

### 1. 自洽性 ✅

- 「觸發」詞族貫穿（觸發價／已被觸發／回報…的觸發）；三種條件單類型（`StopLimit`、`LimitIfTouched`、`TrailingStopLimit`）導讀與正文列舉一致。
- 導讀「條件已成立，但釋出（release）的限價委託（limit order）尚未成交（fill）」與譯註 1 非終態語義同向。

### 2. 矛盾性 ✅

- 頁內無矛盾；`TRIGGERED` 非終態定位與 orders/index.md 狀態流（Accepted→Triggered→…）一致；與 order_released.md（`EMULATED` -> `RELEASED`，不同路徑的 release 語境）不衝突——本頁 release 指條件單釋出限價單，emulated 家族 release 指 emulator 釋出，兩語境在各自頁面自洽。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 6 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（18 行）錨點存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 3/3 列與 EN 逐列對應（程式比對 col0 簽名全等）；「若已知」限定保留；典型轉移與 handler 逐字。
- 「can report the trigger」＝「都可以回報…的觸發」語態正確。

### 6. Signal/Noise ✅

- High Signal：三種條件單類型、`TRIGGERED` 非終態語義（譯註）、三種觸發來源。
- Low Noise：譯註 1 條可稽核（glossary C 取證成立）。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（譯形變體） | 12 | 「trading venue」本頁譯「交易場所」（全譯形），家族主流為「交易 venue（交易場所）」或「交易 venue」（order_expired.md:13、order_cancel_rejected.md:13、本頁導讀 :8 用 venue（交易場所））——同頁導讀與正文兩形並存。語義可辨，登記 corpus 層調和項（與 order-canceled 報告 "local order emulator" 譯形 🟢 同類）。 |

### 改善建議

1. （🟢 登記）「trading venue」譯形（「交易場所」 vs 「交易 venue」）登記 corpus 層調和項，events 家族一併裁決；本頁不動。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；表格零溢出；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 PASS（全 A 批，零編輯宣稱屬實）；譯註 glossary C 宣稱取證成立。無 🔴、無 🟡、1 🟢（trading venue 譯形變體登記項）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
