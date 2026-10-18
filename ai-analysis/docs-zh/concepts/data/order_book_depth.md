# OrderBookDepth（可變深度快照）

> 原文：[docs/concepts/data/order_book_depth.md](../../../../docs/concepts/data/order_book_depth.md) · 最後對齊 `55c0e82053` · EN blob: `bd756ea679209cc9f6e0db579cf319e88ba03003`
> W0 改名（2026-10-17）：`OrderBookDepth10` → `OrderBookDepth`（頁路徑同步由 order_book_depth10.md 改名）；可變深度語義已於 W1 對齊 `55c0e82053`——改名記錄見 [w0-mapping.md](../../../reports/docs-zh-reconciliation/w0-mapping.md)
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的 book 快照頁——`OrderBookDepth` 承載買賣兩側檔位數量可變的自足式深度快照（depth snapshot）。當 venue 發布自足式快照而非增量 delta 時由 adapter 產出；兩側長度可以不同、每筆委託（order）各對應一個筆數，消費端不需維護遞增 book 狀態即可讀取當前深度。與 [QuoteTick](../../../../docs/concepts/data/quote_tick.md)（逐筆報價）、[OrderBookDelta](../../../../docs/concepts/data/order_book_delta.md)（增量串流）互補。

## 正文

`OrderBookDepth` 代表買方與賣方檔位數量可變的快照。當 venue（交易場所）發布自足式深度快照（depth snapshot）而非增量 delta 時，使用此型別。

> This type is not interchangeable with incremental `OrderBookDelta` streams.

## 欄位

| 欄位           | Rust 型別                   | Python 型別       | 必填/預設 | 說明                                     |
| -------------- | --------------------------- | ----------------- | --------- | ---------------------------------------- |
| `instrument_id` | `InstrumentId`              | `InstrumentId`    | 必填      | 此 book 所屬的金融商品（instrument）。   |
| `bids`          | `SmallVec<[BookOrder; 10]>` | `list[BookOrder]` | 必填      | 依 book 順序排列的買方檔位。             |
| `asks`          | `SmallVec<[BookOrder; 10]>` | `list[BookOrder]` | 必填      | 依 book 順序排列的賣方檔位。             |
| `bid_counts`    | `SmallVec<[u32; 10]>`       | `list[int]`       | 必填      | 每個檔位的買方委託（order）筆數。        |
| `ask_counts`    | `SmallVec<[u32; 10]>`       | `list[int]`       | 必填      | 每個檔位的賣方委託（order）筆數。        |
| `flags`         | `u8`                        | `int`             | 必填      | `RecordFlag` 位元欄位，承載事件詮釋資料（metadata）。 |
| `sequence`      | `u64`                       | `int`             | 必填      | venue 序號，若無則為零。                 |
| `ts_event`      | `UnixNanos`                 | `int`             | 必填      | 事件時間戳，單位奈秒。                   |
| `ts_init`       | `UnixNanos`                 | `int`             | 必填      | 初始化時間戳，單位奈秒。                 |

## 行為

- Rust 與 PyO3 Python 建構子接受變動長度的兩側；每一側要求每筆委託（order）各對應一個筆數。買方與賣方兩側的長度可以不同。
- 空側使用空序列。inline 容量為十，更大的快照會按需配置。
- 此型別與增量 `OrderBookDelta` 串流不可互換。

**Legacy 相容性**：

- 先前的 `OrderBookDepth10` 型別名稱已不復存在。名為 `order_book_depth10` 的 catalog 目錄仍會遷移，且 schema 詮釋資料（metadata）中儲存該型別的 Arrow 檔案仍會轉碼（transcode）。
- 舊版 C FFI 與固定深度的 SBE 編碼要求每側恰好十個檔位。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{BookOrder, OrderBookDepth},
    enums::OrderSide,
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let bids = vec![BookOrder::new(OrderSide::Buy, Price::from("2500.10"), Quantity::from("3.5"), 1)];
let asks = vec![BookOrder::new(OrderSide::Sell, Price::from("2500.20"), Quantity::from("2.0"), 2)];

let depth = OrderBookDepth::new(
    InstrumentId::from("ETHUSDT-PERP.BINANCE"),
    bids,
    asks,
    vec![1],
    vec![1],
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
from nautilus_trader.model import BookOrder
from nautilus_trader.model import OrderBookDepth
from nautilus_trader.model import OrderSide

bids = [
    BookOrder(
        OrderSide.BUY,
        Price.from_str(f"{2500.10 - i * 0.10:.2f}"),
        Quantity.from_str("3.5"),
        i + 1,
    )
    for i in range(3)
]
asks = [
    BookOrder(
        OrderSide.SELL,
        Price.from_str(f"{2500.20 + i * 0.10:.2f}"),
        Quantity.from_str("2.0"),
        i + 11,
    )
    for i in range(2)
]

depth = OrderBookDepth(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    bids=bids,
    asks=asks,
    bid_counts=[1] * len(bids),
    ask_counts=[1] * len(asks),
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

- 本頁 Python 範例 import 照原文逐字保留（EN 此範例的 import 排序非字母序——`InstrumentId`／`Price`／`Quantity` 列於 `BookOrder` 之前）。
- `SmallVec<[BookOrder; 10]>` 的 `10` 是 inline 容量（SmallVec 內聯保留的元素數）而非固定長度：不超過十個檔位的快照不額外配置記憶體，超過時才於堆積（heap）配置。這與舊版 `[BookOrder; 10]` 固定陣列（恰好十檔、不足檔位以 null／預設 book order 補滿）語義不同——本頁 W1 對齊後即為可變深度語義。
- Legacy 相容面：`order_book_depth10` 目錄名與 schema 中的 `OrderBookDepth10` 舊名僅作為讀入相容入口（catalog 遷移與 Arrow 轉碼持續支援）；C FFI 與 SBE 固定深度編碼仍要求十檔。新寫入的資料一律以 `OrderBookDepth`（可變深度）表示。
- 「與增量串流不可互換」：快照是自足式——單筆訊息即可完整重現當前深度；`OrderBookDelta` 串流需累積變動才能重建 book。兩種模態不應混接同一訂閱。
