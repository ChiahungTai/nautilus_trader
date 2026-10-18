# consistency 六維單檔檢查：concepts/events/order_updated.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_updated.md` | **評分**: 90/100

檢查基準：全文完整讀取（64 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_updated.md`（59 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+24/−5，與 wave-plan 底冊一致）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）C/B 類處置宣稱逐項獨立複核（未抄 receipt 結論）；欄位表 9 列逐 cell 程式比對；code block 逐位元組 diff（awk 抽取）；殘留掃描（U+2011/NBSP/零寬、fee/BitMEX）rg 機械執行；譯註宣稱對 glossary.md／order_fill_voided.md 取證；跨頁對照 events/index.md 轉移表。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `0859381c67203ccbcde5522942c01de835882acf`：`git hash-object docs/concepts/events/order_updated.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——working tree＝對齊 ref＝宣稱 hash 三方一致；EN 檔乾淨零 drift。
- code block：2/2（text 公式×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 330 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt §逐頁處置表複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | intro C（列舉加 "or calculated protection price"，整段重譯） | PASS | EN diff 確認舊句 "quantity, price, or trigger price" → 新句四列舉；ZH 13 行「數量、價格、觸發價或計算保護價（protection price）」四項俱在、語序同 EN；未殘留舊三項句式 |
| 2 | Contract 節 B（毛額規則全新翻譯） | PASS | ZH 17-27 行與 EN 11-27 節級對應：`leaves_qty = max(quantity - filled_qty - non_reopened_voided_qty, 0)` 公式逐位元組同；「毛額（gross）」加粗對應 EN `**gross**`；終態對帳例外（`reconciliation=True` 且 `quantity`＝非零 `filled_qty` → 以 `FILLED` 結案）雙限定詞俱在；「扣減兩次」＝double-subtract 語義正確 |
| 3 | 欄位 `protection_price` 新列 B | PASS | ZH 40 行「`Price` 或 `None`｜`None`｜委託（order）的計算保護價（protection price）。」與 EN 41 行逐欄等值；`venue_order_id` 連字號 A 類（U+2011→ASCII）EN 已正規化、ZH 無感屬實 |

**碼源／跨頁取證**：

- 契約節與 [order_fill_voided.md](../../../../../ai-analysis/docs-zh/concepts/events/order_fill_voided.md)「adapter 需求」第 4 條（該頁 50 行）互相印證——同一条毛額申報規則、同款「以 `FILLED` 結案」例外句、互設連結（該頁回指 `order_updated.md#contract`）——譯註 3 的宣稱核實成立。
- events/index.md:68 轉移表列 `PendingUpdate -> 先前狀態`、`on_order_updated`——與本頁 15 行「典型轉移：`PENDING_UPDATE` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_updated`」互證一致。

### 1. 自洽性 ✅

- 「計算保護價（protection price）」全頁 3 處（9、13、40 行）同詞同形；「對帳（reconciliation）」語境用詞一致（13、27、42 行）。
- 契約節術語家族與 order_fill_voided.md 成稿同構：毛額（gross）／剩餘量（leaves）／淨額化／非重開（reopen）作廢（void）——跨頁零變體。
- 導讀（9 行）與正文（13 行）對「修改來源可以是 venue（交易場所）、模擬撮合引擎（matching engine）、本地 order emulator 或對帳（reconciliation）」四來源列舉完全一致；「`PENDING_UPDATE` 之後的好結局」與典型轉移句一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：契約節「`quantity` 是毛額」vs 27 行「此處的 `quantity` 是有效的成交（fill）數量，為扣除作廢（void）數量後的淨值」——EN 以「**終態對帳（reconciliation）**是例外」明示這是刻意的例外條款而非矛盾，譯文保留「是例外」標記，語義等值。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（11）、Contract→契約（17）、Fields→欄位（29）、Example→範例（44）、Related guides→相關指南（55）。無跳級、無缺節。
- ZH 增設節位置與 sibling 事件頁模板一致：導讀（7）、正文（11）、譯註（60，倒數第二 H2）；相關指南 2 條 1:1（57-58 行）。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 1 條 `events/index.md#common-python-order-event-fields`（31 行）存在於 EN 目標頁標題集；`order_fill_voided.md` 兩處（19 行正文＋64 行譯註）目標存在。
- 檔頭 `../../../glossary.md`、`../../../README.md` 實存；正文一律 `../../../../docs/concepts/...` EN 全路徑慣例貫徹；對外 URL 0 條；code block 自包含（handler 片段，無跨檔依賴）。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 9/9 列欄位名、Python 型別（`VenueOrderId` 或 `None` 等）、必填/預設（`None`／必填／`False`）與 EN 逐列對應；`is_quote_quantity` 說明「是否以計價貨幣（quote currency）計」＝EN "denominated in the quote currency"。
- 譯註宣稱逐條核實：①「計價貨幣（quote currency）」glossary B 表已登錄——glossary.md:207（base/quote/cost currency 詞對家族）屬實；②「計算保護價（protection price）」未登錄——glossary 全文 0 命中屬實；③見上方 R5 取證。三條全真。

### 6. Signal/Noise ✅

- High Signal 充分：毛額數量契約＋leaves 推導式、adapter 淨額化＝扣減兩次的失敗模式、終態對帳例外（quantity 語義切換）——皆為不可從 API 簽名推得的行為契約。
- Low Noise 控制良好：術語機械保留、code block 逐字鏡像；譯註 3 條皆可稽核。無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 33-42 | 欄位表 3 個單格溢出分隔線（CJK 顯示寬度，程式量測）：40 行 col3「委託（order）的計算保護價（protection price）。」47>44、41 行 col0 `` `is_quote_quantity` `` 19>18、41 行 col3「…以計價貨幣（quote currency）計。」53>44。另有格式殘差：40 行 `` `protection_price` `` 後雙空格、41 行 `` `is_quote_quantity` `` 貼管線無空格——EN 側表格經 prettier 對齊，ZH 換譯後未重排。markdown 渲染不受影響，違反 corpus「最長格定欄寬」標準。 |
| 🟢 | 自洽（跨頁） | 13（vs order_canceled.md:13） | 同一 EN 短語 "local order emulator"（泛稱）兩頁兩形：本頁「本地 order emulator」（保留泛稱英文）、order_canceled.md「本地 `OrderEmulator`」（類別名反引號）。分屬 events-C／events-A 兩批的批次級變體；語義均可辨，登記 corpus 層調和項。 |

### 改善建議

1. （🟡 應修，可交格式工單）欄位表以最長格重排三欄（col0 ≥19、col3 ≥53）並統一 padding，機械可做、不涉文字變更。
2. （🟢 登記）"local order emulator" 譯形（泛稱 vs 類別名）登記 corpus 層調和項，與 events 家族一併裁決。

### 結論

六維全數通過（精準度內容面乾淨）；無 🔴、1 🟡（表格欄寬＋padding 殘差，格式層）、1 🟢（跨頁 emulator 譯形變體）。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——Contract 毛額規則＋終態對帳例外與 EN 及 order_fill_voided.md 互相印證。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
