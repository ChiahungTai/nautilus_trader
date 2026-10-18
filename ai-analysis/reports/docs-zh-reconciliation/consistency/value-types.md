# consistency 六維單檔檢查：value_types.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/value_types.md` | **評分**: 97/100

檢查基準：全文完整讀取（306 行，非 diff）；對照 EN 原文 `docs/concepts/value_types.md`（314 行，blob `2dd0c73c9ac21e8aa1c8b402312daa2e6b91d8ae`，宣稱對齊 ref `55c0e82053`）；11 個 python code block 以抽取腳本逐位元組比對（11/11 相同，exit=0）；跨頁對照對象相關節完整讀取——`ai-analysis/docs-zh/concepts/positions.md` 數值精度節（425-446 行，EN 485-521）、`backtesting/fill-prices-and-matching.md` 精度要求節（195-238 行）、`portfolio.md`（精度語彙掃描）、`overview.md` 值型別節（204-237 行）；舊語義殘留四組掃描 rg 機械執行；R5 精度語義六項對 `crates/model/src/types/`（money.rs／price.rs／fixed.rs）獨立取證。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `2dd0c73c9ac21e8aa1c8b402312daa2e6b91d8ae`：`git hash-object docs/concepts/value_types.md` 實算完全一致；`git status --porcelain docs/concepts/value_types.md` 乾淨（exit=0，零輸出）——working tree EN 零變更。
- 加強：`git cat-file -p 55c0e82053:docs/concepts/value_types.md | git hash-object --stdin` → 同 blob `2dd0c73c…`——ref commit 內容＝工作樹內容，「最後對齊 55c0e82053」的 indexed identity 宣稱精確（非 HEAD-only）。
- code block：11/11（全 python）與 EN **逐位元組相同**（sha1 兩兩一致、bytes 兩兩一致、exit=0）——writer 宣稱 11/11 verbatim 復驗屬實。
- 舊語義殘留掃描：`rg '不回傳原始型別|precision.*欄位追蹤|欄位追蹤'` 本檔 0 命中（exit=1）。
- `model.currencies` 舊 import：import 形（`from nautilus_trader.model.currencies import`）0 命中；裸字串 `model.currencies` 1 命中（303 行譯註，屬記載「已取代」的遷移說明文字，非殘留用法，判定通過並登記於證據表）。
- 深層 import 舊形：`rg 'from nautilus_trader\.[a-z_]+\.[a-z_.]+ import'` 0 命中（exit=1）；本檔全部 11 個 import 均為 v2 頂層 `from nautilus_trader.model import …`。

### 1. 自洽性 ✅

- **精度語彙三層分工貫穿全頁**：精度（precision）核心詞全頁單一；定點（fixed-point）族——定點值型別（9 行）、定點算術（13 行↔EN "fixed-point arithmetic"）、H3 定點表示（168 行↔EN "Fixed-point representation"）；固定精度（fixed precision）僅出現於「全域固定精度」（170 行↔EN "global fixed precision"），與「全域標度」（↔global scale）成對，未與「定點」混用。與 positions.md:430「保留其定點表示」、fill-prices-and-matching.md `FIXED_PRECISION`（code 常數，機械規則保留原文）跨頁各自分工，無語彙漂移。
- **不可變（immutable）**：導讀（9 行）→H2 不可變性（23）→正文粗體不可變的（27）→三好處 bullet（45-47）→精度在建構時設定且不可變（166，EN "Precision is … immutable"）→累加值節以重新賦值（252）——六處敘事互相咬合，均對 EN 逐點同構。
- **Money 精度來源敘事鏈自洽**：精度 intro（166 行）「`Money` 則使用其貨幣的精度」↔定點表示（170 行）去欄位化「精度追蹤建構時使用的小數位數」（主語是精度概念、非欄位）↔導讀（9 行）「`Money` 精度跟隨貨幣」——三處口徑一致；crates 取證互證（`crates/model/src/types/money.rs:193-202` 以 `currency.precision` 檢查、`:458-460` `as_decimal()` 以 `self.currency.precision` 縮放——Money 確無自身 precision 欄位），與 receipt §2 #8-① 的「carries ≠ stores a field」語義核對無誤。
- 高精度模式（precision mode）（170 行）↔譯註 306 精度模式（precision mode）↔overview.md:206/212（「官方 Python wheel 在所有支援平台使用高精度模式（precision mode）」）——三處同形；glossary:75 B-pair 尊重。
- 詮釋資料（metadata）三處（187、190、304 行）單一用名，glossary:183 標準譯法，與 corpus 八頁同形。
- 微幅字面變異（不影響語義）：導讀「相等比較」（9 行）vs 正文「相等性」（185 行）；「報價」（20 行）vs 「quote」（187 行）——詳問題清單 🟢。

