# consistency 六維單檔檢查＋R5 獨立對照：bt-execution-flow.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/backtesting/execution-flow.md` | **評分**: 97/100

檢查基準：全文完整讀取（ZH 239 行，非 diff）；對照 EN 原文 `docs/concepts/backtesting/execution-flow.md`（ref `55c0e82053`，226 行，匯出至 `.agent-tmp/` 後逐段對照）；ZH 檔為未 commit 狀態（工單宣稱正常）；working tree 其他頁的並行未提交變更依工單不檢查不修改。2 個 fenced block 以 Python 腳本抽取＋diff 逐位元組比對（`uv run --project python --no-sync python .agent-tmp/bt-exec-flow-check/fence_check.py`，exit=0）；53 個關鍵 span（API／config／數字／enum）機械掃描在場性；舊語義殘留三項掃描 rg 機械執行；R5 七項逐項對 EN 獨立複核（未抄 receipt 結論），其中第 7 項對 `crates/backtest/src/exchange.rs`、`crates/backtest/src/engine.rs` 取證；跨頁對照對象：`concepts/execution/index.md`、`concepts/execution/reconciliation.md`（在途語彙）、`concepts/orders/advanced.md`（連動委託家族）、`concepts/backtesting/index.md`、`concepts/backtesting/apis-and-runs.md`、`concepts/dst.md`（計時器語域確認無重疊）。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`：`git hash-object docs/concepts/backtesting/execution-flow.md` 實算 = `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`；`git show 55c0e82053:... | git hash-object --stdin` 亦 = `dd31267030...`（三方一致，exit=0）——對齊以來 EN 零 drift（indexed identity 對比，非 HEAD-only）。
- `git status --short` 對 EN 檔零輸出（乾淨）；ZH 檔 ` M`（未 commit，屬工單宣稱的正常狀態）。
- fenced blocks：EN 2 個 ↔ ZH 2 個，mermaid（36 行含圍欄，內容 34 行）與 python（19 行含圍欄，內容 17 行）皆**逐位元組相同**（diff exit=0）——mermaid 含「Option expiry cancels open orders／Settlement waits for the expiry timer」「repeats until no eligible commands」「run simulation modules」三處新圖 note，全部原樣在場（圖內文字不譯＝corpus 慣例）。
- 標題結構機械抽取：EN 3 H2＋5 H3＋5 H4 ↔ ZH 鏡像節 3 H2＋5 H3＋5 H4，數量／層級／次序全同、無跳級（明細見第 3 節）；`:::` directive 兩側均 0 組。

### 1. 自洽性 ✅

- **eligible 終止鏈三處同語義**：主迴圈「此迴圈會重複直到沒有命令符合資格（eligible）」（29 行）↔ 同週期命令節「直到當前週期沒有符合資格（eligible）的命令為止」（101 行）↔ mermaid note "repeats until no eligible commands"（65 行，verbatim）——新語義（命令可能存在但結算點不釋出→不符合資格）全鏈貫穿，無一處退回「待處理」舊義（殘留掃描 0 命中，見證據表）。
- **釋出（release）鏈**：計時器否定句（75 行）↔ 結算點表頭「會被釋出（release）的到期命令」（111 行）↔ sandbox 命令時序三 bullet（160-165 行，到期未釋出→排隊）↔ 譯註（237 行）——釋出主體（引擎）與條件（到期＋結算點）前後咬合。
- **結算點（settlement point）鏈**：8、109、111、237 行四處全帶括注、用形單一；表列「關閉排空→時鐘推進至最後在途抵達」（117 行）與關閉語義 bullet 6「關閉路徑會將引擎時鐘推進到最新的在途（inflight）抵達時間戳」（206-207 行）互證。
- **在途括注拼法三形跟隨原文**（glossary.md:465 拼法註記）：inflight（8、108、117、195、206 行，對應 EN inflight）／in-flight（198 行，EN in-flight）／in transit（164 行，EN in transit）／in flight（181 行，EN in flight）——逐處對照 EN 出處拼法全部吻合，無錯拼、無雙重括注殘留。
- **資金費率／資金費用表內分工**：表列標籤「資金費率（funding rate）結算」（116 行）對 EN "Funding-rate settlement"、cell「資金費用（funding）結算時間戳」對 EN "funding settlement timestamp"——與 glossary.md:147「funding / funding rate｜資金費用（funding）／資金費率（funding rate）」條目逐字分工一致，非用字漂移。
- **導讀計數屬實**：8 行宣稱「另有五個主題」——遞延結算／sandbox 入站延遲／僅計時器回測／關閉語義／確定性 TradeId＝5，與實際節構對映。
- 譯註與正文互證：238 行「模型只涵蓋入站側（inbound leg）」＝128-129 行正文重述；238 行「Python 範例為頂層 import、無 v1 殘留」經 codebase 核實屬實（`python/nautilus_trader/adapters/sandbox/__init__.py:26` `SandboxExecutionClientConfig`；`python/nautilus_trader/execution/__init__.pyi:19/27/190/265` `MakerTakerFeeModel`／`StaticLatencyModel`）。

### 2. 矛盾性 ✅

- 頁內無自相矛盾。兩處需甄別的並存陳述均為 EN 刻意結構的忠實鏡像：① 75 行「僅含 portfolio 快照計時器的時間戳，不會釋出較舊的遞延命令」vs 115 行表列「其他計時器→所有在該計時器時間戳到期的命令」＝兩類計時器的刻意分歧（EN 33-35 vs 表列，碼源 `engine.rs:1812` vs `1820-1822` 同構分歧）；② 102 行「同 tick 命令包括另一商品的」vs 119 行「另一商品的市場資料不會讓較舊命令生效」＝同時間戳（`ts_init==ts_now` 恆釋）與較舊命令（僅限該資料所屬商品）兩條件的分工，非矛盾。
- 跨頁無矛盾：`execution/reconciliation.md` 在途語彙（在途（in-flight），10/304/322/545 行）與本頁同採 glossary 拼法跟隨規則，兩頁在「venue 端 vs 客戶端在途」語境上無重疊衝突；`orders/advanced.md` 連動委託（contingency order）家族（29/279 行）與 OTO 用形（×11）和本頁 167-177 節同詞同義；`execution/index.md` 297 行 "eligible algorithm order" 為執行演算法取消語境，與本頁結算資格語義無涉；`backtesting/index.md:35` 對本頁的定位（「理解順序安排、計時器與 trade ID」）與內容相符；`dst.md` 屬 madsim 確定性模擬域（29/74 行），與本頁回測時鐘無共用規則面。
- corpus 全樹舊終止條件掃描（`待處理命令`／`沒有待處理`）：docs-zh 130 檔 **0 命中**——本頁語義更新未在其他頁留下舊形矛盾。

### 3. 順序 ✅

- EN 全部內容節在本頁 1:1 存在且順序一致：H2 Data and message sequencing→資料與訊息順序（14）、H3 Main loop flow→主迴圈流程（19）、H3 Deferred option settlement→選擇權遞延結算（81）、H3 Command settling→命令結算（95，含 H4 Same-cycle commands→同週期命令 97／H4 Latency-delayed commands→因延遲而遞延的命令 106）、H3 Sandbox inbound latency→Sandbox 入站延遲（122，含 H4 Event and command timing→事件與命令時序 151／H4 Contingent orders→連動委託（contingency order）167／H4 Stopping with commands in flight→仍有命令在途時停止 179）、H3 Shutdown semantics→關閉語義（189）、H2 Timer-only backtests→僅計時器的回測（209）、H2 Deterministic trade IDs→確定性的 trade ID（214）。無跳級。
- ZH 增設節（導讀 6／正文 10／譯註 232）與 sibling 頁模板一致（positions.md 同款）；`:::` directive 兩側皆 0 組，序列 trivially 一致。
- mermaid sequenceDiagram 三階段 rect 順序（Phase 1→2→3）與正文三階段條列順序同構；EN blockquote（70 行）＋譯文緊隨（72 行）為 corpus 金句慣例（positions.md 17/214-216/427 行同款）。

### 4. 自包含 ✅

- 同頁錨點 1 條存在：`#命令結算`（31 行→本頁 95 行 `### 命令結算`）。
- 跨頁錨點 2 條存在（ZH→EN 連結＝corpus 慣例，execution/index.md 36 處、events/index.md 32 處等）：`bar-execution.md#internal-bar-aggregation-timing`（79 行→EN bar-execution.md:146 `## Internal bar aggregation timing`）、`apis-and-runs.md#shutdown-on-error`（191 行→EN apis-and-runs.md:190 `## Shutdown on error`）。
- 相對路徑全數解析：檔頭 `../../../glossary.md`、`../../../README.md`（= `ai-analysis/glossary.md`、`ai-analysis/README.md`，ls 實存）。
- 對外 URL：0 條（全頁 `https?://` 掃描 0 命中），無不完整外連。

