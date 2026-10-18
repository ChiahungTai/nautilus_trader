# 觸價（touch price）限價委託（Limit-If-Touched）

> 原文：[docs/concepts/orders/limit_if_touched.md](../../../../docs/concepts/orders/limit_if_touched.md) · 最後對齊 `55c0e82053` · EN blob: `84840f6aab36ce301461d9e664011853f4ff92ac`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

orders/ 群的條件單（conditional order）頁——觸價（touch price）限價委託（limit-if-touched order，常用簡稱 LIT）在觸發價被觸及時，於指定價格釋出（release）一張限價委託（limit order），兼具觸發條件與限價保護。適合「價格接近目標時才掛出停利（take-profit）限價單」的場景，但觸發後市場穿越限價時可能無法成交（fill）；若 venue（交易場所）不原生支援，可交由 [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)機制在本地模擬。

## 正文

`FIX OrdType <40>` no dedicated value (commonly `4` Stop Limit with a favorable trigger)

觸價（touch price）限價委託（limit-if-touched order）在觸發價被觸及時，於指定價格釋出（release）一張限價委託（limit order）。

> A *Limit-If-Touched* order releases a *Limit* order at the specified price when its trigger price is reached.

## 使用情境

使用觸價（touch price）限價委託（limit-if-touched order），讓帶價格保護的委託（order）只在觸發條件被觸及後才生效——例如在價格接近目標時才掛出停利（take-profit）限價委託（limit order），而不是提早就讓它成為掛單（resting order）。與停損限價委託（stop-limit order）一樣：若觸發後市場穿越限價，委託（order）可能無法成交（fill）。

## 範例

**範例**：在 Binance Futures 建立一張觸價（touch price）限價委託（limit-if-touched order），BUY（買入）5 口 BTCUSDT-PERP 永續合約。設定限價 30,100 USDT、觸發價 30,150 USDT。該委託（order）於建立一小時後到期。

```rust tab="Rust"
use nautilus_core::DurationNanos;
use nautilus_model::{
    enums::{OrderSide, TimeInForce, TriggerType},
    identifiers::InstrumentId,
    types::{Price, Quantity},
};
use ustr::Ustr;

let expire_time = self.clock().timestamp_ns() + DurationNanos::from_mins(60);
let order = self.order().limit_if_touched(
    InstrumentId::from("BTCUSDT-PERP.BINANCE"),
    OrderSide::Buy,
    Quantity::from(5),
    Price::from("30100"),
    Price::from("30150"),
    Some(TriggerType::LastPrice), // optional (default DEFAULT)
    Some(TimeInForce::Gtd),       // optional (default GTC)
    Some(expire_time),            // one hour from now
    Some(true),                   // post_only (default false)
    Some(false),                  // reduce_only (default false)
    None,                         // quote_quantity (default false)
    None,                         // display_qty
    None,                         // emulation_trigger
    None,                         // trigger_instrument_id
    None,                         // exec_algorithm_id
    None,                         // exec_algorithm_params
    Some(vec![Ustr::from("TAKE_PROFIT")]), // tags
    None,                         // client_order_id
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import LimitIfTouchedOrder
from nautilus_trader.model import OrderSide
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import TimeInForce
from nautilus_trader.model import TriggerType

order: LimitIfTouchedOrder = self.order_factory.limit_if_touched(
    instrument_id=InstrumentId.from_str("BTCUSDT-PERP.BINANCE"),
    order_side=OrderSide.BUY,
    quantity=Quantity.from_int(5),
    price=Price.from_str("30_100"),
    trigger_price=Price.from_str("30_150"),
    trigger_type=TriggerType.LAST_PRICE,  # <-- optional (default DEFAULT)
    time_in_force=TimeInForce.GTD,  # <-- optional (default GTC)
    expire_time=self.clock.timestamp_ns() + 3_600_000_000_000,
    post_only=True,  # <-- optional (default False)
    reduce_only=False,  # <-- optional (default False)
    tags=["TAKE_PROFIT"],  # <-- optional (default None)
)
```

詳見 [`LimitIfTouchedOrder` API 參考](https://nautilustrader.io/docs/python-api-latest/model/orders.html#nautilus_trader.model.LimitIfTouchedOrder)。

## 相關指南

- [Orders](../../../../docs/concepts/orders/index.md#trigger-type) — 觸發類型與其他執行指示。
- [Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md) — 在不原生支援的 venue 上模擬條件單（conditional order）。
- [Execution](../../../../docs/concepts/execution/index.md) — 委託（order）如何送達 venue、成交（fill）如何被處理。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 corpus 慣例）。
- 檔首 `FIX OrdType` 規格行屬 FIX 協定標記，原樣保留不譯（MIT/LIT 家族在 FIX 中無專屬 OrdType 值，實務常以停損限價搭配有利方向觸發實現）。
- 「觸價（touch price）限價委託（limit-if-touched order）」「停損限價委託（stop-limit order）」「釋出（release）」為 glossary 未登錄的新譯名（zh-TW 業界慣稱 LIT，corpus spec_exec_testing.md 亦用此簡稱、且以「停損限價單」稱 stop-limit）——均建議入表。Python 範例採 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
