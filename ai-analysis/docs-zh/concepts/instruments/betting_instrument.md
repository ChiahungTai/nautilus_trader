# BettingInstrument（博彩金融商品）

> 原文：[docs/concepts/instruments/betting_instrument.md](../../../../docs/concepts/instruments/betting_instrument.md) · 最後對齊 `55c0e82053`
> EN blob: 06a67b1fb458d00903afdf1714d30d136dec5f36
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`BettingInstrument` 是 instruments/ 群的博彩頁——體育或遊戲市場中的單一投注選項（selection）：攜帶事件、賽事、市場與選項詮釋資料（metadata），讓 Nautilus 能把一個投注選項（selection）當作有價格、數量、限制、保證金與費用的金融商品（instrument）對待（資產類別 `Alternative`、商品類別 `SportsBetting`）。與 [BinaryOption](../../../../docs/concepts/instruments/binary_option.md)（同屬 `Alternative` 的二元結果市場）互補。

## 正文

`BettingInstrument` 代表體育或遊戲市場中的單一投注選項（selection）。它攜帶事件、賽事、市場與選項詮釋資料（metadata），讓 Nautilus 能將投注選項（selection）視為具有價格、數量、限制、保證金與費用的金融商品（instrument）。

實例包括 Betfair 的賽果賠率投注與讓分市場投注。

## 欄位

| 欄位                 | Rust 型別          | Python 型別        | 必填/預設        | 說明                                            |
| -------------------- | ------------------ | ------------------ | ---------------- | ----------------------------------------------- |
| `instrument_id`      | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                         |
| `raw_symbol`         | `Symbol`           | `Symbol`           | 必填             | venue 原生或產生的代號（symbol）。              |
| `event_type_id`      | `u64`              | `int`              | 必填             | 事件類型識別碼。                                |
| `event_type_name`    | `Ustr`             | `str`              | 必填             | 事件類型名稱，例如運動種類。                    |
| `competition_id`     | `u64`              | `int`              | 必填             | 賽事識別碼。                                    |
| `competition_name`   | `Ustr`             | `str`              | 必填             | 賽事名稱。                                      |
| `event_id`           | `u64`              | `int`              | 必填             | 事件識別碼。                                    |
| `event_name`         | `Ustr`             | `str`              | 必填             | 事件名稱。                                      |
| `event_country_code` | `Ustr`             | `str`              | 必填             | 事件國家代碼。                                  |
| `event_open_date`    | `UnixNanos`        | `int`              | 必填             | 事件開始時間。                                  |
| `betting_type`       | `Ustr`             | `str`              | 必填             | venue（交易場所）公布的投注型別。               |
| `market_id`          | `Ustr`             | `str`              | 必填             | 市場識別碼。                                    |
| `market_name`        | `Ustr`             | `str`              | 必填             | 市場名稱。                                      |
| `market_type`        | `Ustr`             | `str`              | 必填             | 市場類型，例如賽果賠率（match odds）。          |
| `market_start_time`  | `UnixNanos`        | `int`              | 必填             | 市場開始時間。                                  |
| `selection_id`       | `u64`              | `int`              | 必填             | 投注選項（selection）或參賽方（runner）識別碼。 |
| `selection_name`     | `Ustr`             | `str`              | 必填             | 投注選項（selection）或參賽方（runner）名稱。   |
| `selection_handicap` | `f64`              | `float`            | 必填             | 讓分市場的讓分值。                              |
| `currency`           | `Currency`         | `Currency`         | 必填             | 計價貨幣（quote currency）與結算貨幣。          |
| `price_precision`    | `u8`               | `int`              | 必填             | 價格允許的小數位數。                            |
| `size_precision`     | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。               |
| `price_increment`    | `Price`            | `Price`            | 必填             | 價格步進，常由 tick scheme 設定。               |
| `size_increment`     | `Quantity`         | `Quantity`         | 必填             | 最小數量變動單位。                              |
| `max_quantity`       | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                         |
| `min_quantity`       | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                         |
| `max_notional`       | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）上限。   |
| `min_notional`       | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）下限。   |
| `max_price`          | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。               |
| `min_price`          | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。               |
| `margin_init`        | `Option<Decimal>`  | `Decimal \| None`  | `1`              | 初始保證金率。                                  |
| `margin_maint`       | `Option<Decimal>`  | `Decimal \| None`  | `1`              | 維持保證金率。                                  |
| `tick_scheme`        | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。                 |
| `info`               | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                  |
| `ts_event`           | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                          |
| `ts_init`            | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                        |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `BettingInstrument` 的資產類別為 `Alternative`、金融商品（instrument）類別為 `SportsBetting`。
- 每個投注選項（selection）或參賽方（runner）都建模為獨立的金融商品（instrument）。
- 博彩金融商品（instrument）通常使用已註冊的 tick scheme 定義有效賠率級距。
- 保證金預設為一，因為下注通常需預留全部注金。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::BettingInstrument,
    types::{Currency, Money, Price, Quantity},
};
use rust_decimal_macros::dec;
use ustr::Ustr;