### 5. 精準度 ✅

- **關鍵 span 53 項機械掃描全數在場**（腳本 exit=0）：`T-{hash:016x}-{count:03d}`、`FNV-1a`、`(venue, raw_id, ts_init)`、16 字元／36 字元、`defer_option_settlement`×3、`InstrumentCloseType::ContractExpired`、`base_latency_nanos=1_000_000_000`、`Money.from_str("10_000 USDT")`、`Decimal("0.001")`×2、`use_random_ids`、`SUBMITTED`／`PENDING_CANCEL`／`Stopped`、`OrderRejected`／`OrderModifyRejected`／`OrderCancelRejected`、`BacktestEngine::end()`／`BacktestEngine.reset()`、`IdsGenerator`、`SimulationModule::process`、`_process_and_settle_venues(T)`／`_drain_commands(T)`／`_core.iterate(T)`、`shutdown_on_error` 等（清單見 `.agent-tmp/bt-exec-flow-check/fence_check.out`）。
- **預設值／數字對 EN 零偏離**：`defer_option_settlement` 預設 `true`（90 行）；`maker_rate=Decimal("0.001")`＋`taker_rate=Decimal("0.001")`；36 字元上限（227 行）；16 字元十六進位（217 行）。
- **新術語首現括注全在**：結算點（settlement point）8/109/111 行、入站側（inbound leg）128 行、執行通道（execution channel）153 行、級聯（cascading）8/29 行——與 glossary 未收狀態相符（譯註 239 行已登記待辦）。
- 語義對 EN 抽查等值：否定句雙限定（75、119 行）、零延遲段排隊例外（162-163 行）、OTO 子單仍可啟動（173 行）、取消全數僅及 venue 已收（164 行）、關閉路徑時鐘推進（206-207 行）逐項與 EN 對應句等值；模擬模組時點＝「命令迴圈完成後執行一次」（104 行），無「每週期」舊形（掃描 0 命中）。

