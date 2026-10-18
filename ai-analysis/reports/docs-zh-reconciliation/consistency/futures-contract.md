# consistency 六維單檔檢查：concepts/instruments/futures_contract.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/futures_contract.md` | **評分**: 93/100

檢查基準：全文完整讀取（137 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/futures_contract.md`（123 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+3/−4 numstat＝+5/−5 hunk 行，與 receipt 記錄一致）逐 hunk 核對；W1 instruments-B 批 receipt futures_contract 列（A1／B1／C1-F1）獨立複核；欄位表 24 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `8c710a67e85a6f2a31db642c7f8ddf5943e29b27`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（24/24 列）；費率列零殘留（僅譯註 136 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt futures_contract 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| F1 | 欄位表刪費率兩列＋譯註補 v2 說明 | PASS | 24 列與 EN 1:1、費率零殘留；譯註 4（136 行）v2 說明行在場 |
| B | 新增 Behavior 點 "Prices can be zero or negative." | PASS | ZH 51「價格可以為零或負。」——位置＝反向計價點（50 行）之後、整數口數點（52 行）之前，依 EN 43-45 序；句式極簡鏡像 EN |
| F2/F3 | 家族共通項（Note 格式、adapters 導語） | PASS | 45 行 `**註**：`；121 行粗體導語形＋2 bullet（Databento/IB）＝EN 115-119 |

### 1. 自洽性 ✅

- 「有日期期貨」（H1、8、12 行）＝EN dated futures 譯形統一；「整數口數」用語（8、30、52 行）貫穿（size_precision 固定 0 語義）。
- 譯註 2（`size_precision` 固定 0／`size_increment` 固定 1 硬性約束）與欄位表 30/31 行「固定 `0`」「固定 `1`」預設欄互證。
- 「計價貨幣（quote currency）與結算貨幣」（27 行 currency 列）與行為 50 行「成本、結算與計價貨幣（quote currency）都用 `currency`」一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 1「範例刻意填 `1` 以簡化（ES 真實乘數 50）」vs code `multiplier=Quantity::from("1")`——譯註如實澄清 EN 示意值，非矛盾。
- 跨頁：與 crypto_future 分工（單一貨幣 vs 標的/結算可不同）在行為末條（53 行）與導讀互引一致。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（47）、Example→範例（55）、Adapters（119）、Related guides→相關指南（126）。
- 新增負價格 bullet 位置＝EN 序（上表 B 行）；ZH 增設節位置與家族模板一致：導讀（6）、譯註（131，倒數第二 H2）；相關指南 2 條 1:1（128-129 行，continuous_futures＋crypto_future）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_future/futures_spread、Adapters 2 條 integrations、相關指南 2 條（含 continuous_futures.md 根層頁）全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 24/24 列與 EN 逐列對應（`exchange` `Option<Ustr>`/`None`、`size_precision` 固定 `0`、`min_quantity` 預設 `1`、margin 預設 `0`）。
- 行為 5 bullet＝EN 41-46（`Future` 類別、絕不反向＋單一 currency、零或負價格、整數口數、`CryptoFuture` 指引）。
- 實例列舉「股指期貨、商品期貨、利率期貨與外匯期貨」＝EN 7；範例數值經 code 逐位元組比對覆核（`ESZ21.GLBX`/`XCME`/`"0.25"`/`2021-12-17`）。
- 譯註 3（`GLBX` venue 代稱 vs `XCME` MIC 並存）屬實——code 兩值並列可證。

### 6. Signal/Noise ✅

- High Signal 充分：單一貨幣語義（與 crypto 版分工）、整數口數硬性約束、乘數示意值警語（譯註 1）、GLBX/XCME 對照（譯註 3）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 27、41 | `currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 27/41 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 24/24 一致；code block 2/2 逐位元組相同；B 類負價格 bullet 依 EN 序落地；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
