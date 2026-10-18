# consistency 六維單檔檢查：concepts/instruments/crypto_option.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/crypto_option.md` | **評分**: 91/100

檢查基準：全文完整讀取（165 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/crypto_option.md`（149 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+3/−9，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt crypto_option 列（A=5／C=1——`min_quantity` 預設 `1`→`None`）獨立複核；欄位表 28 列程式比對＋預設欄逐列對照；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `aff25872c1a42d18a071dca318766afe72da5c43`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（28/28 列，含 `option_kind`/`strike_price`）；費率列零殘留（僅譯註 164 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——`rust_decimal_macros::dec` 依 EN 保留（margin `dec!(0)` 仍用）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 11 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt crypto_option 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 欄位表 `min_quantity` 預設 `1` → `None` | PASS | ZH 38 行 `min_quantity`｜`Option<Quantity>`｜`Quantity \| None`｜**`None`**——預設欄已為 `None`；說明欄「委託（order）數量下限。」文字未動；同名 `max_quantity` 列（37 行）維持 `None` 不動——C 類三要點（僅改預設／說明不動／同名列不動）全落地 |
| F1/F2/F4a | 家族共通項 | PASS | 費率列/行零殘留；50 行 `**註**：`；147 行粗體導語＋4 bullet（Bybit/Deribit/OKX/Tardis）＝EN 139-143 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「賣權（put）／買權（call）」（9、13、27 行）全頁統一；「履約價（strike price）」（9、13、28 行）統一（H1 語境用「履約價（strike）」簡形於譯註 1——括注場一致）。
- 導讀「依幣別組合可為線性、反向或 quanto」與行為 56 行同語；譯註 2 對 USD 報價/BTC 結算 `is_inverse=False` 的解說與 crypto_futures_spread 譯註 2 同構（Deribit 家族慣例）。
- 表格欄寬：1 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 3「數量可為小數（`size_precision=1`、`min_quantity=0.1`），與整數口數的 `OptionContract` 不同」——zh 自有增值層，與 code 數值相符（非 EN 宣稱，屬可靠補充）。
- 跨頁：與 option_contract（整數口數）的對照由 EN 正文「Use `OptionContract` for non-crypto listed options」定位，譯註僅補量維度對照，不越界。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（52）、Example→範例（59）、Adapters（145）、Related guides→相關指南（154）。
- ZH 增設節位置與家族模板一致：導讀（7）、譯註（159，倒數第二 H2）；相關指南 2 條 1:1（156-157 行＝EN options/crypto_option_spread）。

### 4. 自包含 ✅

- 11 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link option_contract/crypto_option_spread、Adapters 4 條 integrations 路徑、相關指南 `../options.md` 全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 28/28 列與 EN 逐列對應（`quote_currency`「權利金報價所用的貨幣」＝EN "currency the premium is quoted in"）；margin 預設 `0`。
- 行為 4 bullet＝EN 46-49（類別、kind+strike 決定報償形狀、線性/反向/quanto、`OptionContract` 指引）。
- 實例列舉「BTC 與 ETH 選擇權」＝EN 7；範例數值經 code 逐位元組比對覆核（`BTC-13JAN23-16000-P.DERIBIT`/`"16000.00"`/`PUT`/`0.1`/`10.00 USD`/`margin_init=Decimal(0)`）。
- 譯註 1（代號四段解讀）屬實——`BTC-13JAN23-16000-P`＝標的－到期－履約價－種類，與 code 字串逐段對應。

### 6. Signal/Noise ✅

- High Signal 充分：kind/strike 報償語義、小數數量 vs 整數口數的家族差異（譯註 3）、Deribit 結算慣例（譯註 2）、代號解讀（譯註 1）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 36 | 欄位表 col4 lot_size 說明格溢出（52>44，程式量測）——crypto-future 報告 🟡 同款，五頁家族殘留。 |

### 改善建議

1. （🟡 應修，格式工單）col4 加寬至 ≥52——與 crypto-future/crypto-futures-spread/crypto-option-spread/perpetual-contract 同批。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 28/28 一致且 `min_quantity` 預設 `None` C 類變更三要點全 PASS；code block 2/2 逐位元組相同；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 兩項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
