# consistency 六維單檔檢查：developer_guide/adapters.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/adapters.md`（1,821 行，全文完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/adapters.md`（2,475 行）
- 對齊基準：檔頭 `55c0e82053`／EN blob `e7da814e4919921afa58b1bccf2530d24fad18ce`
- 檢查日期：2026-10-17 · 聚焦 W2a 對帳後四個風險面：執行 tester「預設下真實委託」安全模型反轉的醒目性與一致性、DST 必要性語義全頁貫徹、新增大節（order book 恢復擁有權／憑證處理／重試閘門表）與既有節銜接、`:::` admonition 帶標題語法的完整與統一

## 總評

**92 / 100 — Gate PASS（0 🔴 / 2 🟡 / 7 🟢）**

W2a 對帳品質高：111 個 EN 標題一一映射（ZH 114 = EN 111 ＋導讀／正文／譯註 corpus 慣例）、層級零跳級；反引號識別字集合 diff 證明 API／config 鍵／enum／方法名零缺漏（EN-only 僅 3 個非識別字項）；43 張表格逐列等寬等行數，重試閘門表 10 個 adapter 逐欄相符；兩個 mermaid 區塊與 EN byte-identical；161 條 inline 連結＋8 條 reference 定義全數解析、錨點全部存在；blob hash 三方實算吻合（工作樂＝對齊 commit＝檔頭宣稱）。DST 必要性五處語義完全貫徹、tester 真實委託反轉語句以粗體保留且全頁唯一。兩個 🟡：`未成交` 括注（fill）／（open）頁內不一致（7 處 vs 1 處，且與 glossary 條目不同形）；EN L1077-1082 的 TC-E84 交叉引用段落被移位至節尾（內容逐字保留、位置偏離且未記錄於譯註）。

## 0. 對齊宣稱機械驗證（前置）

- `git hash-object docs/developer_guide/adapters.md` = `e7da814e4919921afa58b1bccf2530d24fad18ce`，等於檔頭宣稱，且等於 `git rev-parse 55c0e82053:docs/developer_guide/adapters.md`——工作樂 EN 與對齊 commit（`Release Rust crates 0.66.0 and Python package 2.0.0rc7`）零 drift，freshness 宣稱準確。
- `git status`：EN 檔乾淨；ZH 檔 ` M`（W2a 未 commit 變更，符合「剛完成對帳」狀態）。
- 檔頭引用的 glossary（`../../glossary.md`）、目錄（`../../README.md`）存在；譯註 1 引用的 `crates/adapters/interactive_brokers/` 存在。
- 正文零 TODO／FIXME 殘留；唯一「待辦」字樣位於譯註 3（receipt 指標，corpus 慣例）。

## 聚焦面裁決

1. **Tester 安全模型反轉**：ZH L1711「**執行 tester 預設會下出真實委託（order）。**」——粗體、單一句、位於「驗收測試」節內，與 EN L2340 位置與強度完全同構；全頁唯一陳述、無他處弱化或矛盾（`dry_run=False`／`ExecTesterConfig` 識別字逐字）。與 Phase 9.3「安全的預設值」（L362）的語義張力為 EN 原文同構（EN L404 vs L2340），非譯文引入，見 🟢-6。
2. **DST 必要性**：五處語義完全一致且無可選化措辭——導讀 L8（「對維護中（Official 層級）的 adapter，另訂強制的…DST 合約」）、conformance 表 L63（適用對象＝維護中的 adapter）、共享基線 L105（「必要條件…或帶有 venue 範圍遷移記錄」）、基線表 L121-122（兩列 DST 合約指回共享件）、專節 L128-146（ seams／gates／新 adapter 門檻／「在第二個 adapter 證明需要同一個邊界之前，不要引入共享抽象」）。
3. **新增大節銜接**：三個大節均與 EN 逐位映射且被正確回鏈——「Order book 恢復的擁有權」L710-793（位於資料 client 與執行 client 之間，`BookSync`／`BookRecoveryState`／`BookSequenceOutcome`／`BookSyncSignal`／`SnapshotGate`／`PendingSnapshot`／`DEFAULT_BOOK_SNAPSHOT_TIMEOUT_SECS`／`book_snapshot_timeout_secs`／`BookSyncTracker`／`tests/stress/book_stress.rs` 識別字逐字，L716/L793 對 spec 的 `#validation-levels`／`#order-book-sync-conformance` 錨點存在）；「憑證與機密處理」L400-507（八個子節＝EN，conformance 表 L49 每個 adapter 列回鏈錨點存在，`:::warning 停用已認證請求的重定向` 保留，十列機制表與 EN 等行數）；「重試閘門表」L1326-1347（10 個 adapter 與 EN 逐列相符——Architect AX／Binance／Betfair／Bybit／Coinbase／Derive／Hyperliquid／Kraken spot／Lighter／OKX，狀態欄「符合／過度限制／不安全」定義段齊備，「不是完整的普查、不評估 WebSocket 或 gRPC」限制語句保留，45 秒預算／60 秒 `customerRef` 數字逐字）。
4. **Admonition 語法**：3 個 admonition＝EN 3 個，一一對應且全部閉合——`:::note`（無標題，L16）、`:::warning 停用已認證請求的重定向`（空格標題，L493）、`:::danger[部位（position）回報解析即市場曝險（exposure）]`（方括標題，L978）。帶標題語法完整、型態與 EN 一致（warning 用空格、danger 用方括）；ZH warning 省略 EN 的標題後空行（L585），純排版差異，渲染等價。