### 2. 矛盾性 ✅

- 頁內無自相矛盾。兩處需甄別的並存陳述均為 EN 刻意結構：① 166 行「`Price`／`Quantity` 儲存明確 `precision` 欄位、`Money` 用貨幣精度」vs 185 行「`precision` 欄位決定字串格式化」——後者語境是「兩個價格」（`Price` 確有欄位），與 Money 事實不衝突，EN 188-190 行同構；② 170 行「精度追蹤…控制顯示格式化與序列化」（全型別）vs 185 行「`precision` 欄位決定…」（Price 語境）——概念層與欄位層分工，去欄位化僅針對 intro 敘述，互證成立（receipt §2 #9-① 語義正確落地）。
- **float 轉換 16/17/18 界線頁內自洽**（287 行）：≤16 支援（仍可能捨入）／17 或 18 拋 `ValueError`（不捨棄位數）——與 170 行「10^16 全域標度」、譯註 306（128 位元高精度）構成一致邊界；crates 互證：`crates/model/src/types/fixed.rs:186` `pub const MAX_FLOAT_PRECISION: u8 = 16;`、`:87` `pub const FIXED_PRECISION: u8 = 16;`（高精度建置）。
- 跨頁無矛盾：positions.md 數值精度節（440 行）「啟用 `defi` feature 時，將超過 16 個小數位的 `Price`／`Quantity` 轉換為 `f64` 會 panic，因此 `Position` 不支援 17 或 18 個小數位的成交（fill）值」——與本頁 17/18 `ValueError` 為同一 16 邊界的兩層表現（Rust panic／Python `ValueError`），譯註 305 明確橋接且歸屬準確（本次獨立核對 positions.md 原文屬實，非抄 receipt）；fill-prices-and-matching.md 精度要求節（200/206/238 行）的 `FIXED_PRECISION` 兩層規則（未超過＝寬鬆驗證、DeFi 超過＝精確精度）與本頁「17/18 僅存在於 DeFi、float 轉換上限 16」互補不矛盾——兩頁分講委託欄位驗證與型別轉換邊界，16 上限口徑一致；portfolio.md 精度語彙掃描 0 命中，無衝突面。

### 3. 順序 ✅

- EN 全部 6 個 H2 內容節在本頁 1:1 存在且順序一致：Overview→總覽（15）、Arithmetic operations→算術運算（49）、Precision handling→精度處理（164）、Type-specific constraints→型別專屬約束（210）、Common patterns→常見模式（248）；Immutability→不可變性（23）。
- H3 層級 10 節全同且順序一致：Same-type binary→同型別二元運算（53）、Unary→一元運算（96）、Mixed-type→混合型別運算（129）、Fixed-point representation→定點表示（168）、Arithmetic precision→算術精度（195）、Quantity（212）、Money（228）、Accumulating values→累加值（250）、Converting to other types→轉換為其他型別（268）、Creating from strings→從字串建立（289）。無跳級、無缺節。
- `:::` directive 兩側各恰 1 組且位置相同：:::warning（ZH 189-191 ↔ EN 196-199，均在市場資料序列化段後、算術精度節前）。`:::note`→`:::warning` 升級經 EN diff 機械復驗屬實（`git diff a369dfd5b2..55c0e82053` 顯示 `-:::note`→`+:::warning` 且「should not consolidate」→「Do not consolidate」）。
- ZH 增設節位置與 sibling 頁模板一致：導讀（7）、正文（11）、譯註（301，末個 H2）。

