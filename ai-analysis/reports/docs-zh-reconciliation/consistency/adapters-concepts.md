# consistency 六維單檔檢查：concepts/adapters.md（含 R5 獨立對照）

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/adapters.md` | **評分**: 97/100

檢查基準：全文完整讀取（289 行，非 diff）；對照 EN 原文 `docs/concepts/adapters.md`（312 行，@`55c0e82053`，working tree EN blob 與該 ref 實算一致）；ZH 檔為未 commit 狀態（`git status` = ` M`，工單預期）；6 個 code fenced block（mermaid＋python ×5）以腳本逐位元組比對 EN（6/6 相同）；6 條金句 blockquote 的 EN 原文以腳本驗證逐字取自 EN（6/6 verbatim）；19 條 markdown 連結（含 5 個宣稱新增連結與 6 個錨點）逐條解析；殘留掃描（v1 對等 API note 舊句、「public Python v2 API」舊表述）rg 機械執行；跨頁對照對象完整讀取相關節——`ai-analysis/docs-zh/developer_guide/adapters.md`（dg-adapters，CacheView／所有權語彙節）、`ai-analysis/docs-zh/concepts/execution/index.md`（send-or-reject 回指與 reduce_only 語彙）、`ai-analysis/docs-zh/concepts/cache.md`（快取所有權語彙）、`ai-analysis/docs-zh/concepts/live.md`（快取後備與啟動模式），EN 對應源（`docs/developer_guide/adapters.md:13`、`docs/concepts/execution/index.md:299`、`docs/concepts/live.md:233`）同步對照；`python_adapters.md` 查無 ZH 譯本（本頁稱「未譯的 EN 頁」屬實）；R5 另對 `crates/` 取證三點。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `96678f80704cabf61bbe977539482a874a91ee92`：`git hash-object docs/concepts/adapters.md` 實算 = `96678f80704cabf61bbe977539482a874a91ee92` = `git rev-parse 55c0e82053:docs/concepts/adapters.md`，三方一致；`git status --porcelain docs/concepts/adapters.md` 無輸出——EN 檔乾淨、freshness 宣稱準確。
- code block 逐位元組比對：`zh blocks: 6, en blocks: 6 / RESULT: IDENTICAL`（mermaid 519B＋python 846/125/118/786/690B，lang 標籤與內容全同）。
- 金句 blockquote EN 原文驗證：ZH 六條 `>` 引言（L79-80、159-160、166、245-246、252、264-265）經逐行剝前綴＋空白正規化後 `RESULT: ALL-VERBATIM`——EN 原文皆逐字取自 EN 頁對應句，無轉寫或節引。
- 舊語義殘留掃描（工單兩式）：正文（L1-279）**0 命中**——「will eventually provide／matches Python v1／最終提供／對等 API」與「Python v2／v2 API」均無；命中僅兩處譯註：L286「v2 頂層 import」為 import 風格描述（非 API 版本宣稱，且所述為事實——code block 皆 `nautilus_trader.adapters.binance`／`nautilus_trader.model` 頂層路徑），L287 以引號記載 EN 舊 note 全文作「已移除」的歷史記述（actors.md 報告同款認定：歷史記述非使用）。L94「v1 Cython adapter 進行遷移」與 L96 `#migration-from-v1` 錨點為 EN 原文既有內容（EN L110、L112），非殘留。
- 連結與錨點：19/19 全解析（`RESULT: ALL-RESOLVE`），含宣稱新增 5 連結——`python_adapters.md` ×3（L65、L96 兩錨點）、`examples/live/_template/README.md`（L71）、`integrations/binance.md#close-position`（L260），錨點 `#migration-from-v1`／`#independent-rustpyo3-packages` 對應 EN python_adapters.md 既有 H2、`#close-position` 對應 EN binance.md「### Close position」；譯註 L287 另有第 4 個 python_adapters 連結（屬 ZH 增設節，writer 的「×3」按正文計，無誤）。inbound 回指 `execution/index.md:252 → adapters.md#reduce-only-execution-contract` 解析至 EN L276 實標題。
- 獨立重跑 `ai-analysis/scripts/term_gate.py`：exit 0，`[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`（與 receipt 宣稱一致）。

