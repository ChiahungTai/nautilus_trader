# 快取（Cache）

> 原文：[docs/concepts/cache.md](../../../docs/concepts/cache.md) · 最後對齊 `55c0e82053` · EN blob: `a27a9b1867f05d8f8daada3206edf3e53efc4caa`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁深掘 common crate 的 `Cache`：交易狀態（委託（order）、部位（position）、帳戶、金融商品（instrument）、幣別）與有界市場資料歷史（quote、trade、bar、order book）的記憶體內儲存，是引擎與 actor/strategy 之間的單一讀取面。內容依序涵蓋：寫入時機（引擎先寫快取再發布，live adapter 非同步饋入的語義）、`CacheConfig` 容量（`[1, 1_000_000]` 範圍、每序列獨立）與資料庫後備儲存（backing）配置（Redis/Postgres、啟動恢復與 `load_cache`/`flush_on_start` 的對比、Postgres 以 trader ID 為範圍共用資料庫與 `assign-account` 遷移）、市場資料與交易物件的查詢 API（bar 依 `ts_event` 的去重語義、venue 帳戶的唯一查找）、清除（purge）策略（定點、批次、live 引擎的自動排程，HEDGING 虛擬翻轉（virtual flip）來源部位（position）的保留），以及以應用程式鍵共享原始位元組的自訂資料儲存；末段以 `Cache` vs `Portfolio`、快取 vs strategy 變數兩組對比收尾。與 [architecture](../../../docs/concepts/architecture.md) 的資料流追蹤（「先存快取再發布」的完整序列）、[message_bus](../../../docs/concepts/message_bus.md)（發布側）互補，`Portfolio` 細節見 portfolio 頁。

## 正文

`Cache` 是交易狀態與近期市場資料的中央記憶體內儲存。Actor 與 strategy 用它讀取資料引擎（data engine）與執行引擎（execution engine）維護的資料，或以應用程式定義的鍵共享原始位元組。

快取：

- 儲存當前的 order book，以及 quote、trade、bar 與其他市場資料的有界歷史。
- 追蹤委託（order）、部位（position）、帳戶、金融商品（instrument）與幣別，直到被清除（purge）或重置。
- 在元件之間共享呼叫端序列化的資料，並在配置了後備儲存（backing）資料庫時將其持久化。

## 快取的運作方式

引擎會隨著事件流經系統，把內建資料加進 `Cache`。live adapter 以非同步方式把事件饋給引擎，因此快取是在**引擎處理事件時**變動，而不是在 adapter 首次收到事件時。

> Live adapters feed events to the engine asynchronously, so the cache changes **when the engine
> processes an event**, not when the adapter first receives it.

對 quote、trade 與 bar，`DataEngine` 會先嘗試寫入 `Cache`，再發布給訂閱者。寫入成功後，strategy 處理器（handler）執行時最新值已經可用。order book delta 與深度快照（depth snapshot）則直接發布。`BookUpdater` 訂閱另行維護當前 book 狀態：

```mermaid
flowchart LR
    data[Data]
    engine[DataEngine]
    cache[Cache]
    callback["Strategy callback:<br/>on_quote(...)"]

    data --> engine --> cache --> callback
```