### 4. 自包含 ✅

- 全頁 6 條連結逐一解析：檔頭 `../../glossary.md`、`../../README.md` 實存；`../../../docs/concepts/value_types.md`（EN 原文）實存；131 行 `https://docs.python.org/3/library/numbers.html` 完整 https URL（EN 同一連結保留）；193 行 `../../../docs/concepts/instruments/index.md#precision`→EN 目標頁 `## Precision`（instruments/index.md:272）錨點存在；305 行 `../../../docs/concepts/positions.md#numerical-precision`→`## Numerical precision`（positions.md:485）錨點存在——writer 宣稱新增的 positions 交叉連結目標驗證成立。
- 譯註宣稱逐條獨立核實：303 行「strategies.md 等多處先例」——EN strategies.md:116-118 確為 `from nautilus_trader.model import …` 頂層形，屬實；306 行「overview.md『值型別（Value types）』節的精度模式範圍表」——overview.md:204 該節存在，:214（高精度模式 128 位元表，precision 16）／:224（標準精度模式 64 位元表）兩範圍表存在，「官方 wheel 恆為 128 位元高精度」（:237）原文在場。
- 讀者無需外部資訊即可理解：精度語義三層（貨幣精度／欄位／全域標度）與 float 邊界均在頁內閉環，跨頁延伸（instruments Precision、positions numerical-precision、overview 範圍表）皆有可解析連結或可查證路徑。

### 5. 精準度 ✅

- **數字全對**：至多 16 個小數位（287 行↔EN 299 "precision up to 16"）、17 或 18 拋 `ValueError`（↔EN 300）、精度 16（含）以下仍可能捨入＋float 約 16 位有效數字（↔EN 301-302）、10^16 高精度全域標度（170 行↔EN 172）、算術結果取運算元較大精度（197 行↔EN 206-207）——逐項等值；crates 端 `MAX_FLOAT_PRECISION=16`／`FIXED_PRECISION=16` 互證。
- **API 名全對**：`as_decimal()`（278、287、305 行）、`as_double()`（281、287）、`Currency.from_str()`（114、235、236、303 行）、`Quantity.from_str`／`Price.from_str`／`Money.from_str`（296-298）、`result.precision`（207）——與 EN 及 codebase 一致；`Quantity.__neg__` 回傳 `Decimal` 語義（109 行↔EN 104-105）與一元表 `-x`→Quantity 欄 `Decimal`（102 行）互證。
- code block 11/11 逐位元組相同（含 `print(type(...))` 註解的完整模組路徑 `<class 'nautilus_trader.model.Price'>` 等）；四個表（總覽、同型別二元、一元、混合型別）行列全等；三處英文金句 blockquote（25、87、183 行）與 EN 逐字相同（含 R5-1 的 "In Python," 限定詞與 R5-2 語義）。
- 微幅登記（不扣分級）：185 行「精度與相等性」對 EN "**Precision and identity**"——identity 與 Equality 兩詞統一譯「相等性」（EN 188/190/190 三處 identity/equality，ZH 同一關係單一用詞，頁內一致、無語義損失）→🟢；20 行「報價」（quotes）vs 187 行保留「quote、trade、order book deltas」→🟢。

### 6. Signal/Noise ✅

- High Signal 充分：精度來源分流（Price／Quantity 欄位 vs Money 貨幣精度）、精度控制顯示而非相等性、venue tick size 變更前後精度詮釋資料不得整併（:::warning 祈使）、float 16 邊界與 `as_decimal()` 逃生口——皆不可從 API 簽名推得的行為契約。
- 導讀（9 行）一段完成定位且與節構逐項對映（不可變、運算規則、精度語義、型別約束、常見模式），並補入 Money 貨幣精度與 float 上限兩個本次新增主題。
- Low Noise 控制良好：code block 為 EN 逐字鏡像（diff exit=0）；表逐欄譯且欄位名/API 名/enum 保留原文；譯註四條皆為可稽核裁決紀錄（import 決策＋先例、精度語義與 golden fixture 關聯、float 邊界跨頁同源、overview 範圍表定位），本次逐一複核屬實；無裸 URL、無損壞語法、無 `@` transclusion。

