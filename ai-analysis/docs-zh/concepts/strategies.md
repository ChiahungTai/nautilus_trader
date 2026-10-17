# 策略（Strategies）

> 原文：[docs/concepts/strategies.md](../../../docs/concepts/strategies.md) · 最後對齊 `55c0e82053`
> EN blob: `f51fa399a7054b828500ee7bcfed4abc0c38feea`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 `Strategy` 的完整使用指南——strategy 是使用者撰寫 NautilusTrader 系統的主要擴充點。內容涵蓋：完整的管理與資料處理器（handler）清單（生命週期動作、資料、委託（order）事件、部位（position）事件）、時鐘與時間警示／計時器、快取與 Portfolio 存取、交易命令（提交、取消、修改、市場退出（market exit）與平倉）、`StrategyConfig` 配置（含 GTD 到期管理與認領外部委託（external order）），以及多重 strategy 實例的委託（order）ID tag 規則。`Strategy` 建立在 `DataActor` 之上——訂閱、請求與回呼（callback）等基底行為見 actors.md；時鐘一節並涵蓋日曆計時器（calendar timer）的日光節約時間排程語義；Rust 版的對應寫法見 [write_rust_strategy](../../../docs/how_to/write_rust_strategy.md)。命令進入執行體系後的路由分流與風控細節見 execution.md。

## 正文

strategy 繼承 `Strategy` class 並實作其邏輯所需的方法。`Strategy` 建立在 `DataActor` 之上，加入委託（order）管理。

**功能**：

- 歷史資料請求。
- live 資料饋送（feed）訂閱。
- 設定時間警示或計時器。
- 快取存取。
- Portfolio 存取。
- 建立並管理委託（order）與部位（position）。

:::tip
在開發 strategy 之前，請先閱讀 [Actors](../../../docs/concepts/actors.md) 指南。它涵蓋 strategy 所繼承的訂閱、請求與回呼（callback）行為。
:::

