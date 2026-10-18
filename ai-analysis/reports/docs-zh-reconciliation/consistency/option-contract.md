# consistency 六維單檔檢查：concepts/instruments/option_contract.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/option_contract.md` | **評分**: 93/100

檢查基準：全文完整讀取（142 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/option_contract.md`（128 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+2/−4 numstat＝+4/−5 hunk 行，與 receipt 記錄一致）逐 hunk 核對；W1 instruments-B 批 receipt option_contract 列（A1／C1-F1）獨立複核；欄位表 26 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `00b4f8bf4f6f6aac4e86b16054ba423547e628a4`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（26/26 列）；費率列零殘留（僅譯註 141 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt option_contract 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| F1 | 欄位表刪費率兩列＋譯註補 v2 說明 | PASS | 26 列與 EN 1:1、費率零殘留；譯註 3 在場 |
| F2/F3 | 家族共通項（Note 格式、adapters 導語） | PASS | 47 行 `**註**：`；127 行粗體導語形＋2 bullet（Databento/IB）＝EN 121-125 |

### 1. 自洽性 ✅

- 「掛牌賣權（put）或買權（call）」（8、12 行）與欄位表 `option_kind`「賣權（put）或買權（call）」（25 行）同語；與 crypto_option 用語零變體。
- 「整數口數」（8、32、52 行）貫穿（`size_precision` 固定 `0` 語義）；與 crypto_option 譯註 3（小數數量對照）的分工宣稱互補不矛盾。
- 「履約價（strike price）」（8、12、26、53 行）統一（譯註 1 簡形「履約價（strike）」括注場一致）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 2「一張（1 口）控制 100 股，即 `multiplier=100`」vs code `multiplier=Quantity::from("100")`——互證一致；權利金以每股報價、名目＝權利金×數量×乘數的算式與譯註 1 OSI 代碼解讀相容。
- 跨頁：與 crypto_option 的分工句（54 行「標的與結算為加密貨幣的選擇權，請使用 `CryptoOption`」）＝EN 47，方向正確。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（49）、Example→範例（56）、Adapters（125）、Related guides→相關指南（132）。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（137，倒數第二 H2）；相關指南 2 條 1:1（134-135 行＝EN options/crypto_option）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_option/option_spread、Adapters 2 條 integrations、相關指南 `../options.md` 全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 26/26 列與 EN 逐列對應（`strike_price` `Price` 必填、`size_precision` 固定 `0`、`min_quantity` 預設 `1`、margin 預設 `0`）。
- 行為 4 bullet＝EN 43-47（`Option` 類別、整數口數、kind+strike 報償形狀、`CryptoOption` 指引）。
- 實例列舉「股票選擇權、指數選擇權與期貨選擇權」＝EN 7；範例數值經 code 逐位元組比對覆核（`AAPL211217C00150000.OPRA`/`GMNI`/`150.00`/`100`）。
- 譯註 1（OSI 格式：標的＋到期日＋C/P＋履約價×1000）屬實——與 code 代號逐段對應。

### 6. Signal/Noise ✅

- High Signal 充分：整數口數約束、乘數=100 的美式股票選擇權慣例（譯註 2）、OSI 代號解讀（譯註 1）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 29、43 | `currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 29/43 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 26/26 一致；code block 2/2 逐位元組相同；corpus 雙 gate 全綠（本頁 0 findings）；R5 兩項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
