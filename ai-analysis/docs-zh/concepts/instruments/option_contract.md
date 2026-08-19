# OptionContract（選擇權合約）

> 原文：[docs/concepts/instruments/option_contract.md](../../../../docs/concepts/instruments/option_contract.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`OptionContract` 是 instruments/ 群的上市選擇權頁——以非加密標的為對象的掛牌賣權（put）或買權（call）：定義選擇權種類、履約價（strike price）、啟用／到期時間、貨幣、乘數與每手數量（lot size），以整數口數交易。與 [CryptoOption](../../../../docs/concepts/instruments/crypto_option.md)（加密標的版）、[OptionSpread](../../../../docs/concepts/instruments/option_spread.md)（多腿選擇權策略）互補。

## 正文

`OptionContract` 代表以非加密標的為對象的掛牌賣權（put）或買權（call）。它定義選擇權種類、履約價（strike price）、啟用時間、到期時間、貨幣、乘數與每手數量（lot size）。

實例包括股票選擇權、指數選擇權與期貨選擇權。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                       |
| ----------------- | ------------------ | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                     |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                  |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 標的的資產類別。                            |
| `exchange`        | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的交易所 MIC 或 venue 代碼。          |
| `underlying`      | `Ustr`             | `str`              | 必填             | 標的資產、期貨或指數。                      |
| `option_kind`     | `OptionKind`       | `OptionKind`       | 必填             | 賣權（put）或買權（call）。                 |
| `strike_price`    | `Price`            | `Price`            | 必填             | 選擇權履約價（strike price）。              |
| `activation_ns`   | `UnixNanos`        | `int`              | 必填             | 合約啟用時間戳。                            |
| `expiration_ns`   | `UnixNanos`        | `int`              | 必填             | 合約到期時間戳。                            |
| `currency`        | `Currency`         | `Currency`         | 必填             | 權利金計價貨幣（quote currency）與結算貨幣。                      |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                        |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                      |
| `size_precision`  | `u8`               | `int`              | 固定 `0`         | 選擇權以整數口數交易。                      |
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

- `OptionContract` 的金融商品（instrument）類別為 `Option`。
- 以整數口數交易：數量精度 `0`、數量最小變動單位（size increment）`1`。
- 選擇權種類與履約價（strike price）決定報償形狀。
- 標的與結算為加密貨幣的選擇權，請使用 `CryptoOption`。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::{AssetClass, OptionKind},
    identifiers::{InstrumentId, Symbol},
    instruments::OptionContract,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let activation: Timestamp = "2021-09-17T00:00:00Z".parse().unwrap();
let expiration: Timestamp = "2021-12-17T00:00:00Z".parse().unwrap();

let aapl_call = OptionContract::builder()
    .instrument_id(InstrumentId::from("AAPL211217C00150000.OPRA"))
    .raw_symbol(Symbol::from("AAPL211217C00150000"))
    .asset_class(AssetClass::Equity)
    .exchange(Ustr::from("GMNI"))
    .underlying(Ustr::from("AAPL"))
    .option_kind(OptionKind::Call)
    .strike_price(Price::from("150.00"))
    .currency(Currency::from("USD"))
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .price_precision(2)
    .price_increment(Price::from("0.01"))
    .multiplier(Quantity::from("100"))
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
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OptionContract
from nautilus_trader.model import OptionKind
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

aapl_call = OptionContract(
    instrument_id=InstrumentId.from_str("AAPL211217C00150000.OPRA"),
    raw_symbol=Symbol("AAPL211217C00150000"),
    asset_class=AssetClass.EQUITY,
    underlying="AAPL",
    option_kind=OptionKind.CALL,
    strike_price=Price.from_str("150.00"),
    currency=Currency.from_str("USD"),
    activation_ns=pd.Timestamp("2021-09-17", tz="UTC").value,
    expiration_ns=pd.Timestamp("2021-12-17", tz="UTC").value,
    price_precision=2,
    price_increment=Price.from_str("0.01"),
    multiplier=Quantity.from_int(100),
    lot_size=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    exchange="GMNI",
)
```

## Adapters

建立或消費 `OptionContract` 金融商品（instrument）的代表性 adapter 包括：

- [Databento](../../../../docs/integrations/databento.md) — 掛牌選擇權資料。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 掛牌選擇權合約。

## 相關指南

- [Options](../../../../docs/concepts/options.md) — 涵蓋選擇權資料、greeks 與鏈訂閱。
- [Crypto Option](../../../../docs/concepts/instruments/crypto_option.md) — 涵蓋加密選擇權合約。

## 譯註

- 範例代號（symbol）是 OPRA OSI（Option Symbology Initiative）格式：`AAPL` 標的＋`211217` 到期日＋`C`（call；put 為 `P`）＋`00150000` 履約價（strike）×1000——`option_kind`／`strike_price` 欄位與之對應。
- 美式股票選擇權一張（1 口）控制 100 股，即 `multiplier=100`；權利金報價以「每股」為單位，名目金額（notional）＝權利金 × 數量 × 乘數。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