將 strategy 加入任何[環境情境（environment context）](../../../docs/concepts/architecture.md#environment-contexts)的 Nautilus 系統。系統一啟動，它們就會依自身邏輯開始送出命令並接收事件。資料攝入、事件處理與委託（order）管理支援任何 strategy 類型，包括方向性、動量、再平衡、配對與造市（market making）。

Nautilus 交易 strategy 有兩個主要部分：

- strategy 實作本身，透過繼承 `Strategy` class 定義。
- *可選的* strategy 配置，透過繼承 `StrategyConfig` class 定義。

:::note
同一份 strategy 原始碼可在回測與 live 環境運行。live 執行仍會引入 venue、傳輸、時序、持久化、外部活動與對帳（reconciliation）等模擬未必能重現的行為。見[回測與 live 差異](../../../docs/concepts/live.md#backtest-and-live-differences)。
:::

所有可用方法見 [`Strategy` API 參考](https://nautilustrader.io/docs/python-api-latest/trading.html)。

:::info Rust 實作
Rust strategy 作者實作所需的 `DataActor` 回呼（callback），使用 `nautilus_strategy!` 產生 `Strategy` 實作，然後在 `self` 上呼叫如 `clock()`、`cache()`、`order()` 與 `portfolio()` 等門面（facade）方法。

`DataActorNative` 是對 runtime 接線與 actor 核心狀態的原生專屬存取；`StrategyNative` 則暴露借用的 strategy 狀態，如 order factory、order manager 與 portfolio 存取。僅在同 binary 的效能路徑或內部 runtime 接線時才 import 它們。
:::

## Strategy 實作

交易 strategy 繼承自 `Strategy`，因此你必須定義建構子。至少要初始化基底 class：

```python
from nautilus_trader.trading import Strategy


class MyStrategy(Strategy):
    def __init__(self) -> None:
        super().__init__()  # <-- the superclass must be called to initialize the strategy
```

從這裡開始，你可以視需要實作處理器（handler），根據狀態轉移與事件執行動作。

:::warning
在 strategy 向 trader 註冊之前（這發生在 `__init__` 回傳之後），`clock`、`cache`、`portfolio` 與 `order_factory` 會拋出 `RuntimeError`。請在建構子中初始化普通狀態，系統層工作留給 `on_start()`。
:::

### 處理器（handler）

處理器（handler）是 `Strategy` class 上根據事件或狀態變化執行動作的方法。這些方法使用 `on_*` 前綴。依你的 strategy 需求實作其中任意或全部。

類似的事件型別存在多個處理器（handler），讓你控制粒度：用專屬處理器（handler）回應特定事件，或用通用處理器（handler）涵蓋一組相關事件（使用典型的 switch 敘述邏輯）。系統以從**最特定到最通用**的順序依序呼叫處理器（handler）。

訂閱的資料、委託（order）與部位（position）處理器（handler）只在 strategy 處於 `RUNNING` 時派發。在其他狀態下抵達的訊息會被記錄，但不會傳給你的處理器（handler）。請求回應不受此閘門（gate）限制：即使回應在 strategy 停止後才抵達，對應的 `on_historical_*` 處理器（handler）仍會執行。

> Subscribed data, order, and position handlers dispatch only while the strategy is `RUNNING`.
> Messages that arrive in any other state are logged but not passed to your handlers.

#### 有狀態動作

生命週期狀態變化會觸發這些處理器（handler）。建議：

- 使用 `on_start` 方法初始化你的 strategy（例如抓取金融商品（instrument）、訂閱資料）。
- 使用 `on_stop` 方法做清理工作（例如取消未成交（fill）委託（open order）、平倉未平倉部位（position）、退訂資料）。

```python
def on_start(self) -> None:
def on_stop(self) -> None:
def on_resume(self) -> None:
def on_reset(self) -> None:
def on_dispose(self) -> None:
def on_degrade(self) -> None:
def on_fault(self) -> None:
def on_save(self) -> dict[str, bytes]:  # Returns user-defined dictionary of state to be saved
def on_load(self, state: dict[str, bytes]) -> None:
```

#### 資料處理

這些處理器（handler）接收資料更新，包括內建市場資料與使用者自訂資料。

```python
from collections.abc import Sequence
from typing import Any

from nautilus_trader.common import Signal
from nautilus_trader.model import Bar
from nautilus_trader.model import CustomData
from nautilus_trader.model import FundingRateUpdate
from nautilus_trader.model import IndexPriceUpdate
from nautilus_trader.model import InstrumentClose
from nautilus_trader.model import InstrumentStatus
from nautilus_trader.model import MarkPriceUpdate
from nautilus_trader.model import OptionChainSlice
from nautilus_trader.model import OptionGreeks
from nautilus_trader.model import OrderBook
from nautilus_trader.model import OrderBookDelta
from nautilus_trader.model import OrderBookDeltas
from nautilus_trader.model import OrderBookDepth
from nautilus_trader.model import QuoteTick
from nautilus_trader.model import TradeTick

def on_book_deltas(self, deltas: OrderBookDeltas) -> None:
def on_book_depth(self, depth: OrderBookDepth) -> None:
def on_book(self, order_book: OrderBook) -> None:
def on_quote(self, tick: QuoteTick) -> None:
def on_trade(self, tick: TradeTick) -> None:
def on_bar(self, bar: Bar) -> None:
def on_mark_price(self, mark_price: MarkPriceUpdate) -> None:
def on_index_price(self, index_price: IndexPriceUpdate) -> None:
def on_funding_rate(self, funding_rate: FundingRateUpdate) -> None:
def on_instrument(self, instrument: Any) -> None:
def on_instrument_status(self, data: InstrumentStatus) -> None:
def on_instrument_close(self, data: InstrumentClose) -> None:
def on_option_greeks(self, greeks: OptionGreeks) -> None:
def on_option_chain(self, chain: OptionChainSlice) -> None:
def on_historical_data(self, data: CustomData | Sequence[CustomData]) -> None:
def on_historical_book_deltas(self, deltas: Sequence[OrderBookDelta]) -> None:
def on_historical_book_depth(self, depths: Sequence[OrderBookDepth]) -> None:
def on_historical_quotes(self, quotes: Sequence[QuoteTick]) -> None:
def on_historical_trades(self, trades: Sequence[TradeTick]) -> None:
def on_historical_bars(self, bars: Sequence[Bar]) -> None:
def on_historical_mark_prices(self, mark_prices: Sequence[MarkPriceUpdate]) -> None:
def on_historical_index_prices(self, index_prices: Sequence[IndexPriceUpdate]) -> None:
def on_historical_funding_rates(self, rates: Sequence[FundingRateUpdate]) -> None:
def on_data(self, data: CustomData) -> None:
def on_signal(self, signal: Signal) -> None:
```

訂閱更新與請求回應會送達不同的處理器（handler）。操作與處理器（handler）的對照見 [Actors：回呼（callback）處理器（handler）](../../../docs/concepts/actors.md#callback-handlers)。

#### 委託（order）管理

這些處理器（handler）接收與委託（order）相關的事件。
`OrderEvent` 型別的訊息依以下順序傳給處理器（handler）：

1. 特定處理器（handler）（如 `on_order_accepted`、`on_order_rejected` 等）
2. `on_order_event(...)`

```python
from typing import Any

from nautilus_trader.model import OrderAccepted
from nautilus_trader.model import OrderCanceled
from nautilus_trader.model import OrderCancelRejected
from nautilus_trader.model import OrderDenied
from nautilus_trader.model import OrderEmulated
from nautilus_trader.model import OrderExpired
from nautilus_trader.model import OrderFilled
from nautilus_trader.model import OrderFillVoided
from nautilus_trader.model import OrderInitialized
from nautilus_trader.model import OrderModifyRejected
from nautilus_trader.model import OrderPendingCancel
from nautilus_trader.model import OrderPendingUpdate
from nautilus_trader.model import OrderRejected
from nautilus_trader.model import OrderReleased
from nautilus_trader.model import OrderSubmitted
from nautilus_trader.model import OrderTriggered
from nautilus_trader.model import OrderUpdated

def on_order_initialized(self, event: OrderInitialized) -> None:
def on_order_denied(self, event: OrderDenied) -> None:
def on_order_emulated(self, event: OrderEmulated) -> None:
def on_order_released(self, event: OrderReleased) -> None:
def on_order_submitted(self, event: OrderSubmitted) -> None:
def on_order_rejected(self, event: OrderRejected) -> None:
def on_order_accepted(self, event: OrderAccepted) -> None:
def on_order_canceled(self, event: OrderCanceled) -> None:
def on_order_expired(self, event: OrderExpired) -> None:
def on_order_triggered(self, event: OrderTriggered) -> None:
def on_order_pending_update(self, event: OrderPendingUpdate) -> None:
def on_order_pending_cancel(self, event: OrderPendingCancel) -> None:
def on_order_modify_rejected(self, event: OrderModifyRejected) -> None:
def on_order_cancel_rejected(self, event: OrderCancelRejected) -> None:
def on_order_updated(self, event: OrderUpdated) -> None:
def on_order_filled(self, event: OrderFilled) -> None:
def on_order_fill_voided(self, event: OrderFillVoided) -> None:
def on_order_event(self, event: Any) -> None:  # All order event messages are eventually passed to this handler
```

:::note
Python API 不匯出 `OrderEvent` 基底型別。`on_order_event(...)` 收到的是與特定處理器（handler）相同的具體事件物件，例如 `OrderAccepted`。
:::

#### 部位（position）管理

這些處理器（handler）接收與部位（position）相關的事件。
`PositionEvent` 型別的訊息依以下順序傳給處理器（handler）：

1. 特定處理器（handler）（如 `on_position_opened`、`on_position_changed` 等）
2. `on_position_event(...)`

```python
from typing import Any

from nautilus_trader.model import PositionChanged
from nautilus_trader.model import PositionClosed
from nautilus_trader.model import PositionOpened

def on_position_opened(self, event: PositionOpened) -> None:
def on_position_changed(self, event: PositionChanged) -> None:
def on_position_closed(self, event: PositionClosed) -> None:
def on_position_event(self, event: Any) -> None:  # All position event messages are eventually passed to this handler
```

與委託（order）事件相同，Python API 不匯出 `PositionEvent` 基底型別，因此 `on_position_event(...)` 收到的是具體事件物件。

計時器事件用 `on_time_event()`，彙總的委託（order）事件用 `on_order_event()`，彙總的部位（position）事件用 `on_position_event()`。Python API 不提供通用的 `on_event()` hook。

#### 處理器（handler）範例

以下範例展示典型的 `on_start` 處理器（handler）方法實作（取自範例 EMA 交叉 strategy）。
我們在此可以看到：

- 註冊指標以接收 bar 更新。
- 請求歷史資料（為指標暖機，即以歷史資料初始化）。
- 訂閱 live 資料。

快取檢查在即時交易（live trading）中很重要。直接訂閱的前提是該金融商品（instrument）已由金融商品（instrument）供應器配置或先前的金融商品（instrument）請求載入。

> The cache check matters in live trading. Direct subscriptions assume the instrument was
> loaded by the instrument provider config or by an earlier instrument request.

```python
def on_start(self) -> None:
    """
    Actions to be performed on strategy start.
    """
    self.instrument = self.cache.instrument(self.instrument_id)
    if self.instrument is None:
        self.log.error(f"Could not find instrument for {self.instrument_id}")
        self.stop()  # Transitions strategy to STOPPED state
        return

    # Register the indicators for updating
    self.register_indicator_for_bars(self.bar_type, self.fast_ema)
    self.register_indicator_for_bars(self.bar_type, self.slow_ema)

    # Get historical data and subscribe to live data
    self.request_bars(self.bar_type)
    self.subscribe_bars(self.bar_type)
    self.subscribe_quotes(self.instrument_id)
```

已註冊的指標會在 `on_historical_bars()` 執行之前，先收到請求回應中的 bar，因此一次請求即可完成指標暖機。依指標值行動之前，請先檢查 `indicators_initialized()`。

> Registered indicators receive the bars from a request response before `on_historical_bars()`
> runs, so a request hydrates them.

### 時鐘與計時器

strategy 使用 `Clock` 產生時間戳，並排定會觸發 `TimeEvent` 的時間警示或計時器。

所有可用方法見 [`Clock` API 參考](https://nautilustrader.io/docs/python-api-latest/common.html)。

#### 當前時間戳

以下展示兩種取得當前時間戳的常用方法。

要以帶時區資訊的 `datetime` 取得當前 UTC 時間戳：

```python
from datetime import datetime


now: datetime = self.clock.utc_now()
```

要以自 UNIX 紀元起算的奈秒數取得當前 UTC 時間戳：

```python
unix_nanos: int = self.clock.timestamp_ns()
```

#### 時間警示

時間警示會在指定的警示時間，將 `TimeEvent` 派發給 `on_time_event` 處理器（handler）。在即時交易（live trading）中，排程與排隊的工作可能延遲送達；警示時間不是延遲保證。

> Time alerts dispatch a `TimeEvent` to the `on_time_event` handler at the specified alert time. In live
> trading, scheduling and queued work can delay delivery. The alert time is not a latency guarantee.

此範例設定一個從當前時間起一分鐘後觸發的時間警示：

```python
from datetime import timedelta

# Fire a TimeEvent one minute from now
self.clock.set_time_alert(
    name="MyTimeAlert1",
    alert_time=self.clock.utc_now() + timedelta(minutes=1),
)
```

#### 計時器

可以設定連續計時器，它會定期產生 `TimeEvent`，直到計時器到期或被取消。

此範例設定每分鐘觸發一次的計時器。計時器立即啟動，第一個事件在一個間隔之後觸發；傳入 `fire_immediately=True` 可改在起始時間觸發：

```python
from datetime import timedelta

# Fire a TimeEvent every minute
self.clock.set_timer(
    name="MyTimer1",
    interval=timedelta(minutes=1),
)
```

live 的固定時長計時器會將逾期的首個事件移至當前時間——但停止時間為包含邊界時除外——接著補發被 runtime 延遲的 tick。

傳入 `callback` 可將 `TimeEvent` 物件導向你自己的方法而非 `on_time_event`。計時器名稱共用時鐘的命名空間，因此請使用該元件獨有的名稱。見 [Actors：計時器與警示](../../../docs/concepts/actors.md#timers-and-alerts)。

#### 日曆計時器（calendar timer）

使用 `set_timer_zoned()` 排定重複發生的本地時間。傳入正值的 span 字串（span string，如 `"1d"` 或 `"P1M"`）與帶時區資訊的起始 `datetime`。`zoneinfo.ZoneInfo` 會跟隨日光節約時間（daylight saving time，DST）變更；`datetime.timezone` 則保持固定偏移。此範例於紐約時間 09:30 觸發、自明日開始：

```python
from datetime import timedelta
from zoneinfo import ZoneInfo

start = self.clock.utc_now().astimezone(ZoneInfo("America/New_York"))
start = start.replace(hour=9, minute=30, second=0, microsecond=0) + timedelta(days=1)

self.clock.set_timer_zoned(
    name="NewYorkMorning",
    interval="1d",
    start_time=start,
    allow_past=False,
    fire_immediately=True,
)
```

第一個事件預設在 `start_time` 一個間隔之後；`fire_immediately=True` 會把起始時間納入。設 `allow_past=False` 時，第一個事件不得在過去。停止時間為包含邊界；取消會停止後續事件。

日、週、月、年遵循本地日曆；小時與更短的單位度量的是經過時間。在紐約 09:30，`"1d"` 事件在 DST 開始時相隔 23 小時、結束時相隔 25 小時；`"24h"` 事件則恆相隔 24 小時，本地時間逐次偏移一小時。

> Days, weeks, months, and years follow the local calendar. Hour and shorter units measure elapsed
> time. At 09:30 in New York, `"1d"` events are 23 hours apart when DST starts and 25 hours apart
> when it ends. With `"24h"`, events stay 24 hours apart and their local time changes by an hour.

請選擇一個已存在的本地起始時間。起始時間落在 DST 空洞（gap）時不做驗證；起始時間有歧義時，由 `fold` 選擇發生點。重複排程錨定在該起始時間上，因此月末夾限與 DST 調整不會平移之後的到期時間。之後出現的空洞會向前平移一個空洞量；fold 情況使用第一次發生。

> Choose an existing local start. DST gaps at the start are not validated. For an ambiguous start,
> `fold` selects the occurrence. Recurrence stays anchored to that start, so month-end clamping and
> DST adjustments do not shift later deadlines. Later gaps shift forward by the gap. Folds use the
> first occurrence.

即時交易（live trading）中，`set_timer_zoned()` 若已逾期，會以其排程時間戳立即觸發下一個待發事件，然後從現在之後的第一個到期時間恢復。虛擬時鐘在推進期間發出每個到期事件。事件時間戳恆為 UTC UNIX 奈秒。

> In live trading, `set_timer_zoned()` fires the next pending occurrence immediately if overdue,
> using its scheduled timestamp, then resumes at the first deadline after now. Virtual clocks emit
> each due occurrence during advancement. Event timestamps stay UTC UNIX nanoseconds.

:::info Rust 實作
Rust strategy 使用 `ClockApi::set_timer_zoned()`。持有原始 `Clock` 時，將 `Arc::new(CalendarSchedule::new(&start_time, span)?)` 傳給 `set_timer_schedule()`。此排程實作 `TimerSchedule` 並供應 UTC 到期時間；時鐘與計時器掌管送達與取消。
:::

### 快取存取

trader 的中央 `Cache` 儲存資料與執行物件（委託（order）、部位（position）等）。許多方法支援篩選。以下是一些基本用法。

#### 讀取資料

以下範例從快取讀取資料（假設已指派某個金融商品（instrument） ID 屬性）。
若請求的資料不存在，這些方法回傳 `None`。

```python
last_quote = self.cache.quote(self.instrument_id)
last_trade = self.cache.trade(self.instrument_id)
last_bar = self.cache.bar(bar_type)
```

#### 讀取執行物件

以下範例展示如何從快取讀取個別的委託（order）與部位（position）物件：

```python
order = self.cache.order(client_order_id)
position = self.cache.position(position_id)
```

所有可用方法見 [`Cache` API 參考](https://nautilustrader.io/docs/python-api-latest/cache.html)。

### Portfolio 存取

trader 的中央 `Portfolio` 提供帳戶與部位（position）資訊。
以下概略列出可用方法。

#### 帳戶與部位（position）資訊

```python
import decimal
import typing

from nautilus_trader.model import AccountId
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import Price
from nautilus_trader.model import Venue

def account(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
) -> typing.Any | None

def balances_locked(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
) -> dict[Currency, Money] | None
def instrument_initial_margins(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
) -> dict[InstrumentId, Money] | None
def instrument_maintenance_margins(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
) -> dict[InstrumentId, Money] | None
def unrealized_pnls(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> dict[Currency, Money]
def realized_pnls(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> dict[Currency, Money]
def total_pnls(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> dict[Currency, Money]
def net_exposures(
    self,
    venue: Venue | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> dict[Currency, Money] | None

def unrealized_pnl(
    self,
    instrument_id: InstrumentId,
    price: Price | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> Money | None
def realized_pnl(
    self,
    instrument_id: InstrumentId,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> Money | None
def total_pnl(
    self,
    instrument_id: InstrumentId,
    price: Price | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> Money | None
def net_exposure(
    self,
    instrument_id: InstrumentId,
    price: Price | None = None,
    account_id: AccountId | None = None,
    target_currency: Currency | None = None,
) -> Money | None
def net_position(
    self,
    instrument_id: InstrumentId,
    account_id: AccountId | None = None,
) -> decimal.Decimal

def is_net_long(self, instrument_id: InstrumentId, account_id: AccountId | None = None) -> bool
def is_net_short(self, instrument_id: InstrumentId, account_id: AccountId | None = None) -> bool
def is_net_flat(self, instrument_id: InstrumentId, account_id: AccountId | None = None) -> bool
def is_completely_net_flat(self, account_id: AccountId | None = None) -> bool
```

若同時提供 `venue` 與 `account_id`，兩者必須解析到同一個帳戶，否則查詢會拋出 `ValueError`。Portfolio 對 strategy 暴露的是查詢；引擎命令仍屬 Rust runtime 內部。

所有可用方法見 [`Portfolio` API 參考](https://nautilustrader.io/docs/python-api-latest/portfolio.html)。

#### 報表與分析

使用 `Portfolio.statistics()` 與 `Portfolio.snapshots(account_id)` 進行績效分析。見
[Analysis API 參考](https://nautilustrader.io/docs/python-api-latest/analysis.html)與
[Portfolio 統計](../../../docs/concepts/portfolio.md#portfolio-statistics)指南。[Portfolio](../../../docs/concepts/portfolio.md)
指南亦涵蓋權益、逐日盯市（mark-to-market）評價與多帳戶查詢範圍。

### 交易命令

以下交易命令可用於委託（order）管理。
命令貫穿系統的完整流程另見 [Execution](../../../docs/concepts/execution/index.md) 指南。

#### 提交委託（order）

每個 `Strategy` 的基底 class 都提供 `OrderFactory`，減少建立 `Order` 物件所需的樣板程式碼；你也可以直接以 `Order.__init__(...)` 初始化委託（order）。

`SubmitOrder` 或 `SubmitOrderList` 命令首先依以下方式路由：

- 若指定了 `emulation_trigger`，命令會*首先*送往 `OrderEmulator`。
- 若指定了 `exec_algorithm_id`（且無 `emulation_trigger`），命令會*首先*送往對應的 `ExecutionAlgorithm`。
- 否則，命令會*首先*送往 `RiskEngine`。

此範例提交一個用於 emulation 的 `LIMIT` 買入委託（order）（見
[emulated 委託（order）](../../../docs/concepts/orders/emulated.md)）：

```python
from nautilus_trader.model import LimitOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import TriggerType


def buy(self) -> None:
    """
    Users simple buy method (example).
    """
    order: LimitOrder = self.order_factory.limit(
        instrument_id=self.instrument_id,
        order_side=OrderSide.BUY,
        quantity=self.instrument.make_qty(self.trade_size),
        price=self.instrument.make_price(5000.00),
        emulation_trigger=TriggerType.LAST_PRICE,
    )

    self.submit_order(order)
```

:::info
你可以同時指定委託（order）emulation 與執行演算法（execution algorithm）。此時委託（order）會先送往 `OrderEmulator`，釋出（release）後再路由到 `ExecutionAlgorithm`。
:::

此範例將一個 `MARKET` 買入委託（order）提交給 TWAP 執行演算法（execution algorithm）：

```python
from nautilus_trader.model import ExecAlgorithmId
from nautilus_trader.model import MarketOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import TimeInForce


def buy(self) -> None:
    """
    Users simple buy method (example).
    """
    order: MarketOrder = self.order_factory.market(
        instrument_id=self.instrument_id,
        order_side=OrderSide.BUY,
        quantity=self.instrument.make_qty(self.trade_size),
        time_in_force=TimeInForce.FOK,
        exec_algorithm_id=ExecAlgorithmId("TWAP"),
        exec_algorithm_params={"horizon_secs": "20", "interval_secs": "2.5"},
    )

    self.submit_order(order)
```

TWAP 參數規則與衍生委託（spawned order）行為見[執行演算法（execution algorithm）](../../../docs/concepts/execution/algorithms.md)。

#### 取消委託（order）

委託（order）可以個別取消、批次取消，或取消某金融商品（instrument）的所有委託（order）（可選方向篩選）。

若委託（order）已*關閉*（closed）或已在等待取消，會記錄一條警告。

若委託（order）目前處於*未成交（fill）*（open）狀態，狀態會變為 `PENDING_CANCEL`。

路由取決於命令與每筆委託（order）的狀態：

- `cancel_order(...)`：emulated 委託（order）*首先*送往 `OrderEmulator`。非 emulated 委託（order）
  在帶有 `exec_algorithm_id` 且仍在本地系統內活躍時，送往對應的 `ExecutionAlgorithm`；否則送往
  `ExecutionEngine`。
- `cancel_all_orders(...)` 預設取消與該 strategy 相關聯的每筆匹配委託（order），每筆委託（order）
  遵循與 `cancel_order(...)` 相同的路由。若個別取消失敗，方法會繼續嘗試其餘委託（order），最後
  拋出彙總所有取消錯誤的 `RuntimeError`。
- `cancel_orders(...)` 一律作為單一 `BatchCancelOrders` 命令送往 `ExecutionEngine`。

:::info
命令離開 strategy 之後，任何受管理的 GTD 計時器也會一併取消。
:::

以下展示如何取消個別委託（order）：

```python
self.cancel_order(order.client_order_id)
```

以下展示如何批次取消委託（order）。批次中的每筆委託（order）必須屬於同一金融商品（instrument），
且批次不得包含 emulated 或本地委託（order）：

```python
from nautilus_trader.model import ClientOrderId


client_order_ids: list[ClientOrderId] = [
    order1.client_order_id,
    order2.client_order_id,
    order3.client_order_id,
]
self.cancel_orders(client_order_ids)
```

以下展示如何取消所有委託（order）：

```python
self.cancel_all_orders(self.instrument_id)
```

:::warning
傳入 `strategy_only=False` 可改走廣域取消路徑。此時即使 strategy 的快取中沒有匹配的委託（order），也會送出一條 `CancelAllOrders` 命令。執行引擎（execution engine）會解析出單一執行客戶端（execution client）與帳戶，並在該邊界內路由 venue、emulated 與執行演算法（execution algorithm）的取消。

關聯至其他 strategy 的匹配委託（order）可能因此被取消，但指派給其他執行客戶端的委託（order）不受影響。僅在確實想要跨 strategy 範圍時才使用廣域模式。完整流程與客戶端選擇規則見[全數取消路由（Cancel-all routing）](../../../docs/concepts/execution/index.md#cancel-all-routing)。
:::

#### 修改委託（order）

委託（order）可在處於 emulated 狀態時個別修改，或在 venue 上*未成交（fill）*（open）時修改（若 venue 支援）。

對於一次有效的修改，若委託（order）已*關閉*（closed）或已在等待取消，會記錄一條警告。
若委託（order）目前處於*未成交（fill）*（open）狀態，狀態會變為 `PENDING_UPDATE`。

:::warning
所有提供的值皆缺漏或未變更時，`modify_order(...)` 會拋出 `RuntimeError`。委託（order）處於
`PENDING_UPDATE` 時，strategy 可以重送相同的數量。這些檢查先於已關閉（closed）委託（order）與
等待取消的檢查執行。
:::

`ModifyOrder` 命令首先依以下方式路由：

- 若委託（order）目前處於 emulated 狀態，strategy 會將命令*首先*送往 `OrderEmulator`。
- 否則，委託（order）帶有 `exec_algorithm_id` 且仍在本地系統內活躍時，命令會送往對應的
  `ExecutionAlgorithm`。
- 否則，委託（order）會*首先*送往 `RiskEngine`。

:::info
`ExecutionAlgorithm` 會拒絕針對仍在本地活躍（active local）之主委託（primary order）的 `ModifyOrder`：記錄一條警告、不發出事件。演算法的排程以它計算出的數量為鍵，因此當場套用修改會破壞該狀態；主委託（primary order）保持不變。
:::

以下展示如何修改目前在 venue 上*未成交（fill）*（open）之 `LIMIT` 買入委託（order）的數量：

```python
from nautilus_trader.model import Quantity


new_quantity: Quantity = Quantity.from_int(5)
self.modify_order(order.client_order_id, quantity=new_quantity)
```

:::info
價格與觸發價也可以修改（在 emulated 狀態或 venue 支援時）。
:::

使用 `modify_orders(...)` 以單一 `BatchModifyOrders` 命令將多個修改送往 `RiskEngine`。與批次取消相同，每筆委託（order）必須屬於同一金融商品（instrument），且批次不得包含 emulated 或本地委託（order）。

#### 市場退出（market exit）

`market_exit()` 方法提供一種優雅的方式，出清某個 strategy 的所有部位（position）並取消所有委託（order）。退出完成後 strategy 仍在運行，之後可以視需要重新建立部位（position）。

> The `market_exit()` method provides a graceful way to exit all positions and cancel all orders
> for a strategy. The strategy remains running after the exit completes, allowing you to re-enter
> positions later if desired.

```python
self.market_exit()
```

若 strategy 不是 `RUNNING`，或退出已在進行中，此呼叫會記錄警告並直接返回、不產生效果。

市場退出（market exit）流程：

1. 呼叫 `on_market_exit()`。
2. 取消該 strategy 的所有未成交（fill）與在途（inflight）委託（order）。
3. 以標記 `MARKET_EXIT` 的市價委託（market order）平掉所有未平倉部位（position）。
4. 定期檢查（間隔 `market_exit_interval_ms`），直到所有委託（order）落定且部位（position）全部平倉；
   一旦沒有運作中的委託（order），對仍開立的部位（position）重新提交平倉委託（order）。
5. 出清後或達到 `market_exit_max_attempts` 上限後呼叫 `post_market_exit()`，並記錄仍未落定的
   委託（order）與部位（position）。

有兩個 hook 可用於自訂邏輯：

- `on_market_exit()`：退出流程開始時呼叫。
- `post_market_exit()`：退出流程完成時呼叫。

```python
class MyStrategy(Strategy):
    def on_market_exit(self) -> None:
        self.log.info("Beginning market exit...")

    def post_market_exit(self) -> None:
        self.log.info("Market exit complete")
```

市場退出（market exit）期間，非 reduce-only 的委託（order）會被自動拒絕（denied），原因為
`MARKET_EXIT_IN_PROGRESS`。退出流程自身的平倉委託（order）因帶有 `MARKET_EXIT` tag 而可通過。
對委託（order）清單（order list），若清單中有任何一筆非 reduce-only 的委託（order），整份清單都會被
拒絕（denied），以保全清單語義（例如具相互依賴的 bracket 委託（bracket order））。

要檢查退出是否正在進行（例如跳過委託（order）提交邏輯），使用 `is_exiting()`：

```python
def on_quote(self, tick: QuoteTick) -> None:
    if self.is_exiting():
        return  # Skip order logic during exit
    # ... normal order logic
```

要在 strategy 停止時自動執行市場退出（market exit），設 `manage_stop=True`：

```python
config = StrategyConfig(manage_stop=True)
```

啟用此選項後，呼叫 `stop()` 會先執行市場退出（market exit），出清或達到 `market_exit_max_attempts`
上限後才停止 strategy；達到次數上限時，可能仍有未落定的委託（order）或部位（position）。

:::warning
在回測（backtesting）中，於運行結束時請求的管理式停止（managed stop）無法完成。`market_exit()`
會把第一次完成檢查排定在當前時間之後 `market_exit_interval_ms`，這已超出請求的結束時間，而引擎
屆時已完成最後一次計時器清空（flush），沒有回呼（callback）會執行來觀察退出已完成。因此，
strategy 會以仍在 `RUNNING` 的狀態結束運行，並在報告中標為 `ERROR`——即使它其實已經空倉（flat）。
:::

`StrategyConfig` 的配置選項：

- `manage_stop`（預設 `False`）：若為 `True`，`stop()` 會在停止前執行市場退出（market exit）。
- `market_exit_interval_ms`（預設 `100`）：退出完成檢查之間的間隔。
- `market_exit_max_attempts`（預設 `100`）：完成退出前的最大檢查次數。
- `market_exit_time_in_force`（預設 `GTC`）：平倉市價委託（market order）的有效時間（time-in-force）。
- `market_exit_reduce_only`（預設 `True`）：平倉市價委託（market order）是否應為 reduce only。

#### 部位（position）平倉

使用 `close_position(...)` 與 `close_all_positions(...)` 可直接出清，而不執行完整的市場退出（market exit）流程。兩者都提交平倉市價委託（market order），且 strategy 仍可自由提交新委託（order）。
見 [Execution](../../../docs/concepts/execution/index.md) 指南。

## Strategy 配置

獨立的配置 class 讓 strategy 要在哪裡、如何實例化擁有完整的彈性。配置可透過網路序列化，支援分散式回測（backtesting）與遠端即時交易（live trading）。

> A separate configuration class gives full flexibility over where and how a strategy
> is instantiated. Configurations serialize over the wire, enabling distributed backtesting
> and remote live trading.

這是可選的。你可以略過配置，直接把參數傳給你的 strategy 建構子。若需要分散式回測（backtesting）或遠端即時交易（live trading），請定義配置。

`StrategyConfig` 以 Rust 實作：`__new__` 會從建構呼叫中讀取基底欄位（`strategy_id`、`order_id_tag`、
`oms_type` 等）並加以驗證，忽略任何無法辨識的關鍵字。基底 class 沒有 `__init__`。

因此子類別只需要三件事：

- 將自己的欄位宣告為僅限關鍵字（keyword-only）引數，使位置引數不會被匹配到基底欄位。
- 接受 `**_kwargs`，讓基底欄位通過子類別簽名。
- 呼叫不帶引數的 `super().__init__()`，然後指派自己的欄位。

不要讓自訂欄位與基底欄位同名——兩個建構子都會讀取它；值與基底欄位型別不符時，`__new__` 會拋出
`TypeError`。

以下是一個配置範例：

```python
from decimal import Decimal

from nautilus_trader.config import StrategyConfig
from nautilus_trader.model import Bar
from nautilus_trader.model import BarType
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import StrategyId
from nautilus_trader.trading import Strategy


# Configuration definition
class MyStrategyConfig(StrategyConfig):
    def __init__(
        self,
        *,
        instrument_id: InstrumentId,
        bar_type: BarType,
        trade_size: Decimal,
        fast_ema_period: int = 10,
        slow_ema_period: int = 20,
        **_kwargs,
    ) -> None:
        super().__init__()
        self.instrument_id = instrument_id
        self.bar_type = bar_type
        self.trade_size = trade_size
        self.fast_ema_period = fast_ema_period
        self.slow_ema_period = slow_ema_period


# Strategy definition
class MyStrategy(Strategy):
    def __init__(self, config: MyStrategyConfig) -> None:
        # Always initialize the parent Strategy class
        # After this, configuration is stored and available via `self.config`
        super().__init__(config)

        # Custom state variables
        self.time_started = None
        self.count_of_processed_bars: int = 0

    def on_start(self) -> None:
        self.time_started = self.clock.utc_now()  # Remember time, when strategy started
        self.subscribe_bars(
            self.config.bar_type
        )  # See how configuration data are exposed via `self.config`

    def on_bar(self, bar: Bar):
        self.count_of_processed_bars += 1  # Update count of processed bars


# Instantiate configuration with specific values. By setting:
#   - InstrumentId - we parameterize the instrument the strategy will trade.
#   - BarType - we parameterize bar-data, that strategy will trade.
#   - StrategyId - we name this instance, which also fixes its order ID tag.
config = MyStrategyConfig(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    bar_type=BarType.from_str("ETHUSDT-PERP.BINANCE-15-MINUTE-LAST-EXTERNAL"),
    trade_size=Decimal("1"),
    strategy_id=StrategyId("MyStrategy-001"),
)

# Pass configuration to our trading strategy.
strategy = MyStrategy(config=config)
```

透過 `self.config` 讀取配置，並將 runtime 狀態保存在 strategy 的直接屬性中。
這在兩者之間提供了清楚的分離：

- 配置資料（經由 `self.config` 存取）：
  - 包含定義 strategy 運作方式的初始設定。
  - 範例：`self.config.trade_size`、`self.config.instrument_id`

- strategy 狀態變數（作為直接屬性）：
  - 追蹤 strategy 的任何自訂狀態。
  - 範例：`self.time_started`、`self.count_of_processed_bars`

這種分離將初始設定與變動中的狀態分開，使程式碼更容易理解與維護。

:::note
雖然定義只交易單一金融商品（instrument）的 strategy 通常很合理，但單一 strategy 能處理的金融商品（instrument）數量僅受機器資源限制。
:::

### 認領外部委託（external order）

live adapter 可能回報某個 strategy 並未提交、且 NautilusTrader 尚未在本地觀察到的 venue 委託（order）。NautilusTrader 會將這些建立為外部委託（external order）並指派給 `EXTERNAL`
strategy——除非有一筆作用中認領，識別出另一個 strategy 是其擁有者。

設定 `external_order_instrument_ids`，列出該 strategy 打算認領外部委託（external order）、成交（fill）與物化（materialize）對帳（reconciliation）活動的金融商品（instrument）：

```python
from nautilus_trader.config import StrategyConfig
from nautilus_trader.model import InstrumentId


config = StrategyConfig(
    external_order_instrument_ids=[
        InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    ],
)
```

`external_order_instrument_ids` 是可序列化的配置意圖。live 節點註冊該 strategy 時，runtime 會將
此意圖物化（materialize）為共享快取中的作用中認領；每筆認領將一個 `InstrumentId` 指派給一個
`StrategyId`。

註冊在下列情況會失敗，且不改變作用中認領：

- 共享快取已被借用。
- 清單中有重複的金融商品（instrument）。
- 任何列出的金融商品（instrument）已有認領——包括同一 strategy 的認領。

註冊之後，可呼叫 `set_external_order_instrument_ids(...)` 取代該 strategy 完整的作用中認領集。
此方法：

- 保留清單中已由該 strategy 持有的認領。
- 釋放未列出的認領。
- 取得尚無擁有者的已列出金融商品（instrument）。

傳入空清單會釋放該 strategy 持有的每筆認領。若金融商品（instrument）重複出現或屬於另一個
strategy，呼叫會失敗，且作用中認領集保持不變。

認領集的變更只影響更新之後做出的所有權（ownership）決定，不會重新指派快取中既有的外部委託（external order）。

strategy 必須先註冊才能更新作用中認領，且共享快取已被借用時更新會失敗。對 Python strategy
而言，此方法改變的是作用中路由狀態；原始的 `strategy.config` 物件仍顯示建構時的意圖。

停止 strategy 會保留其作用中認領，讓它重新啟動時路由保持穩定；將 strategy 從其 trader 移除則
會釋放認領。快取重置也會保留它們。

:::warning
在 strategy 之間轉移金融商品（instrument）需要兩次呼叫：現任擁有者先釋放該金融商品（instrument），新的擁有者才能認領。此轉移跨 strategy 並非原子操作；在兩次呼叫之間處理的外部
回報沒有作用中認領，會被指派給 `EXTERNAL` strategy。
:::

執行與對帳（reconciliation）如何使用作用中認領，見[外部委託（external order）的建立](../../../docs/concepts/execution/reconciliation.md#external-order-creation)。

### GTD 到期管理

strategy 可以為有效時間（time-in-force）為 GTD（*Good 'till Date*）的委託（order）管理到期。
當交易所／經紀商不支援這種有效時間（time-in-force）選項，或基於任何原因你希望由 strategy 管理，這會很有用。

要使用此選項，在 `StrategyConfig` 傳入 `manage_gtd_expiry=True`。當提交有效時間（time-in-force）為
GTD 的委託（order）時，strategy 會自動啟動一個內部時間警示。內部 GTD 時間警示觸發後，該委託（order）會被取消（若尚未*關閉*（closed））。

啟動時，strategy 也會為快取中持有的未成交（fill） GTD 委託（order）重建警示，並取消到期時間已過的委託（order）。

取消請求被駁回（rejected）時，運行中的 strategy 會保留既有警示。對缺少到期警示的*未成交（fill）*
（open）或在途（inflight）GTD 委託（order）：

- 若到期時間已過，會立即重試取消。
- 否則，會還原到期警示。

此邏輯在 `on_order_cancel_rejected` 之前執行，因此立即重試可能在回呼（callback）執行前，就將
委託（order）帶回 `PENDING_CANCEL`。已停止的 strategy 在駁回（rejected）時既不還原警示、也不
重試取消。

某些 venue（如 Binance Futures）支援 GTD 有效時間（time-in-force），因此使用 `manage_gtd_expiry` 時，應為執行客戶端配置設 `use_gtd=False`，以避免衝突。

### 多重 strategy

若要以不同配置（例如交易不同金融商品（instrument））執行同一個 strategy 的多個實例，請給每個實例**唯一的 strategy ID 與委託（order）ID tag**。

系統必須能識別每個命令與事件屬於哪個 strategy。委託（order）ID tag 也讓產生的客戶端委託（order） ID（client order ID）在同一 trader 的不同 strategy 之間保持唯一。

> The system must be able to identify which strategy various commands and events belong to. The
> order ID tag also keeps generated client order IDs unique across strategies for the same trader.

#### 委託（order）ID tag

在每個配置上設定 `strategy_id`。runtime 從 strategy ID 最後一段連字號分隔的部分取得委託（order）ID
tag，因此 `MyStrategy-001` 與 `MyStrategy-002` 分別產生 tag `001` 與 `002`。

若同時提供 `order_id_tag`，會將該 tag 附加到 runtime strategy ID 之後，除非 ID 已以該 tag 結尾。
例如 `strategy_id=StrategyId("MyStrategy-PRIMARY")` 搭配 `order_id_tag="ABC"` 會註冊為
`MyStrategy-PRIMARY-ABC`。

未以 `strategy_id` 註冊的 strategy，其基底 ID 取自 strategy 型別名稱。`order_id_tag` 成為後綴，
因此 `MyStrategy` 搭配 `order_id_tag="ABC"` 會註冊為 `MyStrategy-ABC`；若無 tag，註冊時會指派
下一個數字 tag，從 `000` 開始。

由於 runtime 會從 strategy ID 最後一段連字號分隔的部分讀回 tag，`order_id_tag` 不能包含連字號。
`StrategyConfig(order_id_tag="A-B")` 會拋出 `ValueError`；子類別以該關鍵字建構時亦然。
不繼承自 `StrategyConfig` 的配置 class 則會把 tag 帶到註冊階段，註冊時拋出 `RuntimeError`。

trader ID 以相同方式攜帶 tag，其最後一段連字號分隔的部分會進入同樣的產生 ID。跨節點保持唯一的
要求見[設定 live 節點](../../../docs/how_to/configure_live_trading.md)。

:::note
平台內建安全措施。註冊重複的 strategy ID 會拋出 `RuntimeError`，指明該 strategy ID 已註冊；兩個不同 strategy ID 共用同一個委託（order）ID tag 時，也會拋出回報 tag 衝突的 `RuntimeError`。
:::

:::info Rust 實作
Rust 將 `StrategyConfig` 視為不可變的建構輸入。runtime `StrategyId` 攜帶委託（order）ID tag，與 Python 行為一致。這讓 actor 註冊、客戶端委託（order） ID（client order ID）產生、委託（order）清單（order list）ID 產生與部位（position）ID 產生，都透過 `strategy_id.get_tag()` 對齊。
:::

進一步細節見 [`StrategyId` API 參考](https://nautilustrader.io/docs/python-api-latest/model/identifiers.html)。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md 慣例）。
- 本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import，無 `nautilus_trader.model.*`／`nautilus_trader.common.*` 形式的 v1 殘留。
- 原文以斜體標示的委託（order）狀態形容詞（*closed*／*open*），譯文以「*關閉*（closed）／*未成交（fill）*（open）」呈現，與 B 詞「未成交（fill）委託（open order）」同族。
- 「市場退出（market exit）」與「時間警示」為本頁首度出現的功能詞，前者建議列入 glossary（見翻譯報告）；`market_exit()` 家族方法名依機械規則保留原文。
- 本版（對齊 `55c0e82053`）隨 EN 更新：`OrderBookDepth10` 型別更名為 `OrderBookDepth`；`StrategyConfig` 子類別改用「僅限關鍵字（keyword-only）引數＋`**_kwargs`＋不帶引數的 `super().__init__()`」新模式，舊版 `_CUSTOM_FIELDS` 元組／`__new__` pop 轉發模式已自原文移除；`ModifyOrder` 的路由行為亦改變——命令可送達對應的 `ExecutionAlgorithm`，由其拒絕仍在本地活躍（active local）的主委託（primary order）。
- 原文 market exit 流程的第 4 步在來源中編號誤植為「1.」（markdown 渲染仍為 4），譯文沿用 4；「日曆計時器（calendar timer）」「span 字串（span string）」「管理式停止（managed stop）」為本版新術語，待 glossary 收錄；「認領」「物化（materialize）」等外部委託（external order）語境譯詞沿用 reconciliation.md 既有譯法。
- Rust strategy 的完整撰寫流程（`nautilus_strategy!` 巨集（macro）等）見 [write_rust_strategy](../../../docs/how_to/write_rust_strategy.md)；本頁的 Rust 實作 admonition 僅摘要 `DataActorNative`／`StrategyNative` 的 native 存取差異。

## 相關指南

- [Actors](../../../docs/concepts/actors.md)：strategy 擴充的基底 class。
- [Events](../../../docs/concepts/events/)：事件型別與處理器（handler）派發。
- [Orders](../../../docs/concepts/orders/)：從 strategy 出發的委託（order）型別與管理。
- [Backtesting](../../../docs/concepts/backtesting/)：以歷史資料測試 strategy。
