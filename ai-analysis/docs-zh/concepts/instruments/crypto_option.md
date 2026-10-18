# CryptoOption（加密選擇權）

> 原文：[docs/concepts/instruments/crypto_option.md](../../../../docs/concepts/instruments/crypto_option.md) · 最後對齊 `55c0e82053`
> EN blob: aff25872c1a42d18a071dca318766afe72da5c43
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`CryptoOption` 是 instruments/ 群的加密選擇權頁——以加密貨幣為標的的賣權（put）或買權（call）：定義選擇權種類、履約價（strike price）、啟用／到期時間、報價與結算貨幣及合約計量；依幣別組合可為線性、反向或 quanto。與 [OptionContract](../../../../docs/concepts/instruments/option_contract.md)（非加密掛牌選擇權）、[CryptoOptionSpread](../../../../docs/concepts/instruments/crypto_option_spread.md)（多腿加密選擇權策略）互補。

## 正文

`CryptoOption` 代表以加密貨幣為標的的賣權（put）或買權（call）。它定義選擇權種類、履約價（strike price）、啟用時間、到期時間、計價貨幣（quote currency）、結算貨幣與合約計量。

實例包括加密衍生性商品 venue（交易場所）上的 BTC 與 ETH 選擇權。

## 欄位

| 欄位                  | Rust 型別          | Python 型別        | 必填/預設        | 說明                                                 |
| --------------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------------------- |
| `instrument_id`       | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                              |
| `raw_symbol`          | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                           |
| `underlying`          | `Currency`         | `Currency`         | 必填             | 選擇權追蹤的加密資產。                               |
| `quote_currency`      | `Currency`         | `Currency`         | 必填             | 權利金報價所用的貨幣。                               |
| `settlement_currency` | `Currency`         | `Currency`         | 必填             | 結算損益（PnL）與費用的貨幣。                        |
| `is_inverse`          | `bool`             | `bool`             | 必填             | 數量與成本計算採反向時為真。                         |
| `option_kind`         | `OptionKind`       | `OptionKind`       | 必填             | 賣權（put）或買權（call）。                          |
| `strike_price`        | `Price`            | `Price`            | 必填             | 選擇權履約價（strike price）。                       |
| `activation_ns`       | `UnixNanos`        | `int`              | 必填             | 合約啟用時間戳。                                     |
| `expiration_ns`       | `UnixNanos`        | `int`              | 必填             | 合約到期時間戳。                                     |
| `price_precision`     | `u8`               | `int`              | 必填             | 價格允許的小數位數。                                 |
| `size_precision`      | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。                    |
| `price_increment`     | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                               |
| `size_increment`      | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                               |
| `multiplier`          | `Quantity`         | `Quantity`         | `1`              | 合約乘數。                                           |
| `lot_size`            | `Quantity`         | `Quantity`         | `1`              | 取整的每手數量（lot size）或整股單位（board size）。 |
| `max_quantity`        | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                              |
| `min_quantity`        | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                              |
| `max_notional`        | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）上限。        |
| `min_notional`        | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）下限。        |
| `max_price`           | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。                    |
| `min_price`           | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。                    |
| `margin_init`         | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                                       |
| `margin_maint`        | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                                       |
| `tick_scheme`         | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。                      |
| `info`                | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                       |
| `ts_event`            | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                               |
| `ts_init`             | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                             |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `CryptoOption` 的資產類別為 `Cryptocurrency`、金融商品（instrument）類別為 `Option`。
- 選擇權種類與履約價（strike price）決定報償形狀。
- 依幣別組合，合約可為線性、反向或 quanto。
- 非加密的掛牌選擇權請使用 `OptionContract`。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::OptionKind,
    identifiers::{InstrumentId, Symbol},
    instruments::CryptoOption,
    types::{Currency, Money, Price, Quantity},
};
use rust_decimal_macros::dec;

let activation: Timestamp = "2022-12-22T00:00:00Z".parse().unwrap();
let expiration: Timestamp = "2023-01-13T08:00:00Z".parse().unwrap();

let btc_option = CryptoOption::builder()
    .instrument_id(InstrumentId::from("BTC-13JAN23-16000-P.DERIBIT"))
    .raw_symbol(Symbol::from("BTC-13JAN23-16000-P"))
    .underlying(Currency::from("BTC"))
    .quote_currency(Currency::from("USD"))
    .settlement_currency(Currency::from("BTC"))
    .is_inverse(false)
    .option_kind(OptionKind::Put)
    .strike_price(Price::from("16000.00"))
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .price_precision(2)
    .size_precision(1)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.1"))
    .multiplier(Quantity::from("1"))
    .lot_size(Quantity::from("1"))
    .max_quantity(Quantity::from("9000"))
    .min_quantity(Quantity::from("0.1"))
    .min_notional(Money::from("10.00 USD"))
    .margin_init(dec!(0))
    .margin_maint(dec!(0))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from decimal import Decimal

import pandas as pd

from nautilus_trader.model import CryptoOption
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import OptionKind
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

BTC = Currency.from_str("BTC")
USD = Currency.from_str("USD")

btc_option = CryptoOption(
    instrument_id=InstrumentId.from_str("BTC-13JAN23-16000-P.DERIBIT"),
    raw_symbol=Symbol("BTC-13JAN23-16000-P"),
    underlying=BTC,
    quote_currency=USD,
    settlement_currency=BTC,
    is_inverse=False,
    option_kind=OptionKind.PUT,
    strike_price=Price.from_str("16000.00"),
    activation_ns=pd.Timestamp("2022-12-22", tz="UTC").value,
    expiration_ns=pd.Timestamp("2023-01-13T08:00:00", tz="UTC").value,
    price_precision=2,
    size_precision=1,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.1"),
    max_quantity=Quantity.from_str("9000"),
    min_quantity=Quantity.from_str("0.1"),
    min_notional=Money(10.00, USD),
    margin_init=Decimal(0),
    margin_maint=Decimal(0),
    ts_event=0,
    ts_init=0,
)
```

## Adapters

**建立或消費 `CryptoOption` 金融商品（instrument）的 adapter 包括**：

- [Bybit](../../../../docs/integrations/bybit.md) — 加密選擇權。
- [Deribit](../../../../docs/integrations/deribit.md) — 加密選擇權。
- [OKX](../../../../docs/integrations/okx.md) — 加密選擇權。
- [Tardis](../../../../docs/integrations/tardis.md) — 加密選擇權詮釋資料（metadata）。

## 相關指南

- [Options](../../../../docs/concepts/options.md) — 涵蓋選擇權資料、greeks 與鏈訂閱。
- [Crypto Option Spread](../../../../docs/concepts/instruments/crypto_option_spread.md) — 涵蓋交易所定義的加密選擇權價差。

## 譯註

- Deribit 代號（symbol）解讀：`BTC-13JAN23-16000-P`＝標的－到期日－履約價（strike）－種類（`P` 賣權（put）／`C` 買權（call））。
- Deribit 的 BTC 選擇權以 USD 報價、BTC 結算（現金結算，且每張合約為 1 BTC 的衍生性暴露，非反向計量），故 `is_inverse=False` 而 `settlement_currency=BTC`——與期貨的線性／反向判斷一樣，以 venue 定義為準。
- 數量可為小數（`size_precision=1`、`min_quantity=0.1`），與整數口數的 `OptionContract` 不同。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
