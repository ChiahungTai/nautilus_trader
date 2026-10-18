# consistency 六維單檔檢查：concepts/events/position_opened.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/events/position_opened.md` | **評分**: 93/100

檢查基準：全文完整讀取（55 行，非 diff）；對照 EN 原文 `docs/concepts/events/position_opened.md`（47 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+10/−10，與 receipt 宣稱一致）逐 hunk 核對；W1 events-C 批 receipt（`receipts/w1-events-c.md`）position_opened 節（欄位 A＝手續費句與 NETTING 重開句移表後拆兩段、ZH 機械套用；譯註維護＝成本貨幣家族入 B 表）與語彙對照檢查節（avg_px_open 已知差異登記）逐項獨立複核（未抄 receipt 結論）；欄位表 9 列逐 cell 程式比對；code block 逐位元組 diff（`.agent-tmp/final-events/check_pages.py`）；殘留掃描 rg 機械執行；譯註宣稱對 glossary.md（B 表 base/quote/cost currency 家族）與 positions.md（currency-considerations／position-snapshotting 錨點）取證；跨頁對照 events/index.md 部位事件表（:101）。檢查日期：2026-10-18（final consistency 補齊批）。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `9cccdd36a682d59a426c9886c89c45cc30affef2`：`git hash-object docs/concepts/events/position_opened.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：1/1（python handler 片段，4 行）與 EN **逐位元組相同**（程式 diff identical=True）。
- 表格欄寬程式量測：**4 單格溢出**（21 行 47>43、22 行 47>43、27 行 58>43、29 行 73>43——均 col2 說明欄，cosmetic）。
- 殘留掃描：U+2011／NBSP／零寬字元 0 命中；`maker_fee`/`taker_fee`/BitMEX 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，本頁 10 條）；`term_gate.py` 336 strict B-pairs、0 bare occurrences（exit=0，本頁 0 findings）。

### R5 獨立對照（receipt 逐節處置複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| 1 | 欄位 A：手續費扣減句與 NETTING 重開句自表格前移至表格後並拆為兩段；「remains」→「stays」 | PASS | ZH 表後兩段＝EN 26-30 行結構：31 行手續費條件句（「若開倉成交（fill）的手續費以該金融商品（instrument）的成本貨幣…計價，已實現損益（PnL）會先扣除這筆手續費；否則為零」）＋33 行 NETTING 新週期句（「留在已關閉部位（position）快照中」＝EN "stays in the closed position snapshot"——stays 語義跟隨）；表格前無殘句 |
| 2 | intro「；」改句點跟隨 EN 句式 | PASS | ZH 13 行句點斷句＝EN 結構 |
| 3 | 譯註維護：成本貨幣/計價貨幣已入 B 表 | PASS | glossary.md:208「base / quote / cost currency｜基準貨幣（base currency）／計價貨幣（quote currency）／成本貨幣（cost currency）」位於 B 節——譯註 55 行宣稱成立 |

**跨頁取證**：events/index.md:101 部位事件表列「一筆成交（fill）建立新部位（position）」＋`on_position_opened`——與本頁 13 行互證一致；31/33 行帶錨點 `positions.md#currency-considerations`／`#position-snapshotting` 連結存在（corpus link_check 全綠）；譯註 1「`realized_pnl` 可以是負值（先扣手續費）」＝EN 手續費扣減句的直接推論，原文明示宣稱成立。

### 1. 自洽性 ✅

- 「開倉快照」定位貫穿導讀/正文/欄位 intro（17 行「`PositionOpened` 包含開倉快照。後續事件才公開額外的聚合與生命週期欄位」＝EN 分工句）。
- 貨幣家族詞對（成本貨幣/計價貨幣）與 glossary B 表括注形一致；`entry`／`side`／`signed_qty` 基礎欄位譯形與 position 家族一致。

### 2. 矛盾性 ✅

- 頁內無矛盾；NETTING 重開＝新週期＋舊週期 PnL 留封存快照（33 行）與譯註 1、position_changed.md（當前週期語義）一致；手續費扣減條件（以成本貨幣計價才扣）限定未弱化。

### 3. 順序 ✅

- EN H2 序（Fields→Example→Related guides）與 ZH（欄位→範例→相關指南）1:1 同序；欄位表 9 列順序與 EN 完全一致（程式比對 col0 簽名全等）；表後兩段位置＝EN；相關指南 3 條 1:1。

### 4. 自包含 ✅

- 10 條連結程式全驗（corpus link_check 1986/1986）：帶錨點 `#from-fill-to-position-the-causal-chain`（13 行）、`#position-event-fields`（17 行）、`positions.md#currency-considerations`（31 行）、`positions.md#position-snapshotting`（33 行）皆存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 9/9 列與 EN 逐列對應：`realized_pnl`「當前週期以成本貨幣…計的已實現損益（PnL）」＝EN "The current cycle's realized PnL in cost currency"；`currency` 列 glossary 家族括注形＝EN "The position quote currency" 的家族化呈現（B 表詞對落地）。
- 手續費條件句雙分支（扣減／否則為零）逐字；`LONG`／`SHORT` 列舉逐字。

### 6. Signal/Noise ✅

- High Signal：開倉快照分工、`realized_pnl` 可為負值的陷阱（譯註 1）、NETTING 重開新週期語義、成本貨幣條件扣減。
- Low Noise：譯註 2 條可稽核（glossary B 取證成立）；無重複解釋。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（表格欄寬） | 21、22、27、29 | col2 說明欄顯示寬 47/47/58/73 > 分隔線 43——CJK 顯示寬度溢出，cosmetic；內容與 EN 逐列一致。 |
| 🟢 | 精準（跨頁譯形） | 28（vs positions.md:363） | `avg_px_open` 本頁譯「平均開倉價格」（EN "The average open price"）、positions.md 譯「平均進場價格」（EN "Average entry price"）——兩頁 EN 用詞相異、譯文各自跟隨本地 EN（receipt 語彙對照節已登記為已知差異非衝突）；登記 corpus 層收線裁決項。 |

### 改善建議

1. （🟢 可選）四列說明欄寬對齊（cosmetic，需全表重排）。
2. （🟢 登記）`avg_px_open` 譯形與 positions.md「平均進場價格」的統一，屬跨頁裁決（EN 源頭用詞即不同），收線時一併處理。

### 結論

六維全數通過；對齊宣稱三方機械驗證成立；code block 1/1 逐位元組相同；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 三項全 PASS——表後兩段重排（A 類機械套用）、glossary 譯註維護落地。無 🔴、無 🟡、2 🟢（欄寬 cosmetic＋avg_px_open 跨頁譯形登記項）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