### 1. 自洽性 ✅（工單列點：adapter 語彙、受理順序、send-or-reject、close-all、唯讀快取視圖、啟動模式）

- **adapter 組件語彙貫穿一致**：五組件名（`HttpClient`／`WebSocketClient`／`InstrumentProvider`／`DataClient`／`ExecutionClient`）在導讀（L8）、mermaid（byte-identical）、組件表（L47-53）三處逐一相同；「資料引擎（data engine）／執行引擎（execution engine）」L12 與 L59 同形。
- **受理順序（admission order）**：L90 首現括注「受理順序（admission order）」，L92「斷線會停止受理」同家族語（EN "stops admission"），頁內無第二譯形；對帳（reconciliation）、委託（order）、成交（fill）、部位（position）、金融商品（instrument）等 B 詞全頁括注形一致（term_gate 0 bare 背書）。
- **send-or-reject**：L262「送出否則駁回（send-or-reject）合約」單一出現，與 execution/index.md:252「送出否則駁回（send-or-reject）合約」詞形逐字相同；「駁回（rejected）」本頁 ×3（L254、260、262）與 execution/index ×2、orders/index ×1 家族一致。
- **close-all**：L260「全部平倉（close-all）條件單（conditional order）」首現括注，`closePosition=true`／`reduceOnly` 依機械規則保留原文；譯註 L288 記載出處，無競爭詞形。
- **唯讀快取視圖**：L75「唯讀的快取視圖」與 dg-adapters.md:611「唯讀的 [`CacheView`]」同族（譯註 L289 記載先例屬實）；「不能更動核心快取」（L75）與「快取更動與引擎狀態轉換保持在核心的所有權（ownership）之下」（L82）頁內互證不矛盾——前者是權限、後者是歸屬，同為 EN L83-89 結構。
- **啟動模式**：L88「兩種啟動模式」與 L94「無論哪種啟動模式」同詞；`node.run()`／`node.run_async()` 語境（節點自有迴圈 vs 既有 asyncio 應用內）L88 單點定義、L94 引用，無漂移。

### 2. 矛盾性 ✅

- **頁內無自相矛盾**：L71「確定性 Python 範本…完成資料傳遞、執行對帳（reconciliation）與一筆委託（order）的成交（fill）」與 Running and stopping 的關閉敘述不同層（範本能力 vs 節點生命週期），EN 亦並存；L90「滿載的命令佇列會拒絕新工作，而不是靜默丟棄」與 L254「絕不可靜默丟棄」的 anti-silently-discard 主題呼應、無重複定義衝突。
- **↔ developer_guide/adapters.md 無矛盾**：dg-adapters.md:611「引擎快取的寫入留在引擎內：發布領域事件與回報，而不是從 adapter 變動引擎快取」與本頁 L75/L77-82（唯讀視圖、邊界外提交、核心所有權）語義同向互證；「所有權（ownership）」括注形與 dg-adapters 全頁（L315、609、710 等十餘處）一致；dg-adapters.md:17 樹外 adapter 導向 python_adapters 與本頁 L65「兩者都使用 [Python client 介面]」指向同一機制——in-tree Rust（該指南）vs out-of-tree Python/PyO3（本頁）分工互補。
- **↔ execution/index.md 無矛盾**：reduce_only 語彙（index.md:173「不會增加所引用的部位（position）」、L241 `reduce_only=true`）與本頁 reduce-only 合約語義同向；index.md:226「模擬交易所不會解譯 `close_position`」與本頁 L262「撮合引擎依 `use_reduce_only` 啟停強制」為兩個不同機制（close_position 模擬 vs reduce_only 強制），EN 兩源各自承載、互補非矛盾；index.md:252 回指連結目標錨點存在（見第 0 節）。
- **↔ cache.md 無矛盾**：cache.md:22「快取是在**引擎處理事件時**變動，而不是在 adapter 首次收到事件時」與本頁 L79-82 金句（「adapter 的輸出呼叫完成，不代表對應的快取更新已經發生」）為同一所有權語義的兩面表述，同向互證。
- **↔ live.md 無矛盾**：live.md:181「自訂 Python client 在兩種啟動模式下都會驅動 asyncio，因此兩者都不支援快取資料庫後備」與本頁 L94「無論哪種啟動模式，Redis/PostgreSQL 快取後備在自訂 client 之下皆不受支援」逐義相同，「啟動模式」詞形跨頁一致；EN 源（live.md:233 "both launch modes, so neither supports cache database backing"）與本頁 EN 源（L109-110）本即同義。
- **python_adapters 若已譯**：查無 ZH 譯本（`ai-analysis/docs-zh/developer_guide/python_adapters.md` 不存在），本頁 L8／L287「未譯的 EN 頁」宣稱屬實，跨頁矛盾檢查以 EN 目標頁錨點存在性代替（第 0 節已驗）。

