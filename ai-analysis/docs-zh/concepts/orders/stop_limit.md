# 停損限價委託（Stop-Limit）

> 原文：[docs/concepts/orders/stop_limit.md](../../../../docs/concepts/orders/stop_limit.md) · 最後對齊 `55c0e82053` · EN blob: `f6910408d796cb59e888f15b9bef0475d1289ce6`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群條件觸發型的第二頁——停損限價委託（stop-limit order）在觸發價被觸及時，於指定價格釋出（release）限價委託（limit order），比停損市價委託（stop-market order）多一層價格保護：成交（fill）不會劣於限價。適合「停損觸發還必須約束最差可接受價格」的場景（有價格保護的出場、突破進場）；代價是市場跳空同時穿越觸發價與限價時可能完全不成交（fill），使部位（position）失去保護。與 [Stop-Market](../../../../docs/concepts/orders/stop_market.md)、[Orders 索引](../../../../docs/concepts/orders/index.md#trigger-type)（觸發型別等執行指示）互補。

## 正文

`FIX OrdType <40>=4` (Stop Limit)

停損限價委託（stop-limit order）會在觸發價被觸及時，以指定價格釋出（release）限價委託（limit order）。

## 使用情境

當停損觸發還必須約束最差可接受的成交（fill）價格時，使用停損限價委託（stop-limit order），例如有價格保護的出場或突破進場。若市場跳空同時穿越觸發價與限價，該委託（order）可能不成交（fill），而使部位（position）暴露在無保護狀態。

> If the market gaps through both the trigger and limit, the order may not fill and can leave a position unprotected.

## 範例

**範例**：在 Currenex FX ECN 建立一張停損限價委託（stop-limit order），BUY（買入）50,000 GBP。設定限價 1.3000 USD、觸發價 1.30010 USD。該委託（order）於建立一小時後到期。

```rust tab="Rust"
use nautilus_core::DurationNanos;
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let expire_time = self.clock().timestamp_ns() + DurationNanos::from_mins(60);
let order = self.order().stop_limit(
    InstrumentId::from("GBP/USD.CURRENEX"),
    OrderSide::Buy,
    Quantity::from(50_000),
    Price::from("1.30000"),
    Price::from("1.30010"),
    Some(TriggerType::BidAsk), // optional (default DEFAULT)
    Some(TimeInForce::Gtd),    // optional (default GTC)
    Some(expire_time),         // one hour from now
    Some(true),                // post_only (default false)
    Some(false),               // reduce_only (default false)
    None,                      // quote_quantity (default false)
    None,                      // display_qty
    None,                      // emulation_trigger
    None,                      // trigger_instrument_id
    None,                      // exec_algorithm_id
    None,                      // exec_algorithm_params
    None,                      // tags
    None,                      // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import StopLimitOrder
from nautilus_trader.model import TimeInForce
from nautilus_trader.model import TriggerType

order: StopLimitOrder = self.order_factory.stop_limit(
    instrument_id=InstrumentId.from_str("GBP/USD.CURRENEX"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(50_000),
    price=Price.from_str("1.30000"),
    trigger_price=Price.from_str("1.30010"),
    trigger_type=TriggerType.BID_ASK,  # <-- optional (default DEFAULT)
    time_in_force=TimeInForce.GTD,  # <-- optional (default GTC)
    expire_time=self.clock.timestamp_ns() + 3_600_000_000_000,
    post_only=True,  # <-- optional (default False)
    reduce_only=False,  # <-- optional (default False)
    tags=None,  # <-- optional (default None)
)
```

詳見 [`StopLimitOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.StopLimitOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trigger-type) — 觸發型別與其他執行指示。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 在 venue 原生不支援條件單（conditional order）時，以 emulation 提供這類委託（order）。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 「停損限價委託（stop-limit order）」為本頁起用的複合譯名——glossary 目前僅登錄通稱「停損單（stop order）」（stop order 家族）與「限價委託（limit order）」，此複合詞已列入 glossary 建議。
- 原文範例敘述寫限價 "1.3000 USD"，而程式碼以 `Price::from("1.30000")` 表示——同一價格，字串位數僅是寫法差異；實際精度以金融商品（instrument）的 price increment 為準。
- 觸發型別 `TriggerType::BidAsk`（Python `BID_ASK`）表示以 bid／ask 觸及判定；範例同時示範 GTD 到期（`expire_time` 為建立時間加一小時；Rust 端以 `DurationNanos::from_mins(60)` 表示，Python 端仍以奈秒整數 `3_600_000_000_000` 表示）。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（同 bar.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
