# 資料測試 Spec（Data Testing Spec）

> 原文：[docs/developer_guide/spec_data_testing.md](../../../docs/developer_guide/spec_data_testing.md) · 最後對齊 `4a842ceb46`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NT 資料面 spec 測試的完整測試矩陣，與 [執行測試 Spec](../../../docs/developer_guide/spec_exec_testing.md) 成對：以 Rust `DataTester` actor（Python 端經 `DataTesterConfig` 內建暴露）逐項驗證 adapter 的資料功能——金融商品（instrument）載入與訂閱、order book 各訂閱模式、quote／trade／bar 串流與歷史請求、衍生性商品資料（derivatives data）——標記價格（mark price）、指數價格（index price）與資金費率（funding rate）——、狀態與收盤事件、選擇權 greeks 與選擇權鏈，到生命週期與自訂參數，共 9 個群組；每張測試卡附前置條件、事件序列、通過準則與跳過條件，頁尾並附 `DataTesterConfig` 全參數速查表。對學習 NT 測試方法論的讀者，這頁示範「測試卡＋回呼（callback）斷言」方法論的資料面半邊——測試群組按資料衍生程度由低到高分層驗收 adapter，資料連通性先於執行測試（執行面見 spec_exec_testing）。

## 正文

本節定義一套嚴謹的測試矩陣，用 Rust `DataTester` actor 驗證 adapter 的資料功能。Python 將它作為內建 actor 暴露，透過 `nautilus_trader.testkit.DataTesterConfig` 配置；Rust 程式碼則從 `nautilus_testkit::testers` import。每個測試案例以帶前綴的 ID（如 TC-D01）識別，並按功能分組。

**每個 adapter 都必須通過與其支援資料型別相符的測試子集。**

> Each adapter must pass the subset of tests matching its supported data types.

測試群組按資料衍生程度由低到高排序：先金融商品（instrument）與原始 book 資料，再 quote、trade、bar 與衍生性商品資料（derivatives data）。通過群組 1-4 的 adapter 視為資料面基線合規。

> Test groups are ordered from least derived to most derived data: instruments and raw book data first, then quotes, trades, bars, and derivatives data. An adapter that passes groups 1-4 is considered baseline data compliant.

adapter 專屬資料行為（自訂頻道、節流（throttling）、快照語義等）記錄在 adapter 自己的指南中，而不是這裡。

> Document adapter-specific data behavior (custom channels, throttling, snapshot semantics, etc.) in the adapter's own guide, not here.

## 前置條件

執行資料測試前：

- 目標金融商品（instrument）可用，且可經由 instrument provider 載入。
- 當 venue 對受測資料要求認證時，已透過環境變數（`{VENUE}_API_KEY`、`{VENUE}_API_SECRET`）設定 API 憑證。
- 若 venue 提供 demo／testnet 模式，使用為該環境建立的憑證。demo 與 production 的 API key 通常各自獨立、不可互換；用錯憑證會產生認證錯誤（如 HTTP 401）。

**Python node 設置**：

舊範例仍使用 `nautilus_trader.live.node.TradingNode`，但目前以 Rust 支撐的 PyO3 adapter 使用 `nautilus_trader.live.LiveNode`。需要在 node 建構前註冊 adapter client factory 時，使用 `LiveNode.builder(...)`。

```python
from nautilus_trader.common import Environment
from nautilus_trader.config import LiveDataEngineConfig
from nautilus_trader.live import LiveNode
from nautilus_trader.model import TraderId
from nautilus_trader.testkit import DataTesterConfig

node = (
    LiveNode.builder("TESTER-001", TraderId("TESTER-001"), Environment.SANDBOX)
    .with_data_engine_config(LiveDataEngineConfig(time_bars_build_with_no_updates=False))
    .add_data_client(None, adapter_data_client_factory, data_client_config)
    .build()
)

tester_config = DataTesterConfig(
    client_id=client_id,
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
)
node.add_builtin_actor("DataTester", tester_config)
# Register remaining components, then start or run
```

**Rust node 設置**（參考：`crates/adapters/{adapter}/examples/node_data_tester.rs`）：

