# Cfd（差價合約）

> 原文：[docs/concepts/instruments/cfd.md](../../../../docs/concepts/instruments/cfd.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`Cfd` 是 instruments/ 群的差價合約（CFD）頁——追蹤標的資產但不移轉標的本身的合約：計價貨幣（quote currency）、精度、變動單位、限制、保證金與費用全由 venue（交易場所）定義。與 [CurrencyPair](../../../../docs/concepts/instruments/currency_pair.md)／[Commodity](../../../../docs/concepts/instruments/commodity.md)（現貨型別——venue 同時提供現貨與 CFD 時應選用的型別）互補。

## 正文

`Cfd` 代表追蹤標的資產、但不移轉標的本身的差價合約。計價貨幣（quote currency）、精度、變動單位、限制、保證金與費用由 venue 定義。

實例包括以外匯、股票、指數與商品為標的的 CFD 合約。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                     |
| ----------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 標的的資產類別。                          |
| `base_currency`   | `Option<Currency>` | `Currency \| None` | `None`           | CFD 追蹤某基準貨幣（base currency）時的該貨幣。            |
| `quote_currency`  | `Currency`         | `Currency`         | 必填             | 報價與估價所用的貨幣。                    |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                      |
| `size_precision`  | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。         |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                    |
| `size_increment`  | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                    |
| `lot_size`        | `Option<Quantity>` | `Quantity \| None` | `None`           | 取整的每手數量（lot size）或整股單位（board size）。 |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                   |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                   |
| `max_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）上限。 |
| `min_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）下限。 |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。         |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。         |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                            |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                            |
| `maker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | maker 費率。負值代表退佣（rebate）。      |
| `taker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | taker 費率。負值代表退佣（rebate）。      |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。           |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                        |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                  |

*註：Python 建構子使用 `instrument_id`；Rust 將同一值儲存為 `id`。*

## 行為

- `Cfd` 的金融商品（instrument）類別為 `Cfd`。
- 絕不採用反向計價，乘數為一。
- 沒有啟用時間戳、到期時間戳、履約價（strike）或選擇權種類。
- venue 同時提供現貨金融商品（instrument）與 CFD 時，請使用來源市場的型別。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::Cfd,
    types::{Currency, Price, Quantity},
};
use rust_decimal_macros::dec;

let audusd = Cfd::builder()
    .instrument_id(InstrumentId::from("AUDUSD.OANDA"))
    .raw_symbol(Symbol::from("AUD/USD"))
    .asset_class(AssetClass::FX)
    .base_currency(Currency::from("AUD"))
    .quote_currency(Currency::from("USD"))
    .price_precision(5)
    .size_precision(0)
    .price_increment(Price::from("0.00001"))
    .size_increment(Quantity::from("1"))
    .lot_size(Quantity::from("1000"))
    .margin_init(dec!(0.03))
    .margin_maint(dec!(0.03))
    .maker_fee(dec!(0.00002))
    .taker_fee(dec!(0.00002))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import AssetClass
from nautilus_trader.model import Cfd
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

audusd = Cfd(
    instrument_id=InstrumentId.from_str("AUDUSD.OANDA"),
    raw_symbol=Symbol("AUD/USD"),
    asset_class=AssetClass.FX,
    quote_currency=Currency.from_str("USD"),
    price_precision=5,
    price_increment=Price.from_str("0.00001"),
    size_precision=0,
    size_increment=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    base_currency=Currency.from_str("AUD"),
    lot_size=Quantity.from_int(1000),
    margin_init=Decimal("0.03"),
    margin_maint=Decimal("0.03"),
    maker_fee=Decimal("0.00002"),
    taker_fee=Decimal("0.00002"),
)
```

## Adapters

建立或消費 `Cfd` 金融商品（instrument）的代表性 adapter 包括：

- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — CFD 合約。

## 相關指南

- [Currency Pair](../../../../docs/concepts/instruments/currency_pair.md) — 涵蓋現貨外匯與加密現貨貨幣對。
- [Commodity](../../../../docs/concepts/instruments/commodity.md) — 涵蓋現貨商品金融商品（instrument）。

## 譯註

- 差價合約（CFD, contract for difference）：買賣雙方交換標的開倉價與平倉價差額的衍生性商品，不持有標的——這也是原文明示「不涉及移轉標的本身」的意涵。
- 行為節最後一條是型別選擇指引：venue 兩邊都掛（如 IB 的外匯現貨 `EUR/USD.IDEALPRO` 與 CFD `EURUSD.OANDA` 類代號（symbol））時，資料與下單應落在現貨型別（`CurrencyPair`／`Commodity`），`Cfd` 留給純 CFD 掛牌。
- 範例中 `AUDUSD.OANDA` 為文件示意（OANDA 並非 NT 內建 adapter；型別語意相同，實際建模以 venue 為準）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
