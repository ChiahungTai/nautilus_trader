# BinaryOption（二元選擇權）

> 原文：[docs/concepts/instruments/binary_option.md](../../../../docs/concepts/instruments/binary_option.md) · 最後對齊 `55c0e82053`
> EN blob: aedb10714d04c48b40cfb11cc03a278417d9f315
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`BinaryOption` 是 instruments/ 群的二元結果頁——依條件是否成立、結算到固定報償（價格收在 0 或 1）的金融商品（instrument）：可建模預測市場、二元選擇權或 venue（交易場所）專屬的是／否合約。與 [BettingInstrument](../../../../docs/concepts/instruments/betting_instrument.md)（同屬 `Alternative` 的博彩市場）、[OptionContract](../../../../docs/concepts/instruments/option_contract.md)（連續報償的上市選擇權）互補。

## 正文

`BinaryOption` 代表依條件是否成立、結算到固定報償的二元結果金融商品（instrument）。它可以建模預測市場、二元選擇權或 venue 專屬的是／否合約。

實例包括預測市場的結果與二元事件合約。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                       |
| ----------------- | ------------------ | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                     |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                  |
| `asset_class`     | `AssetClass`       | `AssetClass`       | 必填             | 結果市場的資產類別。                        |
| `currency`        | `Currency`         | `Currency`         | 必填             | 計價貨幣（quote currency）與結算貨幣。                            |
| `activation_ns`   | `UnixNanos`        | `int`              | 必填             | 合約啟用時間戳。                            |
| `expiration_ns`   | `UnixNanos`        | `int`              | 必填             | 合約到期時間戳。                            |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                        |
| `size_precision`  | `u8`               | `int`              | 必填             | 委託（order）數量允許的小數位數。           |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                      |
| `size_increment`  | `Quantity`         | `Quantity`         | 必填             | 最小有效數量變動單位。                      |
| `event_id`        | `Option<Ustr>`     | `str \| None`      | `None`           | venue 範圍的上層事件識別碼。                |
| `outcome`         | `Option<Ustr>`     | `str \| None`      | `None`           | venue 提供時的結果標籤。                    |
| `description`     | `Option<Ustr>`     | `str \| None`      | `None`           | 人類可讀的市場描述。                        |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                     |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                     |
| `max_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）上限。 |
| `min_notional`    | `Option<Money>`    | `Money \| None`    | `None`           | 委託（order）名目金額（notional value）下限。 |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。           |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。           |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                              |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                              |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。             |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                          |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                      |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                    |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `BinaryOption` 的金融商品（instrument）類別為 `BinaryOption`。
- 絕不採用反向計價，乘數與每手數量（lot size）為一。
- 許多 venue 以 0 到 1 之間的價格報二元結果，但允許的價格區間與最小變動價位由 venue 定義。
- `outcome` 與 `description` 為合約提供人類可讀的上下文。
- `event_id` 標識該金融商品（instrument）所屬市場的事件，範圍以其 venue 為限。
- 共用同一 `event_id` 的金融商品（instrument）屬於同一事件；這不蘊含共享擔保品、互斥的結果或相同的結算規則。

## 範例

```rust tab="Rust"
use jiff::Timestamp;
use nautilus_core::UnixNanos;
use nautilus_model::{
    enums::AssetClass,
    identifiers::{InstrumentId, Symbol, Venue},
    instruments::BinaryOption,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let raw_symbol = Symbol::from(
    "0x12a0cb60174abc437bf1178367c72d11f069e1a3add20b148fb0ab4279b772b2-92544998123698303655208967887569360731013655782348975589292031774495159624905",
);
let expiration: Timestamp = "2024-01-01T00:00:00Z".parse().unwrap();

let yes_outcome = BinaryOption::builder()
    .instrument_id(InstrumentId::new(raw_symbol, Venue::from("POLYMARKET")))
    .raw_symbol(raw_symbol)
    .asset_class(AssetClass::Alternative)
    .currency(Currency::from("USDC"))
    .activation_ns(UnixNanos::default())
    .expiration_ns(UnixNanos::from(expiration))
    .price_precision(3)
    .size_precision(2)
    .price_increment(Price::from("0.001"))
    .size_increment(Quantity::from("0.01"))
    .outcome(Ustr::from("Yes"))
    .description(Ustr::from("Will the outcome of this market be 'Yes'?"))
    .min_quantity(Quantity::from("5"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
import pandas as pd

from nautilus_trader.model import AssetClass
from nautilus_trader.model import BinaryOption
from nautilus_trader.model import Currency
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol
from nautilus_trader.model import Venue

raw_symbol = Symbol(
    "0x12a0cb60174abc437bf1178367c72d11f069e1a3add20b148fb0ab4279b772b2-92544998123698303655208967887569360731013655782348975589292031774495159624905",
)
price_increment = Price.from_str("0.001")
size_increment = Quantity.from_str("0.01")

yes_outcome = BinaryOption(
    instrument_id=InstrumentId(raw_symbol, Venue("POLYMARKET")),
    raw_symbol=raw_symbol,
    asset_class=AssetClass.ALTERNATIVE,
    currency=Currency.from_str("USDC"),
    activation_ns=0,
    expiration_ns=pd.Timestamp("2024-01-01", tz="UTC").value,
    price_precision=price_increment.precision,
    size_precision=size_increment.precision,
    price_increment=price_increment,
    size_increment=size_increment,
    min_quantity=Quantity.from_int(5),
    outcome="Yes",
    description="Will the outcome of this market be 'Yes'?",
    ts_event=0,
    ts_init=0,
)
```

## Adapters

**建立或消費 `BinaryOption` 金融商品（instrument）的 adapter 包括**：

- [Hyperliquid](../../../../docs/integrations/hyperliquid.md) — 二元與預測型市場。
- [OKX](../../../../docs/integrations/okx.md) — venue 定義的二元結果產品。
- [Polymarket](../../../../docs/integrations/polymarket.md) — 預測市場結果。

## 相關指南

- [Order Book](../../../../docs/concepts/order_book.md) — 涵蓋二元市場的 order book 行為。
- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。

## 譯註

- 範例的 Polymarket `raw_symbol` 是「市場合約位址（0x…）-token ID」組成的長雜湊——Polymarket 以鏈上 token 識別每個結果，Nautilus 原樣保留為 venue 代號（symbol），`.POLYMARKET` 之前的整串都是原生代號（symbol）。
- 二元結果的價格即「事件機率」：0.001 步進（`price_precision=3`）對應 0.1% 機率檔位，結算時勝方為 1、敗方為 0（USDC 計價）。
- Python 範例以 `price_increment.precision` 回填 `price_precision`，是「increment 精度必須等於宣告精度」約束（見[索引頁精度節](../../../../docs/concepts/instruments/index.md#precision)）的慣用寫法。
- `maker_fee`／`taker_fee` 已自欄位表與範例移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