### 3. 順序 ✅

- EN 全部 6 個內容 H2 在本頁 1:1 存在且順序一致：Configuration and routing→配置與路由（55）、Custom adapters→自訂 adapter（61）、Instrument providers→金融商品（instrument）provider（98）、Data clients→資料 client（170）、Execution clients→執行 client（232）、Related guides→相關指南（275）。
- H3 層級與順序全同（7/7）：Cache and state ownership→快取與狀態所有權（ownership）（73）、Running and stopping→運行與停止（86）、Research and backtesting→研究與回測（backtesting）（107）、Live trading→即時交易（live trading）（140）、Requesting data→請求資料（174）、Subscribing to data→訂閱資料（203）、Reduce-only execution contract→Reduce-only 執行合約（250）——新 Reduce-only 小節插在合約段（L243-248）之後、非同步段（L264-267）之前，與 EN 新語序（L276 位於 L270-274 與 L295-298 之間）同構，receipt §2-2 憂慮的「誤放節尾」未發生。
- `:::` directive 序列一致：EN 2 組 `:::tip`（L253 Actors 參考、L304 Adapter Developer Guide）↔ ZH 2 組 `:::tip`（228、271）逐一對應、開閉成對、位置相同；ZH 六條金句 `>` blockquote 為 docs-zh 成文慣例（EN 原文 0 個 blockquote，`rg -c "^>"`＝0 命中），非結構偏移。
- ZH 增設節（導讀 6／正文 10／譯註 281）與 sibling 模板一致（actors.md 報告同款認定）；H1「# Adapter（Adapters）」與 actors.md「# Actor（Actors）」樣式一致。

### 4. 自包含 ✅

- 對外連結 19 條全解析（第 0 節機械證據）；宣稱新增 5 連結逐一驗目標存在：`docs/developer_guide/python_adapters.md`（實存）＋`#migration-from-v1`／`#independent-rustpyo3-packages` 錨點（對應該頁既有 H2）、`examples/live/_template/README.md`（實存）、`docs/integrations/binance.md#close-position`（對應「### Close position」）。
- 同頁跨節引用成立：導讀（L8）預告的六個覆蓋面（五組件、配置與 factory、自訂 adapter、instrument 載入政策與陷阱、非同步語義、reduce-only 合約）逐一對映至 L12-53／55-59／61-96／98-168／264-269／250-262 實節；譯註 L285 引「即時交易（live trading）節金句」＝L159-162 實存。
- 跨頁錨點：`architecture.md#environment-contexts`、`execution/reconciliation.md#instrument-availability`／`#bounded-history-safety`、`concepts/actors.md`、`concepts/execution/index.md`、`concepts/live.md`、`concepts/data/` 全解析；inbound `execution/index.md:252` 回指本頁 EN 錨點可用。
- 相對路徑解析：`../../glossary.md`／`../../README.md`（檔頭）與全部 `../../../docs/…` 形自 `ai-analysis/docs-zh/concepts/` 基準皆可達；對外 URL：本頁無（0 條 http/https，無裸 URL）。

### 5. 精準度 ✅