### 6. Signal/Noise ✅

- High Signal 充分：結算點規則表＋其限制語（跨商品不喚醒／僅快照計時器不釋出）、選擇權遞延結算的理由（立即結算可能用到較舊標的價格）、sandbox 延遲只涵蓋入站側的建模邊界、停止時在途命令兩種處置的理由（sandbox 無狀態回報→必須以駁回收尾）、on_stop 不插隊與 reduce-only 被拒陷阱——全為不可從 API 簽名推得的行為契約。
- 導讀一段完成本頁定位（三階段＋結算點＋五主題＋backtest-live parity 定位句），與實際節構對映屬實。
- Low Noise 控制良好：無冗餘 API 表列；code block 為 EN 逐字鏡像；譯註 6 條（3 既有＋3 新增）皆為可稽核裁決紀錄，術語待辦單條收斂並指向 receipt，未展開重複。

### R5 獨立對照（receipt §C 逐項複核，未抄結論）

| # | 要點 | 結果 | 證據 |
|---|---|---|---|
| 1 | 終止條件＝「until no command is eligible」 | **PASS** | ZH 29 行「沒有命令符合資格（eligible）」對 EN 逐詞等值（eligible 保留原詞＋括注）；mermaid note "repeats until no eligible commands"（ZH 65 行＝EN 同位元組，fence verbatim diff exit=0） |
| 2 | Command settling 兩節＋結算點表五列逐 cell | **PASS** | 兩 H4 在場（97/106 行）；五列對照：市場資料→「同時間戳命令，以及該資料所屬金融商品（instrument）的較舊命令」（113 行＝同時間戳＋該商品較舊）；僅 portfolio 快照計時器→「僅同時間戳命令」（114 行，僅＝only）；其他計時器→「所有在該計時器時間戳到期的命令」（115 行）；資金費率結算→「所有在資金費用（funding）結算時間戳到期的命令」（116 行）；關閉排空→「時鐘推進至最後在途（inflight）抵達期間，所有到期的命令」（117 行，措辭微壓縮見 🟢#1，語義等值） |
| 3 | 跨商品限定詞＋雙重限定在場 | **PASS** | 102 行「包括另一金融商品（instrument）的零延遲與同 tick 命令」；119 行「另一金融商品（instrument）的市場資料，不會讓較舊的命令在過時的市場狀態下生效」——「另一商品」＋「過時的市場狀態」雙限定俱全 |
| 4 | 否定句逐字在場 | **PASS** | 75-76 行「僅含投資組合（portfolio）快照計時器的時間戳，不會釋出（release）較早因延遲而遞延的命令」——否定詞＋「僅含」限定詞俱在，且 EN 拆段（計時器段／bar 聚合段）ZH 鏡像拆段（74-76／78-79 行） |
| 5 | 選擇權遞延結算節三要素 | **PASS** | `defer_option_settlement` 預設 `true`（90 行）；兩個替代作法（排程於資料後／設 `false` 立即結算，91-92 行）；粗體後果句「立即結算可能用到**較舊的標的價格**」（93 行）＋同節另一粗體「**同一時間戳的所有資料放在一起**」（88 行） |
| 6 | Sandbox 入站延遲節五件套 | **PASS** | 只涵蓋**入站側（inbound leg）**（128-129 行，粗體）；命令時序三規則（160-165 行：到期前套用＋tick 前排空／零延遲段排隊例外／全數取消僅及已收到）；連動委託五規則（171-177 行：無法啟動未收到／清單為單位／OTO 仍可啟動／late submit 對照現態／數量變更不重放）；停止兩處置（183-185 行提交/修改/定向取消→駁回（rejected）`OrderRejected` 等；186-187 行 `CancelAllOrders`→直接捨棄）；discard→丟棄（181/183 行）與 drop→直接捨棄（186 行）譯法分工在場 |
| 7 | 結算點規則對 crates/ 取證 | **PASS** | 見下 |

