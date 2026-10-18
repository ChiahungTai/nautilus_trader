# FuturesSpread（期貨價差）

> 原文：[docs/concepts/instruments/futures_spread.md](../../../../docs/concepts/instruments/futures_spread.md) · 最後對齊 `55c0e82053` · EN blob: `38b9ed443aa53e6784d97f468705b1f587efe273`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`FuturesSpread` 是 instruments/ 群的期貨價差頁——交易所定義、多於一腿的期貨策略（日曆價差、跨商品價差等）：venue（交易場所）把整個策略掛成單一可交易金融商品（instrument），自帶代號（symbol）、最小變動價位與到期日。與 [FuturesContract](../../../../docs/concepts/instruments/futures_contract.md)（單腿期貨）、[CryptoFuturesSpread](../../../../docs/concepts/instruments/crypto_futures_spread.md)（加密版）互補。

## 正文

`FuturesSpread` 代表交易所定義、多於一腿的期貨策略，例如日曆價差或跨商品價差。策略、代號（symbol）、最小變動價位與到期日都由 venue（交易場所）定義。

實例包括掛牌的期貨日曆價差與交易所支援的價差市場。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                       |
| ----------------- | ------------------ | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                     |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                  |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 標的策略的資產類別。                        |
| `exchange`        | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的交易所 MIC 或 venue 代碼。          |
| `underlying`      | `Ustr`             | `str`              | 必填             | 標的產品或產品系列。                        |
| `strategy_type`   | `Ustr`             | `str`              | 必填             | venue 策略型別，例如日曆價差。              |
| `activation_ns`   | `UnixNanos`        | `int`              | 必填             | 策略啟用時間戳。                            |
| `expiration_ns`   | `UnixNanos`        | `int`              | 必填             | 策略到期時間戳。                            |
| `currency`        | `Currency`         | `Currency`         | 必填             | 計價貨幣（quote currency）與結算貨幣。                            |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                        |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                      |
| `size_precision`  | `u8`               | `int`              | 固定 `0`         | 期貨價差以整數口數交易。                    |
| `size_increment`  | `Quantity`         | `Quantity`         | 固定 `1`         | 最小合約數量變動單位。                      |
| `multiplier`      | `Quantity`         | `Quantity`         | 必填             | 策略乘數。                                  |
| `lot_size`        | `Quantity`         | `Quantity`         | 必填             | 取整的每手數量（lot size）或合約手數。      |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                              |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                              |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                     |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `1`              | 委託（order）數量下限。                     |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。           |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。           |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。             |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                          |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                      |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                    |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `FuturesSpread` 的金融商品（instrument）類別為 `FuturesSpread`。
- venue 將價差掛成單一可交易的金融商品（instrument）。
- 以整數口數交易：數量精度 `0`、數量最小變動單位（size increment）`1`。
- 價差價格可以為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。
- strategy 需要腿專屬細節時，使用 adapter 詮釋資料（metadata）中的腿資料。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::FuturesSpread,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let activation: Timestamp = "2022-06-21T13:30:00Z".parse().unwrap();
let expiration: Timestamp = "2024-06-21T13:30:00Z".parse().unwrap();

let es_spread = FuturesSpread::builder()
    .instrument_id(InstrumentId::from("ESM4-ESU4.GLBX"))
    .raw_symbol(Symbol::from("ESM4-ESU4"))
    .asset_class(AssetClass::Index)
    .exchange(Ustr::from("XCME"))
    .underlying(Ustr::from("ES"))
    .strategy_type(Ustr::from("EQ"))
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .currency(Currency::from("USD"))
    .price_precision(2)
    .price_increment(Price::from("0.01"))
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
from nautilus_trader.model import FuturesSpread
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

es_spread = FuturesSpread(
    instrument_id=InstrumentId.from_str("ESM4-ESU4.GLBX"),
    raw_symbol=Symbol("ESM4-ESU4"),
    asset_class=AssetClass.INDEX,
    underlying="ES",
    strategy_type="EQ",
    activation_ns=pd.Timestamp("2022-06-21T13:30:00", tz="UTC").value,
    expiration_ns=pd.Timestamp("2024-06-21T13:30:00", tz="UTC").value,
    currency=Currency.from_str("USD"),
    price_precision=2,
    price_increment=Price.from_str("0.01"),
    multiplier=Quantity.from_int(1),
    lot_size=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    exchange="XCME",
)
```

## Adapters

**建立或消費 `FuturesSpread` 金融商品（instrument）的 adapter 包括**：

- [Databento](../../../../docs/integrations/databento.md) — 掛牌期貨價差市場。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 交易所定義的期貨策略。

## 相關指南

- [Futures Contract](../../../../docs/concepts/instruments/futures_contract.md) — 涵蓋單腿期貨。
- [Continuous Futures](../../../../docs/concepts/continuous_futures.md) — 涵蓋轉倉調整的連續期貨序列。

## 譯註

- 「交易所定義的價差」與自行用兩張單腿委託（order）組價差不同：venue 把 `ESM4-ESU4` 掛成單一代號（symbol），一筆委託（order）同時進出兩腿、享有價差保證金折扣——各腿明細（腿合約、正負號、比例）由 adapter 放在 `info` 詮釋資料（metadata）。
- 範例 `ESM4-ESU4` 即 ES 的日曆價差（2024 六月－九月合約）；`strategy_type` 的 `EQ` 為 Databento 對該價差策略的分類代碼（CME 口徑）。
- `maker_fee`／`taker_fee` 已自欄位表移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