```rust
use nautilus_testkit::testers::{DataTester, DataTesterConfig};

let tester_config = DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .build()?;
let tester = DataTester::new(tester_config);
node.add_actor(tester)?;
node.run().await?;
```

以下每個群組以一張摘要表開頭，其後是詳細測試卡。測試 ID 採用留空間的編號，以便插入新測試而不需重新編號。

---

## Group 1：金融商品（instrument）

在測試市場資料流之前，先驗證金融商品（instrument）載入與訂閱。

| TC     | 名稱                             | 說明                                     | 跳過條件                     |
| ------ | -------------------------------- | ---------------------------------------- | ---------------------------- |
| TC-D01 | 請求金融商品（instrument）       | 載入某 venue 的全部金融商品（instrument）。| 永不。                       |
| TC-D02 | 訂閱金融商品（instrument）       | 訂閱金融商品（instrument）更新。          | 無金融商品（instrument）訂閱。|
| TC-D03 | 載入特定金融商品（instrument）   | 以 ID 載入單一金融商品（instrument）。    | 永不。                       |

### TC-D01：請求金融商品（instrument）

| 欄位              | 內容                                                                                          |
| ----------------- | --------------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線。                                                                              |
| **操作**          | DataTester 啟動時請求該 venue 的全部金融商品（instrument）。                                   |
| **事件序列**      | `on_instruments` 回呼（callback）收到金融商品（instrument）清單。                              |
| **通過準則**      | 至少收到一個金融商品（instrument）；每個都有有效的代號（symbol）、價格精度與數量最小變動單位（size increment）。 |
| **跳過條件**      | 永不。                                                                                        |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_instruments=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_instruments(true)
    .build()?
```

### TC-D02：訂閱金融商品（instrument）

| 欄位              | 內容                                                             |
| ----------------- | ---------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                    |
| **操作**          | DataTester 訂閱金融商品（instrument）更新。                       |
| **事件序列**      | `on_instrument` 回呼（callback）收到金融商品（instrument）。      |
| **通過準則**      | 收到金融商品（instrument），帶正確的 `instrument_id` 與有效欄位。 |
| **跳過條件**      | adapter 不支援金融商品（instrument）訂閱。                        |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument(true)
    .build()?
```

### TC-D03：載入特定金融商品（instrument）

| 欄位              | 內容                                                                                      |
| ----------------- | ------------------------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線。                                                                           |
| **操作**          | 透過 instrument provider 以 `InstrumentId` 載入特定金融商品（instrument）。                 |
| **事件序列**      | 載入後金融商品（instrument）可在 cache 中取用。                                            |
| **通過準則**      | 金融商品（instrument）以正確的 ID、價格精度、數量最小變動單位（size increment）與交易規則載入。|
| **跳過條件**      | 永不。                                                                                     |

**注意事項：**

- 這直接測試 instrument provider 的 `load` / `load_async` 方法。
- 驗證金融商品（instrument）已快取，且可透過 `self.cache.instrument(instrument_id)` 取用。

---

## Group 2：Order book

測試 order book 訂閱模式與快照請求。

| TC     | 名稱                       | 說明                            | 跳過條件          |
| ------ | -------------------------- | ------------------------------- | ----------------- |
| TC-D10 | 訂閱 book deltas           | 串流 `OrderBookDeltas` 更新。   | 無 book 支援。   |
| TC-D11 | 定期訂閱 book              | 週期性 `OrderBook` 快照。       | 無 book 支援。   |
| TC-D12 | 訂閱 book 深度             | `OrderBookDepth10` 快照。       | 無 book 深度。   |
| TC-D13 | 請求 book 快照             | 一次性 book 快照請求。          | 無 book 快照。   |
| TC-D14 | 從 deltas 建構 managed book | 從 delta 串流建構本地 book。    | 無 book 支援。   |

Python 在這些情境使用 `BookType.L2_MBP`。當 adapter 需要不同的 book 表示法時，Rust builder 可覆寫 `book_type`。

### TC-D10：訂閱 book deltas

