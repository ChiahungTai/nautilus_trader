# 文檔品質檢查報告 — fill-prices-and-matching.md（concepts/backtesting）

**檔案**: `ai-analysis/docs-zh/concepts/backtesting/fill-prices-and-matching.md`（241 行，working tree 未 commit 版本）
**基準**: EN `docs/concepts/backtesting/fill-prices-and-matching.md`（239 行，blob `ce19a6564f53a88335626fd144ad033c6a537737`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔＋R5 獨立對照（gate 第 7 項）
**整體評分**: **96/100**（🔴 0／🟡 1／🟢 4；機械驗證全綠，R5 四項全 pass）

## 檢查基準

whole-document 逐段對照（非僅 diff hunk）：EN 239 行全讀、ZH 241 行全讀、HEAD 舊版 215 行全讀（殘留掃描的舊形判定基準）。跨頁對照：`trade-execution.md`（撮合/預算/消耗語彙）、`order_book.md`（book 語彙）、`fill-models.md`（滑價/殘餘規則分離）、`bar-execution.md`（intrabar 語彙）、`value_types.md`（精度語彙）、orders 群五頁（價格保護用形）。術語對照 `ai-analysis/glossary.md`。crates 取證見 R5-4。

## 第 0 節：對齊宣稱機械驗證

| 宣稱 | 驗證 | 結果 |
| --- | --- | --- |
| 檔頭 EN blob `ce19a6564f53a88335626fd144ad033c6a537737` | `git hash-object docs/concepts/backtesting/fill-prices-and-matching.md` → `ce19a6564f53a88335626fd144ad033c6a537737` | **相等** → EN 新鮮 |
| 對齊 ref `55c0e82053` | `git rev-parse 55c0e82053:docs/concepts/backtesting/fill-prices-and-matching.md` → 同 blob；`git diff 55c0e82053 -- <EN>` → 0 行 | **ref == worktree 逐字相同** |
| EN 檔乾淨 | `git status --porcelain docs/concepts/backtesting/fill-prices-and-matching.md` → 無輸出 | **乾淨** |
| ZH 檔狀態 | `git status --porcelain` → ` M ai-analysis/docs-zh/concepts/backtesting/fill-prices-and-matching.md`（未 commit，工單宣告的正常狀態） | 符合預期 |
| 變更量（receipt §8：50 insertions／25 deletions） | `git diff --stat HEAD -- <ZH 檔>` → 50 insertions／25 deletions | **相符** |

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| code blocks byte diff | 自寫腳本（`.agent-tmp/fpm_compare.py`）抽取兩檔 fenced blocks 逐一 byte 比對 | **3/3 IDENTICAL**（python/python；597/597、593/593、85/85 bytes）——復驗 writer「3/3 IDENTICAL」宣稱屬實；含 `price_protection_points=100`、`MakerTakerFeeModel(maker_rate=..., taker_rate=...)`、`Decimal("0")`、`liquidity_consumption=True`、`instrument.make_price/make_qty` 逐位元組 |
| inline code token | 同腳本：EN 全部 `` `token` `` 在 ZH 搜尋 | **34/34，missing none**（`FIXED_PRECISION`、`price_precision`、`size_precision`、`min_price`、`max_price`、`shutdown_on_error=True`、`original_size - consumed`、`ask + (points * price_increment)`、九種 order type 等） |
| 數字 | 同腳本＋rg 逐項複核 | **28 literals 全在**；腳本誤捕 8 個帶句點項（`100.05.`／`102.`／`18.`／`2.`／`3,`／`3.`／`90.`／`98.`）已以 rg 複核基形全命中（100.05×1、102×1、18×1、精度 2×1、精度 3×2、90×1、98×1、17×1）；另 1.0000×1、0.500×1、20×2、970×1、0.01、1.00、1,000、100.10/100.00、30/50 在位 |
| 標題對位 | 同腳本：`^#{2,4} `（略過 導讀/正文/譯註 包裹層） | **10/10 H2/H3 同序同級**（Fill price determination→L2/L3→L1→bar fills→Price protection→Immutability→L1 passive→Trade consumption→Limitations→Precision requirements） |
| `:::` directive | 同腳本 | **EN 0／ZH 0**，序列一致 |
| 重複括注 artifact（同行＋跨行） | 腳本 backreference 圖式＋`rg -U --pcre2 '（\s*(...)\s*）\n\s*（\s*\1\s*）'` | **現行 0 hits（兩式皆 0）**；HEAD 跨行 3 處（L13-14「（order）（order）」、L64-65「（order）（order）」、L116-117「（fill）（fill）」）全清——receipt §6 前三項 artifact 宣稱復驗屬實 |
| 舊語義殘留（工單指名三類） | 腳本＋rg 對本檔；HEAD 快照對照 | **全 0 命中**：①殘餘規則單條件舊形——HEAD L61「若該殘餘成交（residual fill）會越過配置的邊界，價格保護可阻止它」→現行三條件 bullets（L60-62）；②精度舊概括句——HEAD L184「價格與數量必須使用…`price_precision` 與 `size_precision`」＋舊表頭「不匹配的後果」（HEAD L186）→現行 `FIXED_PRECISION` 兩層規則＋「無效精度的後果」（L210）；③displayed L1 size 舊括注——HEAD L60「顯示量（display quantity）」→現行「顯示量（displayed size）」（L58），`display quantity`／`displayed L1 size` 括注全檔 0 命中 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（319 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1835 links all resolve） |
| 相對路徑 | `ls`／rg 逐一 | EN 原文、`ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/concepts/backtesting/fill-models.md` 皆存在；錨點 `trade-execution.md#trade-driven-matching` 目標存在（EN trade-execution.md L41 `## Trade-driven matching`） |
| 對外 URL | rg `https?://` 全頁 | **0 個**（無外連，免 curl） |
| glossary 收詞 | rg glossary.md | `displayed size`→顯示量（displayed size）L143、`display quantity`→顯示量（display quantity）L279 已收；`exact precision` 未收（＝receipt §3 待辦屬實，本頁 1 處括注補償）；`price protection` 未收（見 🟢-4） |

