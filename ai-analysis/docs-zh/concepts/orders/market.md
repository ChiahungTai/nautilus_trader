# 市價委託（Market）

> 原文：[docs/concepts/orders/market.md](../../../../docs/concepts/orders/market.md) · 最後對齊 `55c0e82053` · EN blob: `8be8a33f2cdc0193dd246084728a39ca8983373a`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群最基礎的委託（order）型別頁——市價委託（market order）不指定價格，指示 venue 立即以最佳可得價格成交（fill）。適合「執行速度優先於精確價格」的場景（緊急風險削減、進入流動性佳且變動快速的市場），代價是沒有價格保護：價差成本、滑價與無市場可交易的風險都由下單方承擔。與 [Orders 索引](../../../../docs/concepts/orders/index.md)（委託（order）概念總覽與 order factory）、[Execution](../../../../docs/concepts/execution/index.md)（委託（order）送達 venue 的流程）互補。

## 正文

`FIX OrdType <40>=1`

市價委託（market order）指示 venue（交易場所）立即以當時最佳可得價格交易某數量。它也可以攜帶有效時間（time-in-force）與 reduce-only 指示。

## 使用情境

當「迅速執行」比「精確價格」更重要時使用市價委託（market order）。例子包括緊急的風險削減，或進入流動性佳、變動快速的市場。

市價委託（market order）**沒有價格保護**。它可能產生價差成本與滑價。當沒有可交易的市場時，venue 仍可能駁回該委託（order）或讓它維持未成交（fill）。

> A *Market* order has **no price protection**. It can incur spread costs and slippage. The venue can still reject it or leave it unfilled when no market is available.

## 範例

**範例**：在 Interactive Brokers 的 [IdealPro](https://ibkr.info/node/1708) Forex ECN 上，建立以 USD 買進（BUY）100,000 AUD 的市價委託（market order）。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce},
    identifiers::InstrumentId,
    types::Quantity,
};
use ustr::Ustr;

let order = self.order().market(
    InstrumentId::from("AUD/USD.IDEALPRO"),
    OrderSide::Buy,
    Quantity::from(100_000),
    Some(TimeInForce::Ioc),          // optional (default GTC)
    Some(false),                     // reduce_only (default false)
    None,                            // quote_quantity (default false)
    None,                            // exec_algorithm_id
    None,                            // exec_algorithm_params
    Some(vec![Ustr::from("ENTRY")]), // tags
    None,                            // client_order_id (auto-generated if None)
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import MarketOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce

order: MarketOrder = self.order_factory.market(
    instrument_id=InstrumentId.from_str("AUD/USD.IDEALPRO"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(100_000),
    time_in_force=TimeInForce.IOC,  # <-- optional (default GTC)
    reduce_only=False,  # <-- optional (default False)
    tags=["ENTRY"],  # <-- optional (default None)
)
```

詳見 [`MarketOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.MarketOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md) — 委託（order）概念、執行指示與 order factory。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 bar.md 慣例）。
- 兩種語言的下單入口不同：Rust 走 `self.order()`（v2 Rust API 暴露的 order factory 存取器），Python 走 `self.order_factory`。可選參數（`time_in_force`、`reduce_only`、`quote_quantity`、Rust 端另有 `client_order_id` 與 `exec_algorithm_id` 等）的預設值以程式碼註解為準。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
