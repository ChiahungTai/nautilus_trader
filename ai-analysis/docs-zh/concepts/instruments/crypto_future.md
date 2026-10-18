# CryptoFuture（加密貨幣期貨）

> 原文：[docs/concepts/instruments/crypto_future.md](../../../../docs/concepts/instruments/crypto_future.md) · 最後對齊 `55c0e82053`
> EN blob: 0e666f74b794ab5adfca87c8cfa9db3740b9437d
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`CryptoFuture` 是 instruments/ 群的有日期加密期貨頁——追蹤加密貨幣標的、以計價貨幣（quote currency）報價、以結算貨幣結算損益（PnL）與費用、於固定時間戳到期的期貨合約：幣別組合決定它是線性（linear）、反向（inverse）或 quanto 合約。與 [CryptoPerpetual](../../../../docs/concepts/instruments/crypto_perpetual.md)（無到期日的加密衍生性商品）、[FuturesContract](../../../../docs/concepts/instruments/futures_contract.md)（非加密期貨）互補。

## 正文

`CryptoFuture` 代表有日期的加密貨幣期貨合約。它追蹤加密貨幣標的，以計價貨幣（quote currency）報價、以結算貨幣結算，並於固定時間戳到期。

實例包括加密衍生性商品 venue（交易場所）上有日期的 BTC 或 ETH 期貨。

## 欄位

| 欄位                  | Rust 型別          | Python 型別        | 必填/預設        | 說明                                                 |
| --------------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------------------- |
| `instrument_id`       | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                              |
| `raw_symbol`          | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                           |
| `underlying`          | `Currency`         | `Currency`         | 必填             | 合約追蹤的加密資產。                                 |
| `quote_currency`      | `Currency`         | `Currency`         | 必填             | 報價所用的貨幣。                                     |
| `settlement_currency` | `Currency`         | `Currency`         | 必填             | 結算損益（PnL）與費用的貨幣。                        |
| `is_inverse`          | `bool`             | `bool`             | 必填             | 數量與成本計算採反向時為真。                         |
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

- `CryptoFuture` 的資產類別為 `Cryptocurrency`、金融商品（instrument）類別為 `Future`。
- 價格可為零或負，反向期貨除外。
- 無到期日的加密衍生性商品請使用 `CryptoPerpetual`。

**結算風格**：幣別組合決定結算風格。

- **線性**：通常設定 `is_inverse=False`，以計價貨幣（quote currency）結算。
- **反向**：設定 `is_inverse=True`，通常以標的貨幣結算。
- **quanto**：以異於標的與計價貨幣（quote currency）的第三貨幣結算。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::CryptoFuture,
    types::{Currency, Money, Price, Quantity},
};

let activation: Timestamp = "2024-01-08T00:00:00Z".parse().unwrap();
let expiration: Timestamp = "2024-03-29T00:00:00Z".parse().unwrap();

let btcusdt_future = CryptoFuture::builder()
    .instrument_id(InstrumentId::from("BTCUSDT-240329.BINANCE"))
    .raw_symbol(Symbol::from("BTCUSDT-240329"))
    .underlying(Currency::from("BTC"))
    .quote_currency(Currency::from("USDT"))
    .settlement_currency(Currency::from("USDT"))
    .is_inverse(false)
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .price_precision(2)
    .size_precision(6)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.000001"))
    .max_quantity(Quantity::from("9000.0"))
    .min_quantity(Quantity::from("0.000001"))
    .min_notional(Money::from("10.00 USDT"))
    .max_price(Price::from("1000000.00"))
    .min_price(Price::from("0.01"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
import pandas as pd

from nautilus_trader.model import CryptoFuture
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

BTC = Currency.from_str("BTC")
USDT = Currency.from_str("USDT")

btcusdt_future = CryptoFuture(
    instrument_id=InstrumentId.from_str("BTCUSDT-240329.BINANCE"),
    raw_symbol=Symbol("BTCUSDT-240329"),
    underlying=BTC,
    quote_currency=USDT,
    settlement_currency=USDT,
    is_inverse=False,
    activation_ns=pd.Timestamp("2024-01-08", tz="UTC").value,
    expiration_ns=pd.Timestamp("2024-03-29", tz="UTC").value,
    price_precision=2,
    size_precision=6,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.000001"),
    max_quantity=Quantity.from_str("9000"),
    min_quantity=Quantity.from_str("0.000001"),
    min_notional=Money(10.00, USDT),
    max_price=Price.from_str("1000000.00"),
    min_price=Price.from_str("0.01"),
    ts_event=0,
    ts_init=0,
)
```

## Adapters

**建立或消費 `CryptoFuture` 金融商品（instrument）的 adapter 包括**：

- [Bybit](../../../../docs/integrations/bybit.md) — 加密期貨市場。
- [Deribit](../../../../docs/integrations/deribit.md) — 有日期的加密期貨。
- [OKX](../../../../docs/integrations/okx.md) — 有日期的加密期貨。
- [Tardis](../../../../docs/integrations/tardis.md) — 加密期貨詮釋資料（metadata）。

## 相關指南

- [Crypto Perpetual](../../../../docs/concepts/instruments/crypto_perpetual.md) — 涵蓋加密永續合約。
- [Futures Contract](../../../../docs/concepts/instruments/futures_contract.md) — 涵蓋非加密期貨合約。

## 譯註

- 幣別組合口訣：計價貨幣（quote currency）＝結算貨幣（如 USDT/USDT）為線性（zh 慣稱「U 本位」）；標的貨幣結算（如 BTC）為反向（inverse，zh 慣稱「幣本位」）；第三貨幣結算為 quanto。`is_inverse` 只標反向；quanto 合約 `is_inverse=False` 但結算貨幣異於計價貨幣（quote currency）。
- 範例 `BTCUSDT-240329.BINANCE` 的日期後綴（YYMMDD）是 Binance 交割期貨命名慣例；到期即結算下市，與永續合約（`-PERP` 後綴）相對。
- `maker_fee`／`taker_fee` 已自欄位表移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
