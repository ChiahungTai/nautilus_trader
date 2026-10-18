# consistency 六維單檔檢查：configuration.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/configuration.md` | **評分**: 95/100

檢查基準：全文完整讀取（ZH 164 行、EN 181 行，非 diff）；對照 EN 原文 working tree（blob 實算＝ref `55c0e82053` 版本，見第 0 節）；3 個 code fence 以抽取腳本＋`diff -r` 逐位元組比對（3/3 相同，exit=0）；H1-H3 標題序列機械抽取對位（內容標題 10:10，ZH 另有導讀/正文/譯註三個模板層）；`:::` directive 兩側掃描（0:0）；4 處 EN echo blockquote 以 whitespace-normalized 子串比對腳本驗證（4/4 MATCH）；術語語彙（未知欄位/預設/Option/包裝器（wrapper）/open order/in-flight）rg 掃描＋glossary 對照；跨頁對照對象——`ai-analysis/docs-zh/concepts/cache.md`、`concepts/execution/index.md`、`concepts/execution/reconciliation.md`（open order 語形）、glossary 相關條目；語義取證讀 `crates/live/src/node/config.rs` 與 `crates/adapters/bybit/src/config.rs` 實作；舊名／U+2011 殘留掃描 rg 機械執行（輸出重導檔案再讀）。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `0923988e94691df782e0ff14eb80170d5da2fa21`：`git hash-object docs/concepts/configuration.md` 實算完全一致；`git show 55c0e82053:docs/concepts/configuration.md | git hash-object --stdin` 同 blob——working tree、ref 版本、宣稱三者同一 indexed identity；`git status --porcelain docs/concepts/configuration.md` 空（exit=0），對齊以來 EN 零 drift，freshness 宣稱準確。
- code block：3/3（python×2、rust×1）與 EN **逐位元組相同**（抽取後 `diff -r` exit=0、輸出 0 行）——含 `BybitDataClientConfig` 省略 vs explicit `None` 範例、`DataEngineConfig` builder vs struct update rust block、改名後的 `LiveExecutionEngineConfig` import/constructor/assert block。writer receipt 宣稱 3:3 identical 復驗屬實。
- 舊語義殘留掃描：`rg 'LiveExecEngineConfig'` 本檔 **1 命中**（L162 譯註改名說明——刻意保留，符合預期）；正文 0 命中。U+2011（`rg $'\u2011'`）0 命中（exit=1）。新名 `LiveExecutionEngineConfig`：ZH 5 命中（L8 導讀、L129 prose、L140/142 fence、L162 譯註）＝EN 3 處（L146 prose、L159/161 fence）＋ZH 專屬層 2 處，承載位 3:3 對位。
- 術語機械 gate（corpus 級）：`link_check.py` → `[OK] link_check: 1835 link(s) all resolve`（exit=0）；`term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`（exit=0）。

### R5-lite 獨立對照（三項對 EN 自驗，禁抄 receipt）

**1. Engine configs 整節 —— PASS（全部子項）**
- **API 改名 3 處**：EN L146 prose "In `LiveExecutionEngineConfig`" ↔ ZH L129「在 `LiveExecutionEngineConfig` 中」；EN L159 `from nautilus_trader.config import LiveExecutionEngineConfig` ↔ ZH L140；EN L161 `config = LiveExecutionEngineConfig(` ↔ ZH L142——後兩者由 fence 逐位元組比對覆蓋，前者 prose 逐字同；正文舊名 0 命中，譯註 L162「三處同步」宣稱與實測一致。
- **[0, 86400] 秒約束句**：EN L177-178 "The delay must be finite and in [0, 86400] seconds." ↔ ZH L154「此延遲必須是有限值，且落在 [0, 86400] 秒的範圍內。」——字面 `[0, 86400]`、finite（有限值）、seconds（秒）三要素齊。codebase 互證：`crates/live/src/node/config.rs:64` `const DELAY_MAX_SECS: f64 = 86_400.0;`＋`:365-371` `validate_delay_secs`（`value.is_finite() && (0.0..=DELAY_MAX_SECS).contains(&value)`——inclusive range 即 [0, 86400]），且由 `:1003-1006` 以 `LiveExecutionEngineConfig.reconciliation_startup_delay_secs` 名義呼叫。
- **"After startup" 句構**：EN L171-173 四要素——①After startup＋available execution client→每 30 秒排程 open-order report requests、②each request covers only previous 60 minutes、③does not schedule periodic position report requests、④intervals positive/finite/≥1 nanosecond——ZH L152 逐一在句且同序：「啟動之後，只要 execution client 可用，此配置便會每 30 秒排程一次……回報請求，且每次請求僅涵蓋前 60 分鐘。它不會排程定期的部位（position）回報請求。所提供的定期間隔必須是正值、有限、且至少一奈秒的數值。」④的實作層證據：`config.rs:373-384` `validate_positive_interval_secs`（positive finite＋"must be at least one nanosecond"）——與延遲的 `validate_delay_secs` 為兩個獨立 validator，譯註 L162「兩組各自獨立的界限」宣稱與碼同構。