| 欄位              | 內容                                                                   |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                          |
| **操作**          | DataTester 訂閱 order book deltas。                                    |
| **事件序列**      | `OrderBookDeltas` 事件在 `on_book_deltas` 收到。                       |
| **通過準則**      | 收到的 delta 帶有效金融商品（instrument）ID；至少一個 delta 含 bid／ask 更新。 |
| **跳過條件**      | adapter 不支援 order book 資料。                                       |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_deltas=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_deltas(true)
    .book_type(BookType::L2_MBP)
    .build()?
```

### TC-D11：定期訂閱 book

| 欄位              | 內容                                                                                  |
| ----------------- | -------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                                          |
| **操作**          | DataTester 訂閱週期性 order book 快照。                                                |
| **事件序列**      | `OrderBook` 事件以配置的間隔在 `on_book` 收到。                                        |
| **通過準則**      | 收到的 book 快照帶 bid／ask 層級；更新大致以配置的間隔抵達。                           |
| **跳過條件**      | adapter 不支援 order book 資料。                                                       |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_at_interval=True,
    book_depth=10,
    book_interval_ms=1000,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_at_interval(true)
    .book_type(BookType::L2_MBP)
    .book_depth(10)
    .book_interval_ms(1000)
    .build()?
```

### TC-D12：訂閱 book 深度

| 欄位              | 內容                                                                |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                        |
| **操作**          | DataTester 訂閱 `OrderBookDepth10` 快照。                             |
| **事件序列**      | `OrderBookDepth10` 事件在 `on_book_depth` 收到。                     |
| **通過準則**      | 收到的深度快照（depth snapshot）含多達 10 層 bid／ask；價格排序正確。|
| **跳過條件**      | adapter 不支援 book 深度訂閱。                                       |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_depth=True,
    book_depth=10,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_depth(true)
    .book_type(BookType::L2_MBP)
    .book_depth(10)
    .build()?
```

### TC-D13：請求 book 快照

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                |
| **操作**          | DataTester 請求一次性 order book 快照。                      |
| **事件序列**      | 透過歷史資料回呼（callback）收到 book 快照。                 |
| **通過準則**      | 快照含帶有效價格與數量的 bid／ask 層級。                     |
| **跳過條件**      | adapter 不支援 book 快照請求。                               |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_book_snapshot=True,
    book_depth=10,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_book_snapshot(true)
    .book_depth(10)
    .build()?
```

### TC-D14：從 deltas 建構 managed book

| 欄位              | 內容                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、book deltas 串流中。                           |
| **操作**          | DataTester 以 `manage_book=True` 訂閱 deltas；從 delta 串流建構本地 order book。            |
| **事件序列**      | `OrderBookDeltas` 套用到本地 `OrderBook`；book 以配置的深度輸出日誌。                        |
| **通過準則**      | 本地 book 從 deltas 正確建構；bid 層級遞減、ask 層級遞增；初始快照後 book 非空。             |
| **跳過條件**      | adapter 不支援 order book 資料。                                                             |

**注意事項：**

- managed book 把每個 delta 套用到由 actor 維護的 `OrderBook` 實例。
- 用 `book_levels_to_print` 控制日誌詳細度。

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_deltas=True,
    manage_book=True,
    book_levels_to_print=10,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_deltas(true)
    .manage_book(true)
    .book_type(BookType::L2_MBP)
    .build()?
```

`DataTesterConfig` 暴露了 `request_book_deltas`，但 `DataTester` 不會發出該歷史請求。在 tester 實作該請求路徑之前，請透過自訂 actor 測試 adapter 的歷史 book delta 支援。

> `DataTesterConfig` exposes `request_book_deltas`, but `DataTester` does not issue that historical request. Test an adapter's historical book delta support through a custom actor until the tester implements the request path.

---

## Group 3：Quotes

測試 quote tick 訂閱與歷史請求。

| TC     | 名稱             | 說明                                  | 跳過條件           |
| ------ | ---------------- | ------------------------------------- | ------------------ |
| TC-D20 | 訂閱 quotes      | 驗證啟動後 `QuoteTick` 事件流動。     | 永不。             |
| TC-D21 | 請求歷史 quotes  | 請求歷史 quote tick。                 | 無歷史 quotes。    |

### TC-D20：訂閱 quotes

| 欄位              | 內容                                                                |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                       |
| **操作**          | DataTester 啟動時訂閱 quotes。                                       |
| **事件序列**      | `QuoteTick` 事件在 `on_quote` 收到。                                 |
| **通過準則**      | 至少收到一個 `QuoteTick`，帶有效 bid／ask 價格與數量；bid < ask。    |
| **跳過條件**      | 永不。                                                               |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .build()?
```

