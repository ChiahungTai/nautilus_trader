# consistency 六維單檔檢查：concepts/instruments/crypto_option_spread.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/crypto_option_spread.md` | **評分**: 91/100

檢查基準：全文完整讀取（146 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/crypto_option_spread.md`（133 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−11，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt crypto_option_spread 列（A=5／C=1——負值規則 bullet，無 except 子句）獨立複核，含與 crypto_futures_spread 禁互相複製驗證；欄位表 27 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `162520000ab620e77bdb2d992ab1da2afc620fa6`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（27/27 列）；費率列零殘留（僅譯註 145 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——`rust_decimal_macros` import 已移除（fee 為殘留唯一使用處三頁之一）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 10 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt crypto_option_spread 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 行為新 bullet（負值規則，**無** except 子句） | PASS | ZH 56「價差價格可為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。」——句尾即止、**無**「反向價差除外」＝EN 49-50（option 版無 except）；與 crypto_futures_spread.md:56 的 except 版差異保留（receipt C 要點 ①「兩頁禁止互相複製」PASS）；"non-positive"＝非正價格、`RiskEngine` 保留 |
| F1/F2/F4a | 家族共通項 | PASS | 費率列/行零殘留＋import 清理落地；49 行 `**註**：`；131 行粗體導語＋2 bullet（Deribit combo／OKX spread markets）＝EN 125-130 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「加密選擇權價差」（H1、9 行）／「策略（組合）」用語＝EN option spread/strategy(combo) 分工；「垂直價差」（27 行 strategy_type 說明）與譯註 1（CS=買權多頭價差=垂直價差）一致。
- 線性/反向/quanto（55 行）與導讀互證；譯註 2 明示「與 [CryptoFuturesSpread] 相同：USD 報價、BTC 結算下 `is_inverse=False`」——跨頁同構宣稱成立（兩頁 Deribit 慣例確實同款）。
- 表格欄寬：1 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 1 說 CS 範例是「70,000 買權 − 75,000 買權」垂直價差（買權多頭價差）——code `BTC-CS-19MAY26-70000_75000` 兩履約價與解說相符。
- 跨頁：except 子句有無的差異（上表）為 EN 刻意區分，非譯漏。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（51）、Example→範例（59）、Adapters（129）、Related guides→相關指南（136）。
- 負價格 bullet 位置＝幣別組合 bullet 後、`info` bullet 前＝EN 49-51 版序；ZH 增設節位置與家族模板一致：導讀（7）、譯註（141，倒數第二 H2）；相關指南 2 條 1:1（138-139 行）。

### 4. 自包含 ✅

- 10 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_option/option_spread、Adapters 2 條 integrations、譯註 2 cross-link crypto_futures_spread、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 27/27 列與 EN 逐列對應（`strategy_type`「venue 策略型別，例如垂直價差」＝EN "venue strategy type, such as a vertical spread"）。
- 行為 5 bullet＝EN 45-51（類別 `OptionSpread`、單一可交易、線性/反向/quanto、負價格無 except、`info` 腿細節）。
- 實例列舉「掛牌的 BTC 或 ETH 選擇權組合（combo）」＝EN 7；範例數值經 code 逐位元組比對覆核（`BTC-CS-19MAY26-70000_75000.DERIBIT`/`"CS"`/`"0.0001"`/`"0.1"`）。
- 譯註 1 屬實（CS=call spread、兩履約價編在代號）。

### 6. Signal/Noise ✅

- High Signal 充分：負價格許可（無反向例外——與期貨價差版的規則差異本身是資訊）、`info` 腿細節慣例、Deribit CS 代號解讀（譯註 1）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 35 | 欄位表 col4 lot_size 說明格溢出（52>44，程式量測）——crypto-future 報告 🟡 同款，五頁家族殘留。 |

### 改善建議

1. （🟡 應修，格式工單）col4 加寬至 ≥52——與 crypto-future/crypto-futures-spread/crypto-option/perpetual-contract 同批。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 27/27 一致；code block 2/2 逐位元組相同（import 清理落地）；C 類負值 bullet「無 except」與鄰頁差異保留驗證 PASS；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 兩項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
