# consistency 六維單檔檢查：concepts/instruments/commodity.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/commodity.md` | **評分**: 93/100

檢查基準：全文完整讀取（118 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/commodity.md`（105 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−8，與 wave-plan 底冊一致）逐 hunk 核對——本頁僅家族共通項＋行為首條句點切分（receipt 逐頁表）；欄位表 21 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；負價格語義與 equity（size precision warning）跨頁對照。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `6648fcc7b66e65b5ba44e25e2f33815ed887d830`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（21/21 列，instrument_id…info）；費率列零殘留（僅譯註 117 行 v2 說明——預期保留）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——無 dec!/Decimal import（本頁範例不含 margin，import 依 EN 不在）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX/`rust_decimal_macros`/`from decimal import Decimal` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt commodity 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A | 行為首條句點切分（逗號→句號，語義不變） | PASS | ZH 47-48 兩句「`Commodity` 的金融商品（instrument）類別為 `Spot`。」「允許負價格：…」＝EN 39-41 分句形（class `Spot`. / It allows negative prices: …） |
| F1 | 家族共通項（欄位表＋範例費率刪除） | PASS | 費率列/行零殘留；code identical |
| F2 | `*Note:*`→`**Note**:` | PASS | 43 行 `**註**：` 新形 |
| F4b | Adapters 改敘述句（單 adapter） | PASS | ZH 106「[Interactive Brokers](…) adapter 會為現貨商品與金屬合約建立或消費 `Commodity` 金融商品（instrument）。」——bullet 摺入句中 |

### 1. 自洽性 ✅

- 「現貨商品」（H1、9、13 行）與「現貨市場」用語分工＝EN Commodity/spot market 分工；`Commodity` 型別名保留。
- 負價格語義三處同語：導讀（9 行「特色是允許負價格…`RiskEngine` 對此明確放行」）、行為（48 行「`RiskEngine` 在委託（order）提交與修改兩側都接受負價格」）、譯註 1（與 `Equity`/`CurrencyPair` 正值要求的對照＋WTI 情境）。
- 「成本貨幣（cost currency）為計價貨幣（quote currency）」（49 行）＝crypto_perpetual/currency_pair 家族三詞組詞場（glossary.md:207）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 1「`Equity`、`CurrencyPair` 等要求正值價格」vs 本頁允許負價格——跨型別對照宣稱：equity.md EN 有無負價格 bullet？EN equity 無負價格許可（僅 commodity/futures 家族有 negative-price bullet），譯註屬 zh 自有增值層、與 EN 家族語義相符，非矛盾。
- 導讀「不是有到期日的期貨合約」與行為「有日期的交易所商品期貨請使用 `FuturesContract`」（51 行）互補一致。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（45）、Example→範例（53）、Adapters（104）、Related guides→相關指南（108）。
- 欄位表內 `ts_event`/`ts_init` 位於 `info` 前＝EN 表序（程式比對序列一致佐證）；ZH 增設節位置與家族模板一致：導讀（7）、譯註（113，倒數第二 H2）；相關指南 2 條 1:1（110-111 行）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link futures_contract/cfd、Adapters integrations/interactive_brokers.md、譯註 1 execution/index.md、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 21/21 列與 EN 逐列對應（`lot_size` `Option<Quantity>`/`None`、margin 預設 `0`）。
- 行為 5 bullet＝EN 39-44（`Spot` 類別、負價格＋`RiskEngine` 提交/修改兩側、絕不反向＋成本貨幣、無啟用/到期/strike/選擇權種類/結算貨幣欄位、`FuturesContract` 指引）。
- 實例列舉 `XAUUSD.IDEALPRO` 逐字＝EN 7；範例數值經 code 逐位元組比對覆核（`GOLD.COMEX`/`"0.01"`/`"1"`）。
- 譯註 2「COMEX 實際掛牌的是期貨；IB 的現貨貴金屬走 `IDEALPRO` 代號（symbol）」屬實（正文實例即 `XAUUSD.IDEALPRO`，範例 `GOLD.COMEX` 為 EN 原文示意——譯註澄清非改動）。

### 6. Signal/Noise ✅

- High Signal 充分：負價格許可（含 `RiskEngine` 提交/修改兩側語義）、現貨 vs 有日期期貨的型別邊界、範例 venue 示意警語（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自包含 | 115 | 譯註 1「見 [execution.md](…execution/index.md)」——連結目標正確（execution/index.md 存在），顯示名「execution.md」與實際檔名寬鬆指稱（家族性 🟢，同 funding_rate_update 報告登記款）。 |

### 改善建議

1. （🟢 可選）譯註 1 顯示名改為 `execution/index.md`（家族性一併處理）。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 21/21 一致；code block 2/2 逐位元組相同；負價格語義三處同語；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 四項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
