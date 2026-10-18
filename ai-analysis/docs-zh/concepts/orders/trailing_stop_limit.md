# 追蹤停損限價委託（Trailing-Stop-Limit）

> 原文：[docs/concepts/orders/trailing_stop_limit.md](../../../../docs/concepts/orders/trailing_stop_limit.md) · 最後對齊 `55c0e82053` · EN blob: `d314cab2cfe695d8659c5026709c9858f6a4c3e6`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的追蹤停損頁——追蹤停損限價委託（trailing-stop-limit order）與追蹤停損市價委託（trailing-stop-market order）同樣讓停損觸發價隨有利行情保持固定偏移，但被觸發後釋出（release）的是一張限價委託（limit order），且在此之前限價也持續隨市場更新。提供動態追蹤保護、並以限價守住可接受的最差成交（fill）價。若 venue（交易場所）不原生支援追蹤停損，可交由 [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)機制在本地模擬。

## 正文

`FIX OrdType <40>=4` (Stop Limit) + trailing peg

追蹤停損限價委託（trailing-stop-limit order）會在市場朝有利方向移動時，讓停損觸發價與指定的市場價格保持固定偏移；被觸發時釋出（release）一張限價委託（limit order），且在此之前限價也會隨市場更新。

> A *Trailing-Stop-Limit* order keeps its stop trigger a fixed offset from the specified market price as the market moves favorably. It releases a *Limit* order when triggered, and the limit price also updates with the market until then.

## 使用情境

當你需要動態的追蹤保護、又想保留一個可接受的最差成交（fill）價時，使用追蹤停損限價委託（trailing-stop-limit order）。與停損限價委託（stop-limit order）一樣：快速反轉時，釋出（release）的限價委託（limit order）可能無法成交（fill），使部位（position）維持未平倉。

## 範例

**範例**：在 Currenex FX ECN 建立一張追蹤停損限價委託（trailing-stop-limit order），以 USD 買入（BUY）1,250,000 AUD。它以 0.71000 USD 的限價起掛，於 0.72000 USD 啟動，之後以距當前 ask 報價 0.00100 USD 的停損偏移追蹤。該委託（order）在另行通知前持續有效。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TrailingOffsetType, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};
use rust_decimal_macros::dec;
use ustr::Ustr;

let order = self.order().trailing_stop_limit(
    InstrumentId::from("AUD/USD.CURRENEX"),
    OrderSide::Buy,
    Quantity::from(1_250_000),
    Price::from("0.71000"),          // limit price
    dec!(0.00050),                   // limit_offset
    dec!(0.00100),                   // trailing_offset
    Some(TrailingOffsetType::Price), // optional (default PRICE)
    Some(Price::from("0.72000")),    // activation_price
    None,                            // trigger_price (materializes from the offset on the first trail)
    Some(TriggerType::BidAsk),       // optional (default DEFAULT)
    Some(TimeInForce::Gtc),          // optional (default GTC)
    None,                            // expire_time
    Some(false),                     // post_only (default false)
    Some(true),                      // reduce_only (default false)
    None,                            // quote_quantity (default false)
    None,                            // display_qty
    None,                            // emulation_trigger
    None,                            // trigger_instrument_id
    None,                            // exec_algorithm_id
    None,                            // exec_algorithm_params
    Some(vec![Ustr::from("TRAILING_STOP")]), // tags
    None,                            // client_order_id
);
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce
from nautilus_trader.model import TrailingOffsetType
from nautilus_trader.model import TrailingStopLimitOrder
from nautilus_trader.model import TriggerType

order: TrailingStopLimitOrder = self.order_factory.trailing_stop_limit(
    instrument_id=InstrumentId.from_str("AUD/USD.CURRENEX"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(1_250_000),
    price=Price.from_str("0.71000"),
    activation_price=Price.from_str("0.72000"),
    trigger_type=TriggerType.BID_ASK,  # <-- optional (default DEFAULT)
    limit_offset=Decimal("0.00050"),
    trailing_offset=Decimal("0.00100"),
    trailing_offset_type=TrailingOffsetType.PRICE,
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    expire_time=None,  # <-- optional (default None)
    reduce_only=True,  # <-- optional (default False)
    tags=["TRAILING_STOP"],  # <-- optional (default None)
)
```

:::info
若 `activation_price` 與 `trigger_price` 兩者皆省略，委託（order）會以當前市場價格立即啟動。第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）出來。
:::

詳見 [`TrailingStopLimitOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.TrailingStopLimitOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trailing-offset-type) — 觸發與追蹤偏移（trailing offset）類型。
- [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md) — 在不原生支援的 venue 上模擬追蹤停損。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- 檔首 `FIX OrdType` 規格行屬 FIX 協定標記，原樣保留不譯（FIX 無追蹤停損專屬 OrdType，慣例以 Stop Limit 加 trailing peg 實現）。
- 「追蹤停損限價委託（trailing-stop-limit order）」「停損限價委託（stop-limit order）」「追蹤偏移（trailing offset）」「釋出（release）」均已成登錄於 glossary B 表的譯名。範例中 `limit_offset`（限價偏移）決定觸發時限價相對觸發價的距離，與 `trailing_offset`（觸發價的追蹤偏移（trailing offset））是兩個不同的偏移參數。Python 範例採 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
