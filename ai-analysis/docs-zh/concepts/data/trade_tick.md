# TradeTick（trade tick）

> 原文：[docs/concepts/data/trade_tick.md](../../../../docs/concepts/data/trade_tick.md) · 最後對齊 `55c0e82053` · EN blob: `9652500f4ced80d646c07335696f9e0ce14b6a68`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的逐筆資料頁之一——`TradeTick` 承載 venue 撮合事件的市場成交價、成交量與主動方（aggressor side）。由 venue 端 adapter 發布、資料引擎（data engine）分派；回測的 trade 驅動撮合以此判定掛單（resting order）的成交（fill），資訊驅動 bar 聚合也依賴其 `aggressor_side`。與 [QuoteTick](../../../../docs/concepts/data/quote_tick.md)（報價側逐筆）、[Bar](../../../../docs/concepts/data/bar.md)（聚合產物）互補。

## 正文

`TradeTick` 代表來自 venue（交易場所）的單筆已執行交易或撮合事件。它攜帶市場成交價、成交量、主動方（aggressor side）與 venue 指派的交易 ID。

> Information-driven bars require `TradeTick` data because they use `aggressor_side`.

## 欄位

| 欄位            | Rust 型別       | Python 型別     | 必填/預設 | 說明                               |
| --------------- | --------------- | --------------- | --------- | ---------------------------------- |
| `instrument_id`  | `InstrumentId`  | `InstrumentId`  | 必填      | 此筆交易所屬的金融商品（instrument）。 |
| `price`          | `Price`         | `Price`         | 必填      | 市場成交價。                               |
| `size`           | `Quantity`      | `Quantity`      | 必填      | 成交量。                           |
| `aggressor_side` | `AggressorSide` | `AggressorSide` | 必填      | `BUY`、`SELL` 或 `NO_AGGRESSOR`。  |
| `trade_id`       | `TradeId`       | `TradeId`       | 必填      | venue 指派的撮合 ID。              |
| `ts_event`       | `UnixNanos`     | `int`           | 必填      | 事件時間戳，單位奈秒。             |
| `ts_init`        | `UnixNanos`     | `int`           | 必填      | 初始化時間戳，單位奈秒。           |

## 行為

- `size` 必須為正。
- 資訊驅動 bar 需要 `TradeTick` 資料，因為它們使用 `aggressor_side`。
- trade bar 使用 `LAST` 價格型別。
- 當 venue 有提供時，`trade_id` 應對該 venue 事件保持穩定。
- 解析與反序列化接受已棄用的 `BUYER`／`SELLER` 值；字串輸出恆為標準形式的 `BUY`／`SELL`。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::TradeTick,
    enums::AggressorSide,
    identifiers::{InstrumentId, TradeId},
    types::{Price, Quantity},
};

let trade = TradeTick::new(
    InstrumentId::from("BTCUSDT.BINANCE"),
    Price::from("65000.10"),
    Quantity::from("0.25"),
    AggressorSide::Buy,
    TradeId::from("123456789"),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import TradeId
from nautilus_trader.model import TradeTick
from nautilus_trader.model import AggressorSide

trade = TradeTick(
    instrument_id=InstrumentId.from_str("BTCUSDT.BINANCE"),
    price=Price.from_str("65000.10"),
    size=Quantity.from_str("0.25"),
    aggressor_side=AggressorSide.BUY,
    trade_id=TradeId("123456789"),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [Bar](../../../../docs/concepts/data/bar.md) 涵蓋 trade 對 bar 的聚合。
- [資訊驅動 bar](../../../../docs/concepts/data/index.md#information-driven-bars) 說明主動方（aggressor side）的用途。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- `BUYER`／`SELLER` 是 v1 的序列化值——v2 的 `AggressorSide` 輸出標準化為 `BUY`／`SELL`，解析端對舊值保留寬容（`crates/model/src/enums.rs` 中 `serialize = "BUYER"` 等標註為 deprecated），以相容既有錄製資料。
