# consistency 六維單檔檢查：concepts/instruments/option_spread.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/option_spread.md` | **評分**: 93/100

檢查基準：全文完整讀取（139 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/option_spread.md`（126 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−5，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-B 批 receipt option_spread 列（A2／B1／C1-F1）獨立複核；欄位表 25 列程式比對；code block 逐位元組 diff；U+2011 掃描；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `4e040aaaf461a9de16a0ceaed886914f4f4bc66c`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（25/25 列）；費率列零殘留（僅譯註 138 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——含含空格與特殊字元的 venue 代號 `"UD:U$: GN 2534559"` 原樣保留。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt option_spread 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| B | 新增 Behavior 點（同 futures_spread：價差價格＋`RiskEngine` 非正價格） | PASS | ZH 53「價差價格可以為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。」＝EN 52-53——無 except 子句（與 crypto_option_spread 同款、與 futures_spread EN 亦同款——B 批兩頁 EN 均無 except）；位置＝整數口數點後、`info` 腿細節點前＝EN 序 |
| A | IB 列 `exchange‑defined`（U+2011）→ zh 零改動 | PASS | ZH 127「交易所定義的選擇權策略」不含連字號；全檔 U+2011 掃描 0 命中 |
| F1/F2/F3 | 家族共通項 | PASS | 費率零殘留；46 行 `**註**：`；124 行粗體導語＋2 bullet（Databento/IB）＝EN 119-123 |

### 1. 自洽性 ✅

- 「垂直價差、日曆價差」（8、14、25 行）用語貫穿；譯註 2 對兩者的定義（同到期不同履約價／同履約價不同到期）與用語一致。
- 「執行規則」（8、12 行）＝EN "execution rules"；「整數口數」與 `size_precision` 固定 `0`（31 行）互證。
- 「腿」語彙（54 行腿細節）與 spread 族語彙場一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 1 說 `UD:U$` 為 Databento 分組代號、`GN` 為策略型別代碼——code `strategy_type="GN"` 與解說互證。
- 跨頁：與 crypto_option_spread 行為 bullet 同構（兩頁 EN 均無 except）無變體；與 option_contract 分工（單腿/多腿）清楚。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（48）、Example→範例（56）、Adapters（122）、Related guides→相關指南（129）。
- 新增負價格 bullet 位置＝EN 序；ZH 增設節位置與家族模板一致：導讀（6）、譯註（134，倒數第二 H2）；相關指南 2 條 1:1（131-132 行＝EN option_contract/options）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link option_contract/crypto_option_spread、Adapters 2 條 integrations、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 25/25 列與 EN 逐列對應（`strategy_type`「例如垂直價差」、`size_precision` 固定 `0`、`min_quantity` 預設 `1`）。
- 行為 5 bullet＝EN 44-54（`OptionSpread` 類別、單一可交易、整數口數、負價格＋`RiskEngine`、`info` 腿細節）。
- 實例列舉「掛牌的垂直價差、日曆價差與其他選擇權策略」＝EN 9；範例數值經 code 逐位元組比對覆核（`UD:U$: GN 2534559.GLBX`/`SR3`/`"GN"`/`XCME`）。
- 譯註 1/2 屬實（SR3=三個月 SOFR 期貨、特殊字元代號由 `raw_symbol` 原樣保留、垂直/日曆價差定義）。

### 6. Signal/Noise ✅

- High Signal 充分：負價格＋`RiskEngine` 規則、含空格/特殊字元代號的保留慣例（譯註 1）、垂直/日曆價差定義（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 28、42 | `currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 28/42 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 25/25 一致；code block 2/2 逐位元組相同（特殊字元代號原樣保留）；B 類負價格 bullet 依 EN 序落地；U+2011 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
