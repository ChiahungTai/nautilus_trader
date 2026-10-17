# CurrencyPair（貨幣對）

> 原文：[docs/concepts/instruments/currency_pair.md](../../../../docs/concepts/instruments/currency_pair.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`CurrencyPair` 是 instruments/ 群的現貨貨幣對頁——以 `BASE/QUOTE` 形式表示的現貨市場：基準貨幣（base currency）是被買賣的資產、計價貨幣（quote currency）為一單位基準貨幣（base currency）定價，法幣外匯對與加密貨幣現貨對共用同一型別。與 [Equity](../../../../docs/concepts/instruments/equity.md)（現貨股票）、[CryptoPerpetual](../../../../docs/concepts/instruments/crypto_perpetual.md)（帶結算貨幣的永續合約——本文警告的重點對比）互補。

## 正文

`CurrencyPair` 代表以 `BASE/QUOTE` 報價的現貨或現金市場。基準貨幣（base currency）是被買入或賣出的資產，計價貨幣（quote currency）為一單位基準貨幣（base currency）定價。Nautilus 對法幣外匯對與加密貨幣現貨對都使用此型別。

實例包括 `EUR/USD.SIM`、`BTCUSDT.BINANCE` 與 `ETH/USD.KRAKEN`。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                     |
| ----------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                |
| `base_currency`   | `Currency`         | `Currency`         | 必填             | 買入或賣出的資產。                        |
| `quote_currency`  | `Currency`         | `Currency`         | 必填             | 為基準資產定價的貨幣。                    |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                      |
| `size_precision`  | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。         |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                    |
| `size_increment`  | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                    |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                  |
| `multiplier`      | `Quantity`         | `Quantity`         | `1`              | 合約乘數。                                |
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

*註：Python 建構子使用 `instrument_id`；Rust 將同一值儲存為 `id`。*

## 行為

- `CurrencyPair` 的金融商品（instrument）類別為 `Spot`。
- 任一貨幣屬加密型別時，資產類別為 `Cryptocurrency`；否則為 `FX`。
- 沒有到期日、履約價（strike price）、選擇權種類或衍生性標的欄位。
- 絕不採用反向計價。結算貨幣與成本貨幣（cost currency）都是計價貨幣（quote currency）。
- 法幣外匯對與加密貨幣現貨對都使用此型別。

:::warning
不要只因為日曆期貨、交換合約或選擇權的代號（symbol）長得像貨幣對，就把它們建模為 `CurrencyPair`。請使用對應的衍生性商品型別，讓成本貨幣（cost currency）、結算貨幣、到期日與名目金額（notional）計算符合 venue 語意。
:::

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::{CurrencyPair, InstrumentAny},
    types::{Currency, Money, Price, Quantity},
};
use rust_decimal_macros::dec;

let btcusdt = CurrencyPair::builder()
    .instrument_id(InstrumentId::from("BTCUSDT.BINANCE"))
    .raw_symbol(Symbol::from("BTCUSDT"))
    .base_currency(Currency::from("BTC"))
    .quote_currency(Currency::from("USDT"))
    .price_precision(2)
    .size_precision(6)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.000001"))
    .min_quantity(Quantity::from("0.000001"))
    .min_notional(Money::from("10.00 USDT"))
    .max_price(Price::from("1000000.00"))
    .min_price(Price::from("0.01"))
    .margin_init(dec!(0.001))
    .margin_maint(dec!(0.001))
    .maker_fee(dec!(0.001))
    .taker_fee(dec!(0.001))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();

let instrument = InstrumentAny::CurrencyPair(btcusdt);
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import Currency
from nautilus_trader.model import CurrencyPair
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

BTC = Currency.from_str("BTC")
USDT = Currency.from_str("USDT")

btcusdt = CurrencyPair(
    instrument_id=InstrumentId.from_str("BTCUSDT.BINANCE"),
    raw_symbol=Symbol("BTCUSDT"),
    base_currency=BTC,
    quote_currency=USDT,
    price_precision=2,
    size_precision=6,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.000001"),
    ts_event=0,
    ts_init=0,
    min_quantity=Quantity.from_str("0.000001"),
    min_notional=Money(10.00, USDT),
    max_price=Price.from_str("1000000.00"),
    min_price=Price.from_str("0.01"),
    margin_init=Decimal("0.001"),
    margin_maint=Decimal("0.001"),
    maker_fee=Decimal("0.001"),
    taker_fee=Decimal("0.001"),
)
```

## Adapters

建立或消費 `CurrencyPair` 金融商品（instrument）的代表性 adapter 包括：

- [Binance](../../../../docs/integrations/binance.md) — 現貨市場。
- [Kraken](../../../../docs/integrations/kraken.md) — 現貨市場。
- [OKX](../../../../docs/integrations/okx.md) — 現貨市場。
- [Tardis](../../../../docs/integrations/tardis.md) — 現貨詮釋資料（metadata）。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 外匯現金合約。
- [Hyperliquid](../../../../docs/integrations/hyperliquid.md) — 現貨資產。

## 相關指南

- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。
- [Execution](../../../../docs/concepts/execution/index.md) — 說明使用金融商品（instrument）精度的委託（order）檢查。
- [Value types](../../../../docs/concepts/value_types.md) — 說明 `Price`、`Quantity` 與 `Money`。

## 譯註

- 本頁的 :::warning 是實務上最常見的建模錯誤：`BTCUSDT` 現貨與 `BTCUSDT-PERP` 永續的 venue 代號（symbol）只差一個後綴，但後者有結算貨幣與資金費率（funding rate）語意，必須建模為 `CryptoPerpetual`。
- 「BASE/QUOTE」慣例：基準貨幣（base currency）是被計價的資產、計價貨幣（quote currency）是計價尺度——`BTCUSDT` 即「一 BTC 值多少 USDT」。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