**2. 未知欄位節 Rust/Python 兩 bullet 行為分工 —— PASS**
- Rust bullet（ZH L46↔EN L46-47）：`#[serde(deny_unknown_fields)]` → **會拒絕**多餘的序列化鍵（EN "rejects extra serialized keys"）；無該屬性 → **可能接受**（EN "may accept"——hedge 語氣如實保留，未譯成「會接受」）。codebase 互證：`crates/adapters/bybit/src/config.rs:38` `#[serde(default, deny_unknown_fields)]` 直接標註於 `:47 pub struct BybitDataClientConfig`。
- Python bullet（ZH L47↔EN L48-49）：固定建構子對不支援關鍵字**引發 `TypeError`**（EN "raise `TypeError`"）；`DataActorConfig`、`StrategyConfig`、`ExecutionAlgorithmConfig` 三者**接受** Python 子類別額外關鍵字——拒絕/放行主體分工與 EN 逐項對位，無端點錯置。
- 前導（L44「各自獨立強制」＝EN "enforce ... independently"）與收束（L49 EN echo＋L51 譯文「不要從一條建構路徑的嚴格度，推論另一條」）齊。

**3. crates/ 取證（一點）**：`crates/adapters/bybit/src/config.rs:121-129` `impl Default for BybitDataClientConfig`——`Self { update_instruments_interval_mins: Some(60), instrument_poll_interval_secs: Some(60), ..Self::builder().build() }`，即 `::default()` 路徑覆寫出 `Some(60)`、`builder().build()` 路徑留 `None` 的**碼層實證**，同時支撐本頁兩處 load-bearing 宣稱：adapter 表 `Some(60)` 預設（ZH L119↔EN L133）與「`Default` 路徑與 builder 路徑有所分歧」（ZH L123↔EN L137-139）。另 `config.rs:125` 即 `instrument_poll_interval_secs: Some(60)`。

### 1. 自洽性 ✅

- **Option 語義**：`Option<T>`／`Some(value)`／`None` 全形貫穿（L8、L20-22、L25-27、L57、L84、L119 `Option<u64>`、L123），與節標題「Option 語義依欄位而定」（L20↔EN L17）同語彙；「欄位的文件定義其含義」加粗（L22）與 EN "**field documentation defines its meaning**" 對應，無變體。
- **未知欄位**：「未知欄位」三處（L8 導讀、L42 標題、L44 正文）用名單一，無「不明欄位／未知字段」異形。
- **預設值語彙**：「預設／預設值」16 行全形單一（8、18、22、29、31、33、57、84、88、90、109、111、129、131、154、161、163），`缺省`／`默認` 0 命中；code 內 `default`（`#[builder(default = value)]`、`#[serde(default)]`、`Default::default()`）按原文保留不譯，prose 與 code 兩層分明。
- **B-pair 用形**：`包裝器（wrapper）` 4 處全形（8、57×2、84）＝glossary.md:262 條目形式；`金融商品（instrument）` 3 處全形（84、119、123）無「商品」縮略；`委託（order）`、`部位（position）`、`對帳（reconciliation）`、`成交（fill）`、`在途（in-flight）委託（order）`（L134——in-flight 連字拼法跟隨原文，符合 glossary.md:473 拼法註記）全形一致。
- **`未成交（fill）委託（open order）`**：頁內 2 處（135、152）形體一致，但與 glossary 條目形有出入——見問題清單 🟡-1。

