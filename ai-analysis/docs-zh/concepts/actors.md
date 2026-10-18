# Actor（Actors）

> 原文：[docs/concepts/actors.md](../../../docs/concepts/actors.md) · 最後對齊 `55c0e82053`
> EN blob: `a57a6537b6b5eb4c376a735ebfd4380e1ba3b6f2`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NT v2 Actor 元件模型的使用者指南：`DataActor` 如何接收請求與訂閱的資料、處理系統事件並管理元件狀態，涵蓋配置與 ID（僅限關鍵字（keyword-only）引數的配置模式）、生命週期 hook、計時器與警示（含 `set_timer_zoned()` 的日曆計時器（calendar timer）排程）、系統存取（`self.cache`／`self.clock`／`self.log`、自訂資料與訊號發布、Python 物件主題（topic）訊息）、佇列壓力（queue pressure）與 socket 傳輸狀態（socket transport state）訂閱（含 channel、client 與端點過濾）、單一 socket 端點重連，以及「請求回應 vs 訂閱更新」兩條派發路徑的處理器（handler）對照。實作上，Python 繼承 `DataActor` class，Rust 實作 `DataActor` trait（runtime 身分與狀態在 `DataActorCore`），基底行為由 `nautilus-common` crate 提供。`Strategy` 在 data actor 能力之上加入委託（order）管理（見 strategies 頁），`ExecutionAlgorithm` 則是同家族的執行切片元件（見 execution 頁）。架構面的 Actor／Component trait 分工見 architecture 頁，可訂閱的資料型別見 data/ 群，訊息基礎設施見 message_bus 頁。

## 正文

**data actor** 接收請求與訂閱的資料、處理系統事件並管理元件狀態。Python 中繼承 `DataActor` class。Rust 中實作 `DataActor` trait。strategy 則在此之上加入委託（order）管理能力。

**能力**：

- 市場資料與自訂資料的訂閱與請求。
- 自訂資料與訊號的發布。
- 事件、計時器與警示的處理。
- 快取存取。
- 結構化日誌。

## 基礎 Python 範例

Actor 支援透過與 strategy 類似的模式進行配置。將自訂欄位宣告為僅限關鍵字（keyword-only）引數，並接受 `**_kwargs`，讓基底欄位（`actor_id` 與日誌設定）得以傳遞給 `DataActorConfig.__new__`，由同一個呼叫讀取。

位置引數則會被匹配到 `actor_id`，並引發 `TypeError`。

```python
from nautilus_trader.common import DataActor
from nautilus_trader.config import DataActorConfig
from nautilus_trader.model import Bar
from nautilus_trader.model import BarType


class MyActorConfig(DataActorConfig):
    def __init__(self, *, bar_type: BarType, **_kwargs) -> None:
        super().__init__()
        self.bar_type = bar_type


class MyActor(DataActor):
    def __init__(self, config: MyActorConfig) -> None:
        super().__init__(config)

        # Keep runtime state on the actor
        self.count_of_processed_bars: int = 0

    def on_start(self) -> None:
        # Subscribe to bars matching the configured bar type
        self.subscribe_bars(self.config.bar_type)

    def on_bar(self, bar: Bar) -> None:
        self.count_of_processed_bars += 1
```

## Actor 配置與 ID

data actor 可接收 `DataActorConfig` 子類。基礎配置接受可選的 `actor_id`。若提供 ID，actor 便以該 ID 註冊；沒有提供時，Python actor 以其 class 名稱註冊。

執行同一個 actor 的多個實例時，請為每個實例給予明確的 `actor_id`，因為重複的 ID 會在註冊時被拒絕（Python 中為 `RuntimeError`）。

> Treat configuration as construction data for the actor. Read user-supplied settings through
> `self.config`, and keep runtime state on the actor itself.

將配置視為 actor 的建構資料。透過 `self.config` 讀取使用者提供的設定，並將 runtime 狀態保存在 actor 本身。

:::info Rust 實作
Rust actor 將 runtime 身分與狀態儲存在 `DataActorCore`。請透過 `actor_id()` 讀取 runtime ID，而不是預期產生的 ID 會被寫回 `DataActorConfig`。未配置 `actor_id` 的 Rust actor 無論型別為何都以 `DataActor` 註冊，因此請為每個 Rust actor 給予明確的 `actor_id`。