### TC-D21：請求歷史 quotes

| 欄位              | 內容                                                          |
| ----------------- | -------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                  |
| **操作**          | DataTester 請求歷史 quote tick。                               |
| **事件序列**      | 歷史 quote 批次透過 `on_historical_quotes` 收到。              |
| **通過準則**      | 收到的 quote 帶有效時間（time-in-force）戳、bid／ask 價格與數量。               |
| **跳過條件**      | adapter 不支援歷史 quote 請求。                                |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_quotes=True,
)
```

---

## Group 4：Trades

測試 trade tick 訂閱與歷史請求。

| TC     | 名稱             | 說明                                  | 跳過條件           |
| ------ | ---------------- | ------------------------------------- | ------------------ |
| TC-D30 | 訂閱 trades      | 驗證啟動後 `TradeTick` 事件流動。     | 永不。             |
| TC-D31 | 請求歷史 trades  | 請求歷史 trade tick。                 | 無歷史 trades。    |

### TC-D30：訂閱 trades

| 欄位              | 內容                                                                 |
| ----------------- | --------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                        |
| **操作**          | DataTester 啟動時訂閱 trades。                                        |
| **事件序列**      | `TradeTick` 事件在 `on_trade` 收到。                                  |
| **通過準則**      | 至少收到一個 `TradeTick`，帶有效價格、數量與主動方（aggressor side）。|
| **跳過條件**      | 永不。                                                                |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_trades=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_trades(true)
    .build()?
```

### TC-D31：請求歷史 trades

| 欄位              | 內容                                                                  |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                          |
| **操作**          | DataTester 請求歷史 trade tick。                                       |
| **事件序列**      | 歷史 trade 批次透過 `on_historical_trades` 收到。                      |
| **通過準則**      | 收到的 trade 帶有效時間（time-in-force）戳、價格、數量與 trade ID。                     |
| **跳過條件**      | adapter 不支援歷史 trade 請求。                                        |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_trades=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_trades(true)
    .build()?
```

---

## Group 5：Bars

測試 bar 訂閱與歷史請求。

| TC     | 名稱            | 說明                            | 跳過條件          |
| ------ | --------------- | ------------------------------- | ----------------- |
| TC-D40 | 訂閱 bars       | 驗證啟動後 `Bar` 事件流動。     | 無 bar 支援。     |
| TC-D41 | 請求歷史 bars   | 請求歷史 OHLCV bar。            | 無歷史 bars。     |

### TC-D40：訂閱 bars

| 欄位              | 內容                                                                                 |
| ----------------- | ------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、bar 型別已配置。                        |
| **操作**          | DataTester 為配置的 `BarType` 訂閱 bar。                                              |
| **事件序列**      | `Bar` 事件在 `on_bar` 收到。                                                          |
| **通過準則**      | 至少收到一個 `Bar`，帶有效 OHLCV 值；high >= low、high >= open、high >= close。      |
| **跳過條件**      | adapter 不支援 bar 訂閱。                                                             |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    bar_types=[BarType.from_str("BTCUSDT-PERP.VENUE-1-MINUTE-LAST-EXTERNAL")],
    subscribe_bars=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .bar_types(vec![bar_type])
    .subscribe_bars(true)
    .build()?
```

### TC-D41：請求歷史 bars