### 2. 矛盾性 ✅（含 1 項跨頁語形分歧，登記 🟡）

- **頁內：未知欄位分工 vs Python 配置節**：L46-47（serde 屬性拒絕／無屬性可能接受；`TypeError`／子類別額外關鍵字）與 L57（省略＝明確傳 `None`）、L61（三者接受額外欄位）分工互補無矛盾——L61 的重複列舉為 EN L68-69 自身的重述鏡像，非譯文添加。
- **頁內：Engine configs 約束與表格互證**：表 L133 `reconciliation` 預設 `True` ↔ L154「預設為 `True`」；表 L134-135（`2_000`/`5_000` 具體預設）↔ L129「有具體預設」；fence 斷言 `position_check_interval_secs is None  # Disabled by default` ↔ L137「啟用或停用各自的定期檢查」↔ L152「不會排程定期的部位（position）回報請求」三方一致；L152 間隔約束（正值/有限/≥1ns）與 L154 延遲約束（有限/[0, 86400]）為兩組界限，碼層兩個獨立 validator 互證，非矛盾。
- **頁內：`None` 映射語義**：L84（Python `instrument_status_poll_secs=None` 保留 60 秒預設；Rust 呼叫端可設 `None` 停用）↔ L121-123（Python 暴露名 `instrument_status_poll_secs`；`builder().build()` 留 `None`）↔ 表 L119 `Some(60)`——三處與 `crates/adapters/bybit/src/config.rs:121-129` 的 Default 覆寫實作互證自洽。
- **跨頁：`LiveExecutionEngineConfig` 改名**：cache.md 舊名 0 命中、新名 4 命中（179/553/556/558）；execution/index.md 新名 4 命中（154/485/488/490）——三頁（含本頁）全用新名，無改名殘留矛盾。
- **跨頁：環境變數語彙**：本頁 `環境變數|environment variable` 0 命中（exit=1）——與 environment_setup（developer_guide 環境設定頁）無共用語彙接觸面；唯一 env 相鄰語「退回執行環境」（L22）＝EN "falling back to the runtime environment" 忠實直譯，與 glossary live/環境條目（:25）無碰撞，無矛盾可生。
- **跨頁：open order 語形**：本頁「未成交（fill）委託（open order）」與 execution/reconciliation.md（open_check 域權威頁，全用「未成交委託（open order）」，如 :539/:558/:600）、live.md:193、accounting.md、adapters.md 語形分歧——語義同（`（open order）` 錨點俱在）、term_gate 綠，屬字面層分歧，登記 🟡-1（含 strategies.md:990 譯註宣稱「B 詞」形體與 glossary.md:161 條目不符的既有出入，非本頁新造）。

### 3. 順序 ✅

- EN 全部 10 個內容標題（H1×1＋H2×5＋H3×4）在本頁 **1:1 且順序完全一致**：# Configuration→# 配置（Configuration）、Design principles→設計原則、Concrete fields carry resolved values→具體欄位承載已解析的值、Option semantics are field-specific→Option 語義依欄位而定、Defaults are type-specific→預設值依型別而定、Unknown-field handling depends on the construction path→未知欄位的處理取決於建構路徑、Python configs→Python 配置、Rust configs→Rust 配置、Adapter config fields→adapter 配置欄位、Engine configs→引擎配置。無 H4、無跳級、無缺漏（rg `^#{1,4} ` 抽取；兩側 fence 內 `#` 註解行由逐位元組 fence 比對覆蓋）。
- `:::` directive 序列：兩側 **0:0**（`rg '^:::'` 各 exit=1）——本頁無 directive，序列一致自明。
- ZH 增設節（導讀 L6、正文 L10、譯註 L158）位置與 sibling 頁模板一致（cache.md 等同款）。

### 4. 自包含 ✅