## 檢查結果

### 1. 自洽性 ✅（1 🟡）

- **層級語彙貫穿一致**：全頁「層級」11 處（L19/30/35/37/38/40/42/124/158/159/184）零變體；「檔位」0 命中。與回測群 `trade-execution.md`（層級 8 處）一致；與 glossary C 表「檔位（book level）」及 `order_book.md` 的 corpus 分歧為已知項，記 🟢-1 備裁決（同 trade-execution 報告 🟢-1）。
- **顯示量括注分流**：`displayed size` → 「顯示量（displayed size）」4 處全括注（L19/58/159/168），EN 原詞逐處匹配；但精度表 L215 `display quantity` 譯作裸「顯示數量」，偏離 glossary L279 規範形「顯示量（display quantity）」，且為 corpus 孤例——記 🟡-1。
- **價格保護一致**：5 處（L8/60/90/92/237）全同形；corpus 六頁（本頁＋orders 群 limit/limit_if_touched/stop_limit/stop_market/market）皆不括注，頁內跨頁一致（見 🟢-4 收詞建議）。
- **撮合/成交語彙**：成交（fill）、委託（order）型別/類別分流（型別=type L33、類別=class L51）、被動方（passive）、顯示量（displayed size）、消耗追蹤語彙與 trade-execution 頁零衝突。L168/175「保持未成交（fill）」＝EN "stay open"：與 orders/index.md L9 狀態詞「未成交（open）」共用「未成交」語幹，兩注並存可讀，語義等值（量未成交＝單保持 open），非衝突。
- **輕微詞形 wobble**：L206「受驗證委託（order）欄位」vs 表頭 L210「被驗證欄位」——EN 同字 "validated"（L208/L214）兩種 ZH 被動形，記 🟢-2。

### 2. 矛盾性 ✅