## 六維小節

### 1. 自洽性（9/10）⚠️

機械計數下術語高度統一：`處理器（handler）`、`閘門（gate）`、`夾具（fixture）`、`擁有權（ownership）`、`對帳（reconciliation）`、`大量狀態（mass status）`、`在途（in-flight）`、`確認（acknowledgement）`（英式拼法全頁零變體，譯註 3 已記錄與 glossary `acknowledgment` 的拼法對照）全頁一致；共享組件名（`HttpClient`、`SubscriptionState`、`CommandFailure`、`RetryManager`、`TaskGroup` 等）在導讀、基線表與各節正文間指稱同一物件。

唯一不一致是 `未成交` 的括注形態（🟡-1）：EN `open order`／`open-order check` 在頁內出現三種括注——`未成交（fill）`×7（L818、L819、L1014、L1019、L1095、L1681、L1702）、`未成交（open）`×1（L882）、無括注×約 4（L845、L892、L901 等）；glossary L158 登錄形 `未成交委託（open order）` 本頁從未使用。最混淆點在 L1681：「帳戶狀態、未成交（fill）委託（order）、成交（fill）、部位（position）」——同一括注（fill）同時掛在未成交與成交兩個相反概念上（EN L2302 "open orders, fills"）。此模式為 corpus 既有問題家族（sibling 報告 execution-reconciliation.md 對同形已列 🟡），但本頁更差在同時存在（open）變體造成頁內自我分歧。

### 2. 矛盾性（10/10）

重點規則面逐項交叉複核，未發現矛盾：

- **DST**：五處（見聚焦面 2）語義同一：必要條件＋遷移記錄逃生口＋OKX 參考實作＋「未被宣示的能力保持在合約之外」；無任何可選化或分歧陳述。
- **Tester 預設**：L1711 唯一權威陳述；L1709「執行該腳本會立即連線並啟動，而不使用 CLI 旗標」與之互補不衝突；Phase 9.3 張力屬 EN 原文同構（🟢-6）。
- **`:::danger` 部位回報塊**（L978-996）與「部位（position）效應」三條（L1026-1030）、「重連後的部位快照涵蓋」測試項（L1684）措辭一致：缺席只有在權威涵蓋確立後才證明零部位；不完整不否決明確回報。
- **重試閘門表 vs 安全規則**：表中 Bybit／Kraken spot／OKX 標「不安全」與正文「只送出一次」規則（L1279-1288）不矛盾——表是現況普查且 L1328 明言「不要複製不安全的閘門」；Betfair 表列 45s/60s 與 L1286 正文數字一致。
- **時間戳合約**（L859-874）：收集前擷取／一致時鐘／保留界限三條與 runtime 跳過規則、兩種錯誤效應（完成時間戳／零時間戳）自洽；與 reconciliation.md 的相應規則經連結（L857、L876）交棒無重複定義。
- **Order book 擁有權不變量**：「失去同步的訂簿需要一個擁有者」（L718）貫穿四步驟（L727-732）與「無擁有者的擱淺狀態」警示（L739）；快照截止時間零值停用語義（L792）與 `max(snapshot_timeout, 60 秒)` 嘗試界限（L749）不衝突（前者停用等待、後者約束重試節奏）。
- **`Ok(None)` 語義**：對帳回報表脈絡（L834：warning＋未對帳）與單筆探查脈絡（L896-901：解析終態＋「可能拒絕或取消活躍委託」警示）各自成立、EN 同構，兩處均保留 EN 原文 blockquote。

### 3. 順序（9/10）⚠️

