# consistency 六維單檔檢查：concepts/instruments/synthetic_instrument.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/synthetic_instrument.md` | **評分**: 90/100

檢查基準：全文完整讀取（92 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/synthetic_instrument.md`（82 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+12/−11，與 wave-plan 底冊一致）逐 hunk 核對；W1 bt-tail 批 receipt（`receipts/w1-bt-tail.md`）synthetic_instrument 列（欄位 A 格式／範例 C code／Note 格式同步／詞形統一＋過時譯註更新）獨立複核；欄位表 8 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；「數值運算式」詞形 corpus 掃描。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `baa7658ea22c17f45a610abe8d7e7a39861f1ff7`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（8/8 列：symbol/id/price_precision/price_increment/components/formula/ts_event/ts_init）；本頁無費率欄（極簡結構）。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True；與 receipt「2/2 IDENTICAL」一致）。
- 殘留掃描：U+2011/NBSP/零寬全 0 命中；「數值表達式」舊詞形 0 命中（現形「數值運算式」，25 行）——receipt 詞形統一（表達式→運算式）落地。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 7 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（bt-tail 批 receipt synthetic_instrument 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| A（欄位格式） | Note 格式同步（斜體→粗體） | PASS | ZH 29 行「**註**：Python 由 `symbol` 與 `SYNTH` venue 組成金融商品（instrument）ID；Rust 將同一值儲存為 `id`。」＝EN 25-26 本頁專屬 Note（粗體導語＋分號分句） |
| C（code） | Rust builder 代碼逐字同步 | PASS | code block 逐位元組同 EN（`BTC-LTC`/`components`/`"(BTC.BINANCE + LTC.BINANCE) / 2.0"`） |
| 詞形 | 「數值表達式」→「數值運算式」統一 | PASS | 25 行欄位表 `formula` 說明「對成分 ID 運算的數值運算式。」＝EN "Numeric expression over component IDs."；corpus 舊詞形殘留=0（receipt 宣稱「corpus 殘留=0」複驗成立） |
| 譯註 | 過時譯註更新 | PASS | 譯註 1/2 現況無過時詞況宣稱；「衍生」欄解說與欄位表 Required/Derived 分欄對應 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「合成金融商品（instrument）」（H1、8、12 行）譯名統一；「本地」（8、12、33 行）＝EN local 語義貫穿。
- 欄位表「衍生」（Derived）欄值（`id`、`price_increment`）與譯註 1 解說（`id` 恆為 `symbol.SYNTH`、`price_increment` 恆為 `10^-precision`）互證。
- 「成分金融商品（instrument）」（14、24 行）＝component instruments——與 synthetics.md「成分」語彙場一致（receipt synthetics 列佐證：兩頁同用「成分」、spread 族才用「腿」）。
- 表格欄寬：2 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表 `price_increment` `Price`/衍生 vs 譯註 1「不需（也不能）手動指定」——欄位存在（型別形狀）與不可手動填（衍生）兩層，EN 同構非矛盾。
- 跨頁：與 synthetics.md 互引（公式語法細節在總覽頁）分工清楚——本頁僅「必須編譯通過」語義（35 行），語法細節外連（譯註 2）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為（31）、Example→範例（38）、Adapters（79，敘述句非 bullet——本頁 EN 特有形）、Related guides→相關指南（83）。
- ZH 增設節位置與家族模板一致：導讀（6）、譯註（88，倒數第二 H2）；相關指南 2 條 1:1（85-86 行＝EN synthetics/data）。

### 4. 自包含 ✅

- 7 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link synthetics.md、Adapters 節無連結（敘述句）、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 8/8 列與 EN 逐列對應（`components` `Vec<InstrumentId>`/`list[InstrumentId]`、`formula` `String`/`str`）。
- 行為 4 bullet＝EN 34-37（僅本地非 venue 可下單市場、恆用 `SYNTH`、公式必須對成分識別碼編譯通過、無 venue 限制/保證金/費用/order book/adapter metadata）。
- 實例列舉公式 `(BTC.BINANCE + LTC.BINANCE) / 2.0` 逐字＝EN 7；範例數值經 code 逐位元組比對覆核。
- 譯註 2（成分引用須與 `components` 清單一致、否則建構編譯失敗）＝行為 35 行「必須能對提供的成分識別碼編譯通過」的操作化解說，屬實。

### 6. Signal/Noise ✅

- High Signal 充分：衍生欄語義（不可手動指定）、公式編譯通過的實際語意（譯註 2）、本地/`SYNTH` 的定位。
- Low Noise：頁面極簡（EN 82 行），導讀/譯註無堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 20、21 | 欄位表 2 單格溢出（程式量測）：20 行 col4「與 venue `SYNTH` 搭配使用的合成代號（symbol）。」47>45（分隔線 45）；21 行「由 `symbol.SYNTH` 組成的金融商品（instrument）ID。」50>45。Markdown 渲染不受影響，純排版。 |

### 改善建議

1. （🟡 應修，格式工單）欄位表 col4 加寬至 ≥50 並統一 padding——與 betting-instrument 同批處理。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬 2 單格溢出——cosmetic）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 8/8 一致；code block 2/2 逐位元組相同；「數值運算式」詞形統一落地且 corpus 舊詞形零殘留；corpus 雙 gate 全綠（本頁 0 findings）；R5 四項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
