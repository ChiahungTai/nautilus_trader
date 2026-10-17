# 事件溯源（Event Sourcing）

> 原文：[docs/concepts/event_sourcing.md](../../../docs/concepts/event_sourcing.md) · 最後對齊 `55c0e82053` · EN blob: `ceb446b4808974c3833d080af06ca55fb17a33fd`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader v2 事件溯源（event sourcing）體系的設計合約：事件儲存（event store）在系統邊界（system boundary）擷取所有影響狀態的訊息，以每 run 一個 redb 檔案的形式提供持久、有序、可驗證的歷史，並在此之上支撐快取重放、崩潰恢復封存、保留規劃與資料標記（data marker）邊車（sidecar）稽核。實作對應 `crates/event_store`（`nautilus-event-store`）——純 Rust、嵌入式、append-only 的事件日誌 crate，本頁提及的多數型別（`EventStoreWriter`、`EventStoreReader`、`RedbBackend`、`Verifier`）都以該 crate 為權威。本頁與[架構](../../../docs/concepts/architecture.md)頁「快取是直寫投影、事件儲存（event store）是持久權威」的分工互相呼應，並與 DST 頁互補——事件儲存（event store）供應輸入歷史、DST 控制非確定性。對 mosaic 消費端而言，目前與 NT 持久化的銜接點在 Postgres 後備儲存（backing store）與啟動狀態恢復；事件儲存（event store）是 v2 新增的另一條 run 級歷史軸，API 仍在 alpha 演進中。原文兩處 warning 尤其值得先記住：關聯標頭傳播尚未完整、`clean` 判定不等於可還原。

## 正文

事件溯源（event sourcing）為 NautilusTrader 提供一份持久（durable）、有序的記錄，記下所有改變引擎狀態的訊息。事件儲存（event store）在系統邊界（system boundary）記錄這些訊息。讀取器、重放工具與驗證器之後用同一份日誌重建「發生了什麼」並還原狀態。

**核心原則**：

- 事件儲存（event store）是影響狀態歷史的持久權威。
- 快取是直寫（write-through）投影，不是真相來源。
- 快取重放透過將擷取到的歷史套用到快取擁有的狀態，來重建狀態。
- 市場資料留在資料目錄（data catalog）。事件儲存（event store）記錄影響狀態的訊息。
- 外部 I/O 只有在被 Nautilus 擷取為命令、原始回報或其他影響狀態的輸入之後，才成為可重放的。

> The event store is the durable authority for state-affecting history. The cache is a write-through
> projection, not the source of truth.