- 相對路徑全數解析：檔頭 `../../../docs/concepts/configuration.md`（→ EN 本頁，blob 已驗）、`../../glossary.md`／`../../README.md`（→ `ai-analysis/glossary.md`／`ai-analysis/README.md`，實存驗證）；正文 `../../../docs/integrations/index.md`（L125，實存）、`../../../docs/how_to/configure_live_trading.md#executionengine-configuration`（L156，目標檔實存、錨點標題 `## ExecutionEngine configuration` 在 EN configure_live_trading.md:318，slug `executionengine-configuration` 相符）。
- corpus link gate：`link_check.py` → `[OK] link_check: 1835 link(s) all resolve`，exit=0。
- 對外 URL：1 條 `https://bon-rs.com`（L88↔EN L97 同源），形式完整，無截斷。
- 讀者無需外部資訊即可理解：省略參數語義、未知欄位分工、兩路徑分歧、兩組約束均在本頁閉環；外部延伸（整合指南、live 引擎選項）有明確連結。譯註 L164 的無 v1 深 import 宣稱機械複驗：`rg 'nautilus_trader\.(model|common)\.'` 0 命中（exit=1），屬實。
- 唯一正文外指涉：導讀 L8 的 `LoggerConfig` 在本頁正文無錨（見 🟢-1，碼層為真）。

### 5. 精準度 ✅

- **code block 逐位元組**：3/3 相同（第 0 節）；fence 內 `http_timeout_secs`/`base_url_http`/`instrument_status_poll_secs`/`open_check_interval_secs`/`open_check_lookback_mins`/`position_check_interval_secs` 等參數名由逐位元組比對覆蓋。
- **API 名**：承載位 `LiveExecutionEngineConfig` 3:3 對 EN（R5-lite-1）；`DataEngineConfig`（8、90、105）、`LiveNodeConfig`/`LiveNode.builder(...)`（12）、`DataActorConfig`/`StrategyConfig`/`ExecutionAlgorithmConfig`（47、61）、`#[serde(deny_unknown_fields)]`（46）、`#[builder(default = value)]`／`#[serde(default)]`（31、33）、`bon::Builder`（88）、`BybitDataClientConfig::default()`（109）、`reconciliation_startup_delay_secs`（154）逐一逐字對 EN。
- **數字**：`[0, 86400]` 逐字（154↔EN 178，碼層 `86_400.0` 互證）；「至少一奈秒」（152↔EN 173，碼層 "at least one nanosecond" 互證）；adapter 表 7 列欄位/型別/預設（`60`/`3`/`1_000`/`10_000`/`20`/`5_000`/`Some(60)`、`u64`×6＋`Option<u64>`）與 EN L127-133 逐格相同；engine 表 3 列（`True`/`2_000`/`5_000`）逐格相同；60 秒預設（71、84、119↔EN 80、91、133）、30.0/60 分鐘（fence＋152）全同。
- **EN echo blockquote ×4**（L24-25、L37-38、L49、L81-82）：whitespace-normalized 子串比對 **4/4 MATCH**（腳本 exit=0），echo 位置與 EN 對應句一一對位。
- **譯註宣稱逐條核實**：L160 詞形碰撞說明（本頁確無 allocation 語境）、L161 兩路徑分歧（正文 35/84/123 依據在＋碼層 Default 覆寫實證）、L162 改名三處＋兩組界限（R5-lite-1 全對）、L163 `True`/`None` 大小寫按原文（表 L133 `True` 與 EN 同形）、L164 無深 import（rg 0 命中）——全部屬實，無虛指。
- 語義微差僅一處：L33「除非該屬性**另外**指名了一個函式」對 EN "unless the attribute names another function"——「另外」略添語氣（EN 為「指名另一個函式」），語義等價（serde `default = "path"` 指名函式），登記 🟢-2。

### 6. Signal/Noise ✅

