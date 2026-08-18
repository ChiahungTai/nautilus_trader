# 架構（Architecture）

> 原文：[docs/concepts/architecture.md](../../../docs/concepts/architecture.md) · 最後對齊 `e0493f10cd`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader v2 架構的總綱：設計哲學（品質屬性（quality attributes）、保證驅動工程（assurance-driven engineering）、崩潰即恢復設計（crash-only design）、資料完整性（data integrity）與快速失敗（fail-fast）政策）、`NautilusKernel` 與核心元件、quote tick 與委託（order）兩條生命週期流程、Actor 與 Component trait 的分工、單執行緒模型，以及 `crates/` workspace 的組織與記憶體配置策略。在 [crates/AGENTS.md](../../../crates/AGENTS.md) 的 L0-L7 分層中，本頁是整個分層的文件側縮影——「相依流向」一節的圖正是該分層的呈現（L0 `core` → L6 `system` → L7 `backtest`/`live`），核心元件則分屬 L2 `common`（`MessageBus`、`Cache`）、L4 `data`、L5 `risk`/`trading` 與 L6 `system`。本頁與 concepts 的 overview（高層次總覽）、message_bus（訊息基礎設施深掘）、cache、execution、reconciliation 等頁互補，適合作為整個 concepts 群的第一讀。

## 正文

本指南說明 NautilusTrader 的架構原則與結構：

- 設計哲學與品質屬性（quality attributes）。
- 核心元件及其互動方式。
- 環境情境（environment contexts）：回測、sandbox 與 live。
- 框架組織與程式碼結構。

:::note
本指南中，*Nautilus 系統邊界（system boundary）* 指單一 Nautilus 節點實例的 runtime 範圍。
:::

## 設計哲學

NautilusTrader 使用以下架構技術與設計模式：

