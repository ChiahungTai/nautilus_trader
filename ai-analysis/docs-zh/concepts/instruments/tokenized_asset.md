# TokenizedAsset（代幣化資產）

> 原文：[docs/concepts/instruments/tokenized_asset.md](../../../../docs/concepts/instruments/tokenized_asset.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`TokenizedAsset` 是 instruments/ 群的代幣化資產頁——在加密 venue（交易場所）上掛牌、追蹤外部資產的類現貨代幣：venue 交易的是代幣，經濟參考卻是外部資產（代幣化股票、代幣化基金等），必要時可攜帶 ISIN。與 [CurrencyPair](../../../../docs/concepts/instruments/currency_pair.md)（普通加密現貨對）、[Equity](../../../../docs/concepts/instruments/equity.md)（鏈下上市股票）互補。

## 正文

`TokenizedAsset` 代表在加密 venue（交易場所）上追蹤另一項資產的類現貨代幣。當交易場所掛出的是代幣、而經濟參考是外部資產時——例如代幣化股票、代幣化基金或類似金融商品（instrument）——請使用此型別。

實例包括加密 venue 上的代幣化股票或 ETF 代號（symbol）。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                     |
| ----------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 經濟資產類別。                            |
| `base_currency`   | `Currency`         | `Currency`         | 必填             | 代幣化資產或基準代幣。                    |
| `quote_currency`  | `Currency`         | `Currency`         | 必填             | 為代幣定價的貨幣。                        |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                      |
| `size_precision`  | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。         |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                    |
| `size_increment`  | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                    |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                  |
| `isin`            | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的國際證券識別碼（ISIN）。          |
| `multiplier`      | `Quantity`         | `Quantity`         | `1`              | 合約乘數。                                |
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

- `TokenizedAsset` 的金融商品（instrument）類別為 `Spot`。
- 絕不採用反向計價，成本貨幣（cost currency）為計價貨幣（quote currency）。
- 代幣參考的是上市證券時，可攜帶 `isin`。
- 沒有啟用時間戳、到期日、履約價（strike）或選擇權種類。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol},
    instruments::TokenizedAsset,
    types::{Currency, Price, Quantity},
};
use rust_decimal_macros::dec;

let aaplx = TokenizedAsset::builder()
    .instrument_id(InstrumentId::from("AAPLx/USD.KRAKEN"))
    .raw_symbol(Symbol::from("AAPLxUSD"))
    .asset_class(AssetClass::Equity)
    .base_currency(Currency::get_or_create_crypto("AAPLx"))
    .quote_currency(Currency::from("USD"))
    .price_precision(2)
    .size_precision(4)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("0.0001"))
    .min_quantity(Quantity::from("0.0001"))
    .maker_fee(dec!(-0.0002))
    .taker_fee(dec!(0.001))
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
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol
from nautilus_trader.model import TokenizedAsset

aaplx = TokenizedAsset(
    instrument_id=InstrumentId.from_str("AAPLx/USD.KRAKEN"),
    raw_symbol=Symbol("AAPLxUSD"),
    asset_class=AssetClass.EQUITY,
    base_currency=Currency.from_str("AAPLx"),
    quote_currency=Currency.from_str("USD"),
    price_precision=2,
    size_precision=4,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("0.0001"),
    ts_event=0,
    ts_init=0,
    min_quantity=Quantity.from_str("0.0001"),
    maker_fee=Decimal("-0.0002"),
    taker_fee=Decimal("0.001"),
)
```

## Adapters

建立或消費 `TokenizedAsset` 金融商品（instrument）的代表性 adapter 包括：

- [Kraken](../../../../docs/integrations/kraken.md) — venue 有提供時的代幣化資產。

## 相關指南

- [Currency Pair](../../../../docs/concepts/instruments/currency_pair.md) — 涵蓋普通加密現貨貨幣對。
- [Equity](../../../../docs/concepts/instruments/equity.md) — 涵蓋上市現貨股票。

## 譯註

- 範例是 Kraken 的 `AAPLx/USD`：以加密貨幣形式交易的 Apple 股票追蹤代幣——`asset_class` 填 `Equity`（經濟參考）、`base_currency` 是鏈上代幣（Rust 側以 `get_or_create_crypto` 建立自訂加密貨幣），這正是「venue 掛代幣、經濟參考是外部資產」的建模示範。
- 範例 `maker_fee=-0.0002` 為負值，即退佣（rebate）費率的實例（提供流動性的 maker 可獲得回饋）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