- High Signal 充分：本頁承載不可從 API 簽名推得的行為契約——`Option<T>` 不記錄省略＋欄位文件定義含義（bold 保留）、省略＝明確傳 `None`、wrapper `None`→非 `None` 預設時 Python 無法表達 Rust `None`（不可逆映射）、未知欄位兩路徑獨立強制、`Default` vs builder 路徑分歧（具體案例＋碼層實證）、兩組獨立數值界限（正值≥1ns vs 有限 [0, 86400]）——全為 high signal，譯文未稀釋、hedge（may accept／可能接受）如實保留。
- 導讀一段完成全頁定位：列舉的四個主題（預設值來源、Option 欄位語義、未知欄位處理、兩路徑分歧）逐一有正文對應段落；「避免把一側的嚴格度推論到另一側」＝L49/L51 收束句的忠實前引。
- Low Noise 控制良好：code block 為 EN 逐字鏡像（diff exit=0）；EN echo ×4 為 corpus 成文慣例（cache.md 5 處同款）；譯註五條皆可稽核且本檔逐一核實屬實；無重複段落（EN 自身的子類別關鍵字重述按原文鏡像）、無空洞修飾。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法、無 `@` transclusion；L156 連結文字譯為「ExecutionEngine 配置」而錨點 slug 保持 `#executionengine-configuration`，目標解析正確。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽/矛盾（跨頁語形） | 135、152 | 「未成交（fill）委託（open order）」與 glossary.md:161 條目形「未成交委託（open order）」不符（多嵌一層 `（fill）` 括注）；corpus 已分裂——execution/reconciliation.md（open_check 域權威頁）、live.md、accounting.md、adapters.md、spec_exec_testing.md 用 glossary 形，strategies.md:82/990 用本頁形（其譯註更宣稱該形為「B 詞」，與 glossary 條目相互矛盾）。`（open order）` 錨點俱在、語義零差、term_gate 綠，屬字面層術語統一議題；建議後續波次統一為 glossary 形（本頁僅 2 處），並將 strategies.md:990 譯註宣稱一併回報術語 owner 修正。 |
| 🟢 | 自包含（導讀對應） | 8 | 導讀列舉 `LoggerConfig` 作為組合體系實例，但本頁正文（EN 亦然）全無 `LoggerConfig` 出現——違反導讀宣稱應有正文對應的 corpus 慣例；碼層為真（`crates/live/src/node/config.rs:781` `LiveNodeConfig` 確有 `pub logging: LoggerConfig` 欄位），非虛構，屬可選修正（刪除或視為碼層佐證的導讀擴充）。 |
| 🟢 | 精準（語氣微差） | 33 | 「除非該屬性另外指名了一個函式」對 EN "unless the attribute names another function"——「另外」較 EN「另一個」略添並列語氣，serde 語義（`default = "path"` 指名函式）不受影響；登記為字面可選項。 |

### 改善建議

1. （🟡 後續波次）將 L135/L152 的「未成交（fill）委託（open order）」統一為 glossary.md:161 條目形「未成交委託（open order）」；同一波次處理 strategies.md:82（及 :990 譯註的「B 詞」宣稱），或反向修訂 glossary 條目——二擇一，由術語 owner 裁決，避免 corpus 三處（glossary／strategies／本頁）持續分歧。
2. （🟢 可選）導讀 L8 的 `LoggerConfig` 若追求嚴格的「導讀宣稱↔正文對應」慣例可移除；保留亦無風險（碼層可稽）。
3. （🟢 登記）L33 語氣微差隨相關波次觀察即可，不需單獨處理。

### 結論

六維全數通過；無 🔴、1 🟡（跨頁 open order 語形分歧，語義零差、機械 gate 綠）、2 🟢。R5-lite 三項獨立對照全 PASS：Engine configs 節 API 改名 3 處 3:3 對 EN（prose/import/constructor，正文舊名 0 命中）；[0, 86400] 秒約束句字面逐字且與 `crates/live/src/node/config.rs:64`（`DELAY_MAX_SECS: f64 = 86_400.0`）＋`:365-371`（is_finite＋inclusive range）互證；"After startup" 句構四要素同序同義，間隔約束另有 `:373-384` validate_positive_interval_secs（≥1ns）為第二個獨立 validator 印證譯註「兩組獨立界限」。未知欄位 Rust/Python 兩 bullet 拒絕/接受分工逐項對 EN（hedge 保留），`deny_unknown_fields` 於 `crates/adapters/bybit/src/config.rs:38`（BybitDataClientConfig）碼層為真。機械基礎紮實：EN blob 宣稱實算一致（working tree＝ref `55c0e82053`＝宣稱，status 乾淨零 drift）、3/3 code fence 逐位元組相同、內容標題 10:10 同序同層級、directive 0:0、4/4 EN echo MATCH、舊名 1 命中（譯註刻意保留）＋U+2011 零命中、link_check 1835 全解析（exit=0）、term_gate 319 B-pairs 0 bare（exit=0）。可過 gate（🟡 為跨頁術語統一議題，不阻擋本頁）。