- [領域驅動設計（domain-driven design, DDD）](https://en.wikipedia.org/wiki/Domain-driven_design)
- [事件驅動（event-driven）架構](https://en.wikipedia.org/wiki/Event-driven_programming)
- [訊息傳遞模式（messaging pattern）](https://en.wikipedia.org/wiki/Messaging_pattern)：發布/訂閱（publish/subscribe）、
  請求/回應（request/response）與點對點（point-to-point）
- [埠與轉接器（ports and adapters）](https://en.wikipedia.org/wiki/Hexagonal_architecture_(software))
- [崩潰即恢復設計（crash-only design）](../../../docs/concepts/architecture.md#crash-only-design)

這些技術有助於達成特定的架構品質屬性（quality attributes）。

### 品質屬性（quality attributes）

架構決策往往是在多個優先事項之間取捨。以下品質屬性（quality attributes）引導設計與架構決策，大致依權重排序：

- 可靠性
- 效能
- 模組化
- 可測性
- 可維護性
- 可部署性

### 保證驅動工程（assurance-driven engineering）

NautilusTrader 對關鍵路徑漸進式套用高保證（high-assurance）實務，以可執行的不變量（invariant）驗證行為是否符合業務需求：

- 識別高影響力的元件，包括核心領域型別與風控、執行流程，並以平白的語言描述其不變量（invariant）。
- 將這些不變量（invariant）編碼為在 CI 中執行的可執行檢查（單元測試、屬性測試（property test）、
  模糊測試（fuzzing / differential fuzzing）器（fuzzer）與靜態斷言）。
- 運用 Rust 的所有權（ownership）與型別系統、明確的 `Result` 介面，以及 panic 即 abort 的 release
  行為。在保證效益足以抵銷成本時，才引入形式化工具。
- 要求整合必須保留既有的關鍵路徑不變量（invariant），並為其引入或改變的不變量（invariant）
  增加可執行的覆蓋。

此做法讓高風險流程獲得額外審視，而不必對每條路徑施加相同的保證成本。

延伸閱讀：[High Assurance Rust](https://highassurance.rs/)。

### 崩潰即恢復設計（crash-only design）

NautilusTrader 在處理無法復原的故障時借鑑[崩潰即恢復設計（crash-only design）](https://en.wikipedia.org/wiki/Crash-only_software)。本 repository 的 release build 在 panic 時直接 abort，讓外部監督器（supervisor）得以重新啟動行程，而不是讓行程帶著可能無效的狀態繼續執行。

原則：

- **啟動恢復**：配置的快取與事件儲存（event store）恢復走正常啟動流程，而非另一個分離的 crash-only
  進入點。一般啟動與聚焦的恢復測試演練的是同一條初始化流程。
- **外部狀態**：配置的後備儲存（backing store）讓選定的狀態可在行程重啟之間保留，減少恢復工作與
  狀態遺失的風險。持久性取決於後備儲存（backing store）及其設定。
- **監督器（supervisor）管理的重啟**：發生無法復原的失敗後，重啟政策由外部行程監督器（supervisor）
  擁有。Abort 會跳過失敗行程內部的優雅關閉（graceful shutdown）清理；實際停機時間取決於
  監督器（supervisor）、配置的狀態與後備儲存（backing store）。
- **快速恢復**：此設計的目標是在監督器（supervisor）重啟行程後，透過正常啟動恢復將停機時間降到
  最低。恢復時間取決於待還原的狀態及其後備儲存（backing store）。
- **執行恢復**：venue 指令通常無法安全地盲目重試；執行對帳（reconciliation）正是為了處理這條邊界。
- **快速失敗（fail-fast）**：資料損毀或不變量（invariant）違規會終止操作或行程，而非放任無效狀態
  傳播。

:::note
正常運作仍使用如 `stop` 與 `dispose` 的優雅關閉（graceful shutdown）流程。這些流程會卸除客戶端，
並在配置啟用時儲存狀態、沖刷寫入器。崩潰即恢復（crash-only）行為僅適用於無法復原的故障——此時
繼續正常清理可能不安全。
:::

此設計與[快速失敗（fail-fast）政策](../../../docs/concepts/architecture.md#data-integrity-and-fail-fast-policy)互補：由無法復原的
不變量（invariant）違規引發的 panic，會立即終止以本 repository release profile 建置的行程。

**參考資料：**

- [Crash-Only Software](https://www.usenix.org/conference/hotos-ix/crash-only-software)：Candea 與
  Fox，HotOS 2003。
- [Microreboot: A technique for cheap recovery](https://www.usenix.org/events/osdi04/tech/candea.html)：
  Candea 等人，OSDI 2004。
- [The properties of crash-only software](https://brooker.co.za/blog/2012/01/22/crash-only.html)：
  Marc Brooker。
- [Crash-only software: More than meets the eye](https://lwn.net/Articles/191059/)：LWN.net。
- [Recovery-Oriented Computing (ROC) Project](http://roc.cs.berkeley.edu/)：UC Berkeley 與 Stanford。

### 資料完整性（data integrity）與快速失敗（fail-fast）政策

對交易操作而言，NautilusTrader 將資料完整性（data integrity）置於可用性之上。算術與資料處理邊界
會回傳錯誤或 panic，而不是默默接受可能影響交易決策的無效值。

> NautilusTrader prioritizes data integrity over availability for trading operations. Arithmetic and
> data-handling boundaries return errors or panic rather than silently accepting invalid values that
> could affect trading decisions.

#### 快速失敗（fail-fast）原則

系統會依 API 合約，以回傳錯誤或 panic 的方式快速失敗（fail-fast），適用於：

- 對時間戳、價格或數量的運算超出有效範圍時的算術溢位（overflow）或下溢（underflow）。
- 反序列化時的無效資料，包括市場資料或配置中的 NaN、無窮大或超範圍值。
- 型別轉換失敗，例如只允許正值（時間戳、數量）的欄位出現負值。
- 價格、時間戳或精度值的輸入解析格式錯誤。

在交易系統中，一個錯誤的價格、時間戳或數量可能傳播為：

- 錯誤的部位（position）規模計算或風控計算。
- 以錯誤價格送出的委託（order）。
- 產生誤導性結果的回測。
- 無聲的財務損失。

在無效操作處直接失敗可帶來：

- **不靜默損毀**：受檢的輸入會在無效值傳播之前失敗。
- **立即回饋**：呼叫端在合約被違反之處收到錯誤，或行程直接終止。
- **診斷資訊**：錯誤與 panic 訊息會指明被拒絕的操作或數值。
- **確定性行為**：在具確定性的順序與配置下，同樣的無效輸入會產生同樣的失敗；非確定性輸入仍可能
  改變結果。

#### 快速失敗（fail-fast）的適用時機

panic 用於：

- 程式設計師錯誤（邏輯 bug、不正確的 API 用法）。
- 違反基本不變量（invariant）的資料（負時間戳、NaN 價格）。
- 會默默產生錯誤結果的算術。

當呼叫端（包括下游 crate）能夠處理失敗或缺失時，API 會回傳 `Result` 或 `Option`，包括：

- 預期中的執行期失敗（網路錯誤、檔案 I/O）。
- 業務邏輯驗證（委託（order）限制、風控限額）。
- 使用者輸入驗證。

#### 範例情境

```rust
let total_ns = timestamp1 + timestamp2; // Panics on overflow.

let price = Price::new_checked(f64::NAN, precision); // Returns Err.

let total_ns = timestamp1.checked_add(timestamp2.as_u64()); // Returns None on overflow.
```

此政策貫徹於核心型別（`UnixNanos`、`Price`、`Quantity` 等），協助 NautilusTrader 在生產交易中維持
強健的資料正確性。

本 repository 的 release profile 設定 `panic = "abort"`，因此 panic 會終止行程，交由
監督器（supervisor）或編排系統處理。下游 Rust binary 則自控其 release profile。

## 系統架構

NautilusTrader 既提供組合交易系統的框架，也為多種[環境情境（environment contexts）](../../../docs/concepts/architecture.md#environment-contexts)
提供預設實作。

```mermaid
flowchart LR
    data_clients[Data clients]
    exec_clients[Execution clients]
    cache_backing[(Optional cache backing)]
    bus_backing[(Optional message bus backing)]

    subgraph kernel[NautilusKernel]
        data[DataEngine]
        risk[RiskEngine]
        execution[ExecutionEngine]
        portfolio[Portfolio]
        trader[Trader: actors, strategies, algorithms]
        bus[MessageBus]
        cache[(Cache)]
    end

    data_clients -->|market data| data
    data -->|store| cache
    data -->|publish| bus
    bus -->|callbacks| trader
    trader -->|strategy portfolio access| portfolio
    trader -->|trading commands| risk
    risk -->|validated commands| execution
    execution <--> exec_clients
    execution -->|execution state| cache
    execution -->|events| bus
    bus -->|order and position events| risk
    risk -->|read state| cache
    risk -->|read portfolio state| portfolio
    bus -->|account, order, position, and price events| portfolio
    portfolio <-->|state| cache
    cache <--> cache_backing
    bus <--> bus_backing
```

kernel 擁有共用的交易核心；adapter則透過各引擎邊界交換市場資料與執行訊息。

### 核心元件

#### `NautilusKernel`

中央編排元件：

- 初始化並管理共用的核心元件。
- 配置訊息基礎設施。
- 選擇依環境而異的時鐘與行為。
- 協調共享資源與生命週期管理。
- 為系統操作提供單一的生命週期邊界。

#### `MessageBus`

`MessageBus` 集中路由元件之間的通訊：

- **發布/訂閱（publish/subscribe）**：將事件與資料廣播給多個消費者。
- **請求/回應（request/response）**：將請求與其回應相互關聯。
- **命令/事件訊息傳遞**：透過型別化端點路由動作與狀態變更。
- **可選的外部後備儲存（backing）**：送出選定的發布內容；對 live 節點，則透過如 Redis 的
  後備儲存（backing）接收配置的外部串流。這些串流提供即時傳輸；持久的狀態恢復屬於快取或
  事件儲存（event store）的職責。

#### `Cache`

`Cache` 將交易狀態保存在記憶體中：

- 儲存金融商品（instruments）、帳戶、委託（orders）、部位（positions）等。
- 為交易元件提供索引化的讀取。
- 可選擇透過快取資料庫後備儲存（backing）持久化配置的狀態。

#### `DataEngine`

在整個系統中處理並路由市場資料：

- 處理 quote、trade、bar、order book、自訂資料及其他支援的型別。
- 管理訂閱，以及經由資料客戶端的關聯式請求/回應（request/response）流程。
- 依消費者的訂閱與請求，將產出的資料路由給消費者。
- 管理從外部來源到內部元件的資料流。

#### `ExecutionEngine`

管理委託（order）生命週期與執行：

- 將交易命令路由到對應的執行客戶端。
- 追蹤委託（order）與部位（position）狀態。
- 與風控系統協調。
- 處理來自 venue 的執行回報（execution report）與成交（fill）。
- 處理外部執行狀態的對帳（reconciliation）。

#### `RiskEngine`

提供風控：

- 驗證委託（order）欄位、餘額、數量、名目金額（notional）、reduce-only 行為與交易狀態。
- 套用可配置的提交與修改速率限制。
- 監控其控制措施所用到的委託（order）與部位（position）事件。

#### `Portfolio`

維護衍生的帳戶與部位（position）狀態：

- 追蹤餘額、淨部位（position）、保證金、已實現與未實現損益（PnL），以及曝險（exposure）。
- 依帳戶、委託（order）、部位（position）、quote、bar 與標記價格（mark price）事件更新狀態與評價。

#### `Trader`

協調使用者的交易元件：

- 註冊 actor、strategy 與執行演算法（execution algorithm）。
- 管理其生命週期、時鐘與事件訂閱。

### 環境情境（environment contexts）

環境情境（environment context）定義一個節點的資料來源與執行設定：

- `Backtest`：歷史資料搭配模擬執行。
- `Sandbox`：即時資料搭配模擬執行。
- `Live`：即時資料搭配 live venue 連線，包括paper 帳戶或真實帳戶。

### 共用核心

backtest、sandbox 與 live 系統共用來自 `nautilus-system` crate 的 `NautilusKernel` struct。kernel
擁有共用的 cache、portfolio、各引擎、trader、時鐘與訊息基礎設施。

*埠與轉接器（ports and adapters）* 架構風格讓模組化元件能透過明確的客戶端、後備儲存（backing
store）與元件介面整合進核心，包括自訂實作。

### 資料與執行流程模式

#### 資料流：一個 quote tick 的生命週期

以下追蹤展示了 `QuoteTick` 從網路到 strategy 的路徑。trade 與 bar 遵循相同的「先存快取再發布」
路徑，只是處理器（handler）名稱不同。order book deltas 與深度快照（depth snapshot）則走另一條
路（見步驟後的 note）。

```mermaid
sequenceDiagram
    participant Adapter as DataClient adapter
    participant Channel as MPSC channel
    participant DE as DataEngine
    participant Cache as Cache
    participant MB as MessageBus
    participant Strategy as Strategy

    Adapter->>Channel: DataEvent::Data(Data::Quote(quote))
    Channel->>DE: process_data(Data::Quote)
    DE->>DE: handle_quote(quote)
    DE->>Cache: add_quote(quote)
    DE->>MB: publish_quote(topic, quote)
    MB->>Strategy: on_quote(quote)
```

1. **adapter接收原始資料。** venue 專屬的 `DataClient`（如 Binance 或 Bybit）收到
   WebSocket 訊息、解析它，並建構 `QuoteTick`。
1. **adapter送出資料事件。** adapter透過 MPSC 通道送出
   `DataEvent::Data(Data::Quote(quote))`。在 live 模式這是一條 async 的無界通道；在回測中，
   引擎直接餵入資料。
1. **`DataEngine` 處理事件。** 通道接收端將事件路由到 `DataEngine::process_data`，再派發至
   `handle_quote`。
1. **`Cache` 儲存 quote。** `handle_quote` 呼叫 `cache.add_quote(quote)`。插入成功後，元件可透過
   `self.cache.quote(instrument_id)` 讀取它。
1. **`MessageBus` 發布。** 引擎在由金融商品（instrument）ID 衍生出的主題（topic）上發布 quote，
   例如 `data.quotes.BINANCE.BTCUSDT-PERP`。`MessageBus` 會找出所有訂閱該主題（topic）的
   處理器（handler）。
1. **strategy 處理器（handler）執行。** 每個已訂閱 strategy 的 `on_quote(quote)` 在單執行緒核心上
   執行。快取插入成功後，`self.cache.quote(instrument_id)` 會回傳同一筆 quote。

:::note
對 quote、trade 與 bar，引擎會先嘗試快取插入再發布。同步的持久化或入列錯誤會阻止記憶體內插入，
但引擎會記錄錯誤並仍發布該值。內建資料庫後備儲存（backing）以非同步方式執行實際寫入，因此之後
的資料庫錯誤不會回滾快取插入。order book deltas 與深度快照（depth snapshot）則直接發布，
`BookUpdater` 訂閱另行維護 book 狀態。
:::

#### 執行流：一個委託（order）的生命週期

一個提交後的委託（order）流經驗證與路由，再以執行事件的形式回到 strategy：

```mermaid
sequenceDiagram
    participant Strategy as Strategy
    participant RE as RiskEngine
    participant EE as ExecutionEngine
    participant EC as ExecutionClient
    participant Venue as Venue
    participant MB as MessageBus

    Strategy->>RE: submit_order(command)
    RE->>RE: pre-trade risk checks
    RE->>EE: route command
    EE->>EC: submit_order
    EC->>Venue: place order (REST/WS)
    Venue-->>EC: OrderAccepted
    EC->>EE: OrderAccepted event
    EE->>MB: publish OrderAccepted
    MB->>Strategy: on_order_accepted(event)
    Venue-->>EC: OrderFilled
    EC->>EE: OrderFilled event
    EE->>MB: publish OrderFilled
    MB->>Strategy: on_order_filled(event)
```

1. **strategy 建立命令。** strategy 呼叫 `self.submit_order(order)`。
1. **`RiskEngine` 驗證。** 執行配置的委託（order）、餘額、數量、名目金額（notional）、交易狀態與
   速率檢查。若有檢查未通過，strategy 會收到 `OrderDenied`，該委託（order）永遠不會到達 venue。
1. **`ExecutionEngine` 路由。** 命令被路由到目標 venue 對應的 `ExecutionClient`。
1. **`ExecutionClient` 提交。** adapter透過 REST 或 WebSocket 將委託（order）送到 venue。
1. **事件回流。** venue 以確認（acknowledgment）與成交（fill）回應。每個事件（`Accepted`、
   `Filled`、`Canceled`、`Rejected` 或 `Expired`）流經 `ExecutionEngine`，後者更新 `Cache` 中的
   委託（order）狀態，並將事件交付給 strategy 的處理器（handler）。成交（fill）事件也會觸發
   部位（position）與投資組合（portfolio）更新。

#### 元件狀態管理

實作 `Component` trait 的型別使用有限狀態機。`ComponentState` 定義穩定與過渡狀態，
`ComponentTrigger` 則約束合法的狀態轉移：

```mermaid
stateDiagram-v2
    [*] --> PRE_INITIALIZED

    PRE_INITIALIZED --> READY : initialize()

    READY --> STARTING : start()
    STARTING --> RUNNING
    STARTING --> STOPPING : stop()
    STARTING --> FAULTING : fault()

    RUNNING --> STOPPING : stop()
    STOPPING --> STOPPED
    STOPPING --> FAULTING : fault()

    STOPPED --> RESETTING : reset()
    RESETTING --> READY

    STOPPED --> RESUMING : resume()
    DEGRADED --> RESUMING : resume()
    RESUMING --> RUNNING
    RESUMING --> STOPPING : stop()
    RESUMING --> FAULTING : fault()

    RUNNING --> DEGRADING : degrade()
    DEGRADING --> DEGRADED

    DEGRADED --> STOPPING : stop()
    DEGRADED --> FAULTING : fault()

    RUNNING --> FAULTING : fault()
    STOPPED --> FAULTING : fault()
    FAULTING --> FAULTED

    READY --> RESETTING : reset()
    READY --> DISPOSING : dispose()
    STOPPED --> DISPOSING : dispose()
    DISPOSING --> DISPOSED

    DISPOSED --> [*]
```

**穩定狀態：**

- **PRE_INITIALIZED**：元件已存在，但尚未能履行其規格。
- **READY**：元件已完成配置，可以啟動。
- **RUNNING**：元件正常運作，可履行其規格。
- **STOPPED**：元件已成功停止。
- **DEGRADED**：元件可能無法完全滿足其規格。
- **FAULTED**：元件因偵測到故障而關閉。
- **DISPOSED**：元件已關閉並釋放其資源。

**過渡狀態：**

- **STARTING**：元件正在執行其 `start` 動作。
- **STOPPING**：元件正在執行其 `stop` 動作。
- **RESUMING**：元件在停止或降級後正在執行其 `resume` 動作。
- **RESETTING**：元件正在執行其 `reset` 動作。
- **DISPOSING**：元件正在執行其 `dispose` 動作。
- **DEGRADING**：元件正在執行其 `degrade` 動作。
- **FAULTING**：元件正在執行其 `fault` 動作。

過渡狀態涵蓋對應的生命週期回呼（callback），且應保持短暫。若回呼（callback）回傳錯誤，轉移會
停留在其過渡狀態。

#### Actor 與 Component trait 對比

Rust 實作將定點訊息派發與生命週期管理分離：

```mermaid
classDiagram
    class Actor {
        <<trait>>
        +id() Ustr
        +handle(message)
    }

    class Component {
        <<trait>>
        +component_id() ComponentId
        +state() ComponentState
        +register()
        +initialize()
        +start()
        +stop()
        +resume()
        +reset()
        +dispose()
        +degrade()
        +fault()
    }

    class ActorRegistry {
        +insert(actor)
        +get(id) shared actor handle
    }

    class ComponentRegistry {
        +insert(component)
        +get(id) shared component handle
    }

    Actor <|.. Throttler : implements
    Actor <|.. Strategy : implements
    Component <|.. Strategy : implements
    Component <|.. Trader : implements

    ActorRegistry --> Actor : manages
    ComponentRegistry --> Component : manages

    class Throttler {
        Actor only
    }

    class Strategy {
        Actor + Component
    }

    class Trader {
        Component only
    }
```

**`Actor` trait：訊息派發**

- 提供 `handle` 方法，用於接收經 actor 登錄表（registry）派發的訊息。
- 支援以 actor ID 查找；型別化的 unchecked 存取器會在執行期檢查具體 actor 型別，並回傳 `ActorRef`
  守衛。
- 供接收定點訊息的型別使用，如 strategy 與 throttler。

**`Component` trait：生命週期管理**

- 管理如 `start`、`stop`、`resume`、`reset` 與 `dispose` 等狀態轉移。
- 以 trader ID、時鐘與快取註冊元件。
- 透過前述有限狀態機追蹤元件狀態。
- 供需要受管理生命週期行為的 actor、strategy、執行演算法（execution algorithm）與 `Trader` 使用。資料引擎（data engine）、
  風控引擎（risk engine）與執行引擎（execution engine）暴露自身的生命週期方法，但未實作此 trait。

:::note
訊息匯流排（message bus）的存取不依賴 `Actor` trait。在節點執行緒上執行的程式碼可使用
執行緒區域（thread-local）的 `MessageBus` API；`Actor` 則專門用於基於登錄表（registry）、
以 actor ID 為目標的派發。
:::

這種分離允許：

- **僅 Actor**：不帶生命週期的輕量訊息處理器（handler），如 `Throttler`。
- **僅 Component**：有生命週期管理、但無定點 actor 派發的型別，如 `Trader`。
- **兩者兼具**：需要生命週期管理與定點派發的資料 actor，包括 strategy 與執行演算法（execution algorithm）。

個別的執行緒區域（thread-local）登錄表（registry）支援這些存取模式。兩個登錄表（registry）的
`get` 方法都回傳共享的 `Rc<UnsafeCell<dyn ...>>` handle。元件生命週期的包裝函式使用私有的借用
守衛（borrow guard）來拒絕重疊的生命週期存取；該保護不適用於透過原始 registry handle 的任意
存取。型別化的 actor 存取器回傳 `ActorRef` 守衛，它並不阻止同一個 actor 同時存在兩個守衛。
建立重疊的可變引用是未定義行為（undefined behavior）。請在同一個同步作用域內取得、使用並丟棄
`ActorRef`。絕不要儲存它，或讓它跨越 `.await` 點。對同一 actor 的重入（re-entrant）查找是現行
派發模型的約束，並非安全的別名（aliasing）保證。

> Creating overlapping mutable references is undefined behavior. Obtain, use, and drop an `ActorRef`
> within one synchronous scope. Never store one or hold it across an `.await` point.

### 訊息傳遞

`MessageBus` 在元件之間傳遞資料、命令與事件，而不需要直接的元件引用。

#### 執行緒模型

在一個節點內，核心在單一執行緒上消費並派發訊息。這包括：

- `MessageBus` 與 actor 回呼（callback）派發。
- strategy 邏輯與委託（order）管理。
- 風控引擎（risk engine）檢查與執行協調。
- 快取讀寫。

這個單執行緒核心提供確定性的事件順序，並有助於維持回測與 live 之間的一致性
（backtest-live parity），儘管 live 輸入與延遲仍可能造成行為差異。元件以*類似*
[actor model](https://en.wikipedia.org/wiki/Actor_model) 的模式同步消費訊息。

> This single-threaded core provides deterministic event ordering and helps maintain backtest-live
> parity, though live inputs and latency can still cause behavioral differences.

:::note
[LMAX 架構](https://martinfowler.com/articles/lmax.html)是單執行緒交易處理的一個相關案例。
:::

背景服務使用獨立執行緒或行程級的多執行緒 Tokio runtime。runtime 的 worker 數量可配置：

- **網路與adapter**：WebSocket 連線、REST 客戶端與資料饋送以 async task 執行。
- **日誌**：一個 worker 在同步核心之外接收日誌事件。
- **持久化**：Redis 與 PostgreSQL 快取後備儲存（backing）將寫入排入 async task 佇列。DataFusion
  在 Tokio runtime 上執行 catalog 查詢 future。

async 生產者透過通道送出資料與執行事件。node runner 接收它們，並使用執行緒區域（thread-local）
的 `MessageBus` 將其派發到核心執行緒上的引擎端點。每個執行緒有自己的 bus 實例；通道負責橋接來自
其他執行緒或 task 的工作。

## 框架組織

Rust workspace 將相關行為分組為 `crates/` 下的 crate。`python/nautilus_trader/` 下的公開套件在
Rust 實作之上提供 Python 門面（facade）與支援工具。

### 核心與領域

- `core`：底層的時間、字串、序列化與 runtime 基礎元件。
- `model`：交易領域型別，包括金融商品（instruments）、帳戶、委託（orders）、部位（positions）與
  市場資料。
- `common`：共享的 runtime 服務，包括快取、訊息匯流排（message bus）、時鐘、actor、元件與日誌。
- `serialization`：為 model 與事件型別提供 schema 與編碼支援。

### 交易與分析

- `analysis`：交易績效統計與分析。
- `indicators`：技術指標。
- `data`：市場資料引擎（data engine）、聚合與資料工具。
- `execution`：委託（order）執行、emulation 與對帳（reconciliation）的基礎元件。
- `portfolio`：投資組合（portfolio）會計與狀態。
- `risk`：交易前控制、部位（position）規模計算與交易狀態。
- `trading`：strategy 與執行演算法（execution algorithm）。

### 基礎設施與執行環境

- `network` 與 `cryptography`：網路客戶端、傳輸支援、簽章與密碼學供應器。
- `infrastructure`、`persistence` 與 `event_store`：資料庫後備儲存（backing）、資料 catalog、
  物件儲存與事件儲存（event store）整合。
- `system`：由回測、sandbox 與 live [環境情境（environment contexts）](../../../docs/concepts/architecture.md#environment-contexts)
  共用的 kernel。
- `backtest` 與 `live`：依環境而異的引擎與節點。
- `adapters/*`：venue、經紀商、資料、區塊鏈與 sandbox 整合。
- `pyo3`：Python 擴充聚合器。
- `plugin`、`cli` 與 `testkit`：plugin 介面、命令列工具與測試支援。

## 程式碼結構

`crates/` 目錄包含 Rust 實作。PyO3 將其 Python 繫結（binding）收集進
`nautilus_trader._libnautilus` 擴充模組，`python/nautilus_trader/` 則暴露公開的
Python 門面（facade）。

`nautilus-core` 與 `nautilus-model` crate 保留了供原生消費端使用的可選 C FFI。其他 workspace
crate 則使用 Rust API 或 PyO3 繫結（binding）。

### 相依流向

```mermaid
flowchart TB
    subgraph trader["python/nautilus_trader<br/>Python"]
    end

    subgraph bindings["crates/pyo3<br/>PyO3"]
    end

    subgraph core["crates<br/>Rust"]
    end

    trader --> bindings
    bindings --> core
```

### Rust crate

Rust crate 的 manifest 宣告 workspace 相依與可選的功能旗標（feature flag）。feature 讓可選功能
得以啟用，而不會加進最小建置。

下圖顯示精選的直接 workspace 相依；箭頭指向被依賴方。圖中省略了無助於澄清整體方向的邊。

```mermaid
flowchart BT
    subgraph Core["Core and domain"]
        core
        model
        common
        serialization
    end

    subgraph Trading
        trading
        data
        execution
        portfolio
        risk
    end

    subgraph Infrastructure
        network
        cryptography
        persistence
    end

    subgraph Runtime
        system
        live
        backtest
    end

    adapters
    pyo3

    model --> core
    common --> core
    common --> model
    system --> common
    trading --> common
    serialization --> model
    network --> cryptography
    persistence --> serialization
    data --> common
    execution --> common
    portfolio --> common
    risk --> portfolio
    live --> system
    live --> trading
    backtest --> system
    backtest --> persistence
    adapters --> live
    adapters --> network
    pyo3 --> adapters
```

**Crate 分類：**

| 分類           | Crates                                                                       | 用途                                       |
| -------------- | ---------------------------------------------------------------------------- | ------------------------------------------ |
| 核心與領域     | `core`, `model`, `common`, `serialization`                                   | 基礎元件、領域型別、共享 runtime 與編碼。  |
| 交易           | `analysis`, `indicators`, `data`, `execution`, `portfolio`, `risk`, `trading`| 分析、strategy、引擎與投資組合（portfolio）狀態。 |
| 基礎設施       | `network`, `cryptography`, `infrastructure`, `persistence`, `event_store`    | 傳輸、簽章、資料庫、catalog 與事件。       |
| 執行環境       | `system`, `live`, `backtest`                                                 | kernel 與依環境而異的節點。                |
| 整合           | `adapters/*`                                                                 | venue、經紀商、資料、區塊鏈與 sandbox 客戶端。 |
| 介面/工具      | `pyo3`, `plugin`, `cli`, `testkit`                                           | Python 繫結（binding）、plugin、CLI 與測試支援。 |

**功能旗標（feature flag）：**

| Feature   | 主要 crate                        | 效果                                                   |
| --------- | --------------------------------- | ------------------------------------------------------ |
| `streaming` | `data`, `system`, `live`, `backtest` | 為 catalog 串流加入持久化支援。                    |
| `cloud`   | `persistence`                     | 加入 AWS、Azure、GCP 與 HTTP 物件儲存後端。            |
| `python`  | 面對 Python 的 crate              | 加入 PyO3 繫結（binding）與各 crate 所需的傳遞性 feature。 |
| `defi`    | 領域、資料、runtime 與繫結（binding）crate | 加入 DeFi 與區塊鏈型別及 runtime 路徑。        |

:::note
從原始碼建置需要 Rust。預建的 Python wheel 在執行時不需要 Rust 工具鏈。
:::

### 型別安全

Rust 程式碼庫依賴編譯器對安全程式碼的保證。每個 `unsafe` 區塊都明確選擇退出這些保證，因此記憶體
與型別安全取決於其文件記載的不變量（invariant）。詳見[開發者指南](../../../docs/developer_guide/rust.md)
的 Rust 部分。

PyO3 會驗證參數繫結（binding），並將 Rust 錯誤轉換為 Python 例外：

:::info
將不相容的 Python 值傳給型別化的 PyO3 參數，會在 Rust 方法主體執行之前拋出 Python 例外。
:::

### 錯誤與例外

API 文檔描述 NautilusTrader 預期的錯誤，以及產生這些錯誤的條件。

:::warning
Python 標準函式庫與第三方相依，也可能在這些文檔化合約之外拋出例外。
:::

### 行程與執行緒

:::warning[一個行程一個節點]
在同一個行程中**同時**執行多個 `LiveNode` 或 `BacktestNode` 實例**不受支援**，因為其 runtime 狀態
並未隔離：

- **日誌模式與時間戳**：日誌子系統使用全域狀態；回測會在靜態與即時模式之間切換日誌時鐘。
- **執行緒區域（thread-local）runtime 狀態**：節點會為驅動它的執行緒安裝其
  訊息匯流排（message bus）、actor 與元件登錄表（registry），以及通道發送端。
- **行程級 runtime 狀態**：Tokio runtime 與日誌 worker 由整個行程共享。

在每個節點於下一個啟動前先 dispose 的前提下，支援多個節點循序執行。聚焦測試演練了循序的節點
建構，以及跨已 dispose 節點的快取後備狀態恢復。

對生產部署，請在一個行程內的一個 `LiveNode` 中加入多個 strategy。若要平行執行或工作負載隔離，
請讓每個節點在自己的獨立行程中執行。
:::

> Running multiple `LiveNode` or `BacktestNode` instances **concurrently** in the same process is not
> supported because their runtime state is not isolated.

### 記憶體配置

事件驅動（event-driven）核心以高頻率配置與釋放小物件：訊息匯流排（message bus）派發、
委託（order）事件處理與 order book 維護，都會在每個事件上用到堆積（heap）。系統預設
配置器（allocator）處理這種模式的效果不佳；性能剖析顯示，在委託（order）流（order flow）工作負載下，
Windows CRT 堆積（heap）與 glibc malloc 上的配置器（allocator）額外開銷接近熱迴圈（hot loop）
時間的一半。

`nautilus` CLI 與 Python wheel 使用 [mimalloc](https://github.com/microsoft/mimalloc) 作為 Rust
配置器（allocator）。依工作負載而定，回測引擎 benchmark 快約 3% 至 44%，委託（order）流（order flow）
繁重的路徑受益最大。代價是 mimalloc 的區段快取使常駐記憶體（resident memory）小幅增加。

一個 Rust binary 恰好連結一個全域配置器（allocator），而函式庫不會強加配置器（allocator），因此
NautilusTrader 的 crate 保持配置器（allocator）中立。直接以這些 crate 建置時，請從你自己的
binary 選擇啟用（見 [Rust 指南](../../../docs/concepts/rust.md#memory-allocator)）。

## 譯註

- 「相依流向」一節的分層圖與 [crates/AGENTS.md](../../../crates/AGENTS.md) 的 L0-L7 分層同一真相的兩面——文檔側讀完可直接切到 crate 側對照原始碼。
- 「執行緒模型」的單執行緒核心對 Python strategy 使用者的含義：每個事件仍會跨越 PyO3 邊界呼叫 Python（v2 的 `wrap_python_indicator` / Python handler 皆然）；零邊界成本的完整 native 效益需要純 Rust actor/strategy/indicator（見 [write_rust_strategy](../../../docs/how_to/write_rust_strategy.md)）。

## 相關指南

- [Overview](../../../docs/concepts/overview.md)：NautilusTrader 的高層次介紹。
- [Message Bus](../../../docs/concepts/message_bus.md)：核心訊息基礎設施。
