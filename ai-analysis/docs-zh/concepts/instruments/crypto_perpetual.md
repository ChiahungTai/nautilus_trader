# CryptoPerpetual（加密永續合約）

> 原文：[docs/concepts/instruments/crypto_perpetual.md](../../../../docs/concepts/instruments/crypto_perpetual.md) · 最後對齊 `55c0e82053`
> EN blob: a8dd80c1e5e5d24f9ba199fc53bfc62e8c5c592a
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`CryptoPerpetual` 是 instruments/ 群的加密永續合約頁——又稱 perpetual swap 的加密永續期貨：沒有到期日、追蹤加密基準資產，以加密貨幣、穩定幣或其他 venue（交易場所）定義的結算貨幣結算；資金費率（funding rate）不在金融商品（instrument）欄位上，而是以 `FundingRateUpdate` 資料形式抵達。與 [CryptoFuture](../../../../docs/concepts/instruments/crypto_future.md)（有日期版）、[PerpetualContract](../../../../docs/concepts/instruments/perpetual_contract.md)（非加密泛用版）互補。

## 正文

`CryptoPerpetual` 代表加密永續期貨合約，又稱永續交換合約（perpetual swap）。它沒有到期日，追蹤加密基準資產，並以加密貨幣、穩定幣或其他 venue（交易場所）定義的結算貨幣結算。

實例包括 `ETHUSDT-PERP.BINANCE`、`BTCUSD.BYBIT` 與 `BTC-USD-SWAP.OKX`。

## 欄位

| 欄位                  | Rust 型別          | Python 型別        | 必填/預設        | 說明                                                 |
| --------------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------------------- |
| `instrument_id`       | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                              |
| `raw_symbol`          | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                           |
| `base_currency`       | `Currency`         | `Currency`         | 必填             | 基準加密資產。                                       |
| `quote_currency`      | `Currency`         | `Currency`         | 必填             | 價格的計價貨幣（quote currency）。                   |
| `settlement_currency` | `Currency`         | `Currency`         | 必填             | 結算損益（PnL）與費用的貨幣。                        |
| `is_inverse`          | `bool`             | `bool`             | 必填             | 數量與成本計算採反向時為真。                         |
| `price_precision`     | `u8`               | `int`              | 必填             | 價格允許的小數位數。                                 |
| `size_precision`      | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。                    |
| `price_increment`     | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                               |
| `size_increment`      | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                               |
| `ts_event`            | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                               |
| `ts_init`             | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                             |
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

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `CryptoPerpetual` 的資產類別為 `Cryptocurrency`、金融商品（instrument）類別為 `Swap`。
- 沒有啟用或到期時間戳。

**結算風格**：幣別組合決定結算風格。

- **線性**：通常設定 `is_inverse=False`，以計價貨幣（quote currency）結算。
- **反向**：設定 `is_inverse=True`，通常以基準貨幣（base currency）結算。
- **quanto**：以異於基準貨幣（base currency）與計價貨幣（quote currency）的第三貨幣結算。

**成本貨幣（cost currency）**：反向合約為基準貨幣（base currency）、quanto 合約為結算貨幣、其餘為計價貨幣（quote currency）。

:::note
資金費用（funding）不是金融商品（instrument）上的欄位。它們以資料形式抵達（例如 `FundingRateUpdate`），並引用金融商品（instrument）ID。
:::

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::{CryptoPerpetual, InstrumentAny},
    types::{Currency, Money, Price, Quantity},
};
use rust_decimal_macros::dec;

let ethusdt_perp = CryptoPerpetual::builder()
    .instrument_id(InstrumentId::from("ETHUSDT-PERP.BINANCE"))
    .raw_symbol(Symbol::from("ETHUSDT"))
    .base_currency(Currency::from("ETH"))
    .quote_currency(Currency::from("USDT"))
    .settlement_currency(Currency::from("USDT"))
    .is_inverse(false)
    .price_precision(2)
    .size_precision(3)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.001"))
    .max_quantity(Quantity::from("10000.000"))
    .min_quantity(Quantity::from("0.001"))
    .min_notional(Money::from("10.00 USDT"))
    .max_price(Price::from("15000.00"))
    .min_price(Price::from("1.00"))
    .margin_init(dec!(1.0))
    .margin_maint(dec!(0.35))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();

let instrument = InstrumentAny::CryptoPerpetual(ethusdt_perp);
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import CryptoPerpetual
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

ETH = Currency.from_str("ETH")
USDT = Currency.from_str("USDT")

ethusdt_perp = CryptoPerpetual(
    instrument_id=InstrumentId.from_str("ETHUSDT-PERP.BINANCE"),
    raw_symbol=Symbol("ETHUSDT"),
    base_currency=ETH,
    quote_currency=USDT,
    settlement_currency=USDT,
    is_inverse=False,
    price_precision=2,
    size_precision=3,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.001"),
    ts_event=0,
    ts_init=0,
    max_quantity=Quantity.from_str("10000.000"),
    min_quantity=Quantity.from_str("0.001"),
    min_notional=Money(10.00, USDT),
    max_price=Price.from_str("15000.00"),
    min_price=Price.from_str("1.00"),
    margin_init=Decimal("1.0"),
    margin_maint=Decimal("0.35"),
)
```

## Adapters

**建立或消費 `CryptoPerpetual` 金融商品（instrument）的 adapter 包括**：

- [Binance](../../../../docs/integrations/binance.md) — USD-M 與 COIN-M 永續期貨。
- [Bybit](../../../../docs/integrations/bybit.md) — 線性與反向永續產品。
- [dYdX](../../../../docs/integrations/dydx.md) — 永續市場。
- [Hyperliquid](../../../../docs/integrations/hyperliquid.md) — 永續市場。
- [Kraken](../../../../docs/integrations/kraken.md) — 期貨 venue 的永續市場。
- [OKX](../../../../docs/integrations/okx.md) — 交換合約市場。
- [Tardis](../../../../docs/integrations/tardis.md) — 加密永續詮釋資料（metadata）。

## 相關指南

- [Data](../../../../docs/concepts/data/) — 涵蓋標記價格（mark price）、指數價格（index price）與資金費率（funding rate）更新。
- [Options](../../../../docs/concepts/options.md) — 涵蓋選擇權專屬的金融商品（instrument）型別。
- [Execution](../../../../docs/concepts/execution/index.md) — 說明委託（order）抵達 venue 前的精度與名目金額（notional）檢查。

## 譯註

- 「perpetual swap（永續交換合約）」＝無到期日、以資金費率（funding rate）錨定標記價格（mark price）貼近現貨的合約——欄位面上「無到期」即無 `activation_ns`／`expiration_ns`，資金費用（funding）走資料流（見 data/ 群的 [FundingRateUpdate](../../../../docs/concepts/data/funding_rate_update.md)）。
- 範例 `margin_init=1.0`（100% 初始保證金）是 Binance 現貨保證金語境的保守預設，非一般合約交易的常見值；實際建模依 venue 公布值。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