- **殘餘規則 unless 結構頁內自洽**：L58「除非該價格會」＋L60-62 三條件，與譯註 L237「任一條件成立，即不以差一 tick 的較差價格成交（fill）」互為同義複述；與 L64「確定性的殘餘規則…與機率性滑價分開」一致。
- **跨頁 fill-models 完美互證**：fill-models.md L37-38「這不會停用撮合引擎（matching engine）針對符合資格市價型委託（order）的另一條殘餘成交（residual fill）規則」＝本頁 L58/L64 的分離陳述；其 `:::warning`「歷史 order book 資料在成交（fill）之後保持不可變」＝本頁 L12/L131/L133。
- **跨頁 trade-execution**：其 L119-120「引擎會先扣除觸發用的 trade 已從 L2 或 L3 book 移走的量，再讓被觸發的委託（order）消耗剩餘深度」＝本頁 L183-184 逐義對應；顯示量（displayed size）/層級/預算語彙同形。
- **跨頁 value_types**：其 L287/305「精度為 17 或 18…拋出 ValueError」「defi feature 時 17 或 18 位轉 f64 panic」與本頁 DeFi 17/18 例互補不矛盾（value_types 談值型別轉換邊界、本頁談撮合引擎欄位驗證；17/18>16=FIXED_PRECISION 的關係兩頁同源）；value_types「精度控制顯示與序列化而非相等比較」屬另一層語義，無衝突。
- **跨頁 order_book.md**：全頁無「不可變/immutable/遞減/decrement」陳述（rg 0 命中）——book 不可變性為本頁自有命題，無矛盾基礎；bar-execution.md「bar 內（intrabar）」語彙與本頁 L75 同形，該頁不含 gap 語義（EN 亦然），跳空規則為本頁自有，無衝突。

### 3. 順序（對照 EN）✅

正文 10 個 H2/H3 與 EN 完全同序同級（機械比對，見證據表）；`:::` directive 兩邊皆 0。導讀 L8 列舉的行進順序（規則表→bar→價格保護→不可變性與消耗→精度）與實際節序一致。導讀/正文/譯註為 corpus 包裹層，非偏差。

### 4. 自包含 ✅

檔頭 blob 三相一致（宣稱==hash-object==ref，EN 乾淨）；本頁 5 個相對連結（EN 原文、glossary、目錄、trade-execution 錨點、fill-models）目標全存在、錨點在位；譯註指名的 trade-execution／fill-models 兩頁存在；corpus link_check 1835 連結全解析；無對外 URL、無同頁錨點。

### 5. 內容精準度 ✅

- **3/3 code blocks 與 EN 逐位元組一致**（597/593/85 bytes；兩個 BacktestVenueConfig 含 `price_protection_points`/`liquidity_consumption`/`fee_model=MakerTakerFeeModel(...)`，及 `make_price`/`make_qty` 工廠例）。
- **數字 28 literals 零缺失**：0.01→1.00 算例、100.10/100.05/100.00/30/50/970 被動成交例、100/102/98 bar 例、`0.500`+`0.500`（兩個俱全，L204）、`1.0000`（L202）、17/18/0（L206）、20（L210 段落加粗 **20 次市場資料精度不匹配**，L219）。
- **API 名逐字**：`FIXED_PRECISION`（prose 3 處＋code）、`MakerTakerFeeModel`、`fee_model`、`Decimal`、`price_protection_points`、`original_size - consumed`、`queue_position=True`、`prob_fill_on_limit`、`shutdown_on_error=True`、`price_precision`/`size_precision`——34 token 機械比對 none missing。
- **語義要點無窄化**：「觸及零或負的價格，**而金融商品（instrument）不允許這種價格**」（L62，where 子句在位）；「除非該價格會」（L58，unless 結構在位）；「以該 trade 的量為上限」的作用域主詞「**該次成交（fill）的**數量」（L66，見 R5-2）；精度兩層的方向詞（較低或相等/較高/精確）與層別（未超過 FIXED_PRECISION／DeFi 建置）全部正確（見 R5-3）；EN 引文塊 L14-15 已同步新 EN 斷句（HEAD 舊引文為「immutable. Simulated」句點形，現行為「**immutable**: simulated」冒號加粗形）。

### 6. Signal/Noise Ratio ✅

High signal 充分且落地：不可變命題＋兩控制、L2/L3 與 L1 兩規則表、三條件殘餘規則、trade 規則量上限、bar 跳空/區間兩分支、價格保護邊界公式與時點、不可變性＋逐層消耗（含 L1 被動表與 970 例、L2/L3 觸發 trade 扣除）、限制（可用量非優先序）、精度兩層規則＋六列後果表＋20 次計數＋Bar 成交量＋工廠方法——全與 EN 對位。導讀補「L1 殘量差一 tick 帶三個防護條件」「`FIXED_PRECISION` 兩層規則」兩處新要點；譯註 5 條皆為決策記錄（跳空假設、三條件複述、兩層規則複述、20 次計數重置語義、三控制正交），與正文互相印證零矛盾。兩處 EN 引文塊（L14-15、L190）為 corpus 既有慣例（HEAD L16-17/L174 已存在；trade-execution／order-book 報告同構先例）。

