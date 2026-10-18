# 文檔品質檢查報告 — concepts/backtesting/simulation-modules.md

**檔案**: `ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md`（95 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/concepts/backtesting/simulation-modules.md`（84 行，blob `5b1cb15a59bb1aa63554d5bdf8d38de12e738181`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 1）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `5b1cb15a…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（略過 導讀/譯註） | **6/6 同序同級**（H1＋Lifecycle→生命週期＋Failure handling→失敗處理＋Python modules→Python 模組＋Linked native types→連結的原生型別＋Built-in modules→內建模組）；ZH 另有導讀/譯註 house 節 |
| code blocks | fence 抽取 | EN 0 組、ZH 0 組——vacuous pass |
| 行內 token | 腳本反查 | EN 27 個（17 uniq）**0 missing**（`Rc<dyn SimulationModule>`、`SimulatedVenueConfig`、`SimulationModuleHandle`×3、`SimulationModuleAny`×2、`pre_process`/`process`/`acknowledge`/`reset`、`BacktestEngine.add_venue`、`cdylib` 等）——receipt「17 span 全命中」宣稱獨立複驗成立 |
| 表格列 | pipe 行計數 | **8/8**（配置邊界表 4＋四欄解析表 4，皆含表頭分隔） |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences）——receipt 首輪的表頭「抽取器」裸用已修為「原生抽取器（extractor）行為」（63 行在位） |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——behavioral_models／fill-models／bar-execution／execution-flow 四連結指 EN 原文路徑＝corpus 慣例（index.md 連 execution-flow 亦指 EN，非缺陷） |
| `:::` directive | `rg '^:::'` | 1 組 `:::warning` 成對，標題中譯「共用模組狀態」＝corpus admonition 慣例 |

## 檢查結果

### 1. 自洽性 ✅

- 模擬模組（simulation module）H1 與導讀/譯註同形（execution-flow 頁既有用法，receipt 已建議收錄）；FX 展期（rollover）三處（8、73、76 行）一致，與 behavioral_models.md:47 跨頁同形——展期（FX rollover）／轉倉（期貨 roll，continuous_futures ×8、本頁 0 命中）兩分流無交叉污染（機械掃）。
- 兩張表的「儲存形式」欄（`SimulationModuleAny`／`SimulationModuleHandle`）與 warning 段、譯註 91 行的三態描述互譯一致：enum 分派↔`Any`、`Rc` 共用↔handle；「第一個失敗即停＋該時間戳起零調整」在導讀（8 行）、正文（33 行）、譯註（93 行）三處語義遞進不矛盾。
- 確認（acknowledgement）括注跟隨原文英式拼法（40、73 行）一致；撮合引擎（matching engine）／登錄表（registry）／名目金額（notional）括注統一。

### 2. 矛盾性 ✅

- 生命週期失敗 vs 診斷失敗的對比（39-42 行）＝EN 33-37：「停留在錯誤狀態直到重置」vs「不改變錯誤狀態」限定詞在位；防止失敗確認重放調整的因果句完整。
- 生命週期第 3 步（34-35 行）「批次套用→`acknowledge` 恰好一次（exactly-once），空批次亦然」與導讀/譯註同語義；「永續合約資金費用（funding）不是模擬模組」（87 行）與導讀（8 行）、譯註（95 行）三處一致，無殘留矛盾。
- 表 2「`BacktestVenueConfig` 不查詢登錄表（registry）」與 68 行「同名不相關類別不會選中已註冊抽取器（extractor）」互補不矛盾（一為配置路徑解析、一為抽取器選擇）。

### 3. 順序（對照 EN）✅

6 個標題同序同級；配置邊界表→warning→生命週期→失敗處理→Python 模組→連結的原生型別→內建模組＝EN 節序；五 bullet 快照清單、三 bullet 缺失輸入清單與 EN 順序全等。

### 4. 自包含 ✅

- 檔頭三鏈一致；導讀兩個互補頁連結（fill-models／bar-execution）與譯註 execution-flow 連結全部解析；無同頁錨點依賴。
- receipt 記錄的「behavioral_models 連結改指 EN 原文（當時尚未譯）」——ZH behavioral_models 頁現已存在，但 corpus 慣例正文連結恆指 EN 原文（index.md 對已譯頁同樣指 EN），維持現狀正確。

### 5. 精準度 ✅

- 逐句對照 EN 全文（84 行）零語義偏差：`SimulationModuleHandle` owns→「持有一個」；三態複製語義（handle 共用／enum 複製狀態／Python 橋接器同一物件＋**distinct Python objects** 粗體在位）；「same read-only exchange snapshot」→「同一份唯讀的交易所快照」；「per-instrument signed daily `Decimal` fractions of settlement notional, with separate long and short values」→「按金融商品（instrument）設定、以結算名目金額（notional）計的帶符號每日 `Decimal` 分數，多頭與空頭的值各自獨立」。
- 兩否定句逐字：「同名的不相關類別不會選中已註冊的抽取器」「並不會為跨 `cdylib` 邊界的 trait 物件建立 runtime ABI」；「defers the whole batch」→「推遲整個批次」；「logs one warning per booking date, instrument, and failure kind before quieter retries」→「對每個記帳日期、金融商品（instrument）與失敗種類各記錄一筆警告，在重試轉趨安靜之前」。
- Python 模組五 bullet（49-53 行）＝EN 44-48；A 詞 order book 保留（52 行）、基準貨幣（base currency）／部位（position）括注在位。

### 6. Signal/Noise ✅

- 導讀一段完成機制定位（可插拔／兩形式／生命週期四步／內建模組／funding 排除）＋互補頁座標；譯註五條皆高價值：形式分界＝配置邊界的後果導向重述、三態共用語義、與 execution-flow 同機制兩面、CFD swap 三輸入推遲、funding 排除的三配置層視角。
- 表格逐欄譯且型別名保留；無冗餘重複；「（EN 首句小寫 `linked` 開頭＝上游 typo）」類編輯註記未攜入正文（receipt 記錄、頁面乾淨）。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（glossary 覆蓋） | 76 | 「三倍展期（triple-roll）」無 glossary 條目（rollover 詞族亦未收，receipt 已登記）；展期／轉倉分流目前僅靠頁面慣例維持，建議 glossary 收錄時一併註記兩分流。 |

## 改善建議

1. （🟢 可選）rollover 詞族（FX 展期／triple-roll）候補 glossary C/B 表並註記與 roll（轉倉）分流——receipt 待辦已有，無需頁面改動。