### R5 獨立對照（對 receipt §C 類要點逐項獨立複核，非抄 receipt）

| # | 要點 | 判定 | 證據 |
| --- | --- | --- | --- |
| 1 | Immutability "In Python," 範圍限定詞在場 | **PASS** | ZH 25 行 blockquote 逐字引 EN（"In Python, all value types are **immutable**…"）；27 行「在 Python 中，所有值型別…都是**不可變的**」——限定詞與粗體均在。 |
| 2 | Same-type binary 首句「回傳 `Decimal`」＋兩 bullet 結構 | **PASS** | ZH 76 行「…乘法、除法、整除與取模回傳 `Decimal`」（正面主張）；91/92 行兩 bullet（價格平方／無因次比值）逐一對 EN 85/86；舊主張「不回傳原始型別」rg 0 命中。 |
| 3 | Precision intro：Price／Quantity 明確 `precision` 欄位＋Money 貨幣精度兩分句 | **PASS** | ZH 166 行兩分句俱在且帶有（carries）／儲存（store）用詞分工對 EN 166-168；crates 互證 money.rs:193（`currency.precision`）vs price.rs:179（precision 欄位）。 |
| 4 | Fixed-point 去欄位化＋不得整併祈使句＋:::warning | **PASS** | ZH 170 行「精度追蹤…」（無「欄位」字樣，對 EN 173 "The precision tracks"）；189-191 行 :::warning「不得整併成單一檔案」（對 EN 196-199 "Do not consolidate"）；EN diff 復驗 note→warning 升級屬實。 |
| 5 | float 轉換新段四要點 | **PASS** | ZH 287 行：① 至多 16 個小數位；② 17 或 18 時 `float()`／`as_double()`／帶 float 運算元算術拋 `ValueError` 而非捨棄位數；③ 16（含）以下仍可能捨入（float 約 16 位有效數字）；④ 精確值走 `as_decimal()`——四點俱全對 EN 299-302。 |
| 6 | crates 取證一點（file:line） | **PASS** | `crates/model/src/types/money.rs:193-202`（`currency.precision > MAX_FLOAT_PRECISION` 檢查＋`check_fixed_precision(currency.precision)`）；佐 `fixed.rs:87`（`FIXED_PRECISION: u8 = 16`）、`fixed.rs:186`（`MAX_FLOAT_PRECISION: u8 = 16`）、`money.rs:437-443`（defi assert ≤16）、`money.rs:458-460`（`as_decimal()` 以 `currency.precision` 縮放）。 |

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準度 | 185 | 「精度與相等性」對 EN "Precision and identity"——EN 區分 identity（標題＋"not identity"）與 Equality（末句），ZH 統一為「相等性」。同一數學關係、頁內一致、無語義損失；術語扁平化登記。 |
| 🟢 | 自洽性 | 20 vs 187 | 總覽表 quotes→「報價」，187 行保留英文「quote、trade、order book deltas」——同頁中英處理不一致；187 語境近資料型別速記（corpus 對 order book 亦保留英文，order_book.md:9/13 先例），字面不一登記。 |
| 🟢 | 自洽性 | 9 vs 185 | 導讀「相等比較」vs 正文「相等性」——同概念字面微差（EN identity/equality 兩詞），語義無差。 |

### 改善建議

1. （🟢 可選）185 行標題若欲嚴格對 EN 詞形，可作「精度與同一性（identity）」或維持現狀＋首次括注；維持現狀無語義風險（頁內單一用詞）。
2. （🟢 可選）20 行與 187 行 quotes/quote 處理擇一：187 行改「報價、成交與 order book deltas」或 20 行維持、187 行加資料型別語境提示；未改前無理解障礙。
3. （🟢 登記）「相等比較／相等性」與「報價／quote」兩項若後續波次觸及本頁可一併收斂；glossary 不需新增（皆非 strict B-pair）。