## R5 獨立對照（receipt §C 要點逐項對 EN 複核，不抄 receipt 結論）

| # | 要點 | 對 EN 驗證 | 結果 |
| --- | --- | --- | --- |
| R5-1 | L1 books 殘餘規則三條件 bullets 逐條＋unless 否定結構 | ZH L58＝EN L49-50：「引擎會將殘量以差一 tick 的較差價格成交（fill），**除非**該價格會」——unless 主句（預設成交）與排除語義（條件成立則不成交）未反轉；L60-62 三 bullets 對 EN L52-54 逐條：①「越過配置的價格保護邊界」＝"Cross the configured price-protection boundary"；②「越過金融商品（instrument）的 `min_price` 或 `max_price`」＝"Cross the instrument's min_price or max_price"；③「觸及零或負的價格，而金融商品（instrument）不允許這種價格」＝"Reach a zero or negative price where the instrument does not allow one"（where 子句在位，非無條件禁止零負價） | **pass** |
| R5-2 | trade 規則上限「該次成交（fill）的數量」作用域限定在場 | ZH L66＝EN L59："It caps **that fill's** quantity at the trade size" →「**該次成交（fill）的**數量，以該筆 trade 的量為上限」——上限作用域=單次 fill 非 order 剩量，限定詞在位；HEAD 舊形「並以該 trade 的量作為數量上限」（作用域含混）已消除 | **pass** |
| R5-3 | Precision requirements 全節 | ZH L198-232＝EN L195-238 逐段：①兩層規則——L200「未超過建置的 `FIXED_PRECISION`…接受較低或相等的精度」（EN L197-198）＋L202「較高的精度會被拒絕，即使多出的小數位都是零：`1.0000` 對 size 精度 3 無效」（EN L201-202 補零例在位）；L200 例「數量 `1` 對 size 精度 3、價格 `100` 對價格精度 2」＝EN L199；②L204「`0.500` 已成交（fill）、`0.500` 剩餘」＝EN L205 兩個 0.500 俱全；③L206 DeFi「要求**精確精度（exact precision）**：…要求 18 時，精度 17 與精度 0 都會被拒絕」＋「市場資料欄位必須與…`price_precision` 與 `size_precision` 完全相符」＝EN L207-210（17 與 0 雙拒、exact 完全相符均在位）；④表頭 L210「無效精度的後果」＝EN L214 "Invalid precision outcome"（HEAD 舊表頭「不匹配的後果」已除）；⑤L219-220 連續 20 次→錯誤→`shutdown_on_error=True`→有效資料重置＝EN L223-225；⑥表六列（QuoteTick/TradeTick/Bar/新委託/更新/產生的 fill）逐列對 EN L216-221 | **pass** |
| R5-4 | crates 取證（FIXED_PRECISION／精度檢查） | ①`crates/model/src/types/fixed.rs:87` `pub const FIXED_PRECISION: u8 = 16;`（defi/高精度建置）、L90/L94 `FIXED_PRECISION_STANDARD: u8 = 9`（標準建置）——「建置的 FIXED_PRECISION」兩檔實存；②`crates/execution/src/matching_engine/mod.rs:1573-1578` `price_matches_precision`：`FIXED_PRECISION.saturating_sub(precision)` 後 `raw % scale == 0`——精度≤配置者整除通過、超過者餘數非零拒絕＝「接受較低或相等、拒絕較高」（`quantity_matches_precision` L1585-1590 同構）；③`mod.rs:7738-7741` `order_precision_valid(actual, expected) = actual <= expected && raw_scales_match(actual, expected)`，`raw_scales_match`（`fixed.rs:244-246` `a == b || a.max(b) <= FIXED_PRECISION`，doc comment 明載 Defi precisions `> FIXED_PRECISION` e.g. 17 or 18 各自 native scale）——expected≤16 時 lower/equal 即過（17>16 場景 a≠b 且 max>16 → 拒），expected=18 時僅 18 過＝「精確精度、17 與 0 皆拒」；測試 `mod.rs:7954-7955` `#[case::lower(0, FIXED_PRECISION, true)]`/`#[case::equal(...)]` 直接對應文檔第一層；④`mod.rs:1495-1515` streak 邏輯：`if streak == 20 { log::error!("Precision mismatches reached {streak} consecutive events...") }`＝文檔「連續 20 次…記錄一則錯誤」 | **pass** |