ZH 114 個標題＝EN 111 ＋導讀／正文／譯註（corpus 慣例）；111 個本體標題與 EN 逐位一一映射、層級一致（含三個 `#####` 五級節族，譯註 2 已記錄）、零跳級；兩個 mermaid flowchart 與 EN 同位置且 byte-identical（節點標籤刻意保留英文）。

唯一內容位移（🟡-2）：EN L1077-1082 的段落（`[Execution reconciliation]…` 說明引擎處理＋TC-E84–TC-E87／TC-E101 啟動對帳＋TC-E88／TC-E89 手續費失敗）原位於五方法表之後、「##### Startup mass status」之前；ZH 將其移至 L915——「共享對帳（reconciliation）變更」節尾、整個「對帳回報」subsection 的最後。內容逐字保留（連結與 TC 編號俱全），但破壞與 EN 的逐位映射，且此位移未記錄於譯註。其餘偏差皆為清單整併（🟢-1／🟢-2），不影響 section 層級順序。

### 4. 自包含（10/10）

全部連結機械解析：161 條 inline link（含 34 條指向 EN adapters.md 自身錨點的頁內交叉引用——corpus 慣例，錨點 slug 全部存在於 EN 現行檔）＋8 條 reference 定義（`[bybit]` 等，全被使用、無懸空）逐一解析成功，0 缺失；跨檔錨點全部存在：`dst.md#adapter-dst-contract`、`ADAPTERS.md#adapter-tiers`、`okx.md#deterministic-simulation-testing`、`okx.md#snapshot-correlation-limitation`、`derive.md#order-book-recovery`、`spec_data_testing.md#validation-levels`、`spec_data_testing.md#order-book-sync-conformance`、`reconciliation.md` 的 `#reported-entry-averages`／`#snapshot-freshness-and-fill-corrections`／`#bounded-history-safety`／`#external-order-creation`、`policies.md#safety-test`、`rust.md#domain-numeric-types`、`rust.md#async-code`、`coding_standards.md#naming-conventions`、`benchmarking.md#writing-criterion-benchmarks`、`data/index.md#delta-flags-and-event-boundaries`；外部路徑（`crates/`、`scripts/`、`.pre-commit-hooks/`、`BENCHMARKING.md`）全存在。檔頭雙 provenance（commit＋blob hash）與實算吻合（見第 0 節）。

### 5. 內容精準度（10/10）

- **識別字逐字**：反引號 token 集合 diff——EN 獨有僅 3 項：`config.rs`／`factories.rs`（ZH 標題 L588 以無反引號形保留於括號內，🟢-4）與 `max(snapshot_timeout, 60 seconds)`（ZH 譯 `60 秒`，🟢-3）；ZH 獨有 14 項全數可解釋（譯註／檔頭 provenance／`set_report_window` 跨行合併／拼法對照說明）。**API／config 鍵／方法／enum 零缺漏**：`book_snapshot_timeout_secs`、`DEFAULT_BOOK_SNAPSHOT_TIMEOUT_SECS`、`log_receipt_level`、`open_check_open_only=false`、`lookback_mins`、`generate_missing_orders`、`with_avg_px_open_reconciliation(AvgPxReconciliation::OpeningOnly)`、`with_avg_px_open_precision(precision)`、`ExecutionMassStatus.ts_init`、`avg_px_open`、`venue_position_id`、`HttpRedirectPolicy::Reject`、`request_with_secret_body`／`request_with_params`、`redact_url(true)`、`CommandFailure::{NotSent,VenueRejected,Ambiguous}`、`RetryError::{Canceled,OperationTimeout,ElapsedBudgetExceeded,InvalidConfiguration}`、`is_closed()`／`!is_open()`、`try_get_exec_event_sender`／`get_exec_event_sender`、`F_LAST`／`F_SNAPSHOT`、`BookSync::gap`／`claim`、`spawn_named`／`TaskSpawner`、`wait_until_async`、`make py-stubs`、`check-dst-conventions`／`dst-smoke`、`ADAPTER_PATHS`、`customerRef`、`send_private_write`／`send_private_once`、`dry_run=False` 等經全文比對全部在場且逐字。
- **表格**：43 張＝EN 43 張，逐張行數相等、表內 pipe 計數零畸形；關鍵數字逐字——重試閘門表 10 列、Betfair 45 秒／60 秒、book 恢復 180 秒／八次嘗試／一分鐘倍增至十五分鐘／`DEFAULT_BOOK_SNAPSHOT_TIMEOUT_SECS`（10 秒）、貨幣精度示例 `"25.000"`→`25.000`／`25`／`25.00`、數值精度表三列轉換式。
- **mermaid**：兩區塊 `diff` 與 EN byte-identical。
- **代碼區塊**：`spawn_request` Rust 範例與 EN 逐字；目錄樹兩個 text fence 與 EN 同構（註釋保留英文）。
- **Admonition**：3 個＝EN 3 個，全部成對閉合、標題語法型態對應（見聚焦面 4）。