### 機械驗證證據表

| 項目 | 命令 | 結果（exit code） |
| --- | --- | --- |
| EN blob 宣稱 | `git hash-object docs/concepts/value_types.md` | `2dd0c73c9ac21e8aa1c8b402312daa2e6b91d8ae`＝檔頭宣稱（一致） |
| EN 工作樹乾淨 | `git status --porcelain docs/concepts/value_types.md` | 空輸出（exit=0）——零 drift |
| ref 一致性 | `git cat-file -p 55c0e82053:docs/concepts/value_types.md \| git hash-object --stdin` | `2dd0c73c…`＝工作樹 blob——對齊 ref 宣稱精確 |
| code block 逐字 | `uv run --project python --no-sync python .agent-tmp/vt-consistency-codecmp.py`（輸出重導 `.agent-tmp/vt-codecmp.txt`） | EN 11／ZH 11，11/11 EQUAL（sha1 兩兩一致），`ALL_CODE_BLOCKS_VERBATIM_EQUAL`（exit=0） |
| 舊主張殘留 | `rg '不回傳原始型別\|precision.*欄位追蹤\|欄位追蹤' <本檔>` | 0 命中（exit=1） |
| `model.currencies` 舊 import | import 形 `from nautilus_trader.model.currencies import`／裸字串掃描 | import 形 0 命中；裸字串 1 命中＝303 行譯註遷移說明文字（非 import、非殘留，通過） |
| 深層 import 舊形 | `rg 'from nautilus_trader\.[a-z_]+\.[a-z_.]+ import' <本檔>` | 0 命中（exit=1）；11 個 import 全為 v2 頂層 `from nautilus_trader.model import …` |
| :::note→:::warning 升級 | `git diff a369dfd5b2..55c0e82053 -- docs/concepts/value_types.md` | `-:::note`→`+:::warning`＋「Do not consolidate」在場——ZH 189-191 鏡像 |
| 跨頁錨點 | `rg '^## Precision' instruments/index.md`／`rg '^## Numerical precision' positions.md` | :272／:485——193、305 行連結目標存在 |
| 譯註先例宣稱 | `rg 'from nautilus_trader.model import' docs/concepts/strategies.md` | :116-118 命中——頂層 import 先例屬實 |
| R5 crates 取證 | `rg 'currency.precision\|MAX_FLOAT_PRECISION' crates/model/src/types/money.rs` 等 | money.rs:193-202、:437-443、:458-460；fixed.rs:87、:186；price.rs:179 |
| corpus 閘門（writer 证据，本次未重跑） | receipt §6：link_check 1835 links（exit=0）／term_gate 319 pairs 0 findings（exit=0） | 引 receipt `reports/docs-zh-reconciliation/receipts/value-types.md` §6；本檔 6 連結已獨立逐條人工解析複驗 |

### 結論

六維全數通過；無 🔴、無 🟡、3 🟢（均為字面微差層級：identity 譯詞扁平化、quotes 中英處理、相等比較/相等性字面）。R5 六項獨立對照全數 PASS——精度語義核心（Money 貨幣精度、去欄位化、不得整併、float 16/17/18 邊界、as_decimal 逃生口）逐項對 EN 與 crates 雙源驗證成立，未採信 receipt 結論、全部獨立複核。機械基礎紮實：EN blob 宣稱與 ref commit 及工作樹三方一致（零 drift）、11/11 code block 逐位元組相同、四組舊語義殘留掃描全過（`model.currencies` 唯一命中為譯註遷移說明文字）、6 條連結與 3 條譯註宣稱逐一核實。可過 gate。

---

*READ-ONLY 聲明：本報告為獨立檢查產出，僅寫入本報告檔；未修改任何頁面、glossary、README 或其他檔案。working tree 其他頁面的並行未提交變更未檢查、未觸碰。*