- code block 6/6 逐位元組相同（含 `load_ids=["BTCUSDT-PERP.BINANCE", "ETHUSDT-PERP.BINANCE"]`、`BinanceProductType.USD_M`、`BinanceEnvironment.LIVE`、`BarType.from_str("BTCUSDT-PERP.BINANCE-1-HOUR-LAST-EXTERNAL")`、`1-MINUTE-LAST-EXTERNAL` 等參數值）。
- 正文 API 名／旗標逐字對 EN：`client_id`（L59↔EN57）、`LiveNode`（L57↔EN53）、`node.run()`／`node.run_async()`（L88↔EN96）、`use_reduce_only`（L262↔EN291）、`reduce_only=true`（L254、260↔EN278、287）、`closePosition=true`／`reduceOnly`（L260↔EN287-288）、`OrderSubmitted`（L264-267↔EN295-296）、`ExecutionEngine`（L269↔EN300）。
- 金句 blockquote EN 原文 6/6 verbatim 取自 EN（第 0 節）；譯文語義逐條等值（見 R5 各項），EN＋譯文成對結構完整——無「只換一處」的不同步。
- 語義抽查零偏離：「時間下限」＝lower time limit（L243↔EN270）、「來源是否已完整取得」＝whether the required…sources completed（L243↔EN271）、「在已知來源時會回到其原始 client」的 when known 附著於來源已知（L269↔EN301-302）、「單靠 GIL 並不允許」（L84↔EN91-92）否定範圍均正確。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（五組件→配置路由→自訂 adapter 三新節→instrument 陷阱→非同步語義→reduce-only 合約）且與節構逐項對映，並標明與 dg-adapters 的「怎麼用／怎麼寫」分工；不可從 API 簽名推得的行為契約全數保留——admission order 執行語義、滿載佇列拒絕不靜默丟棄、輸出呼叫≠快取已更新、請求取消≠工作結束、Client 單次運行專用、快取後備不支援、`OrderSubmitted`≠venue 已接受——皆為 live 交易安全相關的高價值內容。
- 譯註七條皆高價值：catalog 消歧（venue 總表 vs `ParquetDataCatalog`）、與 dg-adapters 分工、`load_ids` 陷阱索引、v2 頂層 import 查證紀錄、rc7 對齊的 note 移除記載、send-or-reject／close-all 詞形出處、新詞（受理順序／快取後備／唯讀快取視圖）出處——無流水帳。
- Low Noise 控制良好：表格逐欄譯且 API 名保留原文；code block 為 EN 逐字鏡像；金句 blockquote 為 corpus 慣例（actors／message_bus 報告同款認定）；無裸 URL、無損壞語法。

### R5 獨立對照（對 receipt §C/B 類要點逐項自行對 EN 複核，未抄 receipt 結論）