### 機械驗證證據表

| # | 項目 | 命令 | 結果 | exit |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱（working tree） | `git hash-object docs/concepts/configuration.md` | `0923988e94691df782e0ff14eb80170d5da2fa21`＝宣稱 | 0 |
| 2 | EN blob（ref 版本） | `git show 55c0e82053:docs/concepts/configuration.md \| git hash-object --stdin` | 同 blob＝working tree＝宣稱 | 0 |
| 3 | EN working tree 乾淨 | `git status --porcelain docs/concepts/configuration.md` | 空輸出 | 0 |
| 4 | code fence 逐位元組 | 抽取腳本＋`diff -r .agent-tmp/docs-zh-config-consistency/fences-en .agent-tmp/docs-zh-config-consistency/fences-zh` | 3:3 全同（python×2、rust×1）、diff 輸出 0 行 | 0 |
| 5 | 舊名殘留 | `rg 'LiveExecEngineConfig' ai-analysis/docs-zh/concepts/configuration.md` | 1 命中（L162 譯註改名說明，刻意保留）；正文 0 | 0 |
| 6 | U+2011 殘留 | `rg -c $'\u2011' <本檔>` | 0 命中 | 1 |
| 7 | 新名對位 | `rg -n 'LiveExecutionEngineConfig' <ZH>`／`<EN>` | ZH 5（L8/129/140/142/162）＝EN 3（L146/159/161）＋ZH 層 2；承載位 3:3 | 0/0 |
| 8 | 標題序列 | `rg -n '^#{1,4} '` 兩側抽取對位 | 內容標題 10:10 同序同層級（＋ZH 導讀/正文/譯註模板層） | 0 |
| 9 | directive 序列 | `rg -n '^:::'` 兩側 | 0:0（各無 directive） | 1/1 |
| 10 | EN echo blockquote | whitespace-normalized 子串比對腳本（check_echo.py） | 4/4 MATCH | 0 |
| 11 | corpus 連結 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] link_check: 1835 link(s) all resolve` | 0 |
| 12 | corpus 術語 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences` | 0 |
| 13 | 錨點目標 | `rg -n '^#+ .*[Ee]xecution[Ee]ngine' docs/how_to/configure_live_trading.md` | `:318 ## ExecutionEngine configuration`（slug 符合 L156 錨點） | 0 |
| 14 | 環境變數接觸面 | `rg '環境變數\|environment variable' <本檔>` | 0 命中（與 environment_setup 無語彙接觸面） | 1 |
| 15 | 跨頁改名 | `rg 'LiveExecEngineConfig' cache.md`／`rg 'LiveExecutionEngineConfig' cache.md`／同 execution/index.md | cache 舊 0／新 4（179/553/556/558）；exec-index 新 4（154/485/488/490） | 1/0/0 |
| 16 | v1 深 import 殘留 | `rg 'nautilus_trader\.(model\|common)\.' <本檔>` | 0 命中（譯註 L164 宣稱屬實） | 1 |
| 17 | 語義取證（讀碼） | `crates/live/src/node/config.rs`（64、365-371、373-384、1003-1006）；`crates/adapters/bybit/src/config.rs`（38、47、121-129） | `DELAY_MAX_SECS=86_400.0`＋finite/inclusive-range 驗證；`validate_positive_interval_secs` ≥1ns；`deny_unknown_fields` 標註於 `BybitDataClientConfig`；`Default` 覆寫 `Some(60)` vs builder `None` | — |

---

*READ-ONLY 聲明：本報告僅寫入 `ai-analysis/reports/docs-zh-reconciliation/consistency/configuration.md` 一檔；未修改任何頁面、glossary、README 或其他檔案。working tree 其他頁面的並行未提交變更未檢查、未觸碰。暫存輸出（fence 抽取、掃描輸出、比對腳本）位於 `.agent-tmp/docs-zh-config-consistency/`。*
