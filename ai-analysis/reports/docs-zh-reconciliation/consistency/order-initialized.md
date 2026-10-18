# consistency 六維單檔檢查：concepts/events/order_initialized.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/order_initialized.md` | **評分**: 93/100

檢查基準：全文完整讀取（70 行，非 diff）；對照 EN 原文 `docs/concepts/events/order_initialized.md`（59 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+2/−2，與 receipt 宣稱一致）逐 hunk 核對；W1 events-A 批 receipt（`receipts/w1-events-a.md`）order_initialized 列（全 A：`reduce_only`／`activation_price` 兩列 U+2011→ASCII，zh 譯文無感零編輯）獨立複核；欄位表 27 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 orders/emulated.md（釋出重建 `OrderInitialized`）與 glossary.md（contingency 詞幹）取證；跨頁對照 events/index.md 轉移表（:58）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `a41ea593ae397c863bf8f9e5e8a8b154a6579b72`：`git hash-object docs/concepts/events/order_initialized.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**4 單格溢出**（32 行 col3 65>46、44 行 49>46、45 行 60>46、48 行 78>46——均為 W1 未觸列的說明欄，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 全 A：`reduce_only`／`activation_price` 兩列 EN U+2011→ASCII；zh 譯文零編輯、僅檔頭更新 | PASS | EN diff 兩 hunk 均為表格內連字號正規化（語義不變）；ZH 28 行「是否帶有 reduce-only 指示」／32 行「追蹤停損單（trailing-stop order）的啟動價格（activation price）」與 EN 對應列逐字核對一致；全頁 U+2011 掃描 0 命中 |

**跨頁／譯註取證**：

- 譯註 2 宣稱「emulated 委託（order）在釋出（release）轉換為 `MARKET`／`LIMIT` 時，會另經一個新的 `OrderInitialized` 種子事件重建」：orders/emulated.md:92「它透過**另一個 `OrderInitialized` 事件**，將該委託（order）轉換為 `MARKET` 或 `LIMIT` 委託（order）」——逐字成立（EN 側 :100 同句）。
- `contingency_type` 列「連動類型」與 glossary.md:78「contingency order｜連動委託（contingency order）（OCO/OUO/OTO 家族）」詞幹一致。
- events/index.md:58 轉移表列 `on_order_initialized`（建立或物化（materialize）委託（order））——與本頁 15 行「本地建立的委託（order）與對帳（reconciliation）期間物化（materialize）的外部委託（external order）的種子」互證一致。

### 1. 自洽性 ✅

- 「種子事件」單一譯名（正文 13、15 行＋譯註 1），譯註 1 揭示其語義（一次性給定全部屬性）頁內自洽。
- 追蹤偏移（trailing offset）三列（`limit_offset`／`trailing_offset`／`trailing_offset_type`）譯形一致；「限價的／觸發價的追蹤偏移」二分＝EN "for the limit price / for the trigger price"。

### 2. 矛盾性 ✅

- 頁內無矛盾；「送上 wire 傳輸、並以相同屬性重建」（13 行）與 27 列屬性完整性同向；`reconciliation` 列（30 行）與 15 行物化語境銜接一致。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；27 列欄位順序與 EN 完全一致（程式比對 col0 簽名逐列全等）；相關指南 2 條 1:1。

### 4. 自包含 ✅

- 8 條連結程式全驗（corpus link_check 1986/1986）：`events/index.md#common-python-order-event-fields`（19 行）錨點存在；orders/emulated 連結（譯註 2）實存；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 27/27 列欄位名、型別、必填/預設與 EN 逐列對應（程式比對全等）：`Price` 或 `None`／`Decimal` 或 `None`／`list[ClientOrderId]` 或 `None` 等型別字串逐字；必填 8 列＋`None` 預設 19 列的分佈＝EN。
- 語義限定詞保留：「UNIX 到期時間戳（奈秒）」＝"The UNIX expiration timestamp in nanoseconds"；「顯示在公開 book 上的數量」＝"displayed on the public book"；「衍生出此單的主委託（primary order）」＝"The spawning primary client order ID"。

### 6. Signal/Noise ✅

- High Signal：種子事件語義（重建完備性）、wire 傳輸語境、emulated 釋出重建機制（譯註 2 跨頁取證成立）、27 列屬性全景。
- Low Noise：譯註 2 條皆有取證；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（表格欄寬） | 32、44、45、48 | col3 說明欄顯示寬 65/49/60/78 > 分隔線 46——CJK 顯示寬度溢出。四列均為 W1 未觸列（receipt 明言本頁 zh 零內容編輯），屬 v1 既有 cosmetic；內容與 EN 逐列一致。 |

### 改善建議

1. （🟢 可選）四列說明欄寬對齊（cosmetic，全表需重排）。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 PASS（全 A 批，零編輯宣稱屬實）；27 列欄位表程式比對逐列全等——events 家族最大表格零漂移；譯註 2 的釋出重建宣稱跨頁碼源核實成立。無 🔴、無 🟡、1 🟢（v1 既有欄寬 cosmetic）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
