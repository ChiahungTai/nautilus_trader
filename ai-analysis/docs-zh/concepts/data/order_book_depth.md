# OrderBookDepth（十檔深度快照）

> 原文：[docs/concepts/data/order_book_depth.md](../../../../docs/concepts/data/order_book_depth.md) · 最後對齊 `2b5a5534e4`
> W0 改名（2026-10-17）：`OrderBookDepth10` → `OrderBookDepth`（頁路徑同步由 order_book_depth10.md 改名）；正文術語已改、程式碼範例與敘述仍為舊語義，內容對齊屬後續波次——見 [w0-mapping.md](../../../reports/docs-zh-reconciliation/w0-mapping.md)
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的訂簿快照頁——`OrderBookDepth` 承載固定 10 個買方與 10 個賣方檔位的自足式深度快照（depth snapshot）。當 venue 發布固定深度報價而非增量 delta 時由 adapter 產出；消費端不需維護遞增 book 狀態即可讀取當前十檔。與 [QuoteTick](../../../../docs/concepts/data/quote_tick.md)（逐筆報價）、[OrderBookDelta](../../../../docs/concepts/data/order_book_delta.md)（增量串流）互補。

## 正文

`OrderBookDepth` 代表固定深度的 book 更新，最多包含 10 個買方檔位與 10 個賣方檔位。當 venue（交易場所）發布自足式深度快照（depth snapshot）而非增量 delta 時，使用此型別。

> This type is not interchangeable with incremental `OrderBookDelta` streams.

## 欄位

| 欄位           | Rust 型別         | Python 型別       | 必填/預設 | 說明                                     |
| -------------- | ----------------- | ----------------- | --------- | ---------------------------------------- |
| `instrument_id` | `InstrumentId`    | `InstrumentId`    | 必填      | 此 book 所屬的金融商品（instrument）。   |
| `bids`          | `[BookOrder; 10]` | `list[BookOrder]` | 必填      | 恰好 10 個買方檔位。                     |
| `asks`          | `[BookOrder; 10]` | `list[BookOrder]` | 必填      | 恰好 10 個賣方檔位。                     |
| `bid_counts`    | `[u32; 10]`       | `list[int]`       | 必填      | 每個檔位的買方委託（order）筆數。        |
| `ask_counts`    | `[u32; 10]`       | `list[int]`       | 必填      | 每個檔位的賣方委託（order）筆數。        |
| `flags`         | `u8`              | `int`             | 必填      | `RecordFlag` 位元欄位，承載事件詮釋資料（metadata）。 |
| `sequence`      | `u64`             | `int`             | 必填      | venue 序號，若無則為零。                 |
| `ts_event`      | `UnixNanos`       | `int`             | 必填      | 事件時間戳，單位奈秒。                   |
| `ts_init`       | `UnixNanos`       | `int`             | 必填      | 初始化時間戳，單位奈秒。                 |

## 行為

- Rust 與 PyO3 Python 建構子皆要求恰好 10 個買方檔位、10 個賣方檔位、10 個買方筆數與 10 個賣方筆數。
- 不可用的檔位以 null 或預設 book order 搭配零筆數表示。
- 此型別與增量 `OrderBookDelta` 串流不可互換。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{BookOrder, OrderBookDepth10, DEPTH10_LEN},
    enums::OrderSide,
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let mut bids = [BookOrder::default(); DEPTH10_LEN];
let mut asks = [BookOrder::default(); DEPTH10_LEN];
bids[0] = BookOrder::new(OrderSide::Buy, Price::from("2500.10"), Quantity::from("3.5"), 1);
asks[0] = BookOrder::new(OrderSide::Sell, Price::from("2500.20"), Quantity::from("2.0"), 2);

let depth = OrderBookDepth10::new(
    InstrumentId::from("ETHUSDT-PERP.BINANCE"),
    bids,
    asks,
    [1; DEPTH10_LEN],
    [1; DEPTH10_LEN],
    0,
    42,
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model.data import BookOrder
from nautilus_trader.model.data import OrderBookDepth10
from nautilus_trader.model.enums import OrderSide

bids = [
    BookOrder(
        OrderSide.BUY,
        Price.from_str(f"{2500.10 - i * 0.10:.2f}"),
        Quantity.from_str("3.5"),
        i + 1,
    )
    for i in range(10)
]
asks = [
    BookOrder(
        OrderSide.SELL,
        Price.from_str(f"{2500.20 + i * 0.10:.2f}"),
        Quantity.from_str("2.0"),
        i + 11,
    )
    for i in range(10)
]

depth = OrderBookDepth10(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    bids=bids,
    asks=asks,
    bid_counts=[1] * 10,
    ask_counts=[1] * 10,
    flags=0,
    sequence=42,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [QuoteTick](../../../../docs/concepts/data/quote_tick.md) 涵蓋由深度衍生的最佳報價層（top of book）資料。
- [Order books](../../../../docs/concepts/data/index.md#order-books) 說明 order book 狀態。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例 import 形式同 [OrderBookDelta](../../../../docs/concepts/data/order_book_delta.md) 頁（頂層 `nautilus_trader.model` 加 `model.data` 深層），照原文逐字保留。
- 簡介說「最多 10 個檔位」、欄位表說「恰好 10 個」並不矛盾：資料結構固定 10 個槽位，不足的檔位以 null／預設 book order 搭配零筆數補滿（見行為節）。
- 「與增量串流不可互換」：十檔快照是自足式——單筆訊息即可完整重現十檔；`OrderBookDelta` 串流需累積變動才能重建 book。兩種模態不應混接同一訂閱。
