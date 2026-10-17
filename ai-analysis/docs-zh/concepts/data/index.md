# 資料（Data）

> 原文：[docs/concepts/data/index.md](../../../../docs/concepts/data/index.md) · 最後對齊 `55c0e82053`
> EN blob: `164a830c414569bafa7021dcef8f73a0d11ae7aa`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data 群的大本營頁：十二種內建市場資料型別的總表（各型別另有專屬指南），加上所有跨型別共用概念——order book 的 L1/L2/L3 模態與 delta 旗標事件邊界、bar 聚合的規則中心（18 種聚合方法、`BarType` 字串語法、時間 bar 配置含時區覆寫與日曆邊界）、`ts_event`／`ts_init` 雙時間戳語意、資料載入（wrangler 與定點原始值），以及自訂資料與訊號。本頁仍是 bar 聚合的規則權威來源：聚合來源（INTERNAL/EXTERNAL）語意與 `BarType` 字串語法全在此定義。catalog 的寫入／查詢／整併／刪除細節已由 EN 拆往新頁 [docs/concepts/data/catalog.md](../../../../docs/concepts/data/catalog.md)（ZH 譯頁待建立，舊譯暫存本頁頁尾「待分流」小節）；資料遷移改由 `nautilus catalog migrate-parquet` CLI 承擔（見 EN [Migrate a Parquet catalog](../../../../docs/how_to/migrate_parquet_catalog.md)）。對 mosaic 數據鏈的意義：時間戳語意與 bar 型別選擇仍以本頁為第一手依據；catalog 寫入約束與 `BacktestDataConfig` 參數以 catalog.md 頁為準。

## 正文

NautilusTrader 支援細粒度的 order book 資料、quote、trade、bar、參考價格與自訂資料。本總覽連結各內建型別，並解釋橫跨回測（backtesting）、sandbox 與 live 環境共用的概念。

## 內建資料型別

每個主要內建市場資料型別都有專屬指南，說明其欄位、行為與建構方式。

| 資料型別                                      | 分類                  | 說明                                                 |
| --------------------------------------------- | --------------------- | ---------------------------------------------------- |
| [`OrderBookDelta`](../../../../docs/concepts/data/order_book_delta.md)       | Order book           | 單筆漸進式 order book 變更。                |
| [`OrderBookDeltas`](../../../../docs/concepts/data/order_book_deltas.md)     | Order book           | 一批相關的 order book deltas。                  |
| [`OrderBookDepth`](../../../../docs/concepts/data/order_book_depth.md)     | Order book           | 變動深度的買賣兩側快照。                     |
| [`QuoteTick`](../../../../docs/concepts/data/quote_tick.md)                  | 最佳報價層（top of book） | 最佳買賣價與量。                   |
| [`TradeTick`](../../../../docs/concepts/data/trade_tick.md)                  | Trades               | 單筆 venue 交易或撮合事件。                |
| [`Bar`](../../../../docs/concepts/data/bar.md)                               | 聚合          | 對應特定 `BarType` 的 OHLCV bar。                  |
| [`MarkPriceUpdate`](../../../../docs/concepts/data/mark_price_update.md)     | 衍生性商品參考 | 衍生性金融商品（instrument）的標記價格（mark price）。             |
| [`IndexPriceUpdate`](../../../../docs/concepts/data/index_price_update.md)   | 衍生性商品參考 | 衍生性市場所使用的指數價格（index price）。            |
| [`FundingRateUpdate`](../../../../docs/concepts/data/funding_rate_update.md) | 衍生性商品參考 | 資金費率（funding rate）與下一次資金費用（funding）的 metadata。              |
| [`OptionGreeks`](../../../../docs/concepts/data/option_greeks.md)            | 選擇權              | venue 提供的 Greeks 與隱含波動率（implied volatility）。        |
| [`InstrumentStatus`](../../../../docs/concepts/data/instrument_status.md)    | 金融商品（instrument）事件     | 交易、報價與停牌狀態變更。           |
| [`InstrumentClose`](../../../../docs/concepts/data/instrument_close.md)      | 金融商品（instrument）事件     | 收盤、結算或其他 venue 收盤價事件。 |

訊息匯流排（message bus）上可依主題（topic）定址的資料位於 `data` 根之下：

- live 串流使用 `data.<kind>...`。
- 資料 pipeline 使用 `data.pipeline.<kind>...`。

