# consistency 六維單檔檢查：concepts/instruments/perpetual_contract.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/perpetual_contract.md` | **評分**: 91/100

檢查基準：全文完整讀取（139 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/perpetual_contract.md`（125 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+2/−8 numstat＝+4/−9 hunk 行，與 receipt 記錄一致）逐 hunk 核對；W1 instruments-B 批 receipt perpetual_contract 列（A1／C2-F1 含 code）獨立複核；欄位表 26 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；跨頁對照 crypto_perpetual（型別分工）。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `cfd7596c86fe90850cc4c6a867f9332323ad2318`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（26/26 列）；費率列零殘留（僅譯註 138 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——Rust builder 無 `.maker_fee()`/`.taker_fee()`、Python 無對應 kwargs（receipt C code 項落地）；`rust_decimal_macros::dec` 與 `from decimal import Decimal` 依 EN 保留（margin `dec!(0.03)`/`Decimal("0.03")` 仍用）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt perpetual_contract 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C（code） | Rust 範例刪 `.maker_fee()`/`.taker_fee()`；Python 刪對應 kwargs | PASS | code block 逐位元組同 EN（上節）——兩範例費率行不存在；margin 行在場證 import 保留正確 |
| F1 | 欄位表刪費率兩列＋譯註補 v2 說明 | PASS | 26 列與 EN 1:1、費率零殘留；譯註 3 在場 |
| F2/F3 | 家族共通項（Note 格式、adapters 導語） | PASS | 47 行 `**註**：`；124 行粗體導語＋2 bullet（Architect AX/Binance）＝EN 116-120 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「泛用永續」（8 行）／「通用永續期貨合約」（12 行）＝EN generic perpetual 分工用語；`PerpetualContract` 型別名保留。
- 與 `CryptoPerpetual` 分工語義三處同語：導讀（8 行）、正文（12 行）、行為末條（55 行「基準資產是貨幣的加密永續，請使用 `CryptoPerpetual`」）＝EN 48。
- 「基準貨幣（base currency）」（24、53 行）glossary 三詞組詞場；「線性合約通常以計價貨幣（quote currency）結算」（54 行）＝EN 46 typically 語義。
- 表格欄寬：1 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表 `base_currency` `Option<Currency>`/`None`（反向合約必填）vs 行為「反向合約需要基準貨幣（base currency）」（53 行）——互證一致；範例 `is_inverse=false` 仍填 base_currency=EUR（顯式給值，EN code 同構）非矛盾。
- 跨頁：與 crypto_perpetual 的結算貨幣表述（本頁線性=quote 結算 vs crypto 版結算風格三分）粒度不同但無衝突——EN 兩頁即如此。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（49）、Example→範例（57）、Adapters（122）、Related guides→相關指南（129）。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（134，倒數第二 H2）；相關指南 2 條 1:1（131-132 行，crypto_perpetual＋data/）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_perpetual、Adapters 2 條 integrations（architect_ax/binance）、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 26/26 列與 EN 逐列對應（`underlying` `Ustr`、`multiplier`/`lot_size` 預設 `1`、margin 預設 `0`）。
- 行為 5 bullet＝EN 42-48（`Swap` 類別、無啟用/到期時間戳、反向需 base currency、線性通常 quote 結算、`CryptoPerpetual` 指引）。
- 實例列舉「非加密永續合約與 venue 專屬的合成 swap」＝EN 7；範例數值經 code 逐位元組比對覆核（`EURUSD-PERP.AX`/`0.00001`/`0.03`）。
- 譯註 1/2 屬實（`Currency` vs `Ustr` 標的分工、AX=Architect ZeroHash 平台、USD-M TradFi 語義）。

### 6. Signal/Noise ✅

- High Signal 充分：與 `CryptoPerpetual` 的分工判準（標的型別）、反向合約的 base currency 必填性、TradFi 永續語義（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 33 | 欄位表 col4 lot_size 說明格溢出（52>44，程式量測）——crypto-future 報告 🟡 同款，五頁家族殘留（crypto_future/crypto_futures_spread/crypto_option/crypto_option_spread＋本頁）。 |

### 改善建議

1. （🟡 應修，格式工單）col4 加寬至 ≥52——與 crypto-futures 家族四頁同批。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 26/26 一致；code block 2/2 逐位元組相同（費率行刪除落地、margin import 保留正確）；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