完整的逐步追蹤見[資料流：一個 quote tick 的生命週期](../../../docs/concepts/architecture.md#data-flow-life-of-a-quote-tick)。

### 基本範例

在 strategy 內，透過 `self.cache` 存取共享的 `Cache`：

```python
def on_bar(self, bar: Bar) -> None:
    # Read recent bars from the cache.
    last_bar = self.cache.bar(self.bar_type, index=0)  # Same bar after a successful cache write.
    previous_bar = self.cache.bar(self.bar_type, index=1)
    third_last_bar = self.cache.bar(self.bar_type, index=2)

    # Read current position state.
    if self.last_position_opened_id is not None:
        position = self.cache.position(self.last_position_opened_id)
        if position is not None and position.is_open:
            open_quantity = position.quantity

    # Read open orders for the instrument.
    open_orders = self.cache.orders_open(instrument_id=self.instrument_id)
```

## 配置

用 `CacheConfig` 類別配置 `Cache` 的行為與容量。依[環境情境（environment context）](../../../docs/concepts/architecture.md#environment-contexts)，把它傳給 `BacktestEngine` 或 `LiveNode`。

同樣的容量設定適用於兩種環境：

```python
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.config import CacheConfig
from nautilus_trader.config import LiveNodeConfig

# For backtesting
engine_config = BacktestEngineConfig(
    cache=CacheConfig(
        tick_capacity=10_000,  # Store last 10,000 ticks per instrument
        bar_capacity=5_000,  # Store last 5,000 bars per bar type
    ),
)

# For live trading
node_config = LiveNodeConfig(
    cache=CacheConfig(
        tick_capacity=10_000,
        bar_capacity=5_000,
    ),
)
```

:::tip
預設下，`Cache` 在每個金融商品（instrument）的 tick 序列中保留至多 10,000 筆值，並為每個 bar 型別保留 10,000 個 bar。這是各自獨立的上限，不是合併總量。將每個容量設為 `[1, 1_000_000]` 範圍內的值。當 strategy 需要更長的記憶體內回看、且額外記憶體用量可接受時，再提高它們。
:::

### 配置選項

`CacheConfig` 型別支援這些參數：

```rust
use nautilus_common::{cache::CacheConfig, enums::SerializationEncoding};

let config = CacheConfig {
    encoding: SerializationEncoding::MsgPack,
    timestamps_as_iso8601: false,
    buffer_interval_ms: None,
    bulk_read_batch_size: None,
    use_trader_prefix: true,
    use_instance_id: false,
    flush_on_start: false,
    drop_instruments_on_reset: true,
    tick_capacity: 10_000,
    bar_capacity: 10_000,
    persist_account_events: true,
    save_market_data: false,
};
```

:::note
每個 bar 型別維護自己的容量。例如同時使用 1 分鐘與 5 分鐘 bar 時，各自儲存至多 `bar_capacity` 個 bar。到達 `bar_capacity` 時，`Cache` 會自動移除最舊的資料。
:::

### 資料庫配置

配置資料庫後備儲存（backing），以便重啟後恢復已成功持久化且受支援的快取紀錄。可恢復的紀錄包括一般資料、幣別、金融商品（instrument）、金融商品（instrument）收盤、帳戶、委託（order）與部位（position）。啟動不會恢復有界的市場資料歷史，也不會恢復執行中的行程。

> Startup does not restore bounded market-data histories or the running process.

只要配置了後備儲存（backing）資料庫，金融商品（instrument）收盤就會持久化；`save_market_data` 不會約束它們，因為它們是恢復用的快照，而不是有界的市場資料歷史。

`CacheConfig` 控制快取行為；連線設定屬於具體的後備儲存（backing）配置，例如 `RedisCacheConfig` 或 `PostgresCacheConfig`。

後備儲存（backing）是一種恢復機制，不是完整的事件封存，也不是同步化的分散式快取。每個節點擁有自己的記憶體內快取。讓多個節點指向同一個資料庫命名空間，並不會讓這些快取保持一致。

> A backing is a recovery mechanism, not a complete event archive or a synchronized distributed cache. Each node
> owns its in-memory cache. Pointing multiple nodes at the same database namespace does not keep those caches
> coherent.

Rust 原生呼叫端建構具體的資料庫配置，並用 `CacheDatabaseFactory` trait 建構要傳入系統 builder 的 adapter：

```rust
use nautilus_common::{
    cache::{CacheConfig, database::CacheDatabaseFactory},
    enums::SerializationEncoding,
};
use nautilus_infrastructure::redis::cache::RedisCacheConfig;

let config = CacheConfig {
    encoding: SerializationEncoding::MsgPack,
    timestamps_as_iso8601: true,
    buffer_interval_ms: Some(100),
    ..Default::default()
};

let database = RedisCacheConfig {
    host: Some("localhost".to_string()),
    port: Some(6379),
    connection_timeout: 2,
    response_timeout: 2,
    ..Default::default()
};

let cache_database = database
    .create(trader_id, instance_id, config.clone())
    .await?;
```

對 Rust 原生 live 節點，在啟動前附接 adapter：

```rust
let node_config = LiveNodeConfig {
    trader_id,
    ..Default::default()
};
let mut node = LiveNode::build("LiveNode".to_string(), Some(node_config))?;
node.set_cache_database(cache_database)?;
node.run().await?;
```

:::warning
在預設的 `LiveExecutionEngineConfig.load_cache = true` 下，節點會在連線客戶端或對執行狀態進行對帳（reconciliation）之前，恢復持久化的快取狀態並重建衍生索引。改設 `CacheConfig.flush_on_start = true` 則會改為清空後備儲存（backing）；Postgres 後備儲存（backing）只會清除該節點 trader 名下的資料列（見下文）。
:::

Python 把同樣的資料庫配置傳給 `LiveNodeBuilder.with_cache_database_factory`。節點在啟動時才建構並擁有 adapter，因此連線只在節點運行時開啟：

```python
from nautilus_trader.common import Environment
from nautilus_trader.infrastructure import RedisCacheConfig
from nautilus_trader.live import LiveNode
from nautilus_trader.model import TraderId

node = (
    LiveNode.builder("LiveNode", TraderId("TRADER-001"), Environment.LIVE)
    .with_cache_database_factory(RedisCacheConfig(host="localhost", port=6379))
    .build()
)

try:
    node.run()
finally:
    node.dispose()
```

改傳 `PostgresCacheConfig` 即可以 Postgres 作為快取資料的後備儲存（backing）。Postgres 不支援 actor 或 strategy 狀態的持久化，因此不要與 `load_state` 或 `save_state` 混用。兩個配置都來自 `nautilus_trader.infrastructure`。

Postgres 後備儲存（backing）以節點的 trader ID 為範圍，因此多個節點可以共用同一個資料庫：

- 節點只會載入與寫入以 trader 為鍵、屬於自己的委託（order）、部位（position）、快照與帳戶，因此兩個 trader 可以重用相同的 client order 或 position ID。
- `flush_on_start` 只刪除該 trader 的資料列。
- 幣別、金融商品（instrument）、金融商品（instrument）收盤、市場資料與一般資料則在所有 trader 之間保持共用。

:::warning
升級既有資料庫是必要的遷移步驟。在以 trader 為範圍的快取（trader-scoped caching）之前持久化的帳戶事件沒有所屬 trader，也沒有任何機制能認定它們屬於哪個 trader，因此只要仍有這類事件，連線就會失敗。這會阻擋每一個使用該資料庫的節點。錯誤訊息會列出受影響的帳戶。先執行 `nautilus database init`，再將每個帳戶指派給其所屬的 trader：

```bash
nautilus database assign-account --account-id <ACCOUNT_ID> --trader-id <TRADER_ID>
```

:::

:::warning
永遠要 dispose 節點。`dispose()` 會關閉後備儲存（backing）；當 `CacheConfig.buffer_interval_ms` 有設定時，它會沖刷仍留在緩衝中的寫入。直接從 `run()` 返回可能丟失這些寫入。
:::

## 使用快取

### 存取市場資料

`Cache` 提供對 order book、quote、trade、bar 與其他市場資料的存取。有界的市場資料序列使用反向索引，**最新的條目位於索引 0**。

> Bounded market-data sequences use reverse indexing, so the **most recent entry sits at index 0**.

#### bar 存取

```python
# Get all cached bars for a bar type.
bars = self.cache.bars(bar_type)  # Returns list[Bar] or None.

# Get the most recent bar.
latest_bar = self.cache.bar(bar_type)  # Returns Bar or None.

# Get a historical bar by index (0 = most recent).
second_last_bar = self.cache.bar(bar_type, index=1)  # Returns Bar or None.

# Check whether bars exist and get the count.
bar_count = self.cache.bar_count(bar_type)
has_bars = self.cache.has_bars(bar_type)
```

bar 以**每個 bar 型別內最新在前**的順序保存。較新的 bar 會被加入。較舊的 bar 會被跳過，但仍會在回應中遞送。

- **時間 bar**：`ts_event` 相同的 bar 會取代快取中的那一筆（較晚的資料勝出），因此重疊的歷史請求所產生的重複不會累積。
- **非時間 bar**：由單一次更新發出的 Renko 磚或成交量 bar，本就可能合法共用同一個 `ts_event`。同一時間戳上的所有 bar 都會保留，包括重疊請求重新遞送者在內。
- **內部請求聚合**：快取會把請求產生的 bar 插入到其有序位置，而不是跳過它們。快取是這些 bar 唯一的遞送路徑。

quote 與 trade 同樣會累積所有 tick，包括共用同一時間戳者在內。

#### quote tick

```python
# Get quotes.
quotes = self.cache.quotes(instrument_id)  # Returns list[QuoteTick] or None.
latest_quote = self.cache.quote(instrument_id)  # Returns QuoteTick or None.
second_last_quote = self.cache.quote(instrument_id, index=1)  # Returns QuoteTick or None.

# Check quote availability.
quote_count = self.cache.quote_count(instrument_id)
has_quotes = self.cache.has_quote_ticks(instrument_id)
```

#### trade tick

```python
# Get trades.
trades = self.cache.trades(instrument_id)  # Returns list[TradeTick] or None.
latest_trade = self.cache.trade(instrument_id)  # Returns TradeTick or None.
second_last_trade = self.cache.trade(instrument_id, index=1)  # Returns TradeTick or None.

# Check trade availability.
trade_count = self.cache.trade_count(instrument_id)
has_trades = self.cache.has_trade_ticks(instrument_id)
```

#### order book

```python
# Get the current order book.
book = self.cache.order_book(instrument_id)  # Returns OrderBook or None.

# Check whether an order book exists.
has_book = self.cache.has_order_book(instrument_id)

# Get the number of applied book updates.
update_count = self.cache.book_update_count(instrument_id)
```

#### 價格存取

```python
from nautilus_trader.model import PriceType

# Get the current price by type. Returns Price or None.
price = self.cache.price(
    instrument_id=instrument_id,
    price_type=PriceType.MID,  # Options: BID, ASK, MID, LAST
)
```

#### bar 型別

```python
from nautilus_trader.model import AggregationSource, PriceType

# Get all available bar types for an instrument. Returns list[BarType].
bar_types = self.cache.bar_types(
    instrument_id=instrument_id,
    price_type=PriceType.LAST,  # Options: BID, ASK, MID, LAST
    aggregation_source=AggregationSource.EXTERNAL,
)
```

#### 簡單範例

```python
from nautilus_trader.model import Bar, BarType
from nautilus_trader.trading import Strategy


class MarketDataStrategy(Strategy):
    def on_start(self) -> None:
        # Subscribe to 1-minute bars.
        self.bar_type = BarType.from_str(f"{self.instrument_id}-1-MINUTE-LAST-EXTERNAL")
        self.subscribe_bars(self.bar_type)

    def on_bar(self, bar: Bar) -> None:
        bars = (self.cache.bars(self.bar_type) or [])[:3]
        if len(bars) < 3:
            return

        # Access the latest three bars for analysis.
        current_bar = bars[0]
        prev_bar = bars[1]
        prev_prev_bar = bars[2]

        # Read the latest quote and trade.
        latest_quote = self.cache.quote(self.instrument_id)
        latest_trade = self.cache.trade(self.instrument_id)

        if latest_quote is not None:
            current_spread = latest_quote.ask_price - latest_quote.bid_price
            self.log.info(f"Current spread: {current_spread}")
```

### 交易物件

`Cache` 提供對下列交易物件的存取：

- 委託（order）
- 部位（position）
- 帳戶
- 金融商品（instrument）

#### 委託（order）

依 venue、strategy、金融商品（instrument）、帳戶或委託（order）方向查詢委託（order）。

##### 基本委託（order）存取

```python
# Get a specific order by its client order ID
order = self.cache.order(ClientOrderId("O-123"))

# Get all orders in the system
orders = self.cache.orders()

# Get orders filtered by specific criteria
orders_for_venue = self.cache.orders(venue=venue)  # All orders for a specific venue
orders_for_strategy = self.cache.orders(
    strategy_id=strategy_id
)  # All orders for a specific strategy
orders_for_instrument = self.cache.orders(
    instrument_id=instrument_id
)  # All orders for an instrument
```

##### 委託（order）狀態查詢

```python
# Get orders by their current state
open_orders = self.cache.orders_open()  # Orders currently active at the venue
closed_orders = self.cache.orders_closed()  # Orders that have completed their lifecycle
emulated_orders = self.cache.orders_emulated()  # Orders being simulated locally by the system
inflight_orders = (
    self.cache.orders_inflight()
)  # Orders submitted (or modified) to venue, but not yet confirmed
local_active_orders = (
    self.cache.orders_active_local()
)  # Orders still managed locally (initialized, emulated, or released)

# Check specific order states
exists = self.cache.order_exists(
    client_order_id
)  # Checks if an order with the given ID exists in the cache
is_open = self.cache.is_order_open(client_order_id)  # Checks if an order is currently open
is_closed = self.cache.is_order_closed(client_order_id)  # Checks if an order is closed
is_emulated = self.cache.is_order_emulated(
    client_order_id
)  # Checks if an order is being simulated locally
is_inflight = self.cache.is_order_inflight(
    client_order_id
)  # Checks if an order is submitted or modified, but not yet confirmed
is_active_local = self.cache.is_order_active_local(
    client_order_id
)  # Checks if an order is still managed locally
```

##### 委託（order）統計

```python
# Get counts of orders in different states
open_count = self.cache.orders_open_count()  # Number of open orders
closed_count = self.cache.orders_closed_count()  # Number of closed orders
emulated_count = self.cache.orders_emulated_count()  # Number of emulated orders
inflight_count = self.cache.orders_inflight_count()  # Number of inflight orders
local_active_count = (
    self.cache.orders_active_local_count()
)  # Number of locally active orders (initialized, emulated, or released)
total_count = self.cache.orders_total_count()  # Total number of orders in the system

# Get filtered order counts
buy_orders_count = self.cache.orders_open_count(
    side=OrderSide.BUY
)  # Number of currently open BUY orders
venue_orders_count = self.cache.orders_total_count(
    venue=venue
)  # Total number of orders for a given venue
```

#### 部位（position）

`Cache` 保留部位（position）直到被清除（purge）或重置，並提供多種查詢方式。

##### 部位（position）存取

```python
# Get a specific position by its ID
position = self.cache.position(PositionId("P-123"))

# Get positions by their state
all_positions = self.cache.positions()  # All positions in the system
open_positions = self.cache.positions_open()  # All currently open positions
closed_positions = self.cache.positions_closed()  # All closed positions

# Get positions filtered by various criteria
venue_positions = self.cache.positions(venue=venue)  # Positions for a specific venue
instrument_positions = self.cache.positions(
    instrument_id=instrument_id
)  # Positions for a specific instrument
strategy_positions = self.cache.positions(
    strategy_id=strategy_id
)  # Positions for a specific strategy
long_positions = self.cache.positions(side=PositionSide.LONG)  # All long positions
```

##### 部位（position）狀態查詢

```python
# Check position states
exists = self.cache.position_exists(position_id)  # Checks if a position with the given ID exists
is_open = self.cache.is_position_open(position_id)  # Checks if a position is open
is_closed = self.cache.is_position_closed(position_id)  # Checks if a position is closed

# Get position and order relationships
orders = self.cache.orders_for_position(position_id)  # All orders related to a specific position
position = self.cache.position_for_order(
    client_order_id
)  # Find the position associated with a specific order
```

##### 部位（position）統計

```python
# Get position counts in different states
open_count = self.cache.positions_open_count()  # Number of currently open positions
closed_count = self.cache.positions_closed_count()  # Number of closed positions
total_count = self.cache.positions_total_count()  # Total number of positions in the system

# Get filtered position counts
long_positions_count = self.cache.positions_open_count(
    side=PositionSide.LONG
)  # Number of open long positions
instrument_positions_count = self.cache.positions_total_count(
    instrument_id=instrument_id
)  # Number of positions for a given instrument
```

#### 帳戶

```python
# Access account information
account = self.cache.account(account_id)  # Retrieve account by ID
account = self.cache.account_for_venue(venue)  # Retrieve account for a specific venue
account_id = self.cache.account_id(venue)  # Retrieve account ID for a venue
```

venue 查找只有在該 venue 之下恰好發行一個帳戶時（即帳戶 ID 前綴，如 `BINANCE-001` 中的 `BINANCE`）才會解析成功。當多個帳戶共用同一個 venue 時，`account_for_venue` 與 `account_id` 會回傳 `None`。請改用 ID 取得這些帳戶。

#### 金融商品（instrument）

```python
# Get instrument information
instrument = self.cache.instrument(instrument_id)  # Retrieve a specific instrument by its ID
all_instruments = self.cache.instruments()  # Retrieve all instruments in the cache

# Get instruments for a venue.
venue_instruments = self.cache.instruments(venue=venue)  # Instruments for a specific venue

# Get instrument identifiers
instrument_ids = self.cache.instrument_ids()  # Get all instrument IDs
venue_instrument_ids = self.cache.instrument_ids(
    venue=venue
)  # Get instrument IDs for a specific venue
```

### 清除（purge）快取資料

長時間運行的 session 會累積已關閉的委託（order）、已關閉的部位（position）、帳戶事件與未使用的金融商品（instrument）。快取暴露定點與批次清除（purge）方法，讓 strategy 與即時交易（live trading）引擎不必重啟系統就能讓記憶體保持有界。

#### 定點清除（purge）

用這些方法丟棄單一實體。實體仍活躍時，每個方法都會拒絕清除（purge）。

- `cache.purge_order(client_order_id)`：移除該委託（order）及每個以委託（order）為鍵的索引項。會跳過 open 委託（order）。
- `cache.purge_position(position_id)`：移除該部位（position）、其快照與以部位（position）為鍵的索引項。會跳過 open 部位（position）。
- `cache.purge_instrument(instrument_id)`：移除該金融商品（instrument）及其暫態 per-instrument map（order book、quote、trade、標記/指數/資金費率（funding / funding rate）價格、金融商品（instrument）狀態與收盤、greeks，以及引用該商品的 bar）。當任何關聯委託（order）處於非終態（尚未到達關閉狀態者，包括 initialized、submitted、accepted、emulated、released 與 inflight 委託（order）），或任何關聯部位（position）未關閉時，會跳過。已快取的委託（order）與部位（position）會保持索引，直到被另行清除（purge），以保留歷史查詢與已實現損益（PnL）。

:::warning
`purge_instrument` 適用於對「何時不再需要某個金融商品（instrument）」自有一套生命週期邏輯的 actor 與 strategy。清除（purge）另一個元件仍依賴的金融商品（instrument），會造成商品查找失敗並丟失市場資料歷史。活躍的訂閱屬於資料引擎（data engine），因此若不再需要更新，請先退訂再清除（purge）。
:::

#### 批次清除（purge）

用這些方法依時間清掃較舊的條目。它們接受當前時間戳，以及以秒計的緩衝或回看窗口。

- `cache.purge_closed_orders(ts_now, buffer_secs)`：關閉時間早於 `buffer_secs` 的已關閉委託（order）。
- `cache.purge_closed_positions(ts_now, buffer_secs)`：關閉時間早於 `buffer_secs` 的已關閉部位（position）。
- `cache.purge_account_events(ts_now, lookback_secs)`：早於 `lookback_secs` 的帳戶狀態事件。值為 `0` 時清除（purge）全部事件。

:::warning
在 `HEDGING` 虛擬翻轉（virtual flip）的委託（order）仍可能收到成交（fill）期間，請保留該翻轉已關閉的來源部位（position）。清除（purge）它會移除後續成交（fill）路由所需的歷史，並可能使引擎拒絕這些成交（fill）。
:::

#### 即時交易（live trading）中的自動清除（purge）

`LiveExecutionEngineConfig` 以計時器排程批次清除（purge）。所有清除（purge）間隔預設為 `None`，即停用對應的迴圈。設定一個間隔即可啟用迴圈；再設定其緩衝或回看，控制多新的條目仍受保護。本範例使用即時交易（live trading）配置指南建議的起始值：

```python
from nautilus_trader.config import LiveExecutionEngineConfig

exec_engine = LiveExecutionEngineConfig(
    purge_closed_orders_interval_mins=15,
    purge_closed_orders_buffer_mins=60,
    purge_closed_positions_interval_mins=15,
    purge_closed_positions_buffer_mins=60,
    purge_account_events_interval_mins=15,
    purge_account_events_lookback_mins=60,
)
```

間隔越短，清除（purge）越頻繁；緩衝或回看越短，被移除的資料越新。請依記憶體上限，以及對帳（reconciliation）或分析所需的近期執行情境，分別選擇每個值。完整參數參考見[配置即時交易（live trading）：記憶體管理](../../../docs/how_to/configure_live_trading.md)。

:::note
金融商品（instrument）的清除（purge）沒有自動迴圈，因為丟棄商品的正確時機取決於 strategy 狀態，而非時間。請從擁有該商品生命週期的 actor 或 strategy 呼叫 `cache.purge_instrument`。
:::

### 自訂資料

`Cache` 以應用程式定義的字串鍵儲存原始位元組。加入前先序列化值，取出後再反序列化。Actor 與 strategy 可以用這些條目共享少量的應用程式資料。

#### 基本儲存與取回

```python
# Store serialized data.
self.cache.add(key="my_key", value=b"some binary data")

# Retrieve serialized data.
stored_data = self.cache.get("my_key")  # Returns bytes or None.
```

:::warning
`Cache` 不是通用資料庫。大型資料集或複雜查詢請使用專用儲存。
:::

## 最佳實務與常見問題

### 快取與 Portfolio 的使用區別

`Cache` 與 `Portfolio` 的職責不同：

**快取**：

- 在清除（purge）或重置之前，保留執行物件、選定的物件歷史，以及有界的近期市場資料。
- 立即套用本地狀態變更，例如提交前初始化一筆委託（order）。
- 在引擎處理外部事件時套用它們，例如委託（order）成交（fill）時。

**Portfolio**：

- 彙總部位（position）、曝險（exposure）與帳戶資訊。
- 從快取狀態與市場價格計算當前的投資組合（portfolio）數值。

```python
from nautilus_trader.model import PositionChanged
from nautilus_trader.trading import Strategy


class MyStrategy(Strategy):
    def on_position_changed(self, event: PositionChanged) -> None:
        # Read the fills retained by the cached position.
        position = self.cache.position(event.position_id)
        fills = position.events() if position is not None else []

        # Read current aggregate exposure from the portfolio.
        current_exposure = self.portfolio.net_exposure(event.instrument_id)
```

### 快取與 strategy 變數

共享的序列化資料用快取條目；本地的工作狀態用 strategy 變數。

> Use cache entries for shared, serialized data and strategy variables for local working state.

**快取儲存**：

- 對共享系統快取的所有 actor 與 strategy 可用。
- 配置了後備儲存（backing）資料庫且寫入完成時，可持久化一般位元組條目。
- 個別 strategy 重置後仍可用，但快取或執行引擎（execution engine）的重置會清掉記憶體內條目。

**Strategy 變數**：

- 將型別化、strategy 專屬的計算與中間值封裝在內。
- 不會向其他元件暴露值，也不會自動持久化。

跨行程重啟的 actor 與 strategy 狀態持久化，使用另外的 `on_save` 與 `on_load` hook 搭配受支援的後備儲存（backing）。見即時交易（live trading）指南的[快取資料庫配置](../../../docs/how_to/configure_live_trading.md#cache-database-configuration)一節。

共享資料加入快取前先序列化：

```python
import json

from nautilus_trader.trading import Strategy


class MyStrategy(Strategy):
    def on_start(self) -> None:
        shared_data = {
            "last_reset": self.clock.timestamp_ns(),
            "trading_enabled": True,
        }
        self.cache.add("shared_strategy_info", json.dumps(shared_data).encode())
```

另一個 strategy 可以這樣取回快取資料：

```python
import json

from nautilus_trader.trading import Strategy


class AnotherStrategy(Strategy):
    def on_start(self) -> None:
        data_bytes = self.cache.get("shared_strategy_info")
        if data_bytes is not None:
            shared_data = json.loads(data_bytes)
            self.log.info(f"Shared data retrieved: {shared_data}")
```

## 譯註

- 容量是「每序列」而非全域：`tick_capacity` 是每個金融商品（instrument）一個上限、`bar_capacity` 是每個 bar 型別一個上限（`:::note` 明說「各自獨立，不是合併總量」），且每個容量只能設在 `[1, 1_000_000]` 內——多商品、多 bar 型別的總記憶體用量是相乘的，調容量時要意識到這點。
- 資料庫後備儲存（backing）恢復的是「可恢復紀錄」（一般資料/幣別/商品/商品收盤/帳戶/委託（order）/部位（position））；有界的市場資料歷史不會恢復——需要更長回看應調高容量，而不是依賴 backing。商品收盤只要配置 backing 就會持久化，不受 `save_market_data` 約束（它是恢復快照，不是市場資料歷史）。每節點各有獨立快取，多節點共用同一資料庫命名空間不保證一致；Postgres 再進一步以 trader ID 為範圍——委託（order）/部位（position）/快照/帳戶按 trader 隔離（兩個 trader 可重用相同 client order/position ID），幣別/商品/商品收盤/市場資料/一般資料跨 trader 共用，既有資料庫升級須先 `nautilus database init`、再以 `assign-account` 指派舊帳戶事件，否則連線失敗。
- bar 去重語義：時間 bar 以 `ts_event` 去重（同戳取代、較晚資料勝出）；非時間 bar（Renko、成交量 bar）同戳全部保留；內部請求聚合產生的 bar 會插入有序位置，且快取是其唯一遞送路徑——依賴 `bars()` 順序的 strategy 要意識到「較舊的 bar 被跳過但仍會遞送」。
- venue 帳戶查找（`account_for_venue`/`account_id`）只在該 venue 恰好發行一個帳戶時解析；多帳戶共用 venue 時回傳 `None`，須改用 ID 查詢。
- `purge_instrument` 的刪除範圍比名稱暗示的更大：連同該商品的暫態 per-instrument map（book、quote、trade、bar 歷史、商品狀態與收盤等）一併移除，但已快取的委託（order）與部位（position）會保持索引直到另行清除（purge）——歷史查詢與已實現損益（PnL）不受影響；且何時清除（purge）取決於 strategy 生命週期而非時間——這是唯一沒有自動排程的清除（purge）。另外批次清除（purge）前須保留 `HEDGING` 虛擬翻轉（virtual flip）已關閉的來源部位（position），否則後續成交（fill）可能被引擎拒絕。
- v1 殘留檢查：本頁範例 import 皆為 v2 淺層樣式（`from nautilus_trader.config import ...` 等），無 `nautilus_trader.(model|common).<深層>` import 殘留。

## 相關指南

- [Data](../../../docs/concepts/data/)：快取中儲存的資料型別。
- [Strategies](../../../docs/concepts/strategies.md)：strategy 存取快取以取得市場資料與狀態。
- [Reports](../../../docs/concepts/reports.md)：從快取資料產生報告。