**R5-7 碼源取證（規則敘述↔碼一致）**：

- `crates/backtest/src/exchange.rs:94-102`（`InflightCommand::matches_scope`）：`Data(instrument_id)` 分支＝`self.command.ts_init() == ts_now || instrument_id.is_some_and(|id| self.command.instrument_id() == id)`——即「同時間戳命令，或該資料所屬商品的命令」，逐字實作表列第 1 列；`All` 分支恆釋出。
- `crates/backtest/src/engine.rs:975-998`（`settlement_scope(data)`）：Quote／Trade／Bar／BookDelta(s)／BookDepth／FundingRate／InstrumentStatus|Close → `Data(Some(instrument_id))`——市場資料結算攜帶商品範圍。
- `crates/backtest/src/engine.rs:1805-1838`（`run_timer_handlers_at`）：1812 行預設 `SettlementScope::Data(None)`；1820-1822 行 `if !is_snapshot_timer(...) { settlement_scope = SettlementScope::All }`——**僅快照計時器的時間戳維持 `Data(None)`（只釋同時間戳），出現任何非快照計時器即升為 `All`**：表列第 2/3 列與否定句（75 行）的實作本體；`is_snapshot_timer` 引自 `nautilus_portfolio::portfolio`（engine.rs:62）。
- `crates/backtest/src/exchange.rs:2270-2279`（unit test）：`!inflight.matches_scope(1, SettlementScope::Data(Some(other_id)))`——**另一商品的資料不釋出較舊命令**的跨商品護欄有測試釘住，對應 119 行敘述。
- `crates/backtest/src/engine.rs:1087-1097`（`end_impl`）：註解「Advance the clock to the latest inflight arrival; otherwise commands deferred by a LatencyModel sit past ts_now and never settle」＋1089 行 `max_inflight_command_ts()`——表列第 5 列「關閉排空」與關閉語義 bullet 6（206-207 行）的逐字對應；1081-1082 行註解「Venue modules are not re-run; process_modules is once per timestamp」同時印證 203-204 行。
- `crates/backtest/src/exchange.rs:174`（`inflight_queue: BinaryHeap<InflightCommand>`）＋881-882 行（`generate_inflight_command` 入隊）——「`LatencyModel` 會將每個命令放入 venue 的在途佇列，並附上抵達時間戳」（108 行）的資料結構本體。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（措辭） | 117 | 表列第 5 列「時鐘推進至最後在途（inflight）抵達**期間**」對 EN "as the clock advances through the final inflight arrival" 略有壓縮——EN 的「時鐘沿途逐段推進、每到一段即釋出該段到期命令」語感在 ZH 讀為「推進至……期間」單一區間；語義等值（碼源 engine.rs:1087-1097 為一次性推進至 max inflight ts，ZH 反而貼近實作），建議可改「時鐘推進至最後在途（inflight）抵達的過程中」。 |
| 🟢 | 自洽（樣式） | 25、29、183、218 | 相鄰雙括注 4 處（如「駁回（rejected）（`OrderRejected`…）」「成交（fill）（例如…」）——術語括注後緊接另一括注，可讀性微損；corpus 已有 35/130 檔同款（positions.md×5、reconciliation.md×5），屬容忍模式，非本頁缺陷。 |
| 🟢 | 自洽（頁內微差） | 8 vs 181/164 | 導讀以「在途（inflight）命令處置」概括停止節，而該節 EN 原文拼法為 in flight（標題）／in transit（正文），ZH 正文括注逐處跟隨原文拼法（glossary.md:465），導讀採 glossary 正典 inflight——導讀非逐句翻譯、概括語用正典拼法可接受，登記字面微差。 |

