# OptionSpread（選擇權價差）

> 原文：[docs/concepts/instruments/option_spread.md](../../../../docs/concepts/instruments/option_spread.md) · 最後對齊 `55c0e82053` · EN blob: `4e040aaaf461a9de16a0ceaed886914f4f4bc66c`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`OptionSpread` 是 instruments/ 群的選擇權價差頁——交易所定義、多於一腿的選擇權策略（垂直價差、日曆價差等）：venue（交易場所）把整個策略掛成單一金融商品（instrument），自帶代號（symbol）、最小變動價位、到期日與執行規則，以整數口數交易。與 [OptionContract](../../../../docs/concepts/instruments/option_contract.md)（單腿上市選擇權）、[CryptoOptionSpread](../../../../docs/concepts/instruments/crypto_option_spread.md)（加密版）互補。

## 正文

`OptionSpread` 代表交易所定義、多於一腿的選擇權策略。venue（交易場所）將該策略掛成單一金融商品（instrument），自帶代號（symbol）、最小變動價位、到期日與執行規則。

實例包括掛牌的垂直價差、日曆價差與其他選擇權策略。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                       |
| ----------------- | ------------------ | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                     |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                  |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 標的策略的資產類別。                        |
| `exchange`        | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的交易所 MIC 或 venue 代碼。          |
| `underlying`      | `Ustr`             | `str`              | 必填             | 標的資產、期貨或指數。                      |
| `strategy_type`   | `Ustr`             | `str`              | 必填             | venue 策略型別，例如垂直價差。              |
| `activation_ns`   | `UnixNanos`        | `int`              | 必填             | 策略啟用時間戳。                            |
| `expiration_ns`   | `UnixNanos`        | `int`              | 必填             | 策略到期時間戳。                            |
| `currency`        | `Currency`         | `Currency`         | 必填             | 權利金計價貨幣（quote currency）與結算貨幣。                      |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                        |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                      |
| `size_precision`  | `u8`               | `int`              | 固定 `0`         | 選擇權價差以整數口數交易。                  |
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

- `OptionSpread` 的金融商品（instrument）類別為 `OptionSpread`。
- venue 將價差掛成單一可交易的金融商品（instrument）。
- 以整數口數交易：數量精度 `0`、數量最小變動單位（size increment）`1`。
- 價差價格可以為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。
- adapter 有提供時，將 venue 專屬的腿細節存於 `info`。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::OptionSpread,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let activation: Timestamp = "2023-11-06T20:54:07Z".parse().unwrap();
let expiration: Timestamp = "2024-02-23T22:59:00Z".parse().unwrap();

let sr3_spread = OptionSpread::builder()
    .instrument_id(InstrumentId::from("UD:U$: GN 2534559.GLBX"))
    .raw_symbol(Symbol::from("UD:U$: GN 2534559"))
    .asset_class(AssetClass::FX)
    .exchange(Ustr::from("XCME"))
    .underlying(Ustr::from("SR3"))
    .strategy_type(Ustr::from("GN"))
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
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OptionSpread
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

sr3_spread = OptionSpread(
    instrument_id=InstrumentId.from_str("UD:U$: GN 2534559.GLBX"),
    raw_symbol=Symbol("UD:U$: GN 2534559"),
    asset_class=AssetClass.FX,
    underlying="SR3",
    strategy_type="GN",
    activation_ns=pd.Timestamp("2023-11-06T20:54:07", tz="UTC").value,
    expiration_ns=pd.Timestamp("2024-02-23T22:59:00", tz="UTC").value,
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

**建立或消費 `OptionSpread` 金融商品（instrument）的 adapter 包括**：

- [Databento](../../../../docs/integrations/databento.md) — 掛牌選擇權價差市場。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 交易所定義的選擇權策略。

## 相關指南

- [Option Contract](../../../../docs/concepts/instruments/option_contract.md) — 涵蓋單腿選擇權合約。
- [Options](../../../../docs/concepts/options.md) — 涵蓋選擇權資料、greeks 與鏈訂閱。

## 譯註

- 範例是 CME 的 SR3（三個月 SOFR 期貨）選擇權價差：`UD:U$` 為 Databento 對標的期貨的分組代號（symbol）、`GN` 為該價差策略的型別代碼、`2534559` 為 venue 指定的策略識別碼——這類含空格與特殊字元的 venue 代號（symbol）由 `raw_symbol` 原樣保留。
- 「垂直價差（vertical）」＝同到期日、不同履約價（strike）的兩腿；「日曆價差（calendar）」＝同履約價（strike）、不同到期日的兩腿——venue 掛牌版由 `strategy_type` 標示。
- `maker_fee`／`taker_fee` 已自欄位表移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
