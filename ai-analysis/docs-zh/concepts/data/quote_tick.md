# QuoteTick（quote tick）

> 原文：[docs/concepts/data/quote_tick.md](../../../../docs/concepts/data/quote_tick.md) · 最後對齊 `55c0e82053` · EN blob: `65d47ce2a965afebaa8d870cb5b27279410cc553`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的逐筆資料頁之一——`QuoteTick` 承載單一金融商品（instrument）最佳報價層（top of book）的買賣價量。由 venue 端 adapter 發布、資料引擎（data engine）分派給訂閱者；回測中 L1 撮合以 quote 為基準，它也是 quote 對 bar 聚合的輸入。與 [TradeTick](../../../../docs/concepts/data/trade_tick.md)（撮合事件逐筆）、[OrderBookDepth](../../../../docs/concepts/data/order_book_depth.md)（快照型）互補。

## 正文

`QuoteTick` 代表單一金融商品（instrument）最佳報價層（top of book）的買價與賣價：特定事件時間上可用的最佳價格與數量。

> `QuoteTick` represents the top-of-book bid and ask for one instrument: the best available prices and sizes at a specific event time.

## 欄位

| 欄位           | Rust 型別      | Python 型別    | 必填/預設 | 說明                              |
| -------------- | -------------- | -------------- | --------- | --------------------------------- |
| `instrument_id` | `InstrumentId` | `InstrumentId` | 必填      | 此報價所屬的金融商品（instrument）。 |
| `bid_price`     | `Price`        | `Price`        | 必填      | 最佳買價。                        |
| `ask_price`     | `Price`        | `Price`        | 必填      | 最佳賣價。                        |
| `bid_size`      | `Quantity`     | `Quantity`     | 必填      | 最佳買價上的可用數量。            |
| `ask_size`      | `Quantity`     | `Quantity`     | 必填      | 最佳賣價上的可用數量。            |
| `ts_event`      | `UnixNanos`    | `int`          | 必填      | 事件時間戳，單位奈秒。            |
| `ts_init`       | `UnixNanos`    | `int`          | 必填      | 初始化時間戳，單位奈秒。          |

## 行為

- 買價與賣價必須使用相同精度。
- 買量與賣量必須使用相同精度。
- `extract_price(...)` 回傳 `BID`、`ASK` 或 `MID` 價格，`extract_size(...)` 回傳對應的數量；其他價格型別視為錯誤。
- `MID` 結果多攜帶一位精度，上限為 `FIXED_PRECISION`。
- quote bar 可使用 `BID`、`ASK` 或 `MID` 價格型別。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::QuoteTick,
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let quote = QuoteTick::new(
    InstrumentId::from("AUD/USD.SIM"),
    Price::from("0.65000"),
    Price::from("0.65002"),
    Quantity::from("1000000"),
    Quantity::from("1200000"),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import QuoteTick

quote = QuoteTick(
    instrument_id=InstrumentId.from_str("AUD/USD.SIM"),
    bid_price=Price.from_str("0.65000"),
    ask_price=Price.from_str("0.65002"),
    bid_size=Quantity.from_int(1_000_000),
    ask_size=Quantity.from_int(1_200_000),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [OrderBookDepth](../../../../docs/concepts/data/order_book_depth.md) 涵蓋含頂部檔位的可變深度快照（depth snapshot）。
- [bar 與聚合](../../../../docs/concepts/data/index.md#bars-and-aggregation) 涵蓋 quote 對 bar 的聚合。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- 「相同精度」指 `Price`／`Quantity` 固定點表示的小數位數必須一致；實務上通常同源於金融商品（instrument）定義的 `price_precision`／`size_precision`。
- `MID` 價格基準即最佳買賣價的中點，是買賣價差（bid-ask spread）與多種指標的計算基準。