| 欄位              | 內容                                                          |
| ----------------- | ---------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、bar 型別已配置。   |
| **操作**          | DataTester 為配置的 `BarType` 請求歷史 bar。                    |
| **事件序列**      | 歷史 bar 透過回呼（callback）收到。                             |
| **通過準則**      | 收到的 bar 帶有效 OHLCV 值與遞增時間戳。                        |
| **跳過條件**      | adapter 不支援歷史 bar 請求。                                   |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    bar_types=[BarType.from_str("BTCUSDT-PERP.VENUE-1-MINUTE-LAST-EXTERNAL")],
    request_bars=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .bar_types(vec![bar_type])
    .request_bars(true)
    .build()?
```

---

## Group 6：衍生性商品資料（derivatives data）

測試衍生性商品專屬資料流：標記價格（mark price）、指數價格（index price）與資金費率（funding rate）。

| TC     | 名稱                                 | 說明                     | 跳過條件           |
| ------ | ------------------------------------ | ------------------------ | ------------------ |
| TC-D50 | 訂閱標記價格（mark price）           | `MarkPriceUpdate` 事件。 | 非衍生性商品。     |
| TC-D51 | 訂閱指數價格（index price）          | `IndexPriceUpdate` 事件。| 非衍生性商品。     |
| TC-D52 | 訂閱資金費率（funding rate）         | `FundingRateUpdate` 事件。| 非永續合約。       |
| TC-D53 | 請求歷史資金費率（funding rate）     | 歷史資金費率（funding rate）資料。| 非永續合約。|

### TC-D50：訂閱標記價格（mark price）

| 欄位              | 內容                                                                      |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、衍生性商品金融商品（instrument）已載入。                    |
| **操作**          | DataTester 訂閱標記價格（mark price）更新。                                 |
| **事件序列**      | `MarkPriceUpdate` 事件在 `on_mark_price` 收到。                             |
| **通過準則**      | 至少收到一個 `MarkPriceUpdate`，帶有效金融商品（instrument）ID 與標記價格（mark price）。|
| **跳過條件**      | 金融商品（instrument）非衍生性商品，或 adapter 不提供標記價格（mark price）。|

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_mark_prices=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_mark_prices(true)
    .build()?
```

### TC-D51：訂閱指數價格（index price）

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、衍生性商品金融商品（instrument）已載入。                      |
| **操作**          | DataTester 訂閱指數價格（index price）更新。                                  |
| **事件序列**      | `IndexPriceUpdate` 事件在 `on_index_price` 收到。                             |
| **通過準則**      | 至少收到一個 `IndexPriceUpdate`，帶有效金融商品（instrument）ID 與指數價格（index price）。|
| **跳過條件**      | 金融商品（instrument）非衍生性商品，或 adapter 不提供指數價格（index price）。|

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_index_prices=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_index_prices(true)
    .build()?
```

### TC-D52：訂閱資金費率（funding rate）

| 欄位              | 內容                                                                   |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、永續合約金融商品（instrument）已載入。                   |
| **操作**          | DataTester 訂閱資金費率（funding rate）更新。                            |
| **事件序列**      | `FundingRateUpdate` 事件在 `on_funding_rate` 收到。                      |
| **通過準則**      | 至少收到一個 `FundingRateUpdate`，帶有效金融商品（instrument）ID 與費率。|
| **跳過條件**      | 金融商品（instrument）非永續合約，或 adapter 不提供資金費率（funding rate）。|

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_funding_rates=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_funding_rates(true)
    .build()?
```

### TC-D53：請求歷史資金費率（funding rate）

| 欄位              | 內容                                                                      |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、永續合約金融商品（instrument）已載入。                       |
| **操作**          | DataTester 請求歷史資金費率（funding rate）（預設 7 天回看窗口）。           |
| **事件序列**      | 歷史資金費率（funding rate）透過回呼（callback）收到。                       |
| **通過準則**      | 收到的資金費率（funding rate）帶有效時間（time-in-force）戳與費率值。                          |
| **跳過條件**      | 金融商品（instrument）非永續合約，或 adapter 不支援歷史資金費率（funding rate）請求。|

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_funding_rates=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_funding_rates(true)
    .build()?
