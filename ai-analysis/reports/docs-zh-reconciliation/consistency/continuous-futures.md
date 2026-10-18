# 文檔品質檢查報告 — continuous-futures.md（concepts 根層）

**檔案**: `ai-analysis/docs-zh/concepts/continuous_futures.md`（247 行，working tree 未 commit 版本：`M`，diff 23 insertions／15 deletions）
**基準**: EN `docs/concepts/continuous_futures.md`（285 行，blob `b39f8c0a11c185deb4fa10a94e39eed88ce86951`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔＋R5-lite 獨立對照（gate 第 7 項）
**整體評分**: **95/100**（🔴 0／🟡 2／🟢 4；機械驗證全綠，R5-lite 三項全 pass）

## 檢查基準

whole-document 逐段對照（非僅 diff hunk）：EN 285 行全讀、ZH 247 行全讀。跨頁對照：`instruments/futures_contract.md` 與 `instruments/futures_spread.md`（轉倉語彙）、`instruments/synthetic_instrument.md`（合成語彙）、`data/index.md`（bar 聚合權威頁＋catalog 記述）、`concepts/index.md`（連續期貨節與暫譯記事）、`positions.md`（導讀/正文包裹層慣例）。術語對照 `ai-analysis/glossary.md`（A/B/C 三表）。crates 取證見 R5-lite-3 與第 2 節。

## 第 0 節：對齊宣稱機械驗證

| 宣稱 | 驗證 | 結果 |
| --- | --- | --- |
| 檔頭 EN blob `b39f8c0a11c185deb4fa10a94e39eed88ce86951` | `git hash-object docs/concepts/continuous_futures.md` → `b39f8c0a11c185deb4fa10a94e39eed88ce86951` | **相等** → EN 新鮮 |
| 對齊 ref `55c0e82053` | `git rev-parse 55c0e82053:docs/concepts/continuous_futures.md` → 同 blob | **ref == worktree 逐字相同** |
| EN 檔乾淨 | `git status --porcelain docs/concepts/continuous_futures.md` → 無輸出 | **乾淨** |
| ZH 檔狀態 | `git status --porcelain` → ` M ai-analysis/docs-zh/concepts/continuous_futures.md`（未 commit，工單宣告的正常狀態） | 符合預期 |

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| code blocks／mermaid byte diff | 自寫腳本（`.agent-tmp/cf_compare.py`）抽取兩檔 fenced blocks 逐一 byte 比對 | **7/7 IDENTICAL**（text 239B；python 866B；mermaid×5：802B／594B／248B／466B／359B）——含 `continuous_future_transitions` params dict（`1773671460000000000`、`"6001.00"`、`"5995.50"`）與五張 mermaid 圖逐位元組 |
| inline code token | 同腳本：EN prose 全部 `` `token` `` 在 ZH 搜尋 | **55/55，missing none**（`ContinuousFutureAdjustmentType`、四個模式名、`last_post_instrument_id`、`first_pre_instrument_id`、`ES.XCME-1-MINUTE-LAST-INTERNAL@1-MINUTE-EXTERNAL`、`activation_ns`、`expiration_ns`、`set_adjustment`、`reset()`、`PriceRaw`、`bar_types = (bar_type_1, bar_type_2)` 等） |
| 數字（prose） | 同腳本 | **2/2**（code block 內數字已由 byte diff 覆蓋） |
| 標題對位 | 同腳本：`^#{2,4} `（略過導讀/正文/譯註包裹層） | **14/14 H2/H3 同序同級**（12 H2＋2 H3；`### Bounded chains`＝`### 有界鏈`、`### Chain aggregators`＝`### 鏈式聚合器` 插位正確）；包裹層與 `positions.md` 同構＝corpus 慣例 |
| directive 序列 | 同腳本：`:::` 行 | **1/1 同序同位**：`:::info`（ZH L165＝EN L197，Request flow 圖後），閉合 `:::` 成對 |
| mermaid participant 改名同步 | `participant\s+\w+\s+as\s+...` 全列舉 | ZH L151 `participant Client as Catalog or DataClient` ＝ EN L183 新名；ZH 全檔 `DataClient` 僅此 1 處且屬 `Catalog or DataClient` 複合形，**舊名單獨形 0 命中**（譯註亦無歷史記述提及） |
| 舊語義殘留：blockquote `on every` | `on every` 全檔掃 | **ZH 0／EN 0**；現行形 `on each` EN L251 ↔ ZH L212（引文塊鏡像）在位。EN mermaid L147 邊標籤 `bars at every level` 為 EN 現行內容且兩側 byte-identical，非殘留 |
| 重複括注 artifact | `（X）（X）` 相鄰重複全掃 | **0 hits** |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（312 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1830 links all resolve） |
| 相對路徑 | `ls` 逐一解析 | `../../../docs/concepts/continuous_futures.md`（repo root docs）、`../../glossary.md` 與 `../../README.md`（自 `concepts/` 上兩層＝`ai-analysis/glossary.md`、`ai-analysis/README.md`）皆存在 |
| 對外 URL | 全頁掃 | **0 個**（無外連，免 curl；EN 亦 0 links） |
| 譯註收詞宣稱 | `rg` 對 glossary／corpus | 「轉倉」沿用宣稱屬實（futures_contract.md L129、futures_spread.md L133 逐字「涵蓋轉倉調整的連續期貨序列」）；但「轉換／段／回溯・前推未登錄 glossary」宣稱與現況矛盾 → 🟡-2 |

