# Commodity（現貨商品）

> 原文：[docs/concepts/instruments/commodity.md](../../../../docs/concepts/instruments/commodity.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`Commodity` 是 instruments/ 群的現貨商品頁——黃金、白銀、石油等以貨幣報價的實物資產現貨市場（不是有到期日的期貨合約）。特色是允許負價格（電力、石油等現貨可能跌破零），`RiskEngine` 對此明確放行。與 [FuturesContract](../../../../docs/concepts/instruments/futures_contract.md)（有日期的交易所期貨）、[Cfd](../../../../docs/concepts/instruments/cfd.md)（追蹤標的的差價合約）互補。

## 正文

`Commodity` 代表黃金、白銀、石油或其他以貨幣報價的實物資產現貨市場。它建模的是現貨市場，不是有日期的期貨合約。

實例包括 `XAUUSD.IDEALPRO` 與各 venue（交易場所）專屬的商品現貨代號（symbol）。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                     |
| ----------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 商品的資產類別。                          |
| `quote_currency`  | `Currency`         | `Currency`         | 必填             | 為商品定價的貨幣。                        |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                      |
| `size_precision`  | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。         |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                    |
| `size_increment`  | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                    |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                  |
| `lot_size`        | `Option<Quantity>` | `Quantity \| None` | `None`           | 取整的每手數量（lot size）或整股單位（board size）。 |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                   |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                   |
| `max_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）上限。 |
| `min_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）下限。 |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。         |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。         |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                            |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                            |
| `maker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | maker 費率。負值代表退佣（rebate）。      |
| `taker_fee`       | `Option<Decimal>`  | `Decimal \| None`  | `0`              | taker 費率。負值代表退佣（rebate）。      |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。           |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                        |

*註：Python 建構子使用 `instrument_id`；Rust 將同一值儲存為 `id`。*

## 行為

- `Commodity` 的金融商品（instrument）類別為 `Spot`。
- 允許負價格：電力或石油等現貨市場可能低於零交易，`RiskEngine` 在委託（order）提交與修改兩側都接受負價格。
- 絕不採用反向計價，成本貨幣（cost currency）為計價貨幣（quote currency）。
- 沒有啟用時間戳、到期日、履約價（strike）、選擇權種類或結算貨幣欄位。
- 有日期的交易所商品期貨請使用 `FuturesContract`。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::Commodity,
    types::{Currency, Price, Quantity},
};

let gold = Commodity::builder()
    .instrument_id(InstrumentId::from("GOLD.COMEX"))
    .raw_symbol(Symbol::from("GOLD"))
    .asset_class(AssetClass::Commodity)
    .quote_currency(Currency::from("USD"))
    .price_precision(2)
    .size_precision(0)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("1"))
    .lot_size(Quantity::from("1"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from nautilus_trader.model import AssetClass
from nautilus_trader.model import Commodity
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

gold = Commodity(
    instrument_id=InstrumentId.from_str("GOLD.COMEX"),
    raw_symbol=Symbol("GOLD"),
    asset_class=AssetClass.COMMODITY,
    quote_currency=Currency.from_str("USD"),
    price_precision=2,
    price_increment=Price.from_str("0.01"),
    size_precision=0,
    size_increment=Quantity.from_int(1),
    ts_event=0,
    ts_init=0,
    lot_size=Quantity.from_int(1),
)
```

## Adapters

建立或消費 `Commodity` 金融商品（instrument）的代表性 adapter 包括：

- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 現貨商品與金屬合約。

## 相關指南

- [Futures Contract](../../../../docs/concepts/instruments/futures_contract.md) — 涵蓋以商品為標的的有日期期貨。
- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。

## 譯註

- 「允許負價格」是 `Commodity` 相對於多數型別的顯著差異（`Equity`、`CurrencyPair` 等要求正值價格）——對應 2020 年 WTI 原油期貨結算價轉負那類情境；見 [execution.md](../../../../docs/concepts/execution/index.md) 的委託（order）價格驗證規則。
- 範例的 `GOLD.COMEX` 為文件示意（COMEX 實際掛牌的是期貨；IB 的現貨貴金屬走 `IDEALPRO` 代號（symbol）如 `XAUUSD`），建模時以 venue 實際公布的定義為準。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