### 改善建議

1. （🟢 可選）117 行第 5 列改寫為「時鐘推進至最後在途（inflight）抵達的過程中，所有到期的命令」，還原 EN 進行態語感。
2. （🟢 可選）四處相鄰雙括注若日後有 corpus 層排版裁決（如「駁回（rejected，`OrderRejected`…）」併括），本頁一併跟隨；現狀無語義風險。
3. （🟢 登記）「結算點（settlement point）」「入站側（inbound leg）」「執行通道（execution channel）」「級聯（cascading）」四新譯名入 glossary B 表的建議隨 receipt §待辦走主 session 裁決；本頁首現括注已符合未收錄期慣例。

### 機械驗證證據表

| 命令 | 結果 |
| --- | --- |
| `git hash-object docs/concepts/backtesting/execution-flow.md` | `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`（exit 0）＝檔頭宣稱 |
| `git show 55c0e82053:docs/concepts/backtesting/execution-flow.md \| git hash-object --stdin` | `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`（exit 0）＝ref blob＝working tree＝宣稱，零 drift |
| `git status --short docs/.../execution-flow.md ai-analysis/docs-zh/.../execution-flow.md` | 僅 ` M ai-analysis/docs-zh/...`（EN 乾淨） |
| `uv run --project python --no-sync python .agent-tmp/bt-exec-flow-check/fence_check.py` | exit 0：fences 2/2 verbatim（mermaid 36 行、python 19 行）；標題 1:1（3 H2＋5 H3＋5 H4 鏡像）；`:::` 0/0；53 spans 全在場 |
| `rg -n "待處理" <ZH>` | 0 命中（exit 1）——舊終止條件譯形零殘留 |
| `rg -n "每週期\|每個週期" <ZH>` | 0 命中（exit 1）——模擬模組時點舊形零殘留 |
| `rg -n "（inflight）（\|（in-flight）（\|inflight）（inflight\|（in transit）（" <ZH>` | 0 命中（exit 1）——雙重括注殘留零命中（另掃全形 `）[（(]` 得 4 處異質相鄰括注，corpus 容忍，見 🟢#2） |
| `rg -n "待處理命令\|沒有待處理" ai-analysis/docs-zh --glob '*.md'` | 0 命中（exit 1）——corpus 全樹無舊形跨頁矛盾 |
| `rg -n "^#.*Shutdown on error" -i docs/concepts/backtesting/apis-and-runs.md` | :190 `## Shutdown on error`（錨點在） |
| `rg -n "aggregation" docs/concepts/backtesting/bar-execution.md` | :146 `## Internal bar aggregation timing`（錨點在） |
| `rg -n "^### 命令結算" <ZH>` | :95（同頁錨點 `#命令結算` 在） |
| `rg -c "https?://" <ZH>` | 0 命中（exit 1，無外連） |
| `rg -n "StaticLatencyModel\|MakerTakerFeeModel" python/nautilus_trader/execution/__init__.pyi` | :19/:27 `__all__`＋:190/:265 class 定義（譯註 import 宣稱屬實）；`adapters/sandbox/__init__.py:26` `SandboxExecutionClientConfig` |
| R5-7 碼源讀取 | `exchange.rs:94-102/174/798-805/2088-2091/2270-2279`、`engine.rs:62/975-998/1087-1097/1805-1838`（引文見 R5 節） |