Rust 作者實作 `DataActor` 並使用 `self` 上的門面（facade）方法。`DataActorNative` 僅供 runtime 接線與借用核心狀態的原生存取，只在同 binary 的效能路徑或內部 runtime 接線時才 import。
:::

## 生命週期

Actor 會經歷下圖所示的主要穩定狀態：

```mermaid
stateDiagram-v2
    [*] --> READY : register()
    READY --> RUNNING : start()
    RUNNING --> STOPPED : stop()
    STOPPED --> RUNNING : resume()
    RUNNING --> DEGRADED : degrade()
    DEGRADED --> RUNNING : resume()
    STOPPED --> READY : reset()
    RUNNING --> FAULTED : fault()
    STOPPED --> DISPOSED : dispose()
```

僅呈現主流程：過渡狀態與較少見的合法邊緣已省略。對具有生命週期處理器（handler）的動作，actor 只在該處理器（handler）成功後才會抵達目標狀態。

覆寫這些方法以掛接生命週期事件：

| 方法            | 呼叫時機                                                          |
| --------------- | ----------------------------------------------------------------- |
| `on_start()`    | Actor 執行其啟動過渡。在此訂閱資料。                              |
| `on_stop()`     | Actor 執行其停止過渡。在此清理 actor 擁有的資源。                 |
| `on_resume()`   | Actor 在停止或降級後正在恢復。                                    |
| `on_reset()`    | Actor 正在重置，包括在回測運行之間。hook 成功後，actor 會釋放保留的資料訂閱。 |
| `on_degrade()`  | Actor 正進入降級狀態，可能僅提供部分功能。                        |
| `on_fault()`    | Actor 在遭遇故障後正進入故障狀態。                                |
| `on_dispose()`  | Actor 正被 dispose，必須釋放其剩餘資源。                          |

## 計時器與警示

Actor 可存取時鐘以進行排程：

```python
from datetime import timedelta

from nautilus_trader.common import TimeEvent


def on_start(self) -> None:
    self._schedule_clock_events()


def on_resume(self) -> None:
    self._schedule_clock_events()


def on_stop(self) -> None:
    self._cancel_clock_events()


def on_degrade(self) -> None:
    self._cancel_clock_events()


def _cancel_clock_events(self) -> None:
    self.clock.cancel_timer("my_actor.timer")
    self.clock.cancel_timer("my_actor.alert")


def _schedule_clock_events(self) -> None:
    # Set a recurring timer with a callback that fires every 5 seconds
    self.clock.set_timer(
        "my_actor.timer",
        timedelta(seconds=5),
        callback=self._on_timer,
    )

    # Set a one-time alert with a callback
    self.clock.set_time_alert(
        "my_actor.alert",
        self.clock.utc_now() + timedelta(minutes=1),
        callback=self._on_alert,
    )


def _on_timer(self, event: TimeEvent) -> None:
    self.log.info("Timer fired!")


def _on_alert(self, event: TimeEvent) -> None:
    self.log.info("Alert triggered!")
```

傳入 `callback` 可將 `TimeEvent` 物件導向你自己的方法。若未傳入，actor runtime 會將時鐘註冊的預設處理器（handler）連接到 `on_time_event()`。

