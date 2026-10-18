# CryptoOptionSpread（加密選擇權價差）

> 原文：[docs/concepts/instruments/crypto_option_spread.md](../../../../docs/concepts/instruments/crypto_option_spread.md) · 最後對齊 `55c0e82053`
> EN blob: 162520000ab620e77bdb2d992ab1da2afc620fa6
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`CryptoOptionSpread` 是 instruments/ 群的加密選擇權價差頁——交易所定義、以加密選擇權為標的的策略（組合）：venue（交易場所）把整個策略掛成單一金融商品（instrument），自帶代號（symbol）、策略型別、精度、變動單位與到期日。與 [CryptoOption](../../../../docs/concepts/instruments/crypto_option.md)（單腿加密選擇權）、[OptionSpread](../../../../docs/concepts/instruments/option_spread.md)（非加密選擇權價差）互補。

## 正文

`CryptoOptionSpread` 代表以加密選擇權為標的、由交易所定義的策略。venue（交易場所）將該策略掛成單一金融商品（instrument），自帶代號（symbol）、策略型別、精度、變動單位與到期日。

實例包括加密衍生性商品 venue 上掛牌的 BTC 或 ETH 選擇權組合（combo）。

## 欄位

| 欄位                  | Rust 型別          | Python 型別        | 必填/預設        | 說明                                                 |
| --------------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------------------- |
| `instrument_id`       | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                              |
| `raw_symbol`          | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                           |
| `underlying`          | `Currency`         | `Currency`         | 必填             | 策略追蹤的加密資產。                                 |
| `quote_currency`      | `Currency`         | `Currency`         | 必填             | 權利金報價所用的貨幣。                               |
| `settlement_currency` | `Currency`         | `Currency`         | 必填             | 結算損益（PnL）與費用的貨幣。                        |
| `is_inverse`          | `bool`             | `bool`             | 必填             | 數量與成本計算採反向時為真。                         |
| `strategy_type`       | `Ustr`             | `str`              | 必填             | venue 策略型別，例如垂直價差。                       |
| `activation_ns`       | `UnixNanos`        | `int`              | 必填             | 策略啟用時間戳。                                     |
| `expiration_ns`       | `UnixNanos`        | `int`              | 必填             | 策略到期時間戳。                                     |
| `price_precision`     | `u8`               | `int`              | 必填             | 價格允許的小數位數。                                 |
| `size_precision`      | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。                    |
| `price_increment`     | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                               |
| `size_increment`      | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                               |
| `multiplier`          | `Quantity`         | `Quantity`         | `1`              | 策略乘數。                                           |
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

- `CryptoOptionSpread` 的資產類別為 `Cryptocurrency`、金融商品（instrument）類別為 `OptionSpread`。
- venue 將價差掛成單一可交易的金融商品（instrument）。
- 依幣別組合，策略可為線性、反向或 quanto。
- 價差價格可為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格。
- adapter 有提供時，將 venue 專屬的腿細節存於 `info`。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::CryptoOptionSpread,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let activation: Timestamp = "2026-05-12T00:00:00Z".parse().unwrap();
let expiration: Timestamp = "2026-05-19T08:00:00Z".parse().unwrap();

let btc_spread = CryptoOptionSpread::builder()
    .instrument_id(InstrumentId::from("BTC-CS-19MAY26-70000_75000.DERIBIT"))
    .raw_symbol(Symbol::from("BTC-CS-19MAY26-70000_75000"))
    .underlying(Currency::from("BTC"))
    .quote_currency(Currency::from("USD"))
    .settlement_currency(Currency::from("BTC"))
    .is_inverse(false)
    .strategy_type(Ustr::from("CS"))
    .activation_ns(UnixNanos::from(activation))
    .expiration_ns(UnixNanos::from(expiration))
    .price_precision(4)
    .size_precision(1)
    .price_increment(Price::from("0.0001"))
    .size_increment(Quantity::from("0.1"))
    .multiplier(Quantity::from("1"))
    .min_quantity(Quantity::from("0.1"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
import pandas as pd

from nautilus_trader.model import CryptoOptionSpread
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

BTC = Currency.from_str("BTC")
USD = Currency.from_str("USD")

btc_spread = CryptoOptionSpread(
    instrument_id=InstrumentId.from_str("BTC-CS-19MAY26-70000_75000.DERIBIT"),
    raw_symbol=Symbol("BTC-CS-19MAY26-70000_75000"),
    underlying=BTC,
    quote_currency=USD,
    settlement_currency=BTC,
    is_inverse=False,
    strategy_type="CS",
    activation_ns=pd.Timestamp("2026-05-12T00:00:00", tz="UTC").value,
    expiration_ns=pd.Timestamp("2026-05-19T08:00:00", tz="UTC").value,
    price_precision=4,
    size_precision=1,
    price_increment=Price.from_str("0.0001"),
    size_increment=Quantity.from_str("0.1"),
    min_quantity=Quantity.from_str("0.1"),
    ts_event=0,
    ts_init=0,
)
```

## Adapters

**建立或消費 `CryptoOptionSpread` 金融商品（instrument）的 adapter 包括**：

- [Deribit](../../../../docs/integrations/deribit.md) — 加密選擇權組合（combo）。
- [OKX](../../../../docs/integrations/okx.md) — 加密選擇權價差市場。

## 相關指南

- [Crypto Option](../../../../docs/concepts/instruments/crypto_option.md) — 涵蓋單腿加密選擇權。
- [Option Spread](../../../../docs/concepts/instruments/option_spread.md) — 涵蓋非加密選擇權價差。

## 譯註

- Deribit 的 `CS` 策略型別即 call spread（買權多頭價差）：範例 `BTC-CS-19MAY26-70000_75000` 是「履約價（strike）70,000 買權 − 75,000 買權」的垂直價差——兩個履約價（strike）直接編在代號（symbol）裡。
- 與 [CryptoFuturesSpread](../../../../docs/concepts/instruments/crypto_futures_spread.md) 相同：Deribit 的 USD 報價、BTC 結算組合下 `is_inverse=False`，依 venue 定義為準。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