主題（topic）階層見 [Message Bus](../../../../docs/concepts/message_bus.md#topic-hierarchy)。

## Order books

一個 Rust `OrderBook` 在回測與即時交易（live trading）中維護單一金融商品（instrument）的狀態。NautilusTrader 支援以下 book 類型：

- `L3_MBO`：Level 3 market-by-order（MBO）資料，每個價位層以委託（order）ID 為鍵。
- `L2_MBP`：Level 2 market-by-price（MBP）資料，依價位層聚合。
- `L1_MBP`：Level 1 market-by-price（MBP）最佳報價層（top of book）資料，又稱 best bid and offer（BBO）。

quote、trade 與 bar 資料（`QuoteTick`、`TradeTick` 與 `Bar`）在回測中也能驅動 `L1_MBP` book。

### Delta 旗標與事件邊界

每個 `OrderBookDelta` 帶有 `flags` 欄位，以 `RecordFlag` 位元遮罩值向 `DataEngine` 標示事件邊界：

- `F_LAST`：標記邏輯事件群組的最後一筆 delta。啟用 `buffer_deltas` 時，`DataEngine` 會累積 delta，直到遇到 `F_LAST` 才發布給訂閱者。每個事件群組**必須**以設有 `F_LAST` 的 delta 結尾。`BacktestNode` 也會在此旗標處收批每個重放的 `OrderBookDeltas`。見 [order book delta 重放](../../../../docs/concepts/backtesting/apis-and-runs.md#order-book-delta-replay)。
- `F_SNAPSHOT`：標記屬於快照（而非漸進更新）的 delta。快照序列以 `Clear` 動作開始，其後跟著重建完整 book 狀態的 `Add` delta。快照的最後一筆 delta 同時設有 `F_SNAPSHOT | F_LAST`。

> Every event group **must** end with a delta that has `F_LAST` set.

:::warning[缺少 F_LAST 會讓受緩衝的消費者停滯]
事件群組最後一筆 delta 缺少 `F_LAST` 時，受緩衝的消費者會無限期累積 delta 而不發布。這一點同樣適用於漸進更新與快照，包括只發出單筆 `Clear` delta 的空 book 快照。
:::

## 金融商品（Instruments）

所有市場資料都隸屬於某個金融商品（instrument）。金融商品（instrument）定義提供身分、精度、價格最小變動單位（price increment）與數量最小變動單位（size increment）、限制、幣別與合約語意，這些讓資料變得有意義。

金融商品（instrument）的分類體系與各型別指南見 [Instruments](../../../../docs/concepts/instruments/)。

## Bar 與聚合

### Bar 簡介

**bar**——又稱 candle、candlestick 或 kline（皆指 K 線（candlestick），或稱蠟燭線）——摘要一段區間內的價格與成交（fill）量：

- 開盤價
- 最高價
- 最低價
- 收盤價
- 成交（fill）量（或以 tick 數作為成交（fill）量代理）

**聚合方法**（aggregation method）定義 NautilusTrader 如何將輸入資料分組成 bar。

### 資料聚合的目的

聚合將細粒度市場資料轉換為 bar，用以：

- 為技術指標與策略供應輸入。
- 對齊策略所需的時間解析度。
- 相較於高頻 order book 資料，降低儲存與處理成本。

### 聚合方法

NautilusTrader 支援以下聚合方法：

| 名稱               | 說明                                               | 分類    |
| :----------------- | :-------------------------------------------------- | :---------- |
| `TICK`             | tick 數量。                                          | 門檻   |
| `TICK_IMBALANCE`   | tick 的買賣失衡。                              | 門檻   |
| `TICK_RUNS`        | tick 的連續買賣走勢。                        | 資訊 |
| `VOLUME`           | 成交（fill）量。                                            | 門檻   |
| `VOLUME_IMBALANCE` | 成交（fill）量的買賣失衡。                      | 門檻   |
| `VOLUME_RUNS`      | 成交（fill）量的連續買賣走勢。                | 資訊 |
| `VALUE`            | 名目金額（notional）交易值，又稱 dollar bars。          | 門檻   |
| `VALUE_IMBALANCE`  | 名目金額（notional）交易值的買賣失衡。               | 門檻   |
| `VALUE_RUNS`       | 名目金額（notional）交易值的連續買賣走勢。         | 資訊 |
| `RENKO`            | 固定價格變動，磚大小以 tick 計。 | 價格       |
| `MILLISECOND`      | 毫秒粒度的時間區間。              | 時間        |
| `SECOND`           | 秒粒度的時間區間。              | 時間        |
| `MINUTE`           | 分鐘粒度的時間區間。              | 時間        |
| `HOUR`             | 小時粒度的時間區間。              | 時間        |
| `DAY`              | 日粒度的時間區間。              | 時間        |
| `WEEK`             | 週粒度的時間區間。              | 時間        |
| `MONTH`            | 月粒度的時間區間。              | 時間        |
| `YEAR`             | 年粒度的時間區間。              | 時間        |

門檻、資訊與時間等分類對應 `BarSpecification` 的判斷述詞（predicate）。`RENKO` 由價格驅動，沒有對應的判斷述詞（predicate）。下方更廣義的資訊驅動概念同時涵蓋失衡 bar（imbalance bars）與連續 bar（runs bars）兩個家族。

### 資訊驅動 bar

資訊驅動 bar 依市場活躍程度調整取樣頻率，而非使用固定區間。它們以**主動方（aggressor side）**概念（交易發起者是買方還是賣方）為基礎，分為兩個家族：**失衡（imbalance）**與**連續（runs）**。

**失衡 bar（imbalance bars）**在買賣**淨**活動的絕對值達到設定的步長時收盤。每筆交易貢獻一個帶符號的值：買方發起的交易為正，賣方發起的交易為負。方向相反的交易會互相抵銷，因此這類 bar 在均衡市場中形成較慢、在趨勢行情中形成較快。

**連續 bar（runs bars）**在來自同一主動方（aggressor side）的**連續**活動達到門檻時收盤。它們會在主動方（aggressor side）改變時重置計數器，因此對持續的單邊壓力敏感，而非對淨失衡敏感。

兩個家族依衡量對象各有三種變體：

| 變體 | 失衡          | 連續          | 衡量內容              |
| :------ | :----------------- | :------------ | :---------------------------- |
| Tick    | `TICK_IMBALANCE`   | `TICK_RUNS`   | 交易筆數。             |
| Volume  | `VOLUME_IMBALANCE` | `VOLUME_RUNS` | 交易數量。              |
| Value   | `VALUE_IMBALANCE`  | `VALUE_RUNS`  | 價格乘以數量。 |

資訊驅動 bar 需要 `TradeTick` 資料，因為它們需要 `aggressor_side` 欄位來分類每筆交易。它們無法僅從 `QuoteTick` 資料聚合而成。

### 聚合的輸入類型

NautilusTrader 支援三種聚合輸入：

| 輸入         | 結果                                    | 價格類型             | 語法要求  |
| ------------- | ----------------------------------------- | ---------------------- | ------------------- |
| `TradeTick`   | trade 轉 bar 聚合。                 | `LAST`                 | 不可有 `@` 來源。      |
| `QuoteTick`   | quote 轉 bar 聚合。                 | `BID`、`ASK` 或 `MID` | 不可有 `@` 來源。      |
| 更小的 `Bar` | bar 轉 bar 聚合為更大的 bar。 | 目標 bar 價格類型。 | 來源接在 `@` 之後。 |

### Bar 類型

`BarType` 由以下要素識別一個 bar：

- **金融商品（instrument）ID**（`InstrumentId`）：bar 對應的金融商品（instrument）。
- **Bar 規格**（`BarSpecification`）：
  - `step`：區間或頻率。
  - `aggregation`：聚合方法。
  - `price_type`：價格基準，如 bid、ask、mid 或 last。
- **聚合來源**（`AggregationSource`）：bar 由 NautilusTrader 聚合，或由外部 venue／資料供應商聚合。

Rust/PyO3 的 `BarSpecification` 會驗證固定子單位的時間聚合，讓 bar 與其母時鐘或日曆單位精準對齊：

- `MILLISECOND` 步長必須整除 1000 且小於 1000。
- `SECOND` 與 `MINUTE` 步長必須整除 60 且小於 60。
- `HOUR` 步長必須整除 24 且小於 24。
- `MONTH` 步長必須整除 12 且可等於 12。

除 `12-MONTH` 外，當步長等於母單位時請改用上一級聚合，例如用 `1-HOUR` 而非 `60-MINUTE`。

在此模型中，`DAY`、`WEEK`、`YEAR`、門檻、資訊驅動與 `RENKO` bar 不受此固定子單位規則限制。時間聚合還必須可轉換為 duration 與奈秒區間，因此超大的 `DAY`、`WEEK` 或 `YEAR` 步長會被拒絕。

bar 類型也可分為*標準*（standard）與*複合*（composite）兩類：

- **標準**：由細粒度市場資料（如 quote tick 或 trade tick）生成。
- **複合**：由更細粒度的 bar 類型衍生，例如由 1 分鐘 bar 聚合成的 5 分鐘 bar。

### 聚合來源

bar 資料聚合可為*內部*（internal）或*外部*（external）：

- `INTERNAL`：NautilusTrader 聚合此 bar。
- `EXTERNAL`：由 venue 或資料供應商聚合此 bar。

對 bar 轉 bar 聚合而言，目標恆為 `INTERNAL`；來源可為 `INTERNAL` 或 `EXTERNAL`。

### 以字串語法定義 bar 類型

#### 標準 bar

以下列語法定義標準 bar 類型：

`{instrument_id}-{step}-{aggregation}-{price_type}-{INTERNAL | EXTERNAL}`

此範例定義由 NautilusTrader 本地聚合的 5 分鐘 AAPL trade bar：

```python
bar_type = BarType.from_str("AAPL.XNAS-5-MINUTE-LAST-INTERNAL")
```

#### 複合 bar

以下列語法定義複合 bar 類型：

`{instrument_id}-{step}-{aggregation}-{price_type}-INTERNAL@{step}-{aggregation}-{INTERNAL | EXTERNAL}`

- 衍生 bar 類型必須使用 `INTERNAL` 聚合來源（因為 bar 正是這樣聚合出來的）。
- 取樣 bar 類型必須比衍生 bar 類型更細粒度。
- 取樣的金融商品（instrument）ID 推定為與衍生 bar 類型相同。
- 複合 bar 可以**從** `INTERNAL` 或 `EXTERNAL` 聚合來源聚合而成。

此範例定義由外部 1 分鐘 bar 聚合而成的內部 5 分鐘 AAPL trade bar：

```python
bar_type = BarType.from_str("AAPL.XNAS-5-MINUTE-LAST-INTERNAL@1-MINUTE-EXTERNAL")
```

### 聚合語法範例

`BarType` 字串格式同時編碼目標 bar 類型與（可選的）來源資料型別：

```text
{instrument_id}-{step}-{aggregation}-{price_type}-{source}@{step}-{aggregation}-{source}
```

`@` 之後的部分僅適用於 bar 轉 bar 聚合：

- **無 `@`**：`LAST` 由 `TradeTick` 物件聚合，`BID`、`ASK` 或 `MID` 由 `QuoteTick` 物件聚合。
- **有 `@`**：由指定來源型別的既有 `Bar` 物件聚合。

#### Trade 轉 bar 範例

```python
def on_start(self) -> None:
    # LAST selects TradeTick data as the source
    bar_type = BarType.from_str("6EH4.XCME-50-VOLUME-LAST-INTERNAL")
    start = self.clock.utc_now() - timedelta(days=30)

    # Deliver historical bars to on_historical_bars
    self.request_bars(bar_type, start=start)

    # Deliver live bars to on_bar
    self.subscribe_bars(bar_type)
```

#### Quote 轉 bar 範例

```python
def on_start(self) -> None:
    # Create 1-minute bars from QuoteTick ask prices
    bar_type_ask = BarType.from_str("6EH4.XCME-1-MINUTE-ASK-INTERNAL")

    # Create 1-minute bars from QuoteTick bid prices
    bar_type_bid = BarType.from_str("6EH4.XCME-1-MINUTE-BID-INTERNAL")

    # Create 1-minute bars from QuoteTick mid prices
    bar_type_mid = BarType.from_str("6EH4.XCME-1-MINUTE-MID-INTERNAL")
    start = self.clock.utc_now() - timedelta(days=30)

    self.request_bars(bar_type_ask, start=start)
    self.subscribe_bars(bar_type_ask)
```

#### Bar 轉 bar 範例

```python
def on_start(self) -> None:
    # Create 5-minute bars from 1-minute Bar objects
    # Format: target_bar_type@source_bar_type
    # The price type appears only on the target side
    bar_type = BarType.from_str("6EH4.XCME-5-MINUTE-LAST-INTERNAL@1-MINUTE-EXTERNAL")
    start = self.clock.utc_now() - timedelta(days=30)

    self.request_bars(bar_type, start=start)

    # Deliver live updates to on_bar
    self.subscribe_bars(bar_type)
```

#### 進階 bar 轉 bar 範例

從 NautilusTrader 已聚合的 bar 建立更長的聚合鏈：

```python
# Create 1-minute bars from TradeTick objects
primary_bar_type = BarType.from_str("6EH4.XCME-1-MINUTE-LAST-INTERNAL")

# Create 5-minute bars from the 1-minute bars
intermediate_bar_type = BarType.from_str("6EH4.XCME-5-MINUTE-LAST-INTERNAL@1-MINUTE-INTERNAL")

# Create hourly bars from the 5-minute bars
hourly_bar_type = BarType.from_str("6EH4.XCME-1-HOUR-LAST-INTERNAL@5-MINUTE-INTERNAL")
```

### 操作 bar：請求 vs. 訂閱

NautilusTrader 提供兩種操作 bar 的方法：

| 方法             | 用途                 | 交付處理器（handler）       |
| ------------------ | ----------------------- | ---------------------- |
| `request_bars()`   | 擷取歷史 bar。  | `on_historical_bars()` |
| `subscribe_bars()` | 訂閱 live bar。 | `on_bar()`             |

`subscribe_bars()` 預期 `BarType` 對應的金融商品（instrument）已存在於快取。其他 live 市場資料訂閱也有相同前置條件。

典型工作流程中這兩個方法搭配使用：

1. `request_bars()` 載入歷史資料以初始化指標或策略狀態。
1. `subscribe_bars()` 以 live bar 接續資料流。

請求會回傳關聯 ID（correlation ID）。歷史資料以 `Sequence[Bar]` 形式經 `on_historical_bars()` 送達。live 資料經 `on_bar()` 一次一個 bar 送達。

```python
from collections.abc import Sequence


def on_start(self) -> None:
    bar_type = BarType.from_str("6EH4.XCME-5-MINUTE-LAST-INTERNAL")
    start = self.clock.utc_now() - timedelta(days=30)

    # Register indicators before requesting history
    self.register_indicator_for_bars(bar_type, self.my_indicator)

    self.request_bars(bar_type, start=start)
    self.subscribe_bars(bar_type)


def on_historical_bars(self, bars: Sequence[Bar]) -> None:
    for bar in bars:
        self.log.info(f"Historical bar: {bar}")


def on_bar(self, bar):
    # Process individual bars from subscribe_bars()
    pass
```

### 請求資料前註冊指標

在請求歷史資料之前先註冊指標，指標才能收到那些更新。

> Register indicators before requesting historical data so they receive those updates.

```python
start = self.clock.utc_now() - timedelta(days=30)

# Correct order
self.register_indicator_for_bars(bar_type, self.ema)
self.request_bars(bar_type, start=start)

# Incorrect order: the indicator misses historical updates
self.request_bars(bar_type, start=start)
self.register_indicator_for_bars(bar_type, self.ema)
```

### 效能考量

bar 聚合器以定點 `Price` 型別追蹤 OHLC 價格。聚合方法決定每次更新的額外工作：

- **時間 bar**：每次更新累積 OHLCV 狀態，並以計時器發出 bar。
- **門檻 bar**：tick、volume、value bar 每次更新增加一次計數器或累加器檢查。當單筆大交易超過剩餘門檻時，volume 與 value bar 可能把該交易拆分到多個 bar。
- **資訊驅動 bar**：失衡 bar（imbalance bars）與連續 bar（runs bars）追蹤主動方（aggressor side）與帶符號的累加。
- **Renko bar**：由價格驅動，單次大幅價格變動可發出多個 bar。
- **複合 bar**：處理已聚合的來源 bar，而非每個底層 tick。

### 時間 bar 配置

`DataEngineConfig` 控制時間 bar 行為。以下選項適用於從毫秒到年的所有時間聚合：

| 選項                              | 型別                        | 預設     | 說明                                                                                                                                                  |
| :-------------------------------- | :-------------------------- | :---------- | :-----------------------------------------------------------------------------------------------------------------------------------------------------------|
| `time_bars_interval_type`           | `BarIntervalType` 或 `str`  | `LEFT_OPEN` | `LEFT_OPEN`：起點排除、終點包含。`RIGHT_OPEN`：起點包含、終點排除。Python 建構子另接受 `"left-open"` 與 `"right-open"`。 |
| `time_bars_timestamp_on_close`      | `bool`                      | `True`      | `True` 時 `ts_event` 為 bar 收盤時間；`False` 時為 bar 開盤時間。                                                                |
| `time_bars_skip_first_non_full_bar` | `bool`                      | `False`     | 聚合在區間中途開始時跳過發出該 bar，避免啟動時出現不完整 bar。                                                                  |
| `time_bars_build_with_no_updates`   | `bool`                      | `True`      | `True` 時，即使區間內沒有任何市場更新仍會發出 bar。                                                                         |
| `time_bars_origin_offset`           | `dict[BarAggregation, int]` | `{}`        | 將聚合類型映射到奈秒偏移，平移 bar 對齊。                                                                                       |
| `time_bars_build_delay`             | `int`                       | `0`         | 建立 bar 前的延遲（微秒）。在回測中有用，確保 bar 邊界時間戳上的資料在計時器觸發前先被處理。              |
| `time_bars_time_zone`               | `str` 或 `None`             | `None`      | 日與更長日曆邊界使用的 IANA 時區，預設為 UTC。                                                                            |

例如 `BarAggregation.DAY` 設 `34_200_000_000_000` 奈秒偏移，可將日 bar 邊界對齊到 09:30 UTC。

```python
from nautilus_trader.config import DataEngineConfig

config = DataEngineConfig(
    time_bars_timestamp_on_close=True,
    time_bars_build_with_no_updates=False,
    time_bars_skip_first_non_full_bar=True,
)
```

設定 `time_bars_time_zone` 可讓日、週、月與年 bar 對齊本地日曆。例如下列配置讓日 bar 在紐約時間 09:30 收盤，且跨日光節約時間（daylight saving time，DST）變更保持一致：

```python
from nautilus_trader.config import DataEngineConfig
from nautilus_trader.model import BarAggregation

config = DataEngineConfig(
    time_bars_time_zone="America/New_York",
    time_bars_origin_offset={BarAggregation.DAY: 34_200_000_000_000},
)
```

#### 時區覆寫

對內部聚合的 bar，可透過請求或訂閱參數覆寫引擎已設定的時區：

- 訂閱時傳 `params={"time_zone": "UTC"}`。
- 歷史聚合請求時，在 `"bar_types"` 請求參數旁附帶 `"time_zone"`。

明確指定 `"UTC"` 會覆寫非 UTC 的配置。共用同一 live bar 類型的訂閱必須使用相同時區。帶 `"update_subscriptions": True` 的歷史請求也會共用該實例，因此指定不同時區會被拒絕。獨立的請求聚合器可使用其他時區。

#### 日曆邊界

origin 偏移套用於 DST 解析前的名目本地邊界：

- **DST 空隙**：落在空隙內的邊界向前平移該空隙的長度。
- **重複邊界**：重複出現的邊界使用其第一次出現。
- **月末鉗制（clamp）**：只有受影響的邊界會被鉗制，後續月份保持名目 origin。

建立延遲會在每個解析完成的邊界之後加上經過的微秒數。bar 時間戳保持 UTC UNIX 奈秒，且短於一天的期間保持 UTC 對齊。這些日曆邊界不含交易所交易時段、假日或提早收盤。

## 時間戳

許多市場資料、委託（order）與事件物件帶有兩個時間戳：

- `ts_event`：事件發生時的 UNIX 奈秒時間戳。
- `ts_init`：NautilusTrader 初始化物件時的 UNIX 奈秒時間戳。

### 典型含義

| 事件型別        | `ts_event`                             | `ts_init`                                        |
| ----------------- | -------------------------------------- | ------------------------------------------------ |
| `TradeTick`       | venue 端的交易時間。               | 本地物件初始化時間。                |
| `QuoteTick`       | venue 端的報價時間。               | 本地物件初始化時間。                |
| `OrderBookDelta`  | venue 端的 book 更新時間。         | 本地物件初始化時間。                |
| `Bar`             | 配置指定的 bar 開盤或收盤邊界。 | 本地聚合或物件初始化時間。 |
| `DefiData`        | 區塊或流動池事件時間。              | 來自鏈上資料的物件初始化時間。  |
| `OrderFilled`     | venue 端的成交（fill）時間。                | 本地成交（fill）事件初始化時間。            |
| `OrderCanceled`   | venue 端的取消時間。        | 本地取消事件初始化時間。    |
| 自訂新聞事件 | 發布時間。                      | 本地物件初始化時間。                |
| 自訂事件      | 由自訂事件定義的時間。      | 本地物件初始化時間。                |

:::note
`ts_init` 是初始化時間，不一定是接收時間。命令與內部生成的事件也使用它，即使 NautilusTrader 並非從外部來源接收它們。
:::

> `ts_init` means initialization time, not always receipt time.

### 延遲分析

差值 `ts_init - ts_event` 只有在產生兩個時間戳的時鐘已同步時，才衡量觀察到的延遲。否則結果還包含時鐘偏移，無法單獨代表系統延遲。

> The difference `ts_init - ts_event` measures observed delay only when the clocks that produced both timestamps are synchronized.

### 依環境而異的行為

#### 回測環境

- 資料以穩定排序依 `ts_init` 排序。
- DeFi 資料（`DefiData`）在 `ts_init` 相同時以鏈上位置（區塊編號、交易索引、日誌索引）打破平手，讓同一區塊的事件依標準鏈序重放。
- 此排序讓回測具有確定性的重放。

#### 即時交易（live trading）環境

即時交易（live trading）在資料到達時即行處理。對 venue 端來源的資料，`ts_event` 記錄外部事件時間，`ts_init` 通常記錄接收後的本地物件初始化。

### 其他備註與考量

- 對來自外部來源的資料，`ts_init` 通常是本地接收或正規化時間。時鐘偏移意味著它不保證大於或等於 `ts_event`。
- 對 NautilusTrader 內部建立的資料，`ts_init` 與 `ts_event` 可以相同。
- 有些帶 `ts_init` 的型別沒有 `ts_event`，原因如下：
  - 物件初始化與事件本身同時發生。
  - 外部事件時間的概念不適用。

#### 已持久化的資料

`ts_init` 欄位保留原始初始化時間戳。對 venue 資料，這通常是接收時間；對內部建立的資料，則是該物件的建立時間。

## 資料流

從 `DataEngine` 開始，資料在每個[環境情境（environment context）](../../../../docs/concepts/architecture.md#environment-contexts)——backtest、sandbox 與 live——都走同一條路徑。進入路徑則有所不同：

- live 與 sandbox 模式中，venue adapter 建立正規化資料物件並經 channel 送出。
- 回測中，引擎直接餵入資料。

在每個環境中，`DataEngine` 都會將可快取型別存入 `Cache`，並在 `MessageBus` 上發布資料給已訂閱的處理器（handler）。逐步追蹤與時序圖見 [Data flow: life of a quote tick](../../../../docs/concepts/architecture.md#data-flow-life-of-a-quote-tick)。

定義並發布其他資料型別見[自訂資料](../../../../docs/concepts/data/index.md#custom-data)。

## 載入資料

將外部記錄轉換為 NautilusTrader model 物件後，再加入回測或寫入 catalog。轉換路徑取決於來源：

- 當 repository 有提供該來源格式的 adapter loader 時，使用它。
- 從正規化資料列或 DataFrame 出發時，直接建構目標 model 型別。
- 對已遵循 NautilusTrader schema 的 Arrow IPC 串流，使用 PyO3 data wrangler。

### 資料載入器

資料載入器針對特定來源格式。例如 Binance order book CSV 資料就不同於 [Databento Binary Encoding（DBN）](https://databento.com/docs/knowledge-base/new-users/dbn-encoding/getting-started-with-dbn)。

`load_binance_order_book_deltas(...)` 將 Binance depth CSV 檔讀入正規化 DataFrame。再以金融商品（instrument）的價格與數量精度將這些資料列轉換為 `OrderBookDelta` 物件。完整的 catalog 與回測工作流程見[教學](../../../../docs/tutorials/)。

### Arrow IPC wrangler

PyO3 persistence 模組為 schema 相容的 Arrow IPC 串流提供以下 wrangler：

| Wrangler                       | 建構身分               | 回傳型別              |
| ------------------------------ | ---------------------------------- | ------------------------ |
| `OrderBookDeltaDataWrangler`   | 金融商品（instrument）ID 與兩種精度。 | `list[OrderBookDelta]`   |
| `OrderBookDepthDataWrangler` | 金融商品（instrument）ID 與兩種精度。 | `list[OrderBookDepth]` |
| `QuoteTickDataWrangler`        | 金融商品（instrument）ID 與兩種精度。 | `list[QuoteTick]`        |
| `TradeTickDataWrangler`        | 金融商品（instrument）ID 與兩種精度。 | `list[TradeTick]`        |
| `BarDataWrangler`              | bar 類型與兩種精度。      | `list[Bar]`              |

每個建構子接受字串形式的身分，其後為 `price_precision` 與 `size_precision`。將完整的 Arrow IPC 串流以 `bytes` 傳給 `process_record_batch_bytes(...)`。

### 定點精度與原始值

NautilusTrader 對 `Price` 與 `Quantity` 使用定點算術。原始值必須與其宣告精度的 scale 相符。

#### 原始值要求

以 `from_raw()` 建構 `Price` 或 `Quantity` 時，原始值須來自：

- 既有值的 `.raw` 欄位，如 `price.raw`。
- NautilusTrader 的定點轉換函式。

對來自現行 Arrow 欄位的 decimal 值，請使用 `Price.from_decimal` 或 `Quantity.from_decimal`，而非 `from_raw()`。

:::warning[未驗證的原始值]
精度低於 `FIXED_PRECISION` 時，原始值必須可被 `10^(FIXED_PRECISION - precision)` 整除。目前建構不會拒絕無效倍數，可能產生錯誤值。
:::

目前 catalog 的定點市場資料價格與數量欄位使用 `Decimal128(38, 16)`。其解碼值為 decimal；其物理 mantissa 使用儲存 scale，可能不同於 model 的原始整數 scale。`from_raw()` 僅用於已以現行 model scale 編碼的整數。

#### 舊版原始值修正

較舊的 catalog 寫入器以 `int(value * FIXED_SCALAR)` 計算原始值，可能引入浮點誤差。明確遷移會將受影響的價格與數量值修正到其精度最近的有效 scale 倍數，哨兵值（sentinel）則保持不變。這些 catalog 在執行時查詢前必須先完成明確遷移。修正會在 Arrow 解碼時增加少量工作。

### 轉換 pipeline

1. 來源專屬的 loader 讀取原始資料。
1. 轉換步驟正規化欄位名稱、時間戳、enum 與精度。
1. model 建構子驗證並建立 NautilusTrader 資料物件。
1. 應用程式將這些物件傳給回測或 catalog 寫入器。

```mermaid
flowchart LR
    raw["Raw source data"]
    loader["Source loader"]
    normalize["Normalize fields and precision"]
    model["NautilusTrader model objects"]
    consumer["Backtest or catalog"]

    raw --> loader
    loader --> normalize
    normalize --> model
    model --> consumer
```

轉換必須保留精確的價格與數量值。請以 decimal 或字串輸入建構 `Price` 與 `Quantity`，而非讓離散值經過二進位浮點。

> The conversion must preserve exact price and quantity values. Build `Price` and `Quantity` from decimal or string input rather than routing discrete values through binary floating point.

## 資料目錄（data catalog）

資料目錄（data catalog）以 [Parquet](https://parquet.apache.org) 檔案儲存 NautilusTrader 資料，供回測、即時交易（live trading）與研究使用。初始化、儲存選項、寫入、查詢與檔案操作見 [data catalog 指南](../../../../docs/concepts/data/catalog.md)。

## 資料遷移

`nautilus_model` crate 定義內部資料格式。NautilusTrader 將這些 model 序列化為 Arrow record batch 並儲存在 Parquet 檔案中。

使用 `nautilus catalog migrate-parquet` 可將以較舊 schema 或[精度模式（precision mode）](../../../../docs/getting_started/installation.md#precision-mode)寫入的 catalog 重寫為現行 Arrow 格式。dry run、遠端儲存選項與遷移報告見 [Migrate a Parquet catalog](../../../../docs/how_to/migrate_parquet_catalog.md)。

## 自訂資料

自訂 payload 以 `DataType` 作為身分與路由、以 `CustomData` 作為共用包裝器（wrapper）：

- **Python payload**：純 Python payload 可免註冊使用 fallback 包裝器（wrapper）進行同進程路由。每個以 `CustomData` 包裝的 Python payload（包括未註冊的同進程 payload）都必須以 UNIX 奈秒時間戳暴露 `ts_event` 與 `ts_init`。
- **註冊**：從 JSON 重構型別、或使用 Arrow、Parquet 或 Feather 持久化之前，必須先註冊該型別。
- **Rust payload**：同 binary 的 Rust 型別可註冊原生處理器（handler）；僅 live 使用的 Rust 型別可省略 Arrow 支援。

登錄表（registry）、包裝器（wrapper）與持久化架構見[自訂資料](../../../../docs/concepts/custom_data.md)。

### 純 Python catalog 範例

與 catalog 搭配使用的 Python class 供應時間戳、JSON 回呼（callback）、Arrow schema 與 Arrow batch 回呼（callback）。`@customdataclass` 會從 class annotations 生成序列化方法與 schema，並供應 `ts_event` 與 `ts_init`——建構時直接傳入即可，無須宣告為 dataclass 欄位。

在啟動時註冊一次：

```python
from nautilus_trader.model import CustomData
from nautilus_trader.model import DataType
from nautilus_trader.model import NautilusDataType
from nautilus_trader.model import register_custom_data_class
from nautilus_trader.model.custom import customdataclass
from nautilus_trader.persistence import ParquetDataCatalog


@customdataclass()
class MarketTickPython:
    symbol: str = ""
    price: float = 0.0
    volume: int = 0


register_custom_data_class(MarketTickPython)

catalog = ParquetDataCatalog("/path/to/catalog")
data_type = DataType("MarketTickPython", metadata={"exchange": "NASDAQ"})
wrapped = [
    CustomData(
        data_type,
        MarketTickPython(ts_event=1, ts_init=1, symbol="AAPL", price=150.5, volume=1000),
    ),
]

catalog.write_custom_data(wrapped)
result = catalog.query_custom_data(NautilusDataType.Custom("MarketTickPython"))
ticks = [item.data for item in result]
```

手寫的 class 可自行供應相同介面：`ts_event` 與 `ts_init`、`type_name_static()`、`to_json()`、`from_json()`、`encode_record_batch_py()` 與 `decode_record_batch_py()`。

**Arrow schema 要求**：

- 註冊時從 `_schema` class 屬性讀取 schema，若無則退回 `arrow_schema_py()` class 方法。`encode_record_batch_py` 產生的 batch 必須與該 schema 相符。
- schema 必須包含 `ts_init`，catalog 以此做時間過濾。
- 任何 `ts_event` 或 `ts_init` 欄位都必須使用 `timestamp("ns", tz="UTC")`。

若 `ts_init` 缺失或任一時間戳欄位型別錯誤，`write_custom_data` 會直接報錯，而不是寫出無法查詢的檔案。

先前以整數時間戳寫入的檔案，請使用 `nautilus catalog migrate-parquet` 轉換。自訂寫入必須依 `ts_init` 升序。

`BacktestDataConfig` 接受內建 catalog 資料型別，不接受任意自訂型別。要重放查詢所得的 `CustomData` 包裝器（wrapper），請直接將其加入已配置的 `BacktestEngine`：

```python
engine.add_data(result)
```

`BacktestEngine.add_data` 預設依 `ts_init` 排序。只有在輸入已處於所需重放順序時才傳 `sort=False`。

### 發布與訂閱

actor 與 strategy 發布並接收 `CustomData` 包裝器（wrapper）：

```python
from nautilus_trader.model import CustomData
from nautilus_trader.model import DataType


data_type = DataType("MarketTickPython", metadata={"exchange": "NASDAQ"})
custom = CustomData(data_type, MarketTickPython(ts_event=1, ts_init=1))
self.subscribe_data(data_type)
self.publish_data(data_type, custom)


def on_data(self, data: CustomData) -> None:
    if data.data_type == data_type:
        tick = data.data
```

`publish_data` 從其 `data_type` 引數（含該引數的 metadata）推導訊息匯流排（message bus）主題（topic）。此引數可覆寫 `CustomData` 包裝器（wrapper）自身的 `data_type`；除非刻意覆寫，兩者請使用相同值。

`on_data` 會收到所有已訂閱的自訂資料，因此使用 `.data` 前先檢查 `data_type`。

對 `subscribe_data`：

- 不給 `client_id` 時，只安裝本地訊息匯流排（message bus）訂閱。
- 提供 `client_id` 時，還會向該資料 client 發送訂閱請求。

### `Cache` 儲存

泛用 `Cache` 以應用程式定義的鍵儲存序列化位元組。註冊 payload 型別後，actor 或 strategy 可完整往返（round-trip）整個 `CustomData` 包裝器（wrapper）：

```python
cache_key = "market_tick:AAPL"
self.cache.add(cache_key, custom.to_json_bytes())

cached = self.cache.get(cache_key)
if cached is not None:
    restored = CustomData.from_json_bytes(cached)
```

### 發布與接收訊號資料

**訊號**是一種具名的自訂資料訊息，其 Python 值會被轉為字串。在 actor 或 strategy 中發布與訂閱：

```python
self.subscribe_signal("signal_name")
self.publish_signal("signal_name", value, ts_event)


def on_signal(self, signal):
    print("Signal", signal)
```

`ts_event` 為零時，`publish_signal` 使用當前時鐘時間。訊號訊息內部使用自訂資料 pipeline，`subscribe_signal` 則將其分發到 `on_signal`。

## 相關指南

- [自訂資料](../../../../docs/concepts/custom_data.md)：執行時註冊、包裝器（wrapper）、路由與持久化。
- [金融商品（Instruments）](../../../../docs/concepts/instruments/)：資料所引用的金融商品（instrument）。
- [選擇權](../../../../docs/concepts/options.md)：選擇權金融商品（instrument）、鏈訂閱與履約價（strike）過濾。
- [Greeks](../../../../docs/concepts/greeks.md)：venue 提供與本地計算的選擇權 Greeks。
- [Cache](../../../../docs/concepts/cache.md)：資料儲存與讀取。
- [Adapters](../../../../docs/concepts/adapters.md)：資料來源與連線。

## 譯註

- 聚合方法表（18 種）與 overview.md 的 bar 聚合清單同源——afml ch2 的 bars 家族（imbalance/runs/value/dollar bars）在 NT 引擎層有直接對應。資訊驅動 bar 硬性依賴 `TradeTick.aggressor_side`（主動方（aggressor side）分類），僅有 quote 資料時無法使用這些聚合。
- 時間 bar 的 `ts_event` 預設為收盤時間（`time_bars_timestamp_on_close=True`）；以開盤時間戳的外部資料未換算時，完整 bar 會提早在回測可見，造成前視（look-ahead）污染——與 bar-execution.md 譯註同一慣例的規則來源。新增的 `time_bars_time_zone` 讓日曆邊界先以名目本地時間解析再處理 DST（空隙前移、重複取首現、月末鉗制），bar 時間戳仍為 UTC 奈秒；共用 live bar 類型的訂閱必須同時區，帶 `update_subscriptions` 的歷史請求亦然。
- `F_LAST` 硬規則對自建 order book 重放流程直接相關：每個事件群組（含空 book 快照——只發出單筆 `Clear` delta）都必須以 `F_LAST` 收尾，否則啟用 `buffer_deltas` 的消費者會無限期累積不發布（飢餓、無錯誤訊號）；`BacktestNode` 重放 `OrderBookDeltas` 時也以 `F_LAST` 作為每批的收批邊界。
- catalog 細節已拆往 EN 新頁 `docs/concepts/data/catalog.md`（ZH 譯頁待建立）：本頁 rc7 前的 catalog 各節譯文暫存於下方「待分流」，其硬約束（單次呼叫單一身分＋`ts_init` 升序＋重疊保護 `OSError`＋檔名承載時間戳範圍）待搬移時併入該頁。
- 定點原始值陷阱：`from_raw()` 的整除性錯誤「不會被拒絕、但值會錯」；現行 catalog 欄位為 `Decimal128(38, 16)`，decimal 值應走 `Price.from_decimal`／`Quantity.from_decimal`。舊 catalog（`int(value * FIXED_SCALAR)` 浮點誤差）的處置已反轉——須先以 `nautilus catalog migrate-parquet` 明確遷移才能執行時查詢（rc7 前文件為 Arrow 解碼自動修正、免遷移可讀）。
- 自訂資料範例改用 `@customdataclass()`：序列化方法與 schema 由 class annotations 生成，`ts_event`／`ts_init` 欄位須為 `timestamp("ns", tz="UTC")`，否則 `write_custom_data` 直接報錯；舊整數時間戳檔案同樣走 `nautilus catalog migrate-parquet` 遷移。

## 待分流

> **EN 去向**：本頁 rc7 前的「資料目錄（data catalog）」完整內容已由 EN 搬移至新頁 [docs/concepts/data/catalog.md](../../../../docs/concepts/data/catalog.md)（ZH 譯頁待 W2b 建立）。以下既有譯文暫存不刪；搬移時必須以當時 EN 為準重對齊——EN 搬移時同步改寫（`OrderBookDepth10`→`OrderBookDepth` 型別改名、`delete_data_range(...)` 改收 `NautilusDataType`、`LiveNodeConfig` 新增 `streaming` 欄位、暫存譯文稱「並未為 `BacktestNode` 提供 `StreamingConfig`」——現行 EN 已明載 `StreamingConfig(writer_path=..., catalog=DataCatalogConfig(...))` 存在（否定反轉，搬移時須改寫）、暫存範例 `data_type="QuoteTick"` 字串形——現行 EN 已改收 `NautilusDataType` 列舉（如 `NautilusDataType.QuoteTick`）、Jiff 0.2.35→0.2.38 等），不可逐字照搬。

### 資料目錄：總覽與架構（待搬移至 catalog.md）

`ParquetDataCatalog` 是 Rust catalog 與 DataFusion 查詢引擎的 Python 介面（interface）。Rust 的 model 與 persistence crate 定義內建資料的 Arrow schema。已註冊的自訂資料在執行時供應其 schema 與編碼/解碼處理器（handler）。

Parquet 提供壓縮的列式儲存與跨語言存取。catalog 將這些檔案儲存於單一根目錄下，無需獨立的資料庫服務。以本地路徑或物件儲存 URI 選擇儲存後端。

### 初始化（待搬移至 catalog.md）

將本地路徑或 URI 作為第一個建構子引數：

```python
from pathlib import Path

from nautilus_trader.persistence import ParquetDataCatalog


CATALOG_PATH = Path.cwd() / "catalog"
catalog = ParquetDataCatalog(str(CATALOG_PATH))
```

### 檔案系統協定與儲存選項（待搬移至 catalog.md）

catalog 接受其 Rust object-store 後端支援的儲存協定。

#### 支援的檔案系統協定

| 儲存              | URI scheme        | 常用選項鍵                                                        |
| -------------------- | ------------------ | ------------------------------------------------------------------------- |
| 本地檔案系統     | 純路徑、`file` | 無。                                                                     |
| Amazon S3            | `s3`               | `region`、`access_key_id`、`secret_access_key`、`endpoint_url`。           |
| Google Cloud Storage | `gs`、`gcs`        | `service_account_path`、`service_account_key`、`application_credentials`。 |
| Azure Blob Storage   | `az`、`abfs`       | `account_name`、`account_key`、`sas_token`。                               |
| HTTP 或 WebDAV       | `http`、`https`    | 無。                                                                     |

透過 `storage_options` 傳入憑證與其他後端設定：

```python
catalog = ParquetDataCatalog(
    "s3://my-bucket/nautilus-data/",
    storage_options={
        "access_key_id": "your-key",
        "secret_access_key": "your-secret",
        "region": "us-east-1",
    },
)

azure_catalog = ParquetDataCatalog(
    "abfs://container@account.dfs.core.windows.net/nautilus-data/",
    storage_options={"account_key": "your-account-key"},
)
```

### 寫入資料（待搬移至 catalog.md）

使用對應具體資料型別的寫入器。金融商品（instrument）定義與自訂資料另有專屬寫入器。

```python
catalog.write_instruments([instrument])
catalog.write_quote_ticks(quote_ticks)

catalog.write_trade_ticks(
    trade_ticks,
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.write_bars(bars, skip_disjoint_check=True)
```

內建市場資料寫入器有：

- `write_quote_ticks`
- `write_trade_ticks`
- `write_order_book_deltas`
- `write_order_book_depths`
- `write_bars`
- `write_mark_price_updates`
- `write_index_price_updates`
- `write_option_greeks`

每個寫入器接受可選的 `start` 與 `end` 覆寫，單位為 UNIX 奈秒。單次呼叫中的資料必須具有單一身分（如單一金融商品（instrument）ID 或 bar 類型），且必須依 `ts_init` 排序。

### 檔案命名與資料組織（待搬移至 catalog.md）

catalog 依時間戳範圍以 `{start_timestamp}_{end_timestamp}.parquet` 模式命名檔案。它將每個 ISO 8601 時間戳轉換為檔名安全形式：把 `:` 與 `.` 換成 `-`。

內建資料依資料型別與識別碼組織為目錄。對金融商品（instrument）ID 與 bar 類型，catalog 在建立 URI 安全目錄名時會移除 `/` 並將 `^` 換成 `_`：

```text
catalog/
├── data/
│   ├── quotes/
│   │   └── EURUSD.SIM/
│   │       └── 2024-01-01T00-00-00-000000000Z_2024-01-01T23-59-59-999999999Z.parquet
│   └── trades/
│       └── BTCUSD.BINANCE/
│           └── 2024-01-01T00-00-00-000000000Z_2024-01-01T23-59-59-999999999Z.parquet
```

自訂資料使用 `data/custom/<type_name>/`，可附加識別碼路徑段。

:::warning
預設情況下，重疊寫入會拋出 `OSError` 以維護資料完整性（data integrity）。只有刻意重疊時才設定 `skip_disjoint_check=True`。
:::

> By default, overlapping writes raise an `OSError` to maintain data integrity.

### 讀取資料（待搬移至 catalog.md）

已知預期回傳型別時使用型別化查詢。`start` 與 `end` 為 UNIX 奈秒：

```python
quotes = catalog.query_quote_ticks(
    identifiers=["EUR/USD.SIM"],
    start=1704067200000000000,
    end=1704153600000000000,
)

trades = catalog.query_trade_ticks(
    identifiers=["BTC/USD.BINANCE"],
    start=1704067200000000000,
    end=1704153600000000000,
)
```

### `BacktestDataConfig`：回測資料（待搬移至 catalog.md）

`BacktestDataConfig` 定義 `BacktestNode` 在單次運行中載入的 catalog 資料。

#### 核心參數

- `data_type` 為 `QuoteTick`、`TradeTick`、`Bar`、`OrderBookDelta`、`OrderBookDepth10`、`MarkPriceUpdate`、`IndexPriceUpdate`、`FundingRateUpdate`、`InstrumentStatus`、`OptionGreeks` 或 `InstrumentClose` 之一。
- `catalog_path` 識別 catalog 根目錄。
- `instrument_id`、`instrument_ids` 或 `bar_types` 三者必須擇一。
- `start_time` 與 `end_time` 為可選的 UNIX 奈秒邊界。
- `filter_expr` 為可選的 DataFusion SQL 判斷述詞（predicate）。
- `catalog_fs_protocol` 作為遠端儲存的 `catalog_path` 協定前綴。
- `catalog_fs_rust_storage_options` 供應 Rust 後端選項。未設定時，`BacktestNode` 退回使用 `catalog_fs_storage_options`。
- 對 bar 而言，`bar_spec` 與金融商品（instrument）ID 結合選出 `EXTERNAL` bar 類型。明確指定 `bar_types` 則可選擇內部、外部或複合 bar。
- `optimize_file_loading` 在可行時註冊整個目錄。

#### 基本用法範例

```python
from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.model import BarAggregation
from nautilus_trader.model import BarSpecification
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import PriceType

quote_data = BacktestDataConfig(
    data_type="QuoteTick",
    catalog_path="/path/to/catalog",
    instrument_id=InstrumentId.from_str("EUR/USD.SIM"),
    start_time=1704067200000000000,
    end_time=1704153600000000000,
)

trade_data = BacktestDataConfig(
    data_type="TradeTick",
    catalog_path="/path/to/catalog",
    instrument_ids=[
        InstrumentId.from_str("BTC/USD.BINANCE"),
        InstrumentId.from_str("ETH/USD.BINANCE"),
    ],
)

bar_data = BacktestDataConfig(
    data_type="Bar",
    catalog_path="/path/to/catalog",
    instrument_id=InstrumentId.from_str("AAPL.NASDAQ"),
    bar_spec=BarSpecification(5, BarAggregation.MINUTE, PriceType.LAST),
)
```

此 bar 配置選出 `AAPL.NASDAQ-5-MINUTE-LAST-EXTERNAL`。

#### 雲端儲存與過濾

```python
book_data = BacktestDataConfig(
    data_type="OrderBookDelta",
    catalog_path="my-bucket/nautilus-data",
    catalog_fs_protocol="s3",
    catalog_fs_rust_storage_options={
        "access_key_id": "your-access-key",
        "secret_access_key": "your-secret-key",
        "region": "us-east-1",
    },
    instrument_id=InstrumentId.from_str("BTC/USD.COINBASE"),
    filter_expr="ts_init >= 1704067200000000000",
)
```

#### 與 `BacktestRunConfig` 整合

將資料配置傳給 `BacktestRunConfig`：

```python
from nautilus_trader.config import BacktestDataConfig
from nautilus_trader.config import BacktestRunConfig
from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OmsType

data_configs = [
    BacktestDataConfig(
        data_type="QuoteTick",
        catalog_path="/path/to/catalog",
        instrument_id=InstrumentId.from_str("EUR/USD.SIM"),
    ),
]

run_config = BacktestRunConfig(
    venues=[
        BacktestVenueConfig(
            name="SIM",
            oms_type=OmsType.HEDGING,
            account_type=AccountType.MARGIN,
            book_type=BookType.L1_MBP,
            starting_balances=["1_000_000 USD"],
        ),
    ],
    data=data_configs,
    start=1704067200000000000,
    end=1704153600000000000,
)
```

#### 資料載入流程

回測運行時，`BacktestNode` 依以下步驟處理每個 `BacktestDataConfig`：

1. 從配置建立 `ParquetDataCatalog`。
1. 建立引擎的同時載入所需的金融商品（instrument）定義。
1. 依配置欄位建立並執行 DataFusion 查詢。
1. 將合併後的資料依 `ts_init` 排序並加入回測引擎。

### 直接存取 catalog（待搬移至 catalog.md）

直接查詢或寫入 catalog 時使用 `ParquetDataCatalog`。當 `BacktestNode` 需為某次運行載入 catalog 資料時使用 `BacktestDataConfig`。`LiveNodeConfig` 不接受 catalog 配置；請透過已配置的資料 client 請求歷史資料，或直接查詢 catalog。

### 查詢與過濾（待搬移至 catalog.md）

通用查詢接受 catalog 目錄名，如 `quotes`、`trades` 或 `bars`。需要 `files` 或 `optimize_file_loading` 控制時使用：

```python
catalog.query(
    data_type="quotes",
    identifiers=["EUR/USD.SIM"],
    start=1704067200000000000,
    end=1704153600000000000,
    where_clause="ts_event <= ts_init",
    files=None,
)
```

`query_quote_ticks`、`query_trade_ticks`、`query_bars` 等型別化方法回傳具體 model 型別。`query_custom_data` 透過執行時登錄表（registry）解析自訂解碼器。`query`、型別化市場資料查詢方法與 `query_custom_data` 使用 UNIX 奈秒時間邊界，並接受 DataFusion SQL `where_clause`。

:::warning
在目前 `Cargo.lock` 下，DataFusion SQL 的時間函式以傳遞依賴 `chrono-tz` 0.10.4 資料庫（IANA 2025b）解析具名時區。Rust 核心時區操作使用 Jiff 0.2.35 及其內建 IANA 2026c 資料庫。在 DataFusion 遷移之前，當時區規則變更或 2025b 之後的歷史資料被修正時，時區結果可能不一致。

若 RustSec 對 `chrono` 或 `chrono-tz` 提出未維護警示（unmaintained advisories），請在 `.cargo/audit.toml` 與 `deny.toml` 維護相符且有文件說明的忽略項，直到 DataFusion 遷移。
:::

### Catalog 操作（待搬移至 catalog.md）

catalog 操作可重新命名、整併或刪除資料檔案。

#### 重設檔名

將 Parquet 檔名重設為與內容時間戳一致，讓依檔名過濾保持精確。`reset_all_file_names()` 處理整個 catalog；`reset_data_file_names(...)` 針對單一資料路徑。對依金融商品（instrument）分割的資料型別請提供金融商品（instrument）ID；未提供時，操作會遞迴讀取該型別目錄，並將改名後的檔案移入該目錄。

```python
catalog.reset_all_file_names()
catalog.reset_data_file_names("quotes", "EUR/USD.SIM")
catalog.reset_data_file_names("trades", "BTC/USD.BINANCE")
```

#### 整併 catalog

合併小型 Parquet 檔以減少檔案數與查詢負擔。不設邊界時，`consolidate_catalog()` 處理 catalog 中每個葉層資料夾。`consolidate_data(...)` 作用於單一目錄；對依金融商品（instrument）分割的資料型別請提供金融商品（instrument）ID。

```python
catalog.consolidate_catalog()

catalog.consolidate_catalog(
    start=1704067200000000000,
    end=1704153600000000000,
    ensure_contiguous_files=True,
)

catalog.consolidate_data(
    "quotes",
    instrument_id="EUR/USD.SIM",
    start=1704067200000000000,
    end=1706745600000000000,
)
```

#### 依期間整併 catalog

將資料檔切分為固定期間。期間長度與時間邊界以奈秒表示。兩個方法都接受可選邊界。對依金融商品（instrument）分割的資料，請在資料型別方法中提供識別碼。

catalog 全域方法處理 quotes、trades、order book deltas、order book depths、bars、指數價格（index price）、標記價格（mark price）、金融商品（instrument）收盤與已註冊的自訂型別；其他型別會記錄警告並跳過。

```python
DAY_NS = 86_400_000_000_000
HOUR_NS = 3_600_000_000_000

catalog.consolidate_catalog_by_period(period_nanos=DAY_NS)

catalog.consolidate_catalog_by_period(
    period_nanos=HOUR_NS,
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.consolidate_data_by_period(
    type_name="quotes",
    identifier="EUR/USD.SIM",
    period_nanos=HOUR_NS,
)

catalog.consolidate_data_by_period(
    type_name="trades",
    identifier="EUR/USD.SIM",
    period_nanos=HOUR_NS,
    start=1704067200000000000,
    end=1706745600000000000,
)
```

#### 刪除資料範圍

刪除時間範圍內的資料，可選擇限定單一資料型別與金融商品（instrument）。省略 `start` 會將範圍延伸至開頭；省略 `end` 則延伸至結尾。對 `delete_data_range(...)`，同時省略兩個邊界會刪除所有符合的資料。對依金融商品（instrument）分割的資料請提供金融商品（instrument）ID。

`delete_data_range(...)` 支援 quotes、trades、bars、order book deltas、order book depth 10 與已註冊的自訂型別。order book depth 10 請傳 `order_book_depth10`，自訂資料請傳 `custom/<TypeName>`（如 `custom/MarketTickPython`）。catalog 全域方法遇到不支援的目錄會記錄警告、繼續執行並保留其資料不變。它也會跳過 order book depth 目錄，因為其儲存路徑名與直接方法的型別名不同。需要確認請求的型別受支援時，請使用型別專屬方法。

```python
catalog.delete_catalog_range(
    start=1704067200000000000,
    end=1704153600000000000,
)

catalog.delete_catalog_range(end=1704067200000000000)

catalog.delete_data_range(
    type_name="quotes",
    instrument_id="BTC/USD.BINANCE",
)

catalog.delete_data_range(
    type_name="trades",
    instrument_id="EUR/USD.SIM",
    start=1704067200000000000,
    end=1706745600000000000,
)
```

:::warning
刪除操作無法復原。catalog 會切分部分重疊的檔案，以保留範圍外的資料。
:::

> Delete operations cannot be undone. The catalog splits partially overlapping files to preserve data outside the range.

### Feather 串流與轉換（待搬移至 catalog.md）

Python API 提供 `StreamingFeatherWriter` 供直接串流；並未為 `BacktestNode` 提供 `StreamingConfig`。當應用程式自行管理寫入器生命週期時，可用 `ParquetDataCatalog.convert_stream_to_data()` 將已完成的 Feather 串流轉換為 Parquet。
