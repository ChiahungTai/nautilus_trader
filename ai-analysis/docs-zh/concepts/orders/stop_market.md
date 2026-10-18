# 停損市價委託（Stop-Market）

> 原文：[docs/concepts/orders/stop_market.md](../../../../docs/concepts/orders/stop_market.md) · 最後對齊 `55c0e82053` · EN blob: `7335414a0023f1721e0068c86faa1b138fe78522`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的條件觸發型委託（order）頁——停損市價委託（stop-market order）本身不進入撮合，而是在觸發價被觸及時釋出（release）市價委託（market order）。最常見用途是保護性停損（stop-loss）：多頭（LONG）部位（position）搭配 SELL、空頭（SHORT）部位（position）搭配 BUY；也用於突破進場。代價是觸發價不等於成交（fill）價，快速或跳空的市場可能帶來顯著滑價。與 [Stop-Limit](../../../../docs/concepts/orders/stop_limit.md)（有價格保護的變體）、[Orders 索引](../../../../docs/concepts/orders/index.md#trigger-type)（觸發型別等執行指示）互補。

## 正文

`FIX OrdType <40>=3` (Stop)

停損市價委託（stop-market order）會在觸發價被觸及時釋出（release）市價委託（market order）。它常被用作停損（stop-loss）：針對多頭（LONG）部位（position）的 SELL 委託（order），或針對空頭（SHORT）部位（position）的 BUY 委託（order）。

## 使用情境

使用停損市價委託（stop-market order）在價位被突破後優先執行。例子包括保護性停損（stop-loss）或突破進場。

觸發價**不是保證的成交（fill）價格**。快速或跳空的市場可能產生可觀的滑價。釋出（release）的委託（order）仍可能被駁回，或在沒有可交易市場時維持未成交（fill）。停損限價委託（stop-limit order）則改為提供價格保護，但可能不成交（fill）。

> The trigger price is **not a guaranteed fill price**. A fast or gapping market can produce substantial slippage. The released order can still be rejected or stay unfilled when no market is available.

## 範例

**範例**：在 Binance 現貨／保證金（Spot/Margin）交易所建立一張停損市價委託（stop-market order），SELL（賣出）1 BTC。設定觸發價 100,000 USDT，並讓委託（order）在另行通知前持續有效。

```rust tab="Rust"
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};

let order = self.order().stop_market(
    InstrumentId::from("BTCUSDT.BINANCE"),
    OrderSide::Sell,
    Quantity::from(1),
    Price::from("100000"),
    Some(TriggerType::LastPrice), // optional (default DEFAULT)
    Some(TimeInForce::Gtc),       // optional (default GTC)
    None,                         // expire_time
    Some(false),                  // reduce_only (default false)
    None,                         // quote_quantity (default false)
    None,                         // display_qty
    None,                         // emulation_trigger
    None,                         // trigger_instrument_id
    None,                         // exec_algorithm_id
    None,                         // exec_algorithm_params
    None,                         // tags
    None,                         // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import StopMarketOrder
from nautilus_trader.model import TimeInForce
from nautilus_trader.model import TriggerType

order: StopMarketOrder = self.order_factory.stop_market(
    instrument_id=InstrumentId.from_str("BTCUSDT.BINANCE"),
    order_side=OrderSide.SELL,
    quantity=Quantity.from_int(1),
    trigger_price=Price.from_int(100_000),
    trigger_type=TriggerType.LAST_PRICE,  # <-- optional (default DEFAULT)
    time_in_force=TimeInForce.GTC,  # <-- optional (default GTC)
    expire_time=None,  # <-- optional (default None)
    reduce_only=False,  # <-- optional (default False)
    tags=None,  # <-- optional (default None)
)
```

詳見 [`StopMarketOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.StopMarketOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trigger-type) — 觸發型別與其他執行指示。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 在 venue 原生不支援條件單（conditional order）時，以 emulation 提供這類委託（order）。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 「停損市價委託（stop-market order）」為本頁起用的複合譯名——glossary 目前僅登錄通稱「停損單（stop order）」（stop order 家族）與「市價委託（market order）」，此複合詞已列入 glossary 建議。
- 「在另行通知前持續有效」對應原文 "active until further notice"，即有效時間（time-in-force）的 GTC 語意（範例程式碼中 `TimeInForce.Gtc` 為預設值）。
- 「駁回」對應 venue 端否決語境（`OrderRejected` 家族，非風控本地否決的「拒絕（denied）」），區分見 glossary。
- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（同 bar.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