### 結論

六維全數通過；無 🔴、無 🟡、3 🟢（1 措辭壓縮＋1 corpus 容忍樣式＋1 拼法字面微差）。R5 七項全數 PASS——終止條件 eligible 語義（含 mermaid note）、結算點表五列逐 cell、跨商品雙限定、否定句逐字、遞延結算三要素、sandbox 五件套（含 discard/drop 分工）均獨立對 EN 複核成立，且結算點規則以 `crates/backtest/src/exchange.rs:94-102`（`matches_scope`）與 `crates/backtest/src/engine.rs:1805-1838`（快照計時器 `Data(None)`／其他計時器升 `All`）為規則本體逐行對上，跨商品護欄有 unit test（exchange.rs:2270-2279）釘住。機械基礎紮實：EN blob 三方一致零 drift、fences 逐位元組相同、三項舊語義殘留掃描與 corpus 全樹舊形掃描皆 0 命中、錨點／相對路徑全解析、53 個關鍵 span 全在場。可過 gate。

---

*本報告為 READ-ONLY 檢查產物：僅寫入本報告檔，未修改任何頁面／glossary／README；發現的 🔴/🟡（本次為零）修復由主 session 另行派工。gate 判定以 receipt（`ai-analysis/reports/docs-zh-reconciliation/receipts/bt-execution-flow.md`）最終輸出為準。暫存證據位於 `.agent-tmp/bt-exec-flow-check/`（fence_check.py／en.md／fence_check.out）。*