1. **Execution clients 合約否定句構重構——PASS**：EN @`55c0e82053` L270-274 由單句「…without applying…」重組為兩句「…recover authoritative order state. **It does not apply** historical position or portfolio economics that the available evidence cannot support」。ZH L245-248：blockquote EN 原文 verbatim（含新句式），譯文「引擎能夠恢復權威的委託（order）狀態；**它**不會套用**現有證據無法支持的**歷史部位（position）或投資組合（portfolio）經濟數字」——否定主語「它」回指前句「引擎」（EN "It" = the engine，正確）；否定對象＝「歷史部位或投資組合經濟數字」；限定語「現有證據無法支持的」前置修飾完整保留 EN restrictive clause "that the available evidence cannot support" 的範圍——未擴大為「不套用任何歷史經濟數字」，也未縮小。receipt §2-2 憂慮的否定範圍擴大未發生。
2. **自訂 adapter 三新節逐段——PASS**：**Custom adapters**（EN62-79↔ZH63-71）五段逐句等值：獨立套件免重建、同職責共構 `LiveNode`、Python 或委派自有 Rust/PyO3 擴充模組、經 PyO3＋GIL 交換已安裝 wheel 物件（免共享 Rust ABI／第二份 model 型別）、相異 client 名稱註冊 factory、可 import 配置自套件路徑載入、確定性範本連結。**Cache and state ownership**（EN83-92↔ZH75-84）：唯讀快取視圖可檢視不可更動、快照不改變 strategy/引擎所見狀態、同步核心邊界外提交型別化事件、「core ownership」譯「核心的所有權（ownership）」（與 dg-adapters 家族括注形一致）、存取綁定所屬節點執行緒與生命週期、單靠 GIL 不允許跨執行緒/釋放後存取——所有權語彙三處（L73 標題、L82、隱含 L84 所屬）語義層級同 EN。**Running and stopping**（EN96-115↔ZH88-96）：狀態機敘述完整——兩啟動模式（自有迴圈 `run()`／既有 asyncio `run_async()`）、連線前綁定迴圈、建構子不啟動網路或背景任務、admission order 逐 client 執行、慢命令延後同 client 後續、滿載佇列拒絕、關宿主迴圈前先待關閉、斷線停止受理並要求終止、取消≠結束、未完成清理回報、實例單次運行不得重用、兩模式下快取後備皆不支援、v1 Cython 需遷移——14 個語義單元無一漏譯或增譯。
3. **Reduce-only 執行合約新節——PASS**：合約條目逐條對 EN（L278-293↔ZH252-262）：①絕不可靜默丟棄 `reduce_only=true`（金句 blockquote EN＋譯文成對，EN verbatim）②送出有文件記載且貫徹相同意圖的指令、或在傳輸前拒絕③venue 三駁回原因 bullets 1:1（產品不支援／不會減少未平倉部位／另一條 venue 規則使組合無效）④close-all 語義：Nautilus 委託保留 `reduce_only=true`＋adapter 送 `closePosition=true` 不帶不相容 `reduceOnly`（見 R5-4 碼證）⑤回測/sandbox 撮合引擎隨 `use_reduce_only` 啟停（啟用強制／停用駁回）⑥「自訂執行 client 與外部路由遵循相同的送出否則駁回（send-or-reject）合約」收尾與 EN "the same send-or-reject contract" 對應。受理順序條目位於 Running and stopping（EN101↔ZH90），與本節同頁語彙自洽（見第 1 節）。
4. **crates/ 取證——PASS（三點）**：
   - `crates/adapters/binance/src/futures/execution.rs:3960-3968`：`if close_position { … if !order.is_reduce_only() { return Err(OrderDeniedReason::ValidationFailed { detail: "`close_position` requires `reduce_only=true` on the Nautilus order" }) } }`——Binance adapter 在傳輸前拒絕未帶 `reduce_only=true` 的 close_position 委託，即文檔「在傳輸前拒絕該委託（order）」與「Nautilus 委託（order）上保留 `reduce_only=true`，但 adapter 送出 `closePosition=true`」的碼證。
   - `crates/execution/src/matching_engine/mod.rs:3201-3205`：`if order.is_reduce_only() && !self.config.use_reduce_only { "Reduce-only orders are not supported by this matching engine" }`——停用時駁回；`mod.rs:4902` `if self.config.use_reduce_only && order.is_reduce_only()` 為啟用時強制分支——即文檔「啟用時強制執行／停用時則駁回（rejected）」的碼證。
   - `crates/adapters/binance/src/futures/conversions.rs:76-86`：`reduce_only_param` 於 hedge mode（position_side 存在）回傳 `None`，註解 `// Binance rejects reduceOnly when positionSide is present in hedge mode`——即「不帶 Binance 不相容的 `reduceOnly` 欄位」的碼證。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | S-N（殘留掃描） | 287 | 譯註以引號全文記載已移除的 EN 舊 note（「Python v2 will eventually provide…matches Python v1」）作移除紀錄——正文 0 殘留，此為歷史記述非使用（actors.md 報告 L487-488 同款認定）；工單掃描式若从严解為「全檔 0 命中」則此行命中，如實記載。 |
| 🟢 | 精準度（字級） | 105 | EN L126 為 `` `sandbox` or `live` `` 兩者皆 code 格式；ZH 保留 `` `sandbox` `` 反引號但 "live" 為 plain text——同一句內格式不對稱，渲染語義無影響。 |
| 🟢 | 自洽（跨頁） | 65（vs dg-adapters:17） | 同一目標頁（python_adapters.md）連結文字跨頁分歧：「Python client 介面」（本頁，EN concepts:68 "Python client interface"）vs「Python adapter 介面」（dg-adapters:17，EN dg:13 "Python adapter interface"）——EN 兩源用詞本即不同、ZH 各自忠實（receipt §3 另註宣稱獨立複核屬實）；登記家族調和項。 |

### 改善建議