## 檢查結果

### 1. 自洽性 ✅

- **核心術語全頁零變體**（機械計數）：轉倉 11、轉換 24、連續期貨 8、回溯 5／前推 5、資料目錄 3（L9/L144×2 皆帶（data catalog）括注）、內部聚合 4／外部聚合 1、快取 6、金融商品（instrument）6（含 H2）；變體掃描 換月／滾動／連續合約／向後／向前／區段 **全 0 命中**。工單術語清單中「收益率曲線」「持有成本」本頁（EN 與 ZH）皆 0 出現＝不適用，非缺失。
- **roll 與 transition 二詞分流正確**：EN prose 6 處 roll（轉換點轉倉、Mid-bar roll boundary、三處 Limitations、導讀）全譯「轉倉」；transition 全譯「轉換」（轉換點、轉換列、轉換表、`continuous_future_transitions` 語境），L17 「轉倉轉換（transition）清單」正確對應 EN "roll transitions" 複合詞，無混流。
- 詞形登錄狀態：轉倉／連續期貨／轉換（transition）／段／回溯・前推 均在 glossary **C 表（自然化中譯，不括注）** L394（HEAD 內已存在）；本頁首現選擇性括注（段（segment）L134 定義處、轉換（transition）L17）與 C 類規則相容。
- 微觀變體僅 L17 「時段」一處（見 🟢-2）與 L15 「人工的」措辭（見 🟢-3）。

### 2. 矛盾性 ✅

- **請求流程次序語義頁內三處互證一致**：L144（已註冊資料目錄先服務、缺口由 client 補齊）↔ L166 `:::info`（每個子回應處理時寫入快取）↔ L128/130（請求路徑 bar 落入快取／依序處理各段）↔ 架構 mermaid `ReqAgg -->|bars at every level| Cache`（byte-identical）。crates 佐證：`crates/data/src/engine/mod.rs:1148-1156`——正常 bar 請求處理中 `catalogs_registered()` 且 date-range variant 時走 `dispatch_date_range_request` 並 return，之後才 `dispatch_request_to_client`，catalog 先／client 後的次序與文檔逐義對應。
- **bounded chains 錨點映射無互換**：`last_post_instrument_id`（回溯零調整錨／前推排除較晚）與 `first_pre_instrument_id`（前推零調整錨／回溯排除較早）兩 bullets 與 EN L79-84 逐義對應，方向×運算矩陣（調整模式表＋累計公式 code block）一致。
- **mid-bar roll 不變量兩處複述一致**：L214（bar 進行中更改調整只影響後續輸入）＝L232（Bar 內轉倉邊界保留 OHLC、只對後續更新套用新調整）＝EN L253/L273-276。
- **跨頁**：`futures_contract.md` L129 與 `futures_spread.md` L133 的「涵蓋轉倉調整的連續期貨序列」與本頁轉倉語彙一致；`synthetic_instrument.md` 的「合成金融商品」（SyntheticInstrument 概念）與本頁 L100 「合成 id」（EN "synthetic id"，連續根的非 SyntheticInstrument 用法）為不同概念、無衝突；`data/index.md` 自稱 bar 聚合規則權威（INTERNAL/EXTERNAL 語意、L402 「內部聚合」）與本頁內部／外部聚合用法一致，其「catalog.md ZH 譯頁待建立」記事與本頁（不連結 catalog 頁）無矛盾；`concepts/index.md` 暫譯分歧見 🟢-1。**唯一實質矛盾為譯註對 glossary 的陳述**（🟡-2）。

### 3. 順序（對照 EN）✅

