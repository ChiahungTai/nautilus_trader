# 市價轉限價委託（Market-To-Limit）

> 原文：[docs/concepts/orders/market_to_limit.md](../../../../docs/concepts/orders/market_to_limit.md) · 最後對齊 `55c0e82053` · EN blob: `72c5d343706ead6fa97890970151930d16712cfa`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的混合型委託（order）頁——市價轉限價委託（market-to-limit order）先以市價委託（market order）身分送出，首次成交（fill）後將未成交（fill）數量轉為掛在該成交（fill）價的限價委託（limit order）。設計目的：以最佳可得價格取用流動性、但不一路掃過更深檔位，適合薄弱的 order book 或需要限制市場衝擊的大額委託（order）；若市場離開首次成交（fill）價，剩餘量可能一直未成交（fill）。與 [Market](../../../../docs/concepts/orders/market.md)、[Limit](../../../../docs/concepts/orders/limit.md)（兩個組成階段各自的型別頁）互補。

## 正文

`FIX OrdType <40>=K` (Market With Left Over as Limit)

市價轉限價委託（market-to-limit order）以市價委託（market order）送出。首次成交（fill）後，任何未成交（fill）數量會以該成交（fill）價格掛為限價委託（limit order）。

## 使用情境

使用市價轉限價委託（market-to-limit order）以最佳可得價格取用流動性，而不一路掃過更深的檔位。這適合薄弱的 order book，或限制進一步市場衝擊很重要的大額委託（order）。若市場價格離開首次成交（fill）價，剩餘數量可能維持未成交（fill）。

> Use a *Market-To-Limit* order to take liquidity at the best available price without sweeping deeper levels.

## 範例

**範例**：在 Interactive Brokers 的 [IdealPro](https://ibkr.info/node/1708) Forex ECN 上，建立以 JPY 買進（BUY）200,000 USD 的市價轉限價委託（market-to-limit order）。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce},
    identifiers::InstrumentId,
    types::Quantity,
};

let order = self.order().market_to_limit(
    InstrumentId::from("USD/JPY.IDEALPRO"),
    OrderSide::Buy,
    Quantity::from(200_000),
    Some(TimeInForce::Gtc), // optional (default GTC)
    None,                   // expire_time
    Some(false),            // reduce_only (default false)
    None,                   // quote_quantity (default false)
    None,                   // display_qty (default full display)
    None,                   // exec_algorithm_id
    None,                   // exec_algorithm_params
    None,                   // tags
    None,                   // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import MarketToLimitOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce

order: MarketToLimitOrder = self.order_factory.market_to_limit(
    instrument_id=InstrumentId.from_str("USD/JPY.IDEALPRO"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(200_000),
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    reduce_only=False,  # <-- optional (default False)
    display_qty=None,  # <-- optional (default None which indicates full display)
    tags=None,  # <-- optional (default None)
)
```

詳見 [`MarketToLimitOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.MarketToLimitOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指示與 order factory。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 「市價轉限價委託（market-to-limit order）」為本頁起用的複合譯名（glossary 未登錄，已列入建議）。FIX OrdType `K` 的正式名稱 "Market With Left Over as Limit"（剩餘量轉限價的市價單）點明此型別的兩段式行為。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（同 bar.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
