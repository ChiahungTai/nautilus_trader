# 觸價（touch price）市價委託（Market-If-Touched）

> 原文：[docs/concepts/orders/market_if_touched.md](../../../../docs/concepts/orders/market_if_touched.md) · 最後對齊 `55c0e82053` · EN blob: `c77f9a16e73099647cc9016c7539386b9dd7fe66`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的條件單（conditional order）頁——觸價（touch price）市價委託（market-if-touched order，常用簡稱 MIT）在觸發價被觸及時，釋出（release）一張市價委託（market order），觸發方向與停損單（stop order）相反：買在當前市場下方、賣在上方。典型用途是回檔進場，或對既有部位（position）停利（take-profit）出場；若 venue（交易場所）不原生支援，可交由 [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)機制在本地模擬。

## 正文

`FIX OrdType <40>=J` (Market If Touched)

觸價（touch price）市價委託（market-if-touched order）在觸發價被觸及時，釋出（release）一張市價委託（market order）。交易者常用它在回檔時進場，或停利（take-profit）出場。停利（take-profit）委託（order）會對多頭（LONG）部位（position）賣出，或對空頭（SHORT）部位（position）買入。

> A *Market-If-Touched* order releases a *Market* order when its trigger price is reached.

## 使用情境

當目標價被觸及、而你優先考慮執行時，使用觸價（touch price）市價委託（market-if-touched order）。它的觸發方向與停損單（stop order）相反——例如在當前市場下方買入、或在上方賣出。觸價（touch price）並不保證成交（fill）價格：釋出（release）的市價委託（market order）仍可能滑價、被駁回（rejected）或保持未成交（fill）。

## 範例

**範例**：在 Binance Futures 建立一張觸價（touch price）市價委託（market-if-touched order），SELL（賣出）10 口 ETHUSDT-PERP 永續合約。設定觸發價 10,000 USDT，並讓委託（order）在另行通知前持續有效。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};
use ustr::Ustr;

let order = self.order().market_if_touched(
    InstrumentId::from("ETHUSDT-PERP.BINANCE"),
    OrderSide::Sell,
    Quantity::from(10),
    Price::from("10000.00"),
    Some(TriggerType::LastPrice),    // optional (default DEFAULT)
    Some(TimeInForce::Gtc),          // optional (default GTC)
    None,                            // expire_time
    Some(false),                     // reduce_only (default false)
    None,                            // quote_quantity (default false)
    None,                            // emulation_trigger
    None,                            // trigger_instrument_id
    None,                            // exec_algorithm_id
    None,                            // exec_algorithm_params
    Some(vec![Ustr::from("ENTRY")]), // tags
    None,                            // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import MarketIfTouchedOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce
from nautilus_trader.model import TriggerType

order: MarketIfTouchedOrder = self.order_factory.market_if_touched(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    order_side=OrderSide.SELL,
    quantity=Quantity.from_int(10),
    trigger_price=Price.from_str("10_000.00"),
    trigger_type=TriggerType.LAST_PRICE,  # <-- optional (default DEFAULT)
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    expire_time=None,  # <-- optional (default None)
    reduce_only=False,  # <-- optional (default False)
    tags=["ENTRY"],  # <-- optional (default None)
)
```

詳見 [`MarketIfTouchedOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.MarketIfTouchedOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trigger-type) — 觸發類型與其他執行指示。
- [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md) — 在不原生支援的 venue 上模擬條件單（conditional order）。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- 檔首 `FIX OrdType` 規格行屬 FIX 協定標記，原樣保留不譯。
- 「觸價（touch price）市價委託（market-if-touched order）」為 glossary 未登錄的新譯名（zh-TW 業界慣稱 MIT，corpus spec_exec_testing.md 亦用此簡稱）；「觸價（touch price）」「釋出（release）」同為新詞——均建議入表。Python 範例採 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
