# consistency 六維單檔檢查：concepts/instruments/equity.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/equity.md` | **評分**: 94/100

檢查基準：全文完整讀取（115 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/equity.md`（102 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+8/−5，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-B 批 receipt equity 列（A1／B1／C1-F1）獨立複核；欄位表 17 列程式比對＋U+2011 掃描；code block 逐位元組 diff；:::warning 新增段（B 類）逐句對照；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `a51a990326adf584afacd596c399c34ec435e654`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（17/17 列，instrument_id…info）；費率列零殘留（僅譯註 114 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011（含 `whole‑share` 舊形）／NBSP／零寬全 0 命中——receipt equity 列「U+2011 zh 譯『整股』不含連字號零改動」宣稱屬實。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 10 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt equity 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| F1 | 欄位表刪 `maker_fee`/`taker_fee`（C 從寧）＋譯註補 v2 說明 | PASS | 17 列與 EN 1:1、費率列零殘留；譯註 3（114 行）v2 說明行在場（B 批慣例形） |
| A | `lot_size` 列 `whole‑share`（U+2011）→ `whole-share`：zh 零改動 | PASS | 25 行「board lot 或整股的每手數量（lot size）。」＝EN "Board lot or whole-share lot size."；全檔 U+2011 掃描 0 命中 |
| B | 新增 `:::warning`：size precision 固定零＋`RiskEngine` 拒絕超精度＋碎股被拒 | PASS | ZH 48-50「`Equity` 將數量精度固定為零。`RiskEngine` 會**拒絕**任何數量精度超過金融商品（instrument）數量精度的委託（order），因此**碎股（fractional share）數量會被拒絕**。」＝EN 43-46；「拒絕」對應 denied 語境（glossary.md:280 區分）；「碎股（fractional share）」B 詞括注在場（receipt 新術語待辦項——zh-TW 慣用語落地）；warning 位於行為清單後＝EN 版序 |

### 1. 自洽性 ✅

- 「上市股票、ETF 或類似的現金市場證券」（12 行）＝EN "listed share, ETF, or similar cash-market security"；與導讀「現貨股票」（8 行）定位一致。
- 數量精度恆為零語義三處同語：導讀（8 行）、行為（43 行）、warning（49 行）；譯註 1（台股一張/美股 round lot 由 `lot_size` 承載）與欄位表 `lot_size` 列互證。
- 「整股（整數單位）」與「整股數量」（43 行）用語連貫。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表 `isin` `None` 預設 vs 譯註 2「查無時為 `None`」——互證一致。
- 跨頁：與 commodity（同 `Spot` 類別、允許負價格）分工清楚——本頁無負價格 bullet（EN 亦無），無誤抄；與 tokenized_asset 互引（鏈下 vs 鏈上）對稱。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為＋warning（40-50）、Example→範例（52）、Adapters（98）、Related guides→相關指南（105）。
- :::warning 位於行為清單後、範例前＝EN 43-46 版序；ZH 增設節位置與家族模板一致：導讀（6）、譯註（110，倒數第二 H2）；相關指南 2 條 1:1（107-108 行）。

### 4. 自包含 ✅

- 10 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link currency_pair/commodity/tokenized_asset、Adapters 2 條（databento/interactive_brokers）、相關指南 2 條（data/、value_types.md）全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 17/17 列與 EN 逐列對應（`isin` `Option<Ustr>`/`None`、`lot_size` `Option<Quantity>`/`None`、margin 預設 `0`）。
- 行為 5 bullet＝EN 35-39（`Equity`/`Spot` 類別、精度恆零、乘數與 size increment 為一、無 base currency/到期/strike/option kind/inverse flag、價格限制僅 venue 公布時）。
- 實例列舉 `AAPL.XNAS`/`MSFT.XNAS` 逐字＝EN 7；範例數值經 code 逐位元組比對覆核（`US0378331005` ISIN/`100` lot_size）。
- 譯註 1/2 屬實（lot_size 承載整股單位、isin 填入條件）。

### 6. Signal/Noise ✅

- High Signal 充分：size precision 硬性約束＋碎股被拒（warning）、整股單位由 `lot_size` 承載（譯註 1）、isin 條件填入（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁） | 49 | 「碎股（fractional share）」首現括注在場，但 glossary 尚未收錄該詞（receipt 新術語待辦項維持未結）——非本頁缺陷，登記待 glossary session。 |

### 改善建議

1. （🟢 登記）fractional share 入表事宜隨 receipt 待辦交主 session。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢（glossary 待辦登記項）。對齊宣稱三方機械驗證成立；欄位表序列 17/17 一致；code block 2/2 逐位元組相同；:::warning（B 類）三要素（精度固定零／`RiskEngine` 拒絕／碎股被拒）逐句對齊；U+2011 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
