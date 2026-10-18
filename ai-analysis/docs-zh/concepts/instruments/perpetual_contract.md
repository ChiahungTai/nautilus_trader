# PerpetualContract（永續合約）

> 原文：[docs/concepts/instruments/perpetual_contract.md](../../../../docs/concepts/instruments/perpetual_contract.md) · 最後對齊 `55c0e82053` · EN blob: `cfd7596c86fe90850cc4c6a867f9332323ad2318`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`PerpetualContract` 是 instruments/ 群的泛用永續頁——跨資產類別的通用永續期貨合約：當 venue（交易場所）提供未被特別建模為 `CryptoPerpetual` 的永續交換合約時使用（非加密永續、venue 專屬的合成 swap 等）。與 [CryptoPerpetual](../../../../docs/concepts/instruments/crypto_perpetual.md)（基準資產為加密貨幣的專用型別）互補。

## 正文

`PerpetualContract` 代表跨資產類別的通用永續期貨合約。當 venue（交易場所）提供未被特別建模為 `CryptoPerpetual` 的永續交換合約時，請使用此型別。

實例包括非加密永續合約與 venue 專屬的合成 swap。

## 欄位

| 欄位                  | Rust 型別          | Python 型別        | 必填/預設        | 說明                                                 |
| --------------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------------------- |
| `instrument_id`       | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                              |
| `raw_symbol`          | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                           |
| `underlying`          | `Ustr`             | `str`              | 必填             | 標的資產或參考市場。                                 |
| `asset_class`         | `AssetClass`       | `AssetClass`       | 必填             | 標的的資產類別。                                     |
| `base_currency`       | `Option<Currency>` | `Currency \| None` | `None`           | 基準貨幣（base currency），反向合約必填。            |
| `quote_currency`      | `Currency`         | `Currency`         | 必填             | 報價所用的貨幣。                                     |
| `settlement_currency` | `Currency`         | `Currency`         | 必填             | 結算損益（PnL）與費用的貨幣。                        |
| `is_inverse`          | `bool`             | `bool`             | 必填             | 數量與成本計算採反向時為真。                         |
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

- `PerpetualContract` 的金融商品（instrument）類別為 `Swap`。
- 沒有啟用時間戳或到期時間戳。
- 反向合約需要基準貨幣（base currency）。
- 線性合約通常以計價貨幣（quote currency）結算。
- 基準資產是貨幣的加密永續，請使用 `CryptoPerpetual`。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::PerpetualContract,
    types::{Currency, Price, Quantity},
};
use rust_decimal_macros::dec;
use ustr::Ustr;

let eurusd_perp = PerpetualContract::builder()
    .instrument_id(InstrumentId::from("EURUSD-PERP.AX"))
    .raw_symbol(Symbol::from("EURUSD-PERP"))
    .underlying(Ustr::from("EURUSD"))
    .asset_class(AssetClass::FX)
    .base_currency(Currency::from("EUR"))
    .quote_currency(Currency::from("USD"))
    .settlement_currency(Currency::from("USD"))
    .is_inverse(false)
    .price_precision(5)
    .size_precision(0)
    .price_increment(Price::from("0.00001"))
    .size_increment(Quantity::from("1"))
    .margin_init(dec!(0.03))
    .margin_maint(dec!(0.03))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import AssetClass
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import PerpetualContract
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

eurusd_perp = PerpetualContract(
    instrument_id=InstrumentId.from_str("EURUSD-PERP.AX"),
    raw_symbol=Symbol("EURUSD-PERP"),
    underlying="EURUSD",
    asset_class=AssetClass.FX,
    quote_currency=Currency.from_str("USD"),
    settlement_currency=Currency.from_str("USD"),
    is_inverse=False,
    price_precision=5,
    size_precision=0,
    price_increment=Price.from_str("0.00001"),
    size_increment=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    base_currency=Currency.from_str("EUR"),
    margin_init=Decimal("0.03"),
    margin_maint=Decimal("0.03"),
)
```

## Adapters

**建立或消費 `PerpetualContract` 金融商品（instrument）的 adapter 包括**：

- [Architect AX](../../../../docs/integrations/architect_ax.md) — venue 定義的永續合約。
- [Binance](../../../../docs/integrations/binance.md) — USD-M 傳統金融永續合約。

## 相關指南

- [Crypto Perpetual](../../../../docs/concepts/instruments/crypto_perpetual.md) — 涵蓋加密永續期貨。
- [Data](../../../../docs/concepts/data/) — 涵蓋標記價格（mark price）、指數價格（index price）與資金費率（funding rate）更新。

## 譯註

- 與 `CryptoPerpetual` 的分工：標的是「加密貨幣（`Currency` 基準資產）」用 `CryptoPerpetual`；標的是任意參考市場（`Ustr` 字串，如 `EURUSD` 外匯對、金屬或 venue 自訂標的）用 `PerpetualContract`——範例的 `EURUSD-PERP.AX` 即外匯永續，非加密。
- 範例 venue `AX` 為 Architect（ZeroHash 的 Architect AX 平台）；Binance 條目的「USD-M TradFi 永續」指幣安掛出的傳統金融標的永續（外匯對等），以 USDT 保證金。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