1. （🟢 可選）L105 對稱化：將 "live" 一併以 `` `live` `` 呈現，與 EN L126 及同句 `sandbox` 格式對齊。
2. （🟢 可選）「Python client 介面／Python adapter 介面」登記為 glossary 層家族調和項（python_adapters.md 譯出時一併裁決），避免逐頁零修；未裁決前現狀無語義風險。
3. （🟢 可選）若後續 gate 想從嚴滿足「全檔 0 命中」殘留判準，可將 L287 的舊句全文引述改為摘要式（「EN 舊 v1 對等 API 預告 note 已移除」）不影響稽核價值；現狀按 corpus 慣例可接受。

### 結論

六維全數通過；無 🔴、無 🟡、3 個 🟢（1 個殘留掃描的歷史記述命中＋1 個字級格式＋1 個跨頁詞形調和項，後者 EN 源差異的忠實鏡像）。R5 四項全 PASS：否定句構重構的主語（引擎）與限定範圍（現有證據無法支持的）精確；自訂 adapter 三新節 14+ 語義單元逐段等值、所有權語彙與 dg-adapters 家族一致；reduce-only 合約六條目逐條對 EN、金句 blockquote EN＋譯文成對且 EN verbatim；crates/ 三點取證（binance execution.rs:3960-3968、matching_engine mod.rs:3201-3205/4902、conversions.rs:76-86）與文檔合約逐義對應。機械基礎紮實：EN blob 三方實算一致且 EN 檔乾淨、6/6 code block 逐位元組相同、6/6 金句 verbatim、19/19 連結（含 5 新連結與全部錨點）解析、正文舊語義 0 殘留、term_gate 獨立重跑 exit 0。可過 gate。

### 機械驗證證據表

| # | 驗證項 | 命令 | exit | 結果 |
| --- | --- | --- | --- | --- |
| 1 | EN blob 宣稱 | `git hash-object docs/concepts/adapters.md` | 0 | `96678f80704cabf61bbe977539482a874a91ee92`＝檔頭宣稱＝`git rev-parse 55c0e82053:docs/concepts/adapters.md` |
| 2 | EN 檔乾淨 | `git status --porcelain docs/concepts/adapters.md` | 0 | 無輸出（乾淨） |
| 3 | code block 逐位元組 | `uv run --project python --no-sync python -c`（提取 fenced blocks 比對） | 0 | `zh blocks: 6, en blocks: 6 / RESULT: IDENTICAL` |
| 4 | 金句 verbatim | `uv run --project python --no-sync python -c`（剝 `> ` 前綴＋空白正規化後 in-EN 檢查） | 0 | `RESULT: ALL-VERBATIM`（6/6） |
| 5 | 舊句殘留 | `rg -n "will eventually provide\|matches Python v1\|最終提供\|對等.*API\|v1 對等\|custom-adapter API" <zh>` | 0（有命中） | 正文 0；僅 L287 譯註引述（歷史記述） |
| 6 | v2 舊表述殘留 | `rg -n "Python v2\|v2 API" <zh>` | 0（有命中） | 正文 0；L286 import 風格描述＋L287 引述 |
| 7 | 連結解析 | `uv run --project python --no-sync python -c`（19 條相對連結＋錨點 slug 檢查） | 0 | `RESULT: ALL-RESOLVE`（19/19，含 5 新連結） |
| 8 | term_gate 獨立重跑 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences` |
| 9 | EN blockquote 基數 | `rg -c "^>" docs/concepts/adapters.md` | 1（0 命中） | EN 0 個 blockquote；ZH 六條為 corpus 慣例 |
| 10 | crates 取證 | `rg -n "reduce_only\|close_position" crates/adapters/binance/src crates/execution/src` + Read | 0 | 見 R5-4 三點 file:line |

---

*READ-ONLY 聲明：本檢查未修改任何頁面／glossary／README／程式碼；唯一寫入＝本報告檔（`ai-analysis/reports/docs-zh-reconciliation/consistency/adapters-concepts.md`）與 `.agent-tmp/adapters_consistency_termgate.out`（term_gate 輸出重導向）。working tree 其他頁面的並行未提交變更依工單未檢查、未觸碰。*
