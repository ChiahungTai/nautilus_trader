# FuturesContract（期貨合約）

> 原文：[docs/concepts/instruments/futures_contract.md](../../../../docs/concepts/instruments/futures_contract.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`FuturesContract` 是 instruments/ 群的有日期期貨頁——交易所掛牌、具備標的、啟用／到期時間、貨幣、乘數與每手數量（lot size）的期貨合約：單一貨幣報價兼結算、以整數口數（數量精度恆 0）交易。與 [CryptoFuture](../../../../docs/concepts/instruments/crypto_future.md)（標的與結算貨幣可以不同的加密期貨）、[FuturesSpread](../../../../docs/concepts/instruments/futures_spread.md)（多腿期貨策略）互補。

## 正文

`FuturesContract` 代表有日期、交易所掛牌的期貨合約，具有明確的標的、啟用時間、到期時間、貨幣、乘數與每手數量（lot size）。

實例包括股指期貨、商品期貨、利率期貨與外匯期貨。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                       |
| ----------------- | ------------------ | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                     |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                  |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 標的的資產類別。                            |
| `exchange`        | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的交易所 MIC 或 venue 代碼。          |
| `underlying`      | `Ustr`             | `str`              | 必填             | 標的資產、指數或產品。                      |
| `activation_ns`   | `UnixNanos`        | `int`              | 必填             | 合約啟用時間戳。                            |
| `expiration_ns`   | `UnixNanos`        | `int`              | 必填             | 合約到期時間戳。                            |
| `currency`        | `Currency`         | `Currency`         | 必填             | 計價貨幣（quote currency）與結算貨幣。                            |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                        |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                      |
| `size_precision`  | `u8`               | `int`              | 固定 `0`         | 期貨以整數口數交易。                        |
| `size_increment`  | `Quantity`         | `Quantity`         | 固定 `1`         | 最小合約數量變動單位。                      |
| `multiplier`      | `Quantity`         | `Quantity`         | 必填             | 合約乘數。                                  |
| `lot_size`        | `Quantity`         | `Quantity`         | 必填             | 取整的每手數量（lot size）或合約手數。      |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                              |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                              |
| `maker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | maker 費率。負值代表退佣（rebate）。        |
| `taker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | taker 費率。負值代表退佣（rebate）。        |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                     |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `1`              | 委託（order）數量下限。                     |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。           |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。           |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。             |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                          |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                      |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                    |

*註：Python 建構子使用 `instrument_id`；Rust 將同一值儲存為 `id`。*

## 行為

- `FuturesContract` 的金融商品（instrument）類別為 `Future`。
- 絕不採用反向計價。成本、結算與計價貨幣（quote currency）都用 `currency`。
- 以整數口數交易：數量精度 `0`、數量最小變動單位（size increment）`1`。
- 標的與結算貨幣可能不同的有日期加密期貨，請使用 `CryptoFuture`。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::FuturesContract,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let activation: Timestamp = "2021-09-10T00:00:00Z".parse().unwrap();
let expiration: Timestamp = "2021-12-17T00:00:00Z".parse().unwrap();

let esz21 = FuturesContract::builder()
    .instrument_id(InstrumentId::from("ESZ21.GLBX"))
    .raw_symbol(Symbol::from("ESZ21"))
    .asset_class(AssetClass::Index)
    .exchange(Ustr::from("XCME"))
    .underlying(Ustr::from("ES"))
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .currency(Currency::from("USD"))
    .price_precision(2)
    .price_increment(Price::from("0.25"))
    .multiplier(Quantity::from("1"))
    .lot_size(Quantity::from("1"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
import pandas as pd

from nautilus_trader.model import AssetClass
from nautilus_trader.model import Currency
from nautilus_trader.model import FuturesContract
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

esz21 = FuturesContract(
    instrument_id=InstrumentId.from_str("ESZ21.GLBX"),
    raw_symbol=Symbol("ESZ21"),
    asset_class=AssetClass.INDEX,
    underlying="ES",
    activation_ns=pd.Timestamp("2021-09-10", tz="UTC").value,
    expiration_ns=pd.Timestamp("2021-12-17", tz="UTC").value,
    currency=Currency.from_str("USD"),
    price_precision=2,
    price_increment=Price.from_str("0.25"),
    multiplier=Quantity.from_int(1),
    lot_size=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    exchange="XCME",
)
```

## Adapters

建立或消費 `FuturesContract` 金融商品（instrument）的代表性 adapter 包括：

- [Databento](../../../../docs/integrations/databento.md) — 期貨參考資料與市場資料。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 掛牌期貨合約。

## 相關指南

- [Continuous Futures](../../../../docs/concepts/continuous_futures.md) — 涵蓋轉倉調整的連續期貨序列。
- [Crypto Future](../../../../docs/concepts/instruments/crypto_future.md) — 涵蓋有日期的加密期貨合約。

## 譯註

- 名目金額（notional）＝價格 × 數量 × `multiplier`（合約乘數）：ES 期貨真實乘數為 50（指數 1 點 = 50 USD）；範例刻意填 `1` 以簡化，實際建模應填 venue 公布值。
- `size_precision` 固定 `0`／`size_increment` 固定 `1` 是本型別的硬性約束（整數口數），與加密貨幣期貨可有小數數量不同。
- `GLBX` 是 Databento 對 CME Globex 的 venue 代稱、`XCME` 是 ISO 10383 交易所 MIC——`InstrumentId` 用前者、`exchange` 欄位用後者，兩者並存不衝突。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