```

---

## Group 7：金融商品（instrument）狀態

測試金融商品（instrument）狀態與收盤事件訂閱。

| TC     | 名稱                                 | 說明                      | 跳過條件           |
| ------ | ------------------------------------ | ------------------------- | ------------------ |
| TC-D60 | 訂閱金融商品（instrument）狀態       | `InstrumentStatus` 事件。 | 無狀態支援。       |
| TC-D61 | 訂閱金融商品（instrument）收盤       | `InstrumentClose` 事件。  | 無收盤支援。       |

### TC-D60：訂閱金融商品（instrument）狀態

| 欄位              | 內容                                                       |
| ----------------- | ------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。               |
| **操作**          | DataTester 訂閱金融商品（instrument）狀態更新。              |
| **事件序列**      | `InstrumentStatus` 事件在 `on_instrument_status` 收到。      |
| **通過準則**      | 收到狀態事件，帶有效 `MarketStatusAction`（如 `Trading`）。  |
| **跳過條件**      | adapter 不支援金融商品（instrument）狀態訂閱。               |

**注意事項：**

- 狀態事件可能只在狀態變化時觸發（如暫停交易 -> 恢復交易）。
- 正常交易時段中，訂閱時可能收到一次 `Trading` 狀態。

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument_status=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument_status(true)
    .build()?
```

### TC-D61：訂閱金融商品（instrument）收盤

| 欄位              | 內容                                                         |
| ----------------- | -------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                 |
| **操作**          | DataTester 訂閱金融商品（instrument）收盤事件。                |
| **事件序列**      | `InstrumentClose` 事件在 `on_instrument_close` 收到。          |
| **通過準則**      | 收到收盤事件，帶有效收盤價與收盤類型。                         |
| **跳過條件**      | adapter 不支援金融商品（instrument）收盤訂閱。                 |

**注意事項：**

- 收盤事件通常在傳統市場的交易日結束時觸發。
- 24/7 加密 venue 可能不觸發，除非 adapter 合成每日收盤。

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument_close=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument_close(true)
    .build()?
```

---

## Group 8：選擇權 greeks

測試選擇權 greeks 與選擇權鏈訂閱。

| TC     | 名稱                 | 說明                                       | 跳過條件           |
| ------ | -------------------- | ------------------------------------------ | ------------------ |
| TC-D62 | 訂閱選擇權 greeks    | 單一金融商品（instrument）的 `OptionGreeks` 資料。| 無 greeks 支援。 |
| TC-D63 | 訂閱選擇權鏈         | 某序列的 `OptionChainSlice` 快照。         | 無選擇權鏈支援。   |

### TC-D62：訂閱選擇權 greeks

| 欄位              | 內容                                                          |
| ----------------- | --------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入。            |
| **操作**          | DataTester 訂閱選擇權 greeks 更新。                             |
| **事件序列**      | `OptionGreeks` 事件在 `on_option_greeks` 收到。                 |
| **通過準則**      | 收到的 greeks 帶有效 delta、gamma、vega、theta 值。             |
| **跳過條件**      | adapter 不支援選擇權 greeks 訂閱。                              |

**注意事項：**

- greeks 僅在選擇權金融商品（instrument）上可用。
- 數值依 venue 的定價模型而定，可能在每次 quote 變動時更新。
- 部分 venue（Bybit、Deribit）逐金融商品（instrument）訂閱；OKX 按金融商品（instrument）家族訂閱，再過濾到請求的金融商品（instrument）。
- venue 不提供 `rho` 時，`rho` 可能為零（Bybit、OKX）。
- `underlying_price` 與 `open_interest` 依 venue 頻道可能為 `None`。

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_option_greeks=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_option_greeks(true)
    .build()?
```

### TC-D63：訂閱選擇權鏈

| 欄位              | 內容                                                                  |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、該序列的選擇權金融商品（instrument）已載入。            |
| **操作**          | DataTester 為某序列訂閱選擇權鏈快照。                                   |
| **事件序列**      | `OptionChainSlice` 快照在 `on_option_chain` 收到。                      |
| **通過準則**      | 鏈快照含符合該序列之金融商品（instrument）的 greeks。                   |
| **跳過條件**      | adapter 不支援選擇權鏈訂閱。                                            |

**注意事項：**

