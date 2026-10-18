# 限價委託（Limit）

> 原文：[docs/concepts/orders/limit.md](../../../../docs/concepts/orders/limit.md) · 最後對齊 `55c0e82053` · EN blob: `c703f5712bb6e330806b4c10da360b0398cc0fb8`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的價格控制型委託（order）頁——限價委託（limit order）以指定價格掛在 limit order book 上，只在該價格或更佳時成交（fill），是控制執行價格（並在適當時機提供流動性）的基本工具：造市（market making）、在選定價位分批進出部位（position）、搭配 post-only 爭取 maker 費率。它保證「不會成交（fill）得比限價差」，代價是可能一直未成交（fill）或只部分成交（fill）。與 [Market](../../../../docs/concepts/orders/market.md)（無價格保護的對比）、[Emulated orders](../../../../docs/concepts/orders/emulated.md)（觸發後轉為市價釋出（release）的 emulation 機制）互補。

## 正文

`FIX OrdType <40>=2`

限價委託（limit order）以指定價格掛在 limit order book 上，且只在該價格或更佳的價格執行。

## 使用情境

使用限價委託（limit order）控制執行價格，並在適當時機提供流動性。常見用途包括造市（market making）、在選定價位分批建立或了結部位（position），以及搭配 post-only 爭取 maker 費率。該委託（order）不會以劣於限價的價格成交（fill），但可能一直未成交（fill），或只部分成交（fill）。

> The order cannot fill worse than its limit price, but it may stay unfilled or fill only partially.

## 範例

**範例**：在 Binance Futures 加密交易所建立一張限價委託（limit order），SELL（賣出）20 口 ETHUSDT-PERP 永續合約。設定 5000 USDT 的限價，以扮演造市（market making）角色。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let order = self.order().limit(
    InstrumentId::from("ETHUSDT-PERP.BINANCE"),
    OrderSide::Sell,
    Quantity::from(20),
    Price::from("5000.00"),
    Some(TimeInForce::Gtc), // optional (default GTC)
    None,                   // expire_time
    Some(true),             // post_only (default false)
    Some(false),            // reduce_only (default false)
    None,                   // quote_quantity (default false)
    None,                   // display_qty (default full display)
    None,                   // emulation_trigger
    None,                   // trigger_instrument_id
    None,                   // exec_algorithm_id
    None,                   // exec_algorithm_params
    None,                   // tags
    None,                   // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import LimitOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce

order: LimitOrder = self.order_factory.limit(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    order_side=OrderSide.SELL,
    quantity=Quantity.from_int(20),
    price=Price.from_str("5_000.00"),
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    expire_time=None,  # <-- optional (default None)
    post_only=True,  # <-- optional (default False)
    reduce_only=False,  # <-- optional (default False)
    display_qty=None,  # <-- optional (default None which indicates full display)
    tags=None,  # <-- optional (default None)
)
```

詳見 [`LimitOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.LimitOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指示與 order factory。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 對限價委託（limit order）做 emulation，觸發時釋出（release）為市價委託（market order）。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文敘述限價 "5000 USDT"，Rust 範例以 `Price::from("5000.00")`、Python 以 `Price.from_str("5_000.00")` 表示——同一價格的不同字串寫法（Python 底線為數值分隔慣例）；實際精度以金融商品（instrument）的 price increment 為準。
- Rust 端參數較 Python 端多（`display_qty`、`emulation_trigger`、`trigger_instrument_id`、`client_order_id` 等），Python 端僅暴露常用子集。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（同 bar.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