正文 14 個 H2/H3 與 EN 完全同序同級（機械比對）：調整模式→輸入（有界鏈 H3）→驗證→目標金融商品（instrument）自動合成→架構總覽→段→請求流程（鏈式聚合器 H3）→訂閱流程→來源解析→BarBuilder 調整→Bar 內轉倉邊界→限制。`:::info` directive 1 組同序同位。mermaid participant `Catalog or DataClient` 改名已同步（機械驗證表）。導讀／正文／譯註為 corpus 包裹層（`positions.md` 同構），非偏差。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等且 ref==worktree（新鮮）；本頁 3 個相對連結（EN 原文、glossary、目錄）目標全存在且解析層級正確（`concepts/` 頁的 `../../`＝`ai-analysis/`，與 `positions.md` 等 corpus 先例同式）；譯註指名的 futures_contract／futures_spread 頁存在；本頁無同頁錨點、無對外 URL；corpus link_check 1830 連結全解析。

### 5. 內容精準度 ✅（一處詞形缺例外）

- **7/7 code blocks 與 EN 逐位元組一致**（text 公式、python params、五張 mermaid）；inline token 55/55、數字零缺失。
- **API／config 名與 crates 實碼對得上**：`continuous_future_transitions`＝`crates/data/src/engine/requests.rs:34` 常數原文；`ContinuousFutureAdjustmentType` 與 `BACKWARD_SPREAD` 等字串形＝`crates/model/src/enums.rs:665-668`（`BackwardSpread = 1`）＋L2500 序列化測試 `"BACKWARD_SPREAD"`；`BarBuilder.set_adjustment`＝`crates/data/src/aggregation.rs:209`。
- **C 類語義要點無窄化**：「必須等每一部分都到達後才會推進」only-after 否定在位（L144）；「僅覆寫 `id`、`raw_symbol`」only 限定在位（L103）；「引擎不會發現轉倉、挑選合約或推斷轉倉價格」三重否定俱全（L238）；比率模式 `f64` 精度限制與價差 `PriceRaw` 精確性對舉無混（L239，crates 佐證見 R5-lite-3）。
- 例外：L100 「快查找詞」為 "cache lookups" 的錯亂詞形（🟡-1）。

### 6. Signal/Noise Ratio ✅

High signal 充分落地：四調整模式×錨點矩陣、累計公式、有界鏈錨點語義、七條驗證規則、自動合成覆寫清單、請求／訂閱兩路徑差異（cache vs msgbus）、段區間定義、四動作 roll 狀態機、來源解析樹、BarBuilder 入口調整、mid-bar 邊界、精度限制——全與 EN 對位。導讀一段濃縮全部要點；譯註 4 條皆決策記錄（譯名出處、功能面性質、回測精度提醒、原樣不譯原則）。3 個 EN 引文塊（L13/L212/L236）為 corpus 既有慣例（trade-execution 報告同構先例）。無噪音段落。

## R5-lite 獨立對照（對 EN 自驗，不抄 receipt）

| # | 要點 | 對 EN 驗證 | 結果 |
| --- | --- | --- | --- |
| R5-lite-1 | 請求流程次序語義 | ZH L144＝EN L173-176：「請求路徑**經由引擎的正常請求處理**，一次派發一個子請求。**因此**，已註冊的資料目錄（data catalog）**會先供應**某段的資料，**缺口再由 client 補齊**」——派發通道、因果連接詞、先後次序俱全；「一段的資料若分別來自資料目錄（data catalog）與 client，**必須等每一部分都到達後**才會推進」＝EN "advances only after each part arrives" only-after 條件在位；crates 佐證 `engine/mod.rs:1148-1156` catalog 分支先 return、client 後派發 | **pass** |
| R5-lite-2 | 訂閱流程四動作 numbered list 次序 | ZH L186-189＝EN L223-226，四項同為 `1.` 前綴且次序一致：①退訂來源以停用當前段（Deactivates…unsubscribing）→②套用下一段的調整（Applies…adjustment）→③訂閱新來源（Subscribes to the new source）→④為下一個轉換設好計時器（Arms the timer）；與 L177 stateDiagram `roll(deactivate, activate, schedule next timer)` 三元組相容 | **pass** |
| R5-lite-3 | crates 取證（continuous future／roll 相關 config 或聚合碼） | ①`crates/data/src/engine/requests.rs:34` `const CONTINUOUS_FUTURE_TRANSITIONS: &str = "continuous_future_transitions";`（參數鍵原文）＋`requests.rs:399` `.context("missing continuous_future_transitions")`；②`crates/model/src/enums.rs:665-668` `pub enum ContinuousFutureAdjustmentType { … BackwardSpread = 1 }`（四模式實存、字串形 `BACKWARD_SPREAD` 見 L2500）；③`crates/data/src/aggregation.rs:209-212` `pub fn set_adjustment(&mut self, adjustment: Decimal, mode: ContinuousFutureAdjustmentType)` 內 `adjustment_ratio = adjustment.to_f64()`，L244 `Price::new(price.as_f64() * self.adjustment_ratio, price.precision)`——直接證成本頁 Limitations「比率調整經 `f64` 重建 `Price`」的陳述 | **pass** |