let event_open: Timestamp = "2022-02-07T23:30:00Z".parse().unwrap();
let market_start: Timestamp = "2022-02-07T23:30:00Z".parse().unwrap();

let selection = BettingInstrument::builder()
    .instrument_id(InstrumentId::from("1-123456789-50214.BETFAIR"))
    .raw_symbol(Symbol::from("1-123456789-50214"))
    .event_type_id(6423)
    .event_type_name(Ustr::from("American Football"))
    .competition_id(12_282_733)
    .competition_name(Ustr::from("NFL"))
    .event_id(29_678_534)
    .event_name(Ustr::from("NFL"))
    .event_country_code(Ustr::from("GB"))
    .event_open_date(UnixNanos::from(event_open))
    .betting_type(Ustr::from("ODDS"))
    .market_id(Ustr::from("1-123456789"))
    .market_name(Ustr::from("AFC Conference Winner"))
    .market_type(Ustr::from("SPECIAL"))
    .market_start_time(UnixNanos::from(market_start))
    .selection_id(50214)
    .selection_name(Ustr::from("Kansas City Chiefs"))
    .selection_handicap(0.0)
    .currency(Currency::from("GBP"))
    .price_precision(2)
    .size_precision(2)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.01"))
    .max_quantity(Quantity::from("1000"))
    .min_quantity(Quantity::from("1"))
    .max_notional(Money::from("10000 GBP"))
    .min_notional(Money::from("10 GBP"))
    .max_price(Price::from("100.00"))
    .min_price(Price::from("1.00"))
    .margin_init(dec!(1))
    .margin_maint(dec!(1))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
import pandas as pd

from nautilus_trader.model import BettingInstrument
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Money
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol
from nautilus_trader.model import Venue

GBP = Currency.from_str("GBP")

selection = BettingInstrument(
    instrument_id=InstrumentId(Symbol("1-123456789-50214"), Venue("BETFAIR")),
    raw_symbol=Symbol("1-123456789-50214"),
    event_type_id=6423,
    event_type_name="American Football",
    competition_id=12282733,
    competition_name="NFL",
    event_id=29678534,
    event_name="NFL",
    event_country_code="GB",
    event_open_date=pd.Timestamp("2022-02-07 23:30:00+00:00").value,
    betting_type="ODDS",
    market_id="1-123456789",
    market_name="AFC Conference Winner",
    market_type="SPECIAL",
    market_start_time=pd.Timestamp("2022-02-07 23:30:00+00:00").value,
    selection_id=50214,
    selection_name="Kansas City Chiefs",
    selection_handicap=0.0,
    currency=GBP,
    price_precision=2,
    size_precision=2,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.01"),
    min_notional=Money(1, GBP),
    ts_event=0,
    ts_init=0,
)
```

## Adapters

[Betfair](../../../../docs/integrations/betfair.md) adapter 會為體育博彩市場建立或消費 `BettingInstrument` 金融商品（instrument）。

## 相關指南

- [Accounting](../../../../docs/concepts/accounting.md) — 涵蓋博彩帳戶行為。
- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。

## 譯註

- Betfair 的層級術語對照：event type（運動種類）→ competition（賽事，如 NFL）→ event（具體賽事）→ market（投注市場，如「AFC 冠軍」）→ selection／runner（市場內的單一投注選項（selection），如 Kansas City Chiefs）——每個 selection 各自是一個 `BettingInstrument`，其 `InstrumentId` 即範例中的 `1-123456789-50214.BETFAIR`（市場 ID + selection ID）。
- 「價格」在此語境是賠率（odds）：`min_price=1.00`／`max_price=100.00` 對應 Betfair 賠率區間，且有效賠率級距由 tick scheme（而非固定 `price_increment`）定義——Betfair 的賠率檔位隨賠率區間變動。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