**R5 彙總：4/4 項全 pass**。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 術語形偏離 glossary 單一源 | L215（精度表「新委託（order）」列） | `display quantity` 譯作裸「顯示數量」，偏離 glossary L279 規範形「顯示量（display quantity）（displayed size 家族）」；全 docs-zh corpus 孤例（其餘 5 處——orders/index.md L215-218、spec_exec_testing.md L1529——皆用規範形）。屬 HEAD 既有譯形沿用（該列 EN 無 diff），receipt §3 記為「括注分流…精度表用顯示數量」，但 glossary 已有明文規範形，分流應以括注而非異形詞為之。修法＝單點改「顯示量（display quantity）」 |
| 🟢 | 語彙分歧（已知，備裁決） | 全頁 vs glossary C 表、order_book.md | 「層級」（11 處）與 glossary「檔位（book level）」及 order_book.md 分歧——本頁依回測群（trade-execution 8 處）同群慣例，頁內用形一致；維持 receipt §3 反饋管道，待 glossary owner 裁決。無動作 |
| 🟢 | 詞形 wobble（輕微） | L206 vs L210 | EN 同字 "validated" 兩種 ZH 被動形：「受驗證委託（order）欄位」／表頭「被驗證欄位」；同概念近距離兩形，語義無損。可選統一為「被驗證」 |
| 🟢 | 導覽宣稱過寬（輕微） | L8（導讀） | 「與 trade-execution／bar-execution／fill-models 三頁**互為**交叉引用」：trade-execution 與 fill-models 確有反向引用，bar-execution 無反向引用、且正文未連結該頁（僅導讀指名）——「互為」對 2/3 頁成立。可選改「與…三頁交叉引用」或補連結 |
| 🟢 | 收詞候選（反饋管道） | 價格保護（price protection） | 本頁將其升為定義性功能詞（H2＋粗體首現＋`price_protection_points` API），orders 群五頁另有 5 處描述性用法，corpus 共 6 頁零括注；glossary 未收、receipt §3 亦未提名。建議經模板反饋提名入表（B 詞候選）；非本檔 defect |

## 改善建議

1. 🟡-1 單點修：L215「顯示數量」→「顯示量（display quantity）」，對齊 glossary L279；本檢查唯讀不代改。
2. （可選）統一 L206/L210「受驗證／被驗證」為「被驗證」；導讀「互為交叉引用」措辭放寬或補 bar-execution 連結。
3. （看板）🟢-1 層級/檔位 corpus 裁決、🟢-5 價格保護收詞，走 glossary 反饋管道；本頁無動作。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告一檔；未修改任何頁面、glossary、README；未 commit。檢查用暫存輸出（`.agent-tmp/`：`fpm_compare.py`、`fpm_compare.out`、`fpm_term_gate.out`、`fpm_link_check.out`、`fpm_zh_head.md`）已清理（僅清本工單所建檔案，並行工單暫存未動）；working tree 其他頁的並行未提交變更未檢查未觸碰。EN blob 驗證為當前值（ref `55c0e82053` == worktree == 檔頭宣稱，三相一致），若上游 `docs/concepts/backtesting/fill-prices-and-matching.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋：blob 三方一致＋變更量對 receipt §8、code block 逐位元組（3/3）、inline token 34/34、數字 28 literals（含 8 誤捕項 rg 逐項複核）、標題 10/10 與 directive 0/0 對位、重複括注同行＋跨行全掃（現行 0／HEAD 3+1 對照）、工單指名三類舊語義殘留全掃（HEAD 基形在位佐證）、term_gate/link_check 兩 corpus gate、相對路徑與錨點解析、glossary 收詞查證、crates 五點取證；R5 四項全部直接對 EN 原文（及 crates 實碼）複核，未引用 receipt 結論作為證據。回測引擎執行期行為未實跑——屬測試套件範疇，本檢查以文檔對 EN 的一致性＋crates 原始碼靜態取證為界。