使用 `set_timer_zoned()` 排定重複發生的本地時間，例如跨日光節約時間（daylight saving time，DST）變更的紐約時間 09:30。設定方式與遞送行為見[日曆計時器（calendar timer）範例](../../../docs/concepts/strategies.md#calendar-timers)。

多個元件共用時鐘時：

- 使用**明確的回呼（callback）**將事件導向預期的元件。
- 在時鐘的命名空間內使用**元件獨有的計時器名稱**。註冊相同名稱會取代既有的計時器。

## 系統存取

Actor 可存取核心系統元件：

| API                                         | 說明                                              |
| ------------------------------------------- | ------------------------------------------------- |
| `self.cache`                                | 金融商品（instrument）、委託（order）與部位（position）的共用狀態。 |
| `self.clock`                                | 當前時間與計時器或警示排程。                      |
| `self.log`                                  | 結構化日誌。                                      |
| `publish_data()` / `subscribe_data()`       | 結構化自訂資料訊息。                              |
| `publish_signal()` / `subscribe_signal()`   | 輕量級警示與通知。                                |
| `publish_message()`                         | 在應用程式主題（topic）上發布 Python 物件。       |
| `subscribe_topic()` / `unsubscribe_topic()` | 管理 Python 物件回呼（callback）。                |
| `subscribe_queue_state()`                   | live runner 佇列壓力（queue pressure）狀態變化。  |
| `subscribe_socket_state()`                  | live socket 傳輸狀態（socket transport state）變化。 |
| `reconnect_socket()`                        | 請求恢復單一 live socket 端點。                   |
| `unsubscribe_queue_state()`                 | 停止接收 runner 佇列壓力（queue pressure）狀態變化。 |
| `unsubscribe_socket_state()`                | 停止接收 socket 傳輸狀態（socket transport state）變化。 |
| `on_queue_state()`                          | 處理 runner 佇列壓力（queue pressure）狀態變化。  |
| `on_socket_state()`                         | 處理 socket 傳輸狀態（socket transport state）變化。 |

Python 的 `DataActor` 與 `Strategy` API 不暴露 `self.msgbus`。結構化內容請使用自訂資料，輕量數值請使用訊號，任意行程內（in-process）Python 物件則使用[主題（topic）訊息](../../../docs/concepts/message_bus.md#python-topic-messaging)。

### 佇列壓力（queue pressure）狀態（queue pressure state）

Actor 可訂閱 runner 佇列壓力（queue pressure）狀態變化：

```rust tab="Rust"
use nautilus_common::{
    actor::DataActor,
    messages::system::QueueStateChanged,
};

impl DataActor for MyActor {
    fn on_start(&mut self) -> anyhow::Result<()> {
        self.subscribe_queue_state(None, Some(50));
        Ok(())
    }

    fn on_stop(&mut self) -> anyhow::Result<()> {
        self.unsubscribe_queue_state(None);
        Ok(())
    }

    fn on_queue_state(&mut self, event: &QueueStateChanged) -> anyhow::Result<()> {
        log::warn!(
            "Queue {:?} changed {:?} to {:?} at depth {}",
            event.channel,
            event.condition,
            event.state,
            event.queue_depth,
        );
        Ok(())
    }
}
```

```python tab="Python"
from nautilus_trader.common import QueueStateChanged


def on_start(self) -> None:
    self.subscribe_queue_state(priority=50)


def on_stop(self) -> None:
    self.unsubscribe_queue_state()


def on_queue_state(self, event: QueueStateChanged) -> None:
    self.log.warning(
        f"Queue {event.channel} changed {event.condition} to {event.state} "
        f"at depth {event.queue_depth}",
    )
```

#### 過濾與遞送

可選的 priority 控制相符訂閱者之間的遞送順序，**數值較高者先執行**。第二次訂閱不會改變既有的 priority；要變更 priority，請先退訂，再以新的 priority 訂閱。

傳入 `channel` 可選取單一 runner channel，例如 Python 的 `self.subscribe_queue_state(channel=SystemChannel.DATA_EVENTS)`。`SystemChannel` 可從 `nautilus_trader.common` import。

- 省略 `channel` 會訂閱所有受監控的 channel。
- 要移除訂閱，請對 `unsubscribe_queue_state` 傳入**同一個 channel**；省略它只會移除未過濾的訂閱。
- 重疊的訂閱對每個相符事件都會各自呼叫回呼（callback）。

Runner 佇列由多個 client 共用，因此沒有 client 過濾器。

#### 佇列事件內容

`QueueStateChanged` 包含 trader ID、runner channel、佇列條件、條件狀態、佇列深度、平均派發時間、事件 ID 與時間戳。遞送使用型別化的行程內訊息匯流排（message bus），沒有對外的 wire 表現形式。觸發與清除（purge）語義見[佇列壓力（queue pressure）監控](../../../docs/concepts/live.md#queue-pressure-monitoring)。

### Socket 傳輸狀態（socket transport state）

Actor 可訂閱會回報 socket 狀態的 live adapter 所發出的狀態變化：

```rust tab="Rust"
use nautilus_common::{
    actor::DataActor,
    messages::system::SocketStateChanged,
};

impl DataActor for MyActor {
    fn on_start(&mut self) -> anyhow::Result<()> {
        self.subscribe_socket_state(None, None, Some(50));
        Ok(())
    }

    fn on_stop(&mut self) -> anyhow::Result<()> {
        self.unsubscribe_socket_state(None, None);
        Ok(())
    }

    fn on_socket_state(&mut self, event: &SocketStateChanged) -> anyhow::Result<()> {
        log::info!(
            "Socket {} for {} changed to {:?}",
            event.endpoint,
            event.client_id,
            event.state,
        );
        Ok(())
    }
}
```

```python tab="Python"
from nautilus_trader.common import SocketStateChanged


def on_start(self) -> None:
    self.subscribe_socket_state(priority=50)


def on_stop(self) -> None:
    self.unsubscribe_socket_state()


def on_socket_state(self, event: SocketStateChanged) -> None:
    self.log.info(
        f"Socket {event.endpoint} for {event.client_id} changed to {event.state}",
    )
```

#### 過濾與遞送

可選的 priority 控制相符訂閱者之間的遞送順序，**數值較高者先執行**。第二次訂閱不會改變既有的 priority；要變更 priority，請先退訂，再以新的 priority 訂閱。

傳入 `client_id`、`endpoint` 或兩者可過濾 socket 事件。Python 中 `self.subscribe_socket_state(client_id=ClientId("BINANCE"), endpoint="binance-futures-market-streams")` 可選取單一傳輸。`ClientId` 可從 `nautilus_trader.model` import。

- 每個省略的過濾器會匹配該欄位的所有值。
- 提供的值採字面（literal）匹配，包括點號與萬用字元。
- 要移除訂閱，請對 `unsubscribe_socket_state` 傳入**相同的過濾器**；兩者皆省略時只會移除未過濾的訂閱。
- 重疊的訂閱對每個相符事件都會各自呼叫回呼（callback）。

#### Socket 事件內容

`SocketStateChanged` 包含 trader ID、client ID、可選的 venue（交易場所）、穩定的端點標籤、傳輸狀態、事件 ID 與時間戳。端點是非機密的邏輯標籤，不是原始連線 URL。`SocketState.DISCONNECTED` 回報作用中傳輸的失去。

:::note
`SocketState.CONNECTED` 回報的是**傳輸可用性**，而非認證、訂閱重播或 adapter 就緒。
:::

遞送使用型別化的行程內訊息匯流排（message bus），沒有對外的 wire 表現形式。支援的 adapter 與精確的連線邊緣語義見[socket 傳輸狀態（socket transport state）](../../../docs/concepts/live.md#socket-transport-state)。

### 重連 socket 端點

live actor 與 strategy 可請求恢復單一端點，而無須重啟其資料或執行客戶端。傳入 `client_id` 與 `SocketStateChanged` 回報的端點標籤：

```rust tab="Rust"
use nautilus_common::actor::DataActor;
use nautilus_model::identifiers::ClientId;

impl MyActor {
    fn recover_market_socket(&self) -> anyhow::Result<()> {
        self.reconnect_socket(
            ClientId::from("POLYMARKET"),
            "polymarket-market-streams",
        )?;
        Ok(())
    }
}
```

```python tab="Python"
from nautilus_trader.model import ClientId


def recover_market_socket(self) -> None:
    self.reconnect_socket(
        client_id=ClientId("POLYMARKET"),
        endpoint="polymarket-market-streams",
    )
```

#### 觀察恢復

:::note
此 API 屬 **fire-and-observe（送出後觀察）**。成功回傳只代表命令通過本地驗證並已入列，不構成 kernel 已接受請求或恢復已完成的確認（acknowledgment）。
:::

請以 `subscribe_socket_state` 使用相同的 `client_id` 與 `endpoint` 過濾器訂閱，並檢視 `SocketStateChanged` 事件。被接受的請求會回報：

1. 傳輸進入重連模式時的 `SocketState.DISCONNECTED`。
1. 傳輸恢復後的 `SocketState.CONNECTED`。

#### 請求失敗

- **同步失敗**：無效的端點標籤以及不可用或已關閉的 runner channel 會同步失敗。端點標籤僅接受 ASCII 字母、數字、`.`、`-` 與 `_`；請傳入邏輯標籤而非原始 URL。
- **Kernel 拒絕**：kernel 會記錄未知 client、不支援的 client、未知或語義不明的端點、重複請求、正在斷線的傳輸與已關閉的傳輸。這些拒絕不會發出 socket 狀態變化，也不影響其他端點。

## 資料處理與回呼（callback）

系統將請求回應與訂閱更新分開派發，由操作決定哪個回呼（callback）處理該資料。

### 請求回應與訂閱

系統區分兩種資料流：

1. **請求回應**：
   - 透過 `request_bars()`、`request_quotes()` 等方法接收。
   - 由型別特定的批次處理器（handler）處理，例如 `on_historical_bars()` 與
     `on_historical_quotes()`。
   - 自訂資料在每次回應時呼叫一次 `on_historical_data()`。純量 `CustomData` 以該物件本身
     送達；批次以單一 list 送達（包括空 list）。
   - 用於初始資料載入與歷史分析。

2. **訂閱資料**：
   - 透過 `subscribe_bars()`、`subscribe_quotes()` 等方法接收。
   - 由 `on_bar()`、`on_quote()` 等特定處理器（handler）處理。
   - 用於持續的事件處理。

### 回呼（callback）處理器（handler）

常見資料操作對應到這些處理器（handler）：

| 操作                            | 類別         | 處理器（handler）               | 用途                                        |
| ------------------------------- | ------------ | ------------------------------- | ------------------------------------------- |
| `subscribe_data()`              | 訂閱         | `on_data()`                     | 自訂資料更新。                              |
| `subscribe_signal()`            | 訂閱         | `on_signal()`                   | 訊號更新。                                  |
| `subscribe_instrument()`        | 訂閱         | `on_instrument()`               | 金融商品（instrument）定義更新。            |
| `subscribe_instruments()`       | 訂閱         | `on_instrument()`               | 單一 venue 的金融商品（instrument）定義更新。 |
| `subscribe_book_deltas()`       | 訂閱         | `on_book_deltas()`              | order book deltas。                         |
| `subscribe_book_depth()`        | 訂閱         | `on_book_depth()`               | order book 深度快照（depth snapshot）。     |
| `subscribe_book_at_interval()`  | 訂閱         | `on_book()`                     | 依間隔取得的 order book 快照。              |
| `subscribe_quotes()`            | 訂閱         | `on_quote()`                    | quote 更新。                                |
| `subscribe_trades()`            | 訂閱         | `on_trade()`                    | trade 更新。                                |
| `subscribe_mark_prices()`       | 訂閱         | `on_mark_price()`               | 標記價格（mark price）更新。                |
| `subscribe_index_prices()`      | 訂閱         | `on_index_price()`              | 指數價格（index price）更新。                              |
| `subscribe_bars()`              | 訂閱         | `on_bar()`                      | bar 更新。                                  |
| `subscribe_funding_rates()`     | 訂閱         | `on_funding_rate()`             | 資金費率（funding / funding rate）更新。                              |
| `subscribe_instrument_status()` | 訂閱         | `on_instrument_status()`        | 金融商品（instrument）狀態更新。            |
| `subscribe_instrument_close()`  | 訂閱         | `on_instrument_close()`         | 金融商品（instrument）收盤更新。            |
| `subscribe_option_greeks()`     | 訂閱         | `on_option_greeks()`            | 選擇權 Greek 更新。                         |
| `subscribe_option_chain()`      | 訂閱         | `on_option_chain()`             | 選擇權鏈切片快照。                          |
| `request_data()`                | 請求         | `on_historical_data()`          | 歷史自訂資料。                              |
| `request_book_deltas()`         | 請求         | `on_historical_book_deltas()`   | 歷史 order book deltas。                    |
| `request_book_depth()`          | 請求         | `on_historical_book_depth()`    | 歷史 order book 深度。                      |
| `request_book_snapshot()`       | 請求         | `on_book()`                     | order book 快照。                           |
| `request_instrument()`          | 請求         | `on_instrument()`               | 金融商品（instrument）定義。                |
| `request_instruments()`         | 請求         | `on_instrument()`               | 金融商品（instrument）定義（多個）。        |
| `request_quotes()`              | 請求         | `on_historical_quotes()`        | 歷史 quote。                                |
| `request_trades()`              | 請求         | `on_historical_trades()`        | 歷史 trade。                                |
| `request_bars()`                | 請求         | `on_historical_bars()`          | 歷史 bar。                                  |
| `request_funding_rates()`       | 請求         | `on_historical_funding_rates()` | 歷史資金費率（funding / funding rate）。                              |

### 請求與訂閱範例

此範例同時展示請求與訂閱的處理：

```python
from collections.abc import Sequence

from nautilus_trader.common import DataActor
from nautilus_trader.config import DataActorConfig
from nautilus_trader.model import Bar
from nautilus_trader.model import BarType


class MyActorConfig(DataActorConfig):
    def __init__(self, *, bar_type: BarType, **_kwargs) -> None:
        super().__init__()
        self.bar_type = bar_type


class MyActor(DataActor):
    def __init__(self, config: MyActorConfig) -> None:
        super().__init__(config)

    def on_start(self) -> None:
        # Limit the historical response, which is handled by on_historical_bars()
        self.request_bars(
            bar_type=self.config.bar_type,
            limit=100,
        )

        # Deliver subscribed updates to on_bar()
        self.subscribe_bars(self.config.bar_type)

    def on_historical_bars(self, bars: Sequence[Bar]) -> None:
        for bar in bars:
            self.log.info(f"Received historical bar: {bar}")

    def on_bar(self, bar: Bar) -> None:
        self.log.info(f"Received subscribed bar: {bar}")
```

分離的請求與訂閱處理器（handler）讓 actor 能區分初始載入資料與持續更新。使用歷史 bar 初始化指標或基準狀態。對回應批次與個別訂閱更新套用不同的驗證或日誌。

:::tip
偵錯資料流時，請檢查該資料來源對應的處理器（handler）。如果 bar 出現在日誌中、卻沒有出現在 `on_bar()`，請檢查 `on_historical_bars()`——它們可能來自請求而非訂閱。
:::

## 委託（order）事件處理

data actor 不管理委託（order），也不定義委託（order）事件回呼（callback）。請在 `Strategy` 中透過其特定的委託（order）回呼（callback）或 `on_order_event()` 處理委託（order）事件。當另一個元件需要衍生數值時，使用自訂資料或訊號傳遞給 data actor。回呼（callback）清單見 [Strategies 的委託（order）管理](../../../docs/concepts/strategies.md#order-management)。

## 譯註

- 本版（對齊 `55c0e82053`）隨 EN 更新：`subscribe_book_depth10()` 更名為 `subscribe_book_depth()`；`DataActorConfig` 子類改用「僅限關鍵字（keyword-only）引數＋`**_kwargs`＋不帶引數的 `super().__init__()`」模式（位置引數會被匹配到 `actor_id`）；佇列與 socket 訂閱新增 channel／`client_id`／`endpoint` 過濾（Rust 簽名因此加入 `None` 佔位參數）；系統存取表新增 `publish_message()` 與 `subscribe_topic()`／`unsubscribe_topic()`；`set_timer_zoned()` 排程細節連結至 strategies 頁日曆計時器（calendar timer）一節。
- 本頁 delivery 一律譯「遞送」（本版自舊譯「交付」收斂），dispatch 譯「派發」——與 live 頁及 execution 家族（policies／reconciliation）一致。
- 佇列壓力（queue pressure）與 socket 傳輸狀態（socket transport state）的語義來源是 live runner 與 live adapter 的傳輸層；細節（觸發／清除（purge）語義、支援的 adapter、連線邊緣語義）都在 live 頁的對應兩節，本頁僅涵蓋 actor 側的訂閱、過濾與重連 API。
- 本頁 Python 範例皆為 `nautilus_trader.common`／`nautilus_trader.model`／`nautilus_trader.config` 頂層 import，無 `nautilus_trader.<module>.<deep>.<path>` 形式的 v1 殘留。
- `DataActorNative` 僅限同 binary 的原生效能路徑與內部 runtime 接線；跨越 PyO3 邊界的 Python 使用者使用的是 `DataActor` 門面（facade）方法（見上文 Rust 實作註記）。

## 相關指南

- [Strategies](../../../docs/concepts/strategies.md)：strategy 在 actor 之上擴充委託（order）管理能力。
- [Data](../../../docs/concepts/data/)：actor 可用的資料型別與訂閱。
- [Message Bus](../../../docs/concepts/message_bus.md)：actor 用於通訊的訊息系統。
