# 追蹤停損市價委託（Trailing-Stop-Market）

> 原文：[docs/concepts/orders/trailing_stop_market.md](../../../../docs/concepts/orders/trailing_stop_market.md) · 最後對齊 `55c0e82053` · EN blob: `47a42360117f958d5a6a0b6f1374a71a44de878a`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的追蹤停損頁——追蹤停損市價委託（trailing-stop-market order）讓停損觸發價在市場朝有利方向移動時，與指定市場價格保持固定偏移；被觸發後釋出（release）一張市價委託（market order）。用途是在讓部位（position）隨行情延續的同時保護既有獲利；偏移可用價格或基點（basis point）表達。若 venue（交易場所）不原生支援追蹤停損，可交由 [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)機制在本地模擬。

## 正文

`FIX OrdType <40>=3` (Stop) + trailing peg

追蹤停損市價委託（trailing-stop-market order）會在市場朝有利方向移動時，讓停損觸發價與指定的市場價格保持固定偏移；被觸發時釋出（release）一張市價委託（market order）。

> A *Trailing-Stop-Market* order keeps its stop trigger a fixed offset from the specified market price as the market moves favorably.

## 使用情境

使用追蹤停損市價委託（trailing-stop-market order），在讓部位（position）隨有利行情繼續延續的同時保護既有獲利。偏移設得太緊，可能在日常波動中就被觸發；設得太寬，則可能回吐較多獲利。急遽反轉時，釋出（release）的市價委託（market order）也可能滑價、被駁回（rejected）或保持未成交（fill）。

## 範例

**範例**：在 Binance Futures 建立一張追蹤停損市價委託（trailing-stop-market order），SELL（賣出）10 口 COIN-M 保證金的 ETHUSD-PERP 永續合約。它在 5,000 USD 的價格啟動，之後以距當前最後成交（fill）價 1%（以基點（basis point）計）的追蹤偏移（trailing offset）追蹤市場。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TrailingOffsetType, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};
use rust_decimal::Decimal;
use ustr::Ustr;

let order = self.order().trailing_stop_market(
    InstrumentId::from("ETHUSD-PERP.BINANCE"),
    OrderSide::Sell,
    Quantity::from(10),
    Decimal::from(100),                    // trailing_offset
    Some(TrailingOffsetType::BasisPoints), // optional (default PRICE)
    Some(Price::from("5000")),             // activation_price
    None,                                  // trigger_price (materializes from the offset on the first trail)
    Some(TriggerType::LastPrice),          // optional (default DEFAULT)
    Some(TimeInForce::Gtc),                // optional (default GTC)
    None,                                  // expire_time
    Some(true),                            // reduce_only (default false)
    None,                                  // quote_quantity (default false)
    None,                                  // display_qty
    None,                                  // emulation_trigger
    None,                                  // trigger_instrument_id
    None,                                  // exec_algorithm_id
    None,                                  // exec_algorithm_params
    Some(vec![Ustr::from("TRAILING_STOP-1")]), // tags
    None,                                  // client_order_id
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
from nautilus_trader.model import TrailingStopMarketOrder
from nautilus_trader.model import TriggerType

order: TrailingStopMarketOrder = self.order_factory.trailing_stop_market(
    instrument_id=InstrumentId.from_str("ETHUSD-PERP.BINANCE"),
    order_side=OrderSide.SELL,
    quantity=Quantity.from_int(10),
    activation_price=Price.from_str("5_000"),
    trigger_type=TriggerType.LAST_PRICE,  # <-- optional (default DEFAULT)
    trailing_offset=Decimal(100),
    trailing_offset_type=TrailingOffsetType.BASIS_POINTS,
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    expire_time=None,  # <-- optional (default None)
    reduce_only=True,  # <-- optional (default False)
    tags=["TRAILING_STOP-1"],  # <-- optional (default None)
)
```

:::info
若 `activation_price` 與 `trigger_price` 兩者皆省略，委託（order）會以當前市場價格立即啟動。第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）出來。
:::

詳見 [`TrailingStopMarketOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.TrailingStopMarketOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trailing-offset-type) — 觸發與追蹤偏移（trailing offset）類型。
- [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md) — 在不原生支援的 venue 上模擬追蹤停損。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- 檔首 `FIX OrdType` 規格行屬 FIX 協定標記，原樣保留不譯（FIX 無追蹤停損專屬 OrdType，慣例以 Stop 加 trailing peg 實現）。
- 「追蹤停損市價委託（trailing-stop-market order）」「追蹤偏移（trailing offset）」「啟動價格（activation price）」「基點（basis point）」「釋出（release）」均已成登錄於 glossary B 表的譯名；「追蹤偏移（trailing offset）」在 corpus execution.md（`MISSING_TRAILING_OFFSET` 等列）已有裸用先例。Rust 範例註解 `trigger_price (materializes from the offset on the first trail)` 對應文末 `:::info` 區塊中「第一次更新時，其觸發價會由 `trailing_offset` 物化（materialize）」一語。Python 範例採 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