### 6. Signal/Noise Ratio（9/10）

翻譯 corpus 以 EN 全量對齊為約定，S-N 以「無自增生內容」衡量：正文零 TODO 殘留；導讀（L8）為高訊號導航——明確指出本頁對 SJ／Shioaji 自訂 adapter 開發者的定位、四級指導分級與 DST 強制合約，與正文各節宣稱核對屬實；關鍵不變量保留 EN 原文 blockquote（L42、L529、L808、L899、L927、L1294、L1414-1416、L1482、L1508、L1700）供雙語對照，屬刻意慣例。輕微噪音：譯註 3 內嵌流程狀態（「建議已列於翻譯報告，待裁決」「列於 receipt 待辦」）屬工作流狀態而非文檔內容；頁內交叉引用改連 EN 錨點的慣例未如 sibling 頁（reconciliation.md 譯註 L730）記錄於本頁譯註（🟢-5），削弱譯註的可審計完整性。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟡 | 自洽性 | L818、L819、L1014、L1019、L1095、L1681、L1702 vs L882 | `open order` 括注三態並存：`未成交（fill）`×7、`未成交（open）`×1、無括注×約 4；glossary L158 登錄形 `未成交委託（open order）` 本頁未用。L1681 同行 `未成交（fill）`與`成交（fill）`同括注掛相反概念，誤導性最強（讀者可能將 open order report 誤讀為 fill report）。corpus 既有問題家族（spec_exec_testing.md 46 處同形），但本頁因存在（open）變體而頁內自我分歧。 |
| 🟡 | 順序 | L915（原 EN L1077-1082） | 「執行對帳說明＋TC-E84–E101／TC-E88–E89」段落由五方法表後（「啟動大量狀態」之前）移至「共享對帳變更」節尾；內容逐字保留，但偏離 EN 逐位映射且未記錄於譯註。 |
| 🟢 | 順序 | L1250 | EN L1713-1719「For request preparation and recovery:」三步驟有序清單整併為散文，引導語消失；內容完整。 |
| 🟢 | 順序 | L1235 | EN L1691-1692 分頁測試段落併入前段尾；內容完整。 |
| 🟢 | 精準度 | L749 | `max(snapshot_timeout, 60 秒)`——公式內單位就地中譯（EN `60 seconds`）；語義等價，損害逐字對照性。 |
| 🟢 | 精準度 | L588 | 標題 `（data.rs、execution.rs、factories.rs）` 未加反引號（EN 標題反引號包裹）；名稱俱在。 |
| 🟢 | 自包含/S-N | L1817-1821 | 頁內交叉引用改連 EN 錨點的 corpus 慣例未記錄於本頁譯註（sibling reconciliation.md 譯註 L730 有記），譯註可審計項少一條。 |
| 🟢 | 矛盾性（EN 同構） | L362 vs L1711 | Phase 9.3「tester…提供安全的預設值」與「執行 tester 預設會下真實委託」的張力為 EN 原文既有（EN L404 vs L2340），非譯文引入；譯文如實保留兩處。 |

## 改善建議

1. **（🟡-1）統一 `open order` 括注**：七處 `未成交（fill）` 改為 glossary 登錄形 `未成交委託（open order）`（或起碼 `未成交（open）`），並同步 L882 使頁內單一形態；L1681／L1019 優先（與回報類型分類直接相關）。此修復同時收斂 corpus 家族問題，可與 spec_exec_testing.md 的 46 處同形一併立卡處理。
2. **（🟡-2）TC-E84 段落歸位或記錄**：將 L915 段落移回五方法表之後（EN 原位），或在譯註記錄位移理由；二者擇一以恢復逐位映射的可審計性。
3. **（🟢）小修批次**：L1250 恢復三步驟有序清單；L749 公式內保留 `60 seconds`；L588 標題補反引號；譯註補記錨點改連慣例。
4. **（上游建議，非譯文缺失）**：tester 真實委託反轉可考慮上游升級為 `:::warning` admonition（目前為粗體句，EN 同強度）；本頁導讀以 SJ adapter 開發者為主要讀者，可考慮補一句 tester 預設行為的提醒。
