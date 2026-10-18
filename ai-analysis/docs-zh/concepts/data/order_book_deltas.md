# OrderBookDeltas（order book deltas 批次）

> 原文：[docs/concepts/data/order_book_deltas.md](../../../../docs/concepts/data/order_book_deltas.md) · 最後對齊 `55c0e82053` · EN blob: `d1bc668137c7da5507f6e1c2655b96a2367b7d1e`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的 order book 批次頁——`OrderBookDeltas` 將同一邏輯 book 事件的多筆 `OrderBookDelta` 打包為單一資料。adapter 在一次接收或產生多筆變動時產出，以降低逐則訊息的開銷；下游消費方式同 `OrderBookDelta`。與 [OrderBookDelta](../../../../docs/concepts/data/order_book_delta.md)（單筆型）、[Order books](../../../../docs/concepts/order_book.md)（book 狀態總覽）互補。

## 正文

`OrderBookDeltas` 將來自單一邏輯 book 事件的一批非空 `OrderBookDelta` 記錄群組起來。當 adapter 一次接收或產生多筆變動時，它可以降低逐則訊息的開銷。

> It reduces per-message overhead when an adapter receives or produces several changes at once.

## 欄位

| 欄位           | Rust 型別             | Python 型別            | 必填/預設       | 說明                            |
| -------------- | --------------------- | ---------------------- | --------------- | ------------------------------- |
| `instrument_id` | `InstrumentId`        | `InstrumentId`         | 必填            | book 正在變動的金融商品（instrument）。 |
| `deltas`        | `Vec<OrderBookDelta>` | `list[OrderBookDelta]` | 必填            | 非空的 delta 批次。             |
| `flags`         | `u8`                  | `int`                  | 取自最後一筆 delta | 最後一筆 delta 的 flags。       |
| `sequence`      | `u64`                 | `int`                  | 取自最後一筆 delta | 最後一筆 delta 的序號。         |
| `ts_event`      | `UnixNanos`           | `int`                  | 取自最後一筆 delta | 最後一筆 delta 的事件時間戳。   |
| `ts_init`       | `UnixNanos`           | `int`                  | 取自最後一筆 delta | 最後一筆 delta 的初始化時間戳。 |

## 行為

- 批次必須包含至少一筆 delta。
- 每筆 delta 的 `instrument_id` 必須與批次的 `instrument_id` 一致。
- 批次詮釋資料（metadata）鏡射最後一筆 delta。
- 當最後一筆 delta 為某個邏輯事件群組的結尾時，應攜帶 `F_LAST`。詳見
  [Delta flags 與事件邊界](../../../../docs/concepts/data/index.md#delta-flags-and-event-boundaries)。
- 快照批次通常以一筆 `CLEAR` delta 開始，並以 `F_SNAPSHOT | F_LAST` 結束。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{BookOrder, OrderBookDelta, OrderBookDeltas},
    enums::{BookAction, OrderSide, RecordFlag},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let instrument_id = InstrumentId::from("ETHUSDT-PERP.BINANCE");
let bid = OrderBookDelta::new(
    instrument_id,
    BookAction::Add,
    BookOrder::new(OrderSide::Buy, Price::from("2500.10"), Quantity::from("3.5"), 1),
    0,
    41,
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
let ask = OrderBookDelta::new(
    instrument_id,
    BookAction::Add,
    BookOrder::new(OrderSide::Sell, Price::from("2500.20"), Quantity::from("2.0"), 2),
    RecordFlag::F_LAST as u8,
    42,
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);

let deltas = OrderBookDeltas::new(instrument_id, vec![bid, ask]);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import BookAction
from nautilus_trader.model import BookOrder
from nautilus_trader.model import OrderBookDelta
from nautilus_trader.model import OrderBookDeltas
from nautilus_trader.model import OrderSide
from nautilus_trader.model import RecordFlag

instrument_id = InstrumentId.from_str("ETHUSDT-PERP.BINANCE")
bid = OrderBookDelta(
    instrument_id=instrument_id,
    action=BookAction.ADD,
    order=BookOrder(
        OrderSide.BUY,
        Price.from_str("2500.10"),
        Quantity.from_str("3.5"),
        1,
    ),
    flags=0,
    sequence=41,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
ask = OrderBookDelta(
    instrument_id=instrument_id,
    action=BookAction.ADD,
    order=BookOrder(
        OrderSide.SELL,
        Price.from_str("2500.20"),
        Quantity.from_str("2.0"),
        2,
    ),
    flags=RecordFlag.F_LAST,
    sequence=42,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)

deltas = OrderBookDeltas(instrument_id, [bid, ask])
```

## 相關指南

- [OrderBookDelta](../../../../docs/concepts/data/order_book_delta.md) 涵蓋所包裹的更新型別。
- [Order books](../../../../docs/concepts/order_book.md) 說明支援的 order book 狀態。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留（`BookOrder` 等原經 `model.data`／`model.enums` 深層路徑 import，EN @ `55c0e82053` 已改為頂層）。
- 「批次詮釋資料（metadata）鏡射最後一筆 delta」的設計意義：下游可直接以批次層的 `sequence`／`ts_event` 做排序與新舊判斷，不需展開整批 delta。