- 選擇權鏈訂閱由資料引擎（data engine）管理，它會在內部建立逐金融商品（instrument）的 quote 與 greeks 訂閱。
- 相對 ATM 的履約價（strike）範圍需要在訂閱開始前先完成遠期價格（forward price）啟動程序。
- 尚無法透過 `DataTesterConfig` 配置；需要以 `subscribe_option_chain` 與 `OptionSeriesId` 手動設置 actor。

> Option chain subscriptions are managed by the DataEngine, which creates per-instrument quote and greeks subscriptions internally.

---

## Group 9：生命週期

測試 actor 生命週期行為：退訂處理與自訂參數。

| TC     | 名稱             | 說明                                  | 跳過條件           |
| ------ | ---------------- | ------------------------------------- | ------------------ |
| TC-D70 | 停止時退訂       | actor 停止時從 data feed 退訂。       | 無退訂支援。       |
| TC-D71 | 自訂訂閱參數     | adapter 專屬訂閱參數。                | 不適用。           |
| TC-D72 | 自訂請求參數     | adapter 專屬請求參數。                | 不適用。           |

### TC-D70：停止時退訂

| 欄位              | 內容                                                            |
| ----------------- | ----------------------------------------------------------------- |
| **前置條件**      | 活躍的資料訂閱（quote、trade、book）。                            |
| **操作**          | 以 `can_unsubscribe=True`（預設）停止 actor。                     |
| **事件序列**      | 資料訂閱被移除；不再收到資料事件。                                |
| **通過準則**      | 乾淨退訂；日誌無錯誤；停止後無資料事件。                          |
| **跳過條件**      | adapter 不支援退訂。                                              |

**Python 配置：**

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
    subscribe_trades=True,
    can_unsubscribe=True,
)
```

**Rust 配置：**

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .subscribe_trades(true)
    .can_unsubscribe(true)
    .build()?
```

### TC-D71：自訂訂閱參數

| 欄位              | 內容                                                                    |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、adapter 接受額外訂閱參數。                                |
| **操作**          | 以 adapter 專屬 `subscribe_params` 訂閱。                                 |
| **事件序列**      | 訂閱建立且套用自訂參數。                                                  |
| **通過準則**      | 資料在 adapter 專屬參數生效下流動。                                       |
| **跳過條件**      | 不適用（adapter 專屬）。                                                  |

**Rust 配置：**

```rust
use nautilus_core::Params;
use serde_json::json;

let mut subscribe_params = Params::new();
subscribe_params.insert("key".to_string(), json!("value"));

DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .subscribe_params(subscribe_params)
    .build()?
```

**注意事項：**

- `subscribe_params` 對 DataTester 不透明，直接透傳給 adapter。
- Python 的 `DataTesterConfig` 建構子不暴露這個 Rust 專屬欄位。
- 支援的參數請查閱 adapter 的指南。

### TC-D72：自訂請求參數

| 欄位              | 內容                                                                  |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、adapter 接受額外請求參數。                               |
| **操作**          | 以 adapter 專屬 `request_params` 請求資料。                              |
| **事件序列**      | 請求被完成且套用自訂參數。                                               |
| **通過準則**      | 歷史資料在 adapter 專屬參數生效下收到。                                  |
| **跳過條件**      | 不適用（adapter 專屬）。                                                 |

**Rust 配置：**

```rust
use nautilus_core::Params;
use serde_json::json;

let mut request_params = Params::new();
request_params.insert("key".to_string(), json!("value"));

DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_quotes(true)
    .request_params(request_params)
    .build()?
```

**注意事項：**

- `request_params` 對 DataTester 不透明，直接透傳給 adapter。
- Python 的 `DataTesterConfig` 建構子不暴露這個 Rust 專屬欄位。
- 支援的參數請查閱 adapter 的指南。

---

## DataTester 配置參考

Python 建構子接受以下參數。預設值為建構後解析出的值。歷史 quote、trade 與 bar 請求使用一小時回看窗口；資金費率（funding rate）請求使用七天。回看窗口無法透過 `DataTesterConfig` 配置。

