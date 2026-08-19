# OrderBookDelta（order book delta）

> 原文：[docs/concepts/data/order_book_delta.md](../../../../docs/concepts/data/order_book_delta.md) · 最後對齊 `2b5a5534e4`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的訂簿逐筆頁——`OrderBookDelta` 承載對 order book 的單筆變動（新增／更新／刪除／清除），是 L1／L2／L3 增量串流的基本單位。由 venue 端 adapter 發布，`BookUpdater` 訂閱以在本地維護 book 狀態，L2/L3 回測撮合亦由此驅動。與 [OrderBookDeltas](../../../../docs/concepts/data/order_book_deltas.md)（批次包裹）、[OrderBookDepth10](../../../../docs/concepts/data/order_book_depth10.md)（快照型）互補，總覽見 [data 索引](../../../../docs/concepts/data/index.md)。

## 正文

`OrderBookDelta` 代表對 order book 的單筆變動。它是最細粒度的內建 book 資料型別，支援 NautilusTrader 用於增量更新的 book 型別：

- `L3_MBO`：Level 3 market-by-order（MBO）資料。
- `L2_MBP`：Level 2 market-by-price（MBP）資料。
- `L1_MBP`：Level 1 market-by-price（MBP）最佳報價層（top of book）資料。

來源 feed 與目標 `BookType` 決定單筆 delta 攜帶的粒度。

當 venue（交易場所）或資料供應商發布增量 book 變動、而 Nautilus 應在本地維護 book 狀態時，使用此型別。

> It is the most granular built-in book data type and supports the book types NautilusTrader uses for incremental updates.

## 欄位

| 欄位           | Rust 型別      | Python 型別    | 必填/預設 | 說明                                     |
| -------------- | -------------- | -------------- | --------- | ---------------------------------------- |
| `instrument_id` | `InstrumentId` | `InstrumentId` | 必填      | book 正在變動的金融商品（instrument）。   |
| `action`        | `BookAction`   | `BookAction`   | 必填      | `ADD`、`UPDATE`、`DELETE` 或 `CLEAR`。   |
| `order`         | `BookOrder`    | `BookOrder`    | 必填      | 價格、數量、邊與委託（order）ID 的 payload。 |
| `flags`         | `u8`           | `int`          | 必填      | `RecordFlag` 位元欄位，承載事件詮釋資料（metadata）。 |
| `sequence`      | `u64`          | `int`          | 必填      | venue 序號，若無則為零。                 |
| `ts_event`      | `UnixNanos`    | `int`          | 必填      | 事件時間戳，單位奈秒。                   |
| `ts_init`       | `UnixNanos`    | `int`          | 必填      | 初始化時間戳，單位奈秒。                 |

## BookOrder 欄位

`order` 欄位包含此 delta 的 `BookOrder` payload。

| 欄位      | Rust 型別         | Python 型別 | 說明                          |
| --------- | ----------------- | ----------- | ----------------------------- |
| `side`    | `OrderSide`       | `OrderSide` | 委託（order）邊。             |
| `price`   | `Price`           | `Price`     | 委託（order）價格。           |
| `size`    | `Quantity`        | `Quantity`  | 委託（order）數量。           |
| `order_id` | `OrderId` (`u64`) | `int`      | 來源 feed 攜帶的委託（order）ID。 |

null／預設委託（order）使用 `NO_ORDER_SIDE`、零價格、零數量，且 `order_id` 為零。

## BookAction 變體

| Rust 變體         | Python 變體 | 值   | 意義                             |
| ----------------- | ----------- | ---- | -------------------------------- |
| `BookAction::Add`    | `ADD`    | `1`  | 將一筆委託（order）加入 book。     |
| `BookAction::Update` | `UPDATE` | `2`  | 更新 book 中既有的委託（order）。  |
| `BookAction::Delete` | `DELETE` | `3`  | 刪除 book 中既有的委託（order）。  |
| `BookAction::Clear`  | `CLEAR`  | `4`  | 清除 order book 狀態。             |

## 行為

- `ADD` 與 `UPDATE` delta 要求為正的委託（order）數量。
- `CLEAR` delta 會重置 book 狀態，並使用 null book order。
- `flags` 承載事件邊界與快照詮釋資料（metadata）。詳見 [Delta flags 與事件邊界](../../../../docs/concepts/data/index.md#delta-flags-and-event-boundaries)。
- Rust 提供 `OrderBookDelta::clear(...)`；Python 使用者以 `BookAction.CLEAR` 搭配 null 或預設 book order 建構 clear delta。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{BookOrder, OrderBookDelta},
    enums::{BookAction, OrderSide, RecordFlag},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let delta = OrderBookDelta::new(
    InstrumentId::from("ETHUSDT-PERP.BINANCE"),
    BookAction::Add,
    BookOrder::new(
        OrderSide::Buy,
        Price::from("2500.10"),
        Quantity::from("3.5"),
        12_345,
    ),
    RecordFlag::F_LAST as u8,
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
from nautilus_trader.model.data import OrderBookDelta
from nautilus_trader.model.enums import BookAction
from nautilus_trader.model.enums import OrderSide
from nautilus_trader.model.enums import RecordFlag

delta = OrderBookDelta(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    action=BookAction.ADD,
    order=BookOrder(
        OrderSide.BUY,
        Price.from_str("2500.10"),
        Quantity.from_str("3.5"),
        12_345,
    ),
    flags=RecordFlag.F_LAST,
    sequence=42,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [OrderBookDeltas](../../../../docs/concepts/data/order_book_deltas.md) 涵蓋 delta 的批次處理。
- [Order books](../../../../docs/concepts/order_book.md) 說明 book 型別與本地 book 狀態。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例混用 v2 頂層 `nautilus_trader.model` 與 `nautilus_trader.model.data` 深層 import（`BookOrder`／`OrderBookDelta`）——均照原文逐字保留。
- `RecordFlag` 語意（源碼 `crates/model/src/enums.rs`）：`F_LAST` 標記 venue 端同一 `instrument_id` 之 book 事件或封包的最後一則訊息；`F_SNAPSHOT` 標記來自重放來源（如快照伺服器）的訊息。事件邊界的完整說明見 data 索引（尚未翻譯）。
