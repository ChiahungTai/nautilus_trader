# consistency 六維單檔檢查：concepts/instruments/futures_spread.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/futures_spread.md` | **評分**: 93/100

檢查基準：全文完整讀取（139 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/futures_spread.md`（126 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−5，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-B 批 receipt futures_spread 列（A2／B1／C1-F1）獨立複核；欄位表 25 列程式比對；code block 逐位元組 diff；U+2011 掃描（IB 列 exchange‑defined 項）；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `38b9ed443aa53e6784d97f468705b1f587efe273`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（25/25 列）；費率列零殘留（僅譯註 138 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011（含 IB 列 `exchange‑defined` 舊形）／NBSP／零寬全 0 命中——ZH 127「交易所定義的期貨策略」不含連字號，receipt「zh 不含連字號零改動」宣稱屬實。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt futures_spread 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| B | 新增 Behavior 點：價差價格可零/負＋`RiskEngine` 對此類別接受非正價格 | PASS | ZH 53「價差價格可以為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。」＝EN 52-53——位置＝整數口數點（52 行）之後、腿資料點（54 行）之前，依 EN 序；「非正價格」（含零）用語與 crypto 價差版同款 |
| F1 | 欄位表刪費率兩列＋譯註補 v2 說明 | PASS | 25 列與 EN 1:1、費率零殘留；譯註 3 在場 |
| A/F3 | IB 列 U+2011 零改動＋adapters 導語 | PASS | U+2011 掃描 0 命中；124 行粗體導語形＋2 bullet（Databento/IB）＝EN 119-123 |

### 1. 自洽性 ✅

- 「多於一腿」（8、12 行）＝EN "more than one leg"；「腿」語彙與譯註 1（兩腿、各腿明細）貫穿——spread 族「腿」語彙場（與 synthetics「成分」分工，receipt synthetics 列佐證）。
- 「日曆價差、跨商品價差」（8、12、25 行）與實例句（14 行）、譯註 2（ES 2024 六月−九月日曆價差）一致。
- 欄位表 `strategy_type`「venue 策略型別，例如日曆價差」與 crypto_futures_spread 同款說明一致（EN 同源）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 1「一筆委託（order）同時進出兩腿、享有價差保證金折扣」——zh 自有增值層（EN 無此句），與行為「venue 將價差掛成單一可交易的金融商品（instrument）」（51 行）相容、無衝突。
- 跨頁：與 crypto_futures_spread 的 except 子句差異（期貨價差 EN 無 except、crypto 期貨價差 EN 有）——ZH 53 無「除外」＝EN 本頁現狀，正確（注意與 crypto_futures_spread.md:56 的「反向價差除外」是兩個 EN 事實，非不一致）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（48）、Example→範例（56）、Adapters（122）、Related guides→相關指南（129）。
- 新增負價格 bullet 位置＝EN 序；ZH 增設節位置與家族模板一致：導讀（6）、譯註（134，倒數第二 H2）；相關指南 2 條 1:1（131-132 行）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link futures_contract/crypto_futures_spread、Adapters 2 條 integrations、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 25/25 列與 EN 逐列對應（`strategy_type` 必填、`size_precision` 固定 `0`、`min_quantity` 預設 `1`）。
- 行為 5 bullet＝EN 47-54（`FuturesSpread` 類別、單一可交易、整數口數、負價格＋`RiskEngine`、adapter 詮釋資料腿資料）。
- 實例列舉「掛牌的期貨日曆價差與交易所支援的價差市場」＝EN 9；範例數值經 code 逐位元組比對覆核（`ESM4-ESU4.GLBX`/`"EQ"`/`2022-06-21`→`2024-06-21`）。
- 譯註 1/2 屬實（單一代號價差 vs 自行組兩張單腿、EQ=Databento CME 口徑分類代碼）。

### 6. Signal/Noise ✅

- High Signal 充分：交易所定義價差 vs 自組腿的差異（譯註 1）、負價格＋`RiskEngine` 規則、腿明細在 adapter metadata（行為末條）、EQ 代碼解讀（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 28、42 | `currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 28/42 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 25/25 一致；code block 2/2 逐位元組相同；B 類負價格 bullet 依 EN 序落地；U+2011 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