| 參數                          | 型別                 | 預設值  | 影響群組        |
| ----------------------------- | -------------------- | ------- | --------------- |
| `actor_id`                    | `ActorId?`           | `None`  | 全部            |
| `client_id`                   | `ClientId?`          | `None`  | 全部            |
| `instrument_ids`              | `list[InstrumentId]` | `[]`    | 全部            |
| `bar_types`                   | `list[BarType]?`     | `None`  | 5               |
| `subscribe_book_deltas`       | `bool`               | `False` | 2               |
| `subscribe_book_depth`        | `bool`               | `False` | 2               |
| `subscribe_book_at_interval`  | `bool`               | `False` | 2               |
| `subscribe_quotes`            | `bool`               | `False` | 3               |
| `subscribe_trades`            | `bool`               | `False` | 4               |
| `subscribe_mark_prices`       | `bool`               | `False` | 6               |
| `subscribe_index_prices`      | `bool`               | `False` | 6               |
| `subscribe_funding_rates`     | `bool`               | `False` | 6               |
| `subscribe_bars`              | `bool`               | `False` | 5               |
| `subscribe_instrument`        | `bool`               | `False` | 1               |
| `subscribe_instrument_status` | `bool`               | `False` | 7               |
| `subscribe_instrument_close`  | `bool`               | `False` | 7               |
| `subscribe_option_greeks`     | `bool`               | `False` | 8               |
| `can_unsubscribe`             | `bool`               | `True`  | 9               |
| `request_instruments`         | `bool`               | `False` | 1               |
| `request_book_snapshot`       | `bool`               | `False` | 2               |
| `request_book_deltas`         | `bool`               | `False` | 未實作         |
| `request_quotes`              | `bool`               | `False` | 3               |
| `request_trades`              | `bool`               | `False` | 4               |
| `request_bars`                | `bool`               | `False` | 5               |
| `request_funding_rates`       | `bool`               | `False` | 6               |
| `book_depth`                  | `PositiveInt?`       | `None`  | 2               |
| `book_interval_ms`            | `PositiveInt`        | `1000`  | 2               |
| `book_levels_to_print`        | `PositiveInt`        | `10`    | 2               |
| `manage_book`                 | `bool`               | `True`  | 2               |
| `log_data`                    | `bool`               | `True`  | 全部            |
| `stats_interval_secs`         | `int`                | `5`     | 全部            |
| `log_events`                  | `bool`               | `True`  | 全部            |
| `log_commands`                | `bool`               | `True`  | 全部            |

Rust builder 另外暴露這些參數：

| 參數              | 型別      | 預設值   | 影響群組        |
| ----------------- | --------- | -------- | -------------- |
| `book_type`       | `BookType`| `L2_MBP` | 2              |
| `subscribe_params`| `Params?` | `None`   | 9              |
| `request_params`  | `Params?` | `None`   | 9              |

---

## 譯註

1. 本頁與 [執行測試 Spec](../../../docs/developer_guide/spec_exec_testing.md) 成對：執行面用 `ExecTester` strategy，資料面用本頁的 `DataTester` actor。NT 文檔的驗收順序是資料連通性先由本頁驗證，再跑執行測試。
2. 測試 ID 刻意跳號（D01-D03 之後接 D10-D14，各群組內十位數跳號）是原文採用的 spaced numbering——在既有編號間保留插入空間，便於新增測試而不重新編號，非譯文缺漏。另注意群組 7（狀態／收盤）與群組 8（選擇權）共用 D6x 編號段（D60-D63 連續），是兩個群組共享一段編號空間。
3. `request_book_deltas` 參數已於 `DataTesterConfig` 暴露，但 `DataTester` 尚未實作發送路徑（原文明言）——測 adapter 的歷史 book delta 支援目前需自訂 actor；配置參考表中該參數的「影響群組」欄標「未實作」即此意。
4. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：greeks、選擇權鏈沿用 corpus 既有用法（concepts/message_bus.md「選擇權 greeks」「選擇權鏈切片」）；衍生性商品、永續合約、快照自然化；指數價格（index price）、履約價（strike）、遠期價格（forward price）、數量最小變動單位（size increment）、節流（throttling）、衍生性商品資料（derivatives data）採 B 式每次括注。
