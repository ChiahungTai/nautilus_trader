# consistency 六維單檔檢查：concepts/instruments/tokenized_asset.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/tokenized_asset.md` | **評分**: 93/100

檢查基準：全文完整讀取（120 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/tokenized_asset.md`（108 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+6/−16，與 wave-plan 底冊一致）逐 hunk 核對；W1 tokenized_asset receipt（A=4／B=1／C=1——正文首段句構重寫）獨立複核，含 C 類重譯要點三件事逐項驗證；欄位表 24 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `2bea4a22a951d494061b8ec3a159762c23767cf2`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（24/24 列）；費率列零殘留（僅譯註 119 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——Rust 無 `rust_decimal_macros` import 與費率行、Python 無 `from decimal import Decimal` 與 kwargs（receipt A 項機械刪除落地）；`min_quantity` 行 trailing comma 依 EN 保留。
- 殘留掃描：U+2011/NBSP/零寬/`rust_decimal_macros`/`dec!(`/`from decimal import Decimal` 全 0 命中（receipt 殘留檢查覆驗）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（W1 tokenized_asset receipt 複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 正文首段重寫（一句拆兩句；but 對比→whose 歸屬） | PASS | ZH 12「`TokenizedAsset` 代表在加密 venue（交易場所）上追蹤另一項資產的類現貨代幣。**請用於**代幣化股票、代幣化基金或類似金融商品（instrument）。**在這類金融商品（instrument）中**，交易場所掛出的代幣以外部資產為經濟參考。」＝EN 3-5 "Use it for…. In these instruments, … a token whose economic reference…"——C 類三要點全落地：①句構重組（兩句）非沿用舊條件句；②"In these instruments" 指代落地（「在這類金融商品（instrument）中」）且 B 詞括注形完整；③whose 歸屬語義（代幣的經濟參考＝外部資產）未譯回對比 |
| A | 欄位表／Rust／Python 費率與 import 機械刪除 | PASS | 上節（code identical＋殘留全零） |
| A | `*註：…；…*` → `**註**：…。……。` | PASS | 45 行新形（鏡像 A 批譯形） |
| B | Adapters 改敘述句（單 adapter：Kraken） | PASS | ZH 109「[Kraken](…) adapter 會為 venue 有提供時的代幣化資產建立或消費 `TokenizedAsset` 金融商品（instrument）。」＝EN 102-103；bullet 摺入句中＝A 批建立譯形 |
| 譯註層 | 舊退佣譯註替換為家族標準費率譯註行 | PASS | 譯註 2（119 行）＝家族標準 v2 說明行（無 `InstrumentAny` 尾句——本頁 Rust 無包裹行，receipt 點名差異正確）；AAPLx 建模示範譯註保留（譯註 1） |

### 1. 自洽性 ✅

- 「代幣化資產」（H1、8、14、109 行）、「類現貨代幣」（8、12 行）、代幣化股票/基金用語統一；「經濟參考」（8、12 行）＝EN economic reference 兩處同語。
- 導讀（8 行）「venue 交易的是代幣，經濟參考卻是外部資產」與正文（12 行）歸屬句、譯註 1（AAPLx 建模示範：`asset_class` 填 `Equity` 經濟參考、`base_currency` 是鏈上代幣）三層一致。
- 「必要時可攜帶 ISIN」（導讀）與行為 51 行「代幣參考的是上市證券時，可攜帶 `isin`」＋欄位表 31 行 `isin` `None` 一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表 `base_currency` `Currency` 必填 vs 範例 `get_or_create_crypto("AAPLx")`——自訂加密貨幣建立（譯註 1 解說 Rust 側細節），EN code 同構。
- 跨頁：與 equity（鏈下上市股票）、currency_pair（普通現貨對）互引分工對稱（導讀＋相關指南雙向）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（47）、Example→範例（54）、Adapters（107）、Related guides→相關指南（111）。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（116，倒數第二 H2）；相關指南 2 條 1:1（113-114 行＝EN currency_pair/equity）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link currency_pair/equity、Adapters integrations/kraken.md、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 24/24 列與 EN 逐列對應（`asset_class`「經濟資產類別」＝EN "asset class of the economic asset"、`multiplier` 預設 `1`、margin 預設 `0`）。
- 行為 4 bullet＝EN 39-45（`Spot` 類別、絕不反向＋成本貨幣=計價貨幣、`isin` 條件、無啟用/到期/strike/option kind）。
- 實例列舉「加密 venue 上的代幣化股票或 ETF 代號（symbol）」＝EN 7；範例數值經 code 逐位元組比對覆核（`AAPLx/USD.KRAKEN`/`get_or_create_crypto`/`0.0001`）。
- 譯註 1 屬實（AAPLx=Kraken 蘋果股票追蹤代幣、`asset_class` 經濟參考語義）——「venue 掛代幣、經濟參考是外部資產」的建模示範與正文呼應。

### 6. Signal/Noise ✅

- High Signal 充分：代幣 vs 經濟參考的分離語義（建模決策核心）、AAPLx 示範（譯註 1）、`get_or_create_crypto` 的 Rust 側細節。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 24、43 | `quote_currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 24/43 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 24/24 一致；code block 2/2 逐位元組相同（費率/import 機械刪除落地）；C 類句構重寫三要點（兩句重組／指代落地／歸屬語義）全 PASS；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 五項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