:::note
事件儲存（event store）的擷取、重放、驗證、恢復與保留規劃已有針對性的測試覆蓋，但 API 介面（surface）仍在演進。請將本頁視為設計合約，並以 [`nautilus-event-store` README](https://github.com/nautechsystems/nautilus_trader/blob/develop/crates/event_store/README.md) 與 [docs.rs](https://docs.rs/nautilus-event-store) 作為 API 參考。
:::

## 為什麼需要事件溯源（event sourcing）

快取回答「現在什麼是真的」；事件儲存（event store）回答「Nautilus 是怎麼走到這一步的」。它為讀取器、重放工具與驗證器提供一份以 run 為範圍的歷史。這份歷史解釋過去狀態時，不需要 strategy 邏輯、venue（交易場所）查詢或當下的 live 快取。

事件儲存（event store）提供持久基礎，可以：

- 在重放或封存之前，證明一個已封存的 run 是否乾淨。
- 檢視某個委託（order）或元件意圖背後確切的命令、回報與事件序列。
- 從擷取到的歷史重建快取狀態，包括快照錨點（snapshot anchor）加上 run 尾部。
- 追蹤一個意圖在引擎側引發的後續訊息。
- 在行程結束或寫入器停機後、下一個 run 開始前，封存過期的 run 檔案。

## 術語

- **Run**：一個 kernel session，對應單一實例、binary 與配置。
- **條目（Entry）**：一則被擷取的訊息，加上重放詮釋資料（metadata）。
- `seq`：由寫入器分配的 run 內序列，作為重放順序。
- **高水位（High-watermark）**：後端持久確認（acknowledgment）過的最大 `seq`。
- **快照錨點（Snapshot anchor）**：隨快取快照一併記錄的高水位（high-watermark）。
- **標頭（Headers）**：隨擷取訊息一併傳播的關聯與因果詮釋資料（metadata）。

## 事件儲存（event store）記錄什麼

事件儲存（event store）記錄單一交易實例、單一 run 的影響狀態訊息匯流排（message bus）流量。一個 run 從 kernel 啟動開始，到行程乾淨停止或崩潰為止。

**被擷取的條目包括**：

- 執行命令，如提交、修改與取消。
- 定義 actor 或 strategy 觀測窗口的資料訂閱命令。
- 已觸發的時間事件，以及產生的委託（order）、部位（position）與帳戶事件。
- 對帳（reconciliation）合成衍生事件之前的原始 venue 執行回報（execution report）。
- 由這些原始回報產生的對帳（reconciliation）輸出。
- 跨越匯流排且影響狀態的請求與回應訊息，或其稽核相關詮釋資料（metadata）。
- Run 生命週期條目，如 `RunStarted` 與 `RunEnded`。

串流市場資料觀測留在資料目錄（data catalog）。事件儲存（event store）記錄的是命令流、原始回報、產生的事件與詮釋資料（metadata）——重放「引擎如何回應那個世界」所需的一切。

兩條擷取規則將資料回應與金融商品（instrument）收盤自串流觀測中區分出來：

- **資料回應**：對引擎請求的每一個回應都會被擷取，包括 book（訂簿）、選擇權鏈參考價格（option-chain reference price）與自訂資料的回應。只有[快取重放](../../../docs/concepts/event_sourcing.md#cache-replay)所列者，帶有將其套回快取狀態的規則；其餘是檢視記錄。
- **金融商品（instrument）收盤**：每個發布的 `InstrumentClose` 都會被擷取，因為合約到期會結算部位（position）。

## 邊界

事件儲存（event store）刻意保持窄域：

- 它不取代資料目錄（data catalog）。
- 它不提供分析或 OLAP 查詢。
- 它不將多個 trader 實例聚合為共識日誌。
- 它尚未定義去識別化（redaction）、靜態加密（encryption-at-rest）或竄改證據（tamper evidence）。

## 擷取流程

擷取發生在訊息匯流排（message bus）派發邊界，因此分接器（tap）會在下游處理器（handler）見到每則影響狀態的訊息之前，先看到它。

```mermaid
flowchart LR
    Producer["Engine, adapter, strategy, or component"] --> Bus["MessageBus publish/send"]
    Bus --> Tap["Capture tap"]
    Tap --> Adapter["BusCaptureAdapter"]
    Adapter --> Writer["EventStoreWriter"]
    Writer --> Backend["redb run file"]
    Bus --> Handlers["Downstream handlers"]
    Backend --> Reader["Reader, replay, verifier"]
```

擷取從餵送下游處理器（handler）的同一個派發分支出來，而讀取器永遠只能觸及持久後端。

擷取是**非同步的**，不是派發上的接受閘門（gate）。一次成功的擷取會將條目排入寫入器；寫入器執行緒接著分配下一個 `seq`、提交一個批次，並在後端確認持久性後推進高水位（high-watermark）。

讀取器透過一份不暴露任何附加操作的介面，掃描已封存或執行中的後端。

寫入器透過有界通道接收條目，有兩條不同的失敗路徑：

- **背壓**：一次提交若停滯超過配置的 `halt_threshold`，會觸發停機信號。背壓永遠不會靜默丟棄已接受的條目。
- **後端提交失敗**：寫入器觸發停機信號、丟棄待處理批次並結束其迴圈。那些條目永遠不會變成持久的。

:::warning
**故障即停（fail-stop）不會中斷 run**。分接器（tap）記錄失敗，訊息仍會送達其處理器（handler）；一旦停機，分接器便停止記錄，因此該 session 的剩餘部分會在未擷取狀態下執行。

沒有任何 runtime 元件輪詢停機信號來停止 trader；是下次啟動時的恢復掃描封存該 run——尾部乾淨時封存為 `CrashedRecovered`。
:::

有些訊息正如預期會跨越多個分接器可見的邊界：

- 執行引擎（execution engine）將委託（order）事件送到 portfolio 端點，並在同一事件的 strategy 主題（topic）上發布。
- 交易命令則從 strategy 跳到風控再到執行。

同一訊息的重複派發落在單一引擎週期內，因此擷取 adapter 會以最近擷取訊息身分（event id、command id）的有界窗口去重。每個邏輯訊息成為一個條目，重放不會將同一事件套用兩次。

## 生命週期選項

`EventStoreConfig` 是可序列化的 run 政策。行程本地的建構政策位於 `EventStoreLifecycleOptions`，進階呼叫端透過 `EventStoreLifecycle::boot_with_options(...)` 傳入。

預設生命週期會開啟 `RedbBackend`，並安裝預設的編碼器登錄表（registry）與資料標記（data marker）萃取器登錄表（registry）。生命週期選項可替換三者之一：

- 編碼器登錄表（registry），或為每個 run 建造一個的 factory——在匯流排分接器開始擷取前套用。
- 後端開啟器，為新 run 回傳任何 `EventStore` 實作。
- 針對所配置標記類別的資料標記（data marker）萃取器登錄表（registry）factory。

後端開啟器是記憶體擷取的模擬安全路徑。DST harness 或聚焦測試可以透過正常生命週期開啟 `MemoryBackend`，保持相同的匯流排分接器與寫入器語義，並在封存後於行程內讀取擷取的條目。使用 `MemoryBackend` 開啟器時，擷取不需要 `redb` run 檔案。

在 `cfg(madsim)` 下，寫入器同步提交每次 submit，因此擷取的 `seq` 順序具確定性。

## 條目模型

每個事件儲存（event store）條目是一則被擷取的訊息加上詮釋資料（metadata）：

- `seq`：run 內重放順序的權威。
- `ts_init`：擷取訊息上的領域時間戳。
- `ts_publish`：匯流排接受或寫入器接收的時間戳。
- `topic`：匯流排主題（topic）或邏輯端點。
- `payload_type`：編碼後的訊息型別。
- `payload`：編碼後的訊息位元組。
- `headers`：關聯與因果詮釋資料（metadata）。
- `entry_hash`：對條目內容計算的規範雜湊。

`seq` 決定重放順序。時間戳有助於解釋 run，但不覆寫 `seq`。

二級索引涵蓋按 `client_order_id` 與 `venue_order_id` 的查找。當具體的檢視呼叫端需要那種查找模式時，可再加入 `correlation_id` 索引。在那之前，關聯 ID（correlation ID）掃描可以遍歷擷取到的串流。

## 關聯模型

目標模型使用三層身分來區分範圍、血緣（lineage）與訊息身分：

- `correlation_id`：邏輯工作流程或鏈。
- `causation_id`：造成此訊息的直接父訊息。
- `command_id`、`event_id` 或 `report_id`：這則特定訊息自身的身分。

```mermaid
flowchart TD
    Command["SubmitOrder command_id"] --> Event["OrderAccepted event_id"]
    Event --> Fill["OrderFilled event_id"]
    Correlation["correlation_id"] --> Command
    Correlation --> Event
    Correlation --> Fill
    Command -. "causation_id" .-> Event
    Event -. "causation_id" .-> Fill
```

一個 `correlation_id` 橫跨整個工作流程，而 `causation_id` 將每則訊息連到其直接父訊息。

:::warning
**標頭傳播尚未完整**，因此目前多數擷取條目帶著空標頭。請將上圖視為設計合約，而非對擷取 run 實際內容的描述。

預設編碼器登錄表（registry）為交易命令、資料命令與資料回應註冊了萃取器，這些萃取器會轉發訊息攜帶的一切。實際上：

- **資料訊息**：只有資料請求與資料回應會產生已填入的標頭。請求貢獻其 `request_id`，回應帶有必要的 `correlation_id`。
- **交易命令**：專案樹內（in-tree）的產生器讓 `correlation_id` 與 `causation_id` 保持未設定。
- **事件與回報**：委託（order）、部位（position）與帳戶事件、執行回報（execution report）與時間事件則完全沒有萃取器。

:::

在標頭已填入之處，這讓維運人員能提出兩個常見問題：

- 「顯示這個工作流程中的一切」：按 `correlation_id` 過濾或掃描。
- 「顯示這個事件為何發生」：沿 `causation_id` 回溯到直接父訊息。

## Run 檔案與 manifest

預設後端是 `redb`。它為每個 run 儲存一個檔案，路徑如下：

```text
<base>/<instance_id>/<run_id>.redb
```

每個 run 檔案包含：

- 以 `seq` 為鍵的條目。
- 委託（order）識別碼的二級索引。
- 一份在 run 開始時寫入、結束時封存的 manifest。
- 一個可選的快照錨點（snapshot anchor），供快取還原使用。

manifest 記錄 run 身分與可重現性輸入：

- Run 身分：
  - `run_id`
  - `parent_run_id`
  - `instance_id`

- 建置身分：
  - `binary_hash`
  - `schema_version`
  - `crate_versions`
  - `feature_flags`
  - `adapter_versions`

- 配置身分：
  - `config_hash`
  - `registered_components`
  - `seed`

- 生命週期狀態：
  - `start_ts_init`
  - `end_ts_init`
  - `high_watermark`
  - `status`

Run 狀態是 `Running`、`Ended`、`CrashedRecovered` 或 `Quarantined` 之一。

## Run 生命週期

```mermaid
flowchart TD
    Start["RunStarted entry"] --> Running["Running manifest"]
    Running --> Capture["Capture state-affecting entries"]
    Capture --> Anchor["Record optional snapshot anchors"]
    Anchor --> Capture
    Capture --> RunEnded["RunEnded entry"]
    RunEnded --> Ended["Ended manifest"]
```

Run 以 `RunStarted` 開啟、以 `RunEnded` 關閉。快照錨點（snapshot anchor）是 manifest 維持 `Running` 期間記錄的可選點。

- `RunStarted` 是新 run 的第一個條目。同一行程內重複的 `open()` 會先封存當前 session，再開始新 run。
- manifest 為 `Running` 時，匯流排分接器記錄影響狀態的條目，快取快照可以對持久高水位（high-watermark）記錄錨點。
- 乾淨關閉、kernel 卸除（drop）或 reset/rerun 封存，會附加 `RunEnded` 並將 manifest 封存為 `Ended`。
- 故障即停（fail-stop，停機）的 session 會跳過行程內封存，由下次啟動時的恢復掃描負責。停機信號的範圍限於觸發它的那個 run。稍後的 `open()` 會重新備妥一個新信號，因此一次停機不會污染同一行程中的後續 run。

## 恢復封存

前身（predecessor）是同一實例較舊的 run 檔案，其 manifest 仍標示 `Running`。這表示前一個行程未完成正常生命週期，或寫入器在 manifest 封存完成前停機。

```mermaid
flowchart TD
    Predecessor["Running predecessor"] --> Scan["Scan durable tail"]
    Scan --> Empty["No durable entries"]
    Empty --> Recovered["Seal as CrashedRecovered"]
    Scan --> TailEnded["Tail contains RunEnded"]
    TailEnded --> Ended["Seal as Ended"]
    Scan --> CleanTail["Clean tail without RunEnded"]
    CleanTail --> Recovered
    Scan --> BadTail["Hash, gap, or structural failure"]
    BadTail --> Quarantined["Seal as Quarantined"]
    Recovered --> Parent["Eligible parent_run_id"]
    Ended --> NoParent["No parent link"]
    Quarantined --> NoParent
```

啟動恢復會掃描每個 `Running` 前身（predecessor），並依持久尾部選定最終 manifest 狀態：

| 持久尾部                     | 封存狀態           | 可作為 parent |
| ---------------------------- | ------------------ | ------------- |
| 無條目                       | `CrashedRecovered` | 是            |
| 乾淨，但沒有 `RunEnded`      | `CrashedRecovered` | 是            |
| 乾淨，以 `RunEnded` 結尾     | `Ended`            | 否            |
| 雜湊不符、缺口或結構性失敗   | `Quarantined`      | 否            |

掃描絕不會因為一個 run 檔案損壞而讓 trader 無法啟動：

- **修復**：行程被強制殺死（SIGKILL、OOM kill 或斷電）後，redb 會拒絕以唯讀方式開啟該 run 檔案；列表會退回可寫開啟，在恢復進行前執行 redb 的修復流程。
- **跳過並重試**：仍無法開啟或缺少 manifest 的檔案，恢復會跳過它並記錄錯誤，下次啟動時再重試，因此恢復與保留能繼續處理健康的 run。

只有 `CrashedRecovered` 前身（predecessor）會成為 `parent_run_id`。配置的 `replay_from_run_id` 在驗證後會覆寫恢復出的 parent。

唯讀驗證器另行檢視已封存的 run 而不改動它們，並回報 `quarantine=not-performed`。

## 重放輸入

重放遵守一條排序規則：按 `seq` 順序套用事件儲存（event store）條目。`ts_init` 與 `ts_publish` 解釋訊息何時發生，但 `seq` 才是持久的重放順序。

> Replay follows one ordering rule: apply event-store entries in `seq` order.

Rust 重放輸入 API 將規劃與執行分離：

- 僅事件儲存（event store）的重放輸入只回傳條目。
- catalog 聯結的重放輸入額外加入呼叫端選擇的 catalog 切片，供情境分析。

catalog 規劃器接受明確的 `CatalogSliceSelector` 值與一個唯讀 `ReplayCatalog`：

- **規劃**：從事件儲存（event store）掃描解析 catalog 時間邊界（除非選擇器提供明確邊界）、回報缺失的 catalog 切片，並保留 `seq` 作為條目排序權威。
- **載入**：回傳 `ReplayInputs`——按 `seq` 順序的事件儲存（event store）條目，加上依所選切片分組的 catalog 記錄。

Rust 呼叫端可以啟用預設關閉的 `persistence` feature，用 `nautilus_event_store::ParquetReplayCatalog` 包裝 `ParquetDataCatalog`，以規劃選定的 catalog 檔案與從檔名衍生的區間。這座橋接會將 `quotes`、`trades` 與 `bars` 載入為型別化的 `CatalogReplayRecord` 值。

:::note
持久化橋接是唯讀的：它使用 catalog 探索與查詢 API，但**不會寫入 catalog**。不支援的 catalog 類別會使載入失敗，直到重放為該類別加入型別化 payload 合約為止。
:::

這些 API **不會**：

- 開啟 live venue 客戶端
- 執行 strategy 或 actor
- 重新執行對帳（reconciliation）
- 刪除檔案
- 重放時鐘註冊/取消生命週期

## 快取重放

kernel 管理的重放使用 `EventStoreConfig::replay_from_run_id`。設定後，kernel 會從已封存的 run 還原快取狀態、將該 run 記錄為新子 run 的 parent，並跳過 live 引擎、客戶端、啟動與 venue 對帳（reconciliation）。

**重放前提**：

- 被隔離（`Quarantined`）的 run 會被拒絕。
- 重放還需要 `load_state=true`：若停用，kernel 會記錄錯誤並直接返回，不還原快取也不開啟子 run。

快取重放載入器**僅處理狀態**。它還原快取擁有的快照、按 `seq` 順序掃描事件儲存（event store）尾部、解碼受支援的影響快取 payload，並將其直接套用到 `Cache`。受支援的 payload 包括：

- 合成的帳戶、委託（order）與部位（position）事件
- 擷取到的委託清單（order list）
- 金融商品（instrument）、quote、trade、資金費率（funding rate）與 bar 的完整資料回應
- 金融商品（instrument）收盤，以與 live 執行相同的方式結算二元選擇權部位（position）。在該結算之後重放的成交（fill）或成交（fill）作廢（void），會更新其委託（order），但不更新已結算的部位（position）

載入器**不會**：

- 將重放的條目發布到 live 訊息匯流排（message bus）
- 執行 strategy 或 actor 程式碼
- 查詢 venue
- 執行對帳（reconciliation）
- 重新推導識別碼
- 重新備妥時鐘

已觸發的 `TimeEvent` 與原始 venue 回報在此路徑上是檢視記錄。重放套用的是 run 後段擷取到的合成委託（order）、部位（position）與帳戶事件。

## 資料標記邊車（sidecar）

:::note
標記邊車（sidecar）透過 `EventStoreConfig.data_markers` 選擇啟用，預設關閉。
:::

確切的資料交付順序不由 catalog 時間戳推斷。標記邊車（sidecar）把在訊息匯流排（message bus）派發邊界觀測到的資料，記錄在事件儲存（event store）run 旁的 `<base>/<instance_id>/<run_id>.markers.redb` 檔案。它不將完整市場資料 payload 寫入 `EventStoreEntry` 資料列。

邊車（sidecar）支撐一項稽核主張。當標記擷取啟用時，Nautilus 在該 run 的匯流排邊界按 `marker_seq` 順序觀測資料交付，且每個標記都帶有足以聯結回候選 catalog 資料列的身分。它不能：

- 證明單靠 catalog 時間戳就能定義匯流排順序。
- 在 catalog 資料列缺失或已變更時重建資料點。
- 證明 Nautilus 觀測到訊息之前的 venue 送出順序。
- 對停用標記擷取的 run 提出任何主張。
- 保證每個被觀測到的資料訊息都產生了標記。

邊車（sidecar）以完整性換取與交易路徑的隔離，因此不繼承條目寫入器的背壓合約。一次標記提交若發現有界通道已滿，會丟掉該標記——而不是拖延呼叫端或停機 run——並將其序列併入缺口記錄：

- `Overflow`：稍後的提交將被丟棄區間沖刷出去。
- `WriterClosed`：寫入器在被丟棄區間仍待處理時關閉。

### 排序與身分

標記不消耗事件儲存（event store）的 `seq` 值，也不會在條目表產生缺口。每個標記有自己的單調遞增 `marker_seq`，加上 `event_seq_before`——觀測到該標記前已分配的最大事件儲存（event store）`seq`。對影響狀態的條目，事件儲存（event store）的 `seq` 仍是重放順序權威。

已封存 run 的分析可以：

- 從 `event_seq_before + 1` 推導標記之後的下一個事件儲存（event store）條目。
- 將共享同一 `event_seq_before` 的標記按 `marker_seq` 排序。

邊車（sidecar）有兩種標記：

- **游標快照（cursor snapshot）**：`DataCursorSnapshot` 是預設擷取模式。每份快照記錄 `marker_seq`、`event_seq_before`、`ts_init`，以及自前一份快照以來推進過的 `StreamCursor` 條目。`StreamCursor` 帶有串流 `slot`、該 slot 見過的最高 `ts_init`（`ts_init_hi`）與記錄 `count`。`StreamDictEntry` 將每個 `slot` 映射到其 `data_cls`（`BookDeltas`、`BookDepth`、`Quote`、`Trade`、`Bar`）與金融商品（instrument）`identifier`。
- **高保真標記（high-fidelity marker）**：`HiFiMarker` 透過 `DataMarkerConfig.high_fidelity` 依金融商品（instrument）選擇啟用。每個標記記錄 `marker_seq`、`event_seq_before`、`slot`、`ts_event`、`ts_init`、`same_ts_ordinal`，以及對規範型別化資料列欄位計算的 32 位元組指紋（fingerprint）`record_fingerprint`。

`same_ts_ordinal` 與 `record_fingerprint` 為重複的同一時間戳資料消歧，而不儲存價格、數量、大小或 MessagePack payload。兩個 catalog 資料列可能在相同鍵與時間戳上位元組相同；此時邊車（sidecar）能證明 Nautilus 以特定標記順序觀測到兩次交付，但在 catalog 壓實（compaction）改寫資料列順序後，它無法指名唯一的實體 catalog 資料列。

### 驗證與重放邊界

標記驗證證明 `marker_seq` 序列全部有帳可查——已記錄的缺口計入覆蓋。**讀取缺口記錄**即可找出被丟棄的內容。

穩定合約包括標記 schema、選擇啟用的擷取與讀取原語、標記序列驗證，以及 catalog 聯結規則。分析工具可以在這份合約之上建構：選擇窗口、解讀 venue 專屬資料、對標記排名或分群、產生報表，以及打包 run 包（bundle）。

標記擷取停用時，不會安裝任何資料標記（data marker）寫入器。快取重放與 live 重啟不讀取這座邊車（sidecar）。快照尾部重放仍按 `seq` 順序套用事件儲存（event store）條目，live 重啟仍從快取擁有的狀態加上事件儲存（event store）parent 鏈結啟動。

## 快照錨定的恢復

快取快照由快取擁有。事件儲存（event store）只儲存快照錨點（snapshot anchor）。錨點包含快照當時的高水位（high-watermark）、一個命名該快照、由快取擁有的不透明 `blob_ref`，以及該 blob 的快取端 `content_hash`。

```mermaid
sequenceDiagram
    participant Cache
    participant Store as Event store
    participant Replay

    Cache->>Store: Record snapshot anchor at high-watermark N
    Replay->>Store: Read manifest and latest anchor
    Replay->>Cache: Load snapshot blob from anchor
    Replay->>Store: Scan entries with seq > N
    Replay->>Replay: Apply tail in seq order
```

恢復會載入錨點命名的快照，然後只套用錨點高水位（high-watermark）之後的條目。

恢復情境依訊息推進的距離排序：

| 失敗點                                     | 恢復行為                                                 |
| ------------------------------------------ | -------------------------------------------------------- |
| 入列之前                                   | 訊息從未到達寫入器，套用生產者的重試政策。               |
| 入列之後、提交之前                         | 在途（inflight）批次尚未持久，高水位（high-watermark）不推進。 |
| 提交之後、快照錨點（snapshot anchor）之前 | 載入前一個快照並重放尾部。                               |
| 快照錨點（snapshot anchor）之後            | 載入最新快照並重放錨點之後的條目。                       |

:::info
live 重啟仍使用「快照加對帳（reconciliation）」。只有在擷取覆蓋與重放規則涵蓋所有影響狀態路徑之後，事件儲存（event store）恢復才會成為 live 重啟路徑。
:::

重放正確性依賴四項檢查：

- 條目以不可變的 `seq` 值定址。
- 寫入拒絕失序提交。
- 讀取器偵測高水位（high-watermark）內的缺口。
- 快照重放計畫拒絕指向持久高水位（high-watermark）之後的錨點。

## 保留規劃

保留以整個 run 檔案為回收單位。事件儲存（event store）提供一個非破壞性規劃器：列出已封存 run 的 manifest、檢查其最新快照錨點（snapshot anchor）狀態，並回傳候選 run 檔案，供之後的監督器（supervisor）或維運行程回收。

規劃器支援三種模式：

- `Full`：保留每個已封存 run，不回傳任何回收候選。
- `Bounded { keep_last }`：保留最新的已封存 run，並至少保留一個已知良好（known-good）還原點。
- `SnapshotAnchored`：只回收比最新已知良好還原點更舊的已封存 run。

已知良好還原點是一個已封存、非 `Quarantined` 的 run，帶有有效快照錨點（snapshot anchor），且錨點高水位（high-watermark）不超過該 run 的持久高水位（high-watermark）。規劃器以磁碟上實際的最後一個條目比對，而非 manifest 記錄的值，因此尾部被修剪過的 run 無法取得還原點資格。

**保留防護**：

- `Running` 的 run 絕不會被列為已封存 run 或選為回收候選。
- 缺失、損壞或無效的快照錨點（snapshot anchor）不算還原點。當規劃器無法證明至少還剩一個結構有效的還原點時，它不回傳任何候選。

**驗證界限**：規劃器從不載入快照 blob，檢查在錨點止步，因此無法排除因 blob 缺失或被竄改而失敗的還原。

## 完整性與驗證

每個條目都對其完整內容帶有一個規範雜湊。讀取器與驗證器會重新計算雜湊並回報不一致。驗證器還會檢查 manifest／高水位（high-watermark）狀態，並對照條目表驗證二級索引。它回報無法解碼或指向持久高水位（high-watermark）之後的快照錨點（snapshot anchor）。

:::warning
`clean` 判定證明的是結構完整性，不是可還原性或擷取完整性：

- 驗證器會檢查快照錨點（snapshot anchor），但從不載入或對其命名的 blob 計算雜湊，因此 blob 缺失或被竄改的 run 會驗證為 clean，卻在還原時失敗。保留規劃器也基於同樣「僅錨點」的證據挑選還原點。
- 標記驗證把已記錄的缺口計入覆蓋，因此在背壓下丟失標記的 run 會驗證為 clean。
- 在 session 中途故障即停（fail-stop）的 run，對其確實擷取到的部分驗證為 clean，對停機之後的訊息則一無所言。

:::

run 驗證是行程隔離的。這一點很重要，因為某些損壞的 `redb` 檔案會在開啟或首次讀取時 panic，而 release build 使用 `panic = "abort"`。驗證器在 worker 子行程中執行掃描，因此壞檔案只會讓該 worker 中止，不會影響呼叫端。

驗證一個已封存 run 檔案：

```bash
cargo run -p nautilus-event-store --bin verify -- ./event_store/trader-001/1700000000-cafe0001.redb
```

乾淨輸出長這樣：

```text
clean run_id=1700000000-cafe0001 status=Ended high_watermark=3 entries_scanned=3 markers=absent
```

損壞輸出會包含 `quarantine=not-performed`：

```text
corrupt run_id=1700000000-cafe0001 status=Ended high_watermark=3 entries_scanned=3 findings=1 marker_findings=0 markers=absent quarantine=not-performed
- hash mismatch at seq 2
```

`markers=` 欄位回報邊車（sidecar）掃描結果：

| 值                   | 意義                                                                                               |
| -------------------- | -------------------------------------------------------------------------------------------------- |
| `absent`             | run 檔案旁沒有 `<run_id>.markers.redb`。                                                           |
| `clean` 或 `corrupt` | 邊車（sidecar）被讀取，附帶掃描到的游標快照（cursor snapshot）、高保真標記（high-fidelity marker）、缺口與字典條目的計數。 |
| `error`              | 邊車（sidecar）存在，但無法開啟或掃描。                                                            |

結束代碼：

- `0`：run 乾淨。
- `1`：run 有損壞發現（findings），或 worker 中止或逾時。
- `2`：驗證器無法開啟或無法對請求的檔案執行。

為大型已封存 run 調高 worker 逾時：

```bash
env NAUTILUS_EVENT_STORE_VERIFY_TIMEOUT_SECS=120 \
    cargo run -p nautilus-event-store --bin verify -- ./event_store/trader-001/1700000000-cafe0001.redb
```

從 Rust 讀取已封存 run：

```rust
use nautilus_event_store::{EventStoreReader, RedbBackend, ScanDirection};

fn inspect_run() -> Result<(), Box<dyn std::error::Error>> {
    let backend =
        RedbBackend::open_sealed_file("./event_store/trader-001/1700000000-cafe0001.redb")?;
    let reader = EventStoreReader::new(backend);
    let high_watermark = reader.high_watermark()?;

    for entry in reader.scan_range(1, high_watermark, ScanDirection::Forward) {
        let entry = entry?;
        println!("{} {}", entry.seq, entry.topic);
    }

    Ok(())
}
```

:::note
驗證器回報損壞，但不改動 run 檔案。隔離（Quarantine）是維運人員或監督器（supervisor）的政策。
:::

## 驗證覆蓋

事件儲存（event store）測試套件針對 alpha 介面（surface）的這些核心正確性保證設有固定測試：

- 預設編碼器登錄表（registry）涵蓋已稽核的影響狀態擷取介面（surface）。
- 已觸發的 `TimeEvent` 透過 `TimeEventHandler::run` 命中已安裝的事件儲存（event store）分接器。
- 寫入器在有界背壓下停機，而不是丟棄已接受的條目。
- 條目雜湊驗證偵測位元組級的 payload 損壞。
- 行程隔離驗證將被截斷或尾部為零的 run 檔案回報為 corrupt。
- 快取重放對產生的擷取事件流，重建出與 live 快取相同的已觀測帳戶、委託（order）與部位（position）狀態。
- 跨越多個匯流排邊界派發的同一委託（order）事件只被擷取一次。
- 無法解碼或指向持久高水位（high-watermark）之後的快照錨點（snapshot anchor），會以驗證器發現的形式浮現，而不是驗證為 clean。
- catalog 聯結重放輸入規劃涵蓋所選切片、缺失切片、時間邊界與事件儲存（event store）`seq` 排序。
- 崩潰恢復依持久尾部將 `Running` 前身（predecessor）封存為 `Ended`、`CrashedRecovered` 或 `Quarantined`，且只有 `CrashedRecovered` 的 run 成為 parent。
- 啟動恢復會修復硬崩潰的 run 檔案，並跳過無法讀取者，而不是讓掃描失敗。

## 與 DST 的關係

事件儲存（event store）與[確定性模擬測試（deterministic simulation testing）](../../../docs/concepts/dst.md)（DST）解決重放的不同部分。

- 事件儲存（event store）供應擷取到的輸入歷史。
- DST 控制排程、時間、種子化隨機性與其他範圍內的非確定性。

兩者結合，讓 run 能在確定性模擬範圍內重現引擎行為。manifest 將識別此類 run 的輸入與擷取日誌本身一併記錄：`seed`、`binary_hash`、`config_hash` 與 `schema_version`。

在 `cfg(madsim)` 下，寫入器同步提交，而不 spawn 自己的寫入器執行緒。當模擬 harness 透過生命週期選項提供 `MemoryBackend` 開啟器時，擷取保持在行程內，不需要 `redb` 檔案。在那條進階選項路徑之外，redb 仍是預設的持久後端。

adapter 網路 I/O 仍在位元級一致重放（bit-identical replay）的範圍之外，除非 Nautilus 擷取相關的原始輸入，並讓它們經過確定性介面路由。

## 譯註

- 本頁引入的域詞已由 glossary 收錄：事件溯源（event sourcing）、高水位（high-watermark）、快照錨點（snapshot anchor）、前身（predecessor）、故障即停（fail-stop）、邊車（sidecar）與資料標記（data marker）家族。「條目（entry）」於術語節中英對照後自然化，run／session 因對應 `run_id` 與 run 檔案等識別語境而保留英文；本次對齊新引入「選擇權鏈參考價格（option-chain reference price）」，glossary 尚未收錄，已列入 receipt 待辦。
- 抓兩條主軸即可貫穿全頁：① `seq` 是重放順序的唯一權威（時間戳只解釋、不覆寫）；② 快取是直寫投影、事件儲存（event store）才是持久權威——重放、恢復封存、保留規劃與標記邊車（sidecar）全部是這兩條原則的推論。
- 原文兩處 warning 是「設計合約 vs 現況」的落差聲明：關聯標頭傳播不完整（多數擷取條目標頭為空）；`clean` 判定只證結構完整性，既不保證可還原（blob 未載入驗證），也不保證擷取完整（缺口計入覆蓋）。
- 原文內部連結 `[Cache replay](#cache-replay)` 與 `dst.md` 已依檔頭慣例改指原文路徑；外部連結（GitHub README、docs.rs）保持原樣。