**R5-lite 彙總：3/3 項全 pass**。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 譯文詞形錯亂 | L100 | 「下游消費者（聚合器、**快查找詞**、序列化）」＝EN "(aggregators, cache lookups, serialization)"——「快查找詞」為錯亂形（快＋查找＋詞），讀者無法映射回 "cache lookups"；應作「快取查詢」。句級語義（下游需要快取中有 `Instrument`）尚可恢復 |
| 🟡 | 譯註事實陳述過時 | L243（譯註 bullet 1） | 「『轉換』（transition）、『段』（segment）、『回溯／前推』為本頁新詞，**未登錄 glossary**」與現況矛盾：glossary C 表 L394 已登錄 轉換（transition）／段／回溯・前推（連 轉倉／連續期貨 同列），且該列在 HEAD 內已存在（`git show HEAD:ai-analysis/glossary.md` 命中 1）。應改為「已登錄 glossary C 表」或刪除該半句，避免後續重複登錄 |
| 🟢 | corpus 暫譯分歧（已知，index 頁自declare） | 本頁 vs `concepts/index.md` L42/L156 | index 頁暫譯「轉倉表（roll table）」「bar 內轉倉邊界**政策**」≠ 本頁定稿「轉換表」「Bar 內轉倉邊界」（EN "transition table"；"roll table" 於現行 EN 0 命中，暫譯為譯前 coinage）；index L156 自記「建議隨 continuous_futures 頁翻譯時列入 glossary」——該建議已由 C 表 L394 部分執行，index 頁記事待清理（committed-clean 頁，非本頁 defect） |
| 🟢 | 詞形變體（單發） | L17 | 「為每個**時段**選取真實合約」＝EN "For each time segment"——「時段」全頁僅此 1 處，與正式術語「段（segment）」（L134 定義）不同形；建議改「每個時間段」或「每段」以收斂 |
| 🟢 | 措辭 calque（輕微） | L15 | 「引入**人工的**價格跳空」＝EN "artificial price jumps"——zh-TW 慣用「人為的」；語義無誤，可選潤飾 |
| 🟢 | 一詞二義（輕微） | L84 | 「在**配置**聚合器或子段狀態之前」＝EN "before **allocating** an aggregator or child segment state"——glossary C 表 L372 已將 config/configuration 譯「配置」，此處再用「配置」表 allocating 造成同詞二義；建議「分配」或「建立」 |

## 改善建議

1. L100 「快查找詞」→「快取查詢」（🟡-1，單詞編輯）。
2. L243 譯註改寫「未登錄 glossary」半句以反映 C 表 L394 現況（🟡-2，單句編輯）。
3. （可選）L17 「時段」→「時間段」；L15 「人工的」→「人為的」；L84 「配置」→「分配」（🟢-2/3/4）。
4. （看板）`concepts/index.md` L42/L156 暫譯記事隨本頁定稿清理（🟢-1，該頁 committed-clean，另立工單處理）。本檢查唯讀不代改。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告一檔；未修改任何頁面、glossary、README；未 commit。檢查用暫存輸出（`.agent-tmp/`：`cf_compare.py`／`cf_residue.py` 兩腳本與四份輸出重導）已清理；working tree 其他頁的並行未提交變更未檢查未觸碰（glossary.md 與 concepts/index.md 僅唯讀查證，其中 glossary.md 的未提交變更內容未審）。EN blob 驗證為當前值（ref `55c0e82053` == worktree == 檔頭宣稱，三相一致），若上游 `docs/concepts/continuous_futures.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋：blob 三方一致、7/7 code blocks 逐位元組、inline token 55/55、標題 14/14 與 directive 對位、participant 改名與 `on every` 舊形殘留全掃（含 work order 指名兩類舊形之譯註歷史記述判定——本頁譯註無 DataClient 記述）、重複括注掃描、term_gate/link_check 兩 corpus gate、相對路徑解析、glossary 收詞查證；R5-lite 三項全部直接對 EN 原文（及 crates 實碼 `engine/mod.rs`、`requests.rs`、`enums.rs`、`aggregation.rs`）複核，未引用 receipt 結論作為證據。資料引擎執行期行為（catalog 先服務的實跑）未執行——屬測試套件範疇，本檢查以文檔對 EN 的一致性＋crates 原始碼靜態取證為界。
