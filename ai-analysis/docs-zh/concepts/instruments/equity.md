# Equity（股票）

> 原文：[docs/concepts/instruments/equity.md](../../../../docs/concepts/instruments/equity.md) · 最後對齊 `55c0e82053` · EN blob: `a51a990326adf584afacd596c399c34ec435e654`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`Equity` 是 instruments/ 群的現貨股票頁——代表在現金市場交易的上市股票、ETF 或類似證券：以單一貨幣報價、以整股（整數單位）交易、沒有合約到期日，數量精度恆為零。與 [CurrencyPair](../../../../docs/concepts/instruments/currency_pair.md)、[Commodity](../../../../docs/concepts/instruments/commodity.md)（另兩種現貨型別）及 [TokenizedAsset](../../../../docs/concepts/instruments/tokenized_asset.md)（加密 venue 上的代幣化股票）互補。

## 正文

`Equity` 代表上市股票、ETF 或類似的現金市場證券。Nautilus 對以整數單位交易、以單一貨幣報價、沒有合約到期日的金融商品（instrument）使用此型別。

實例包括 `AAPL.XNAS`、`MSFT.XNAS` 與各 venue（交易場所）專屬的 ETF 代號（symbol）。

## 欄位

| 欄位              | Rust 型別          | Python 型別        | 必填/預設        | 說明                                     |
| ----------------- | ------------------ | ------------------ | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`     | `InstrumentId`     | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`           | `Symbol`           | 必填             | venue 原生代號（symbol）。                |
| `currency`        | `Currency`         | `Currency`         | 必填             | 計價貨幣（quote currency）與結算貨幣。                          |
| `price_precision` | `u8`               | `int`              | 必填             | 價格允許的小數位數。                      |
| `price_increment` | `Price`            | `Price`            | 必填             | 最小有效價格變動單位。                    |
| `lot_size`        | `Option<Quantity>` | `Quantity \| None` | `None`           | board lot 或整股的每手數量（lot size）。  |
| `ts_event`        | `UnixNanos`        | `int`              | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`        | `int`              | 必填             | 初始化時間戳，單位奈秒。                  |
| `isin`            | `Option<Ustr>`     | `str \| None`      | `None`           | 已知時的國際證券識別碼（ISIN）。          |
| `max_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量上限。                   |
| `min_quantity`    | `Option<Quantity>` | `Quantity \| None` | `None`           | 委託（order）數量下限。                   |
| `max_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格上限。         |
| `min_price`       | `Option<Price>`    | `Price \| None`    | `None`           | 有效報價或委託（order）價格下限。         |
| `margin_init`     | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 初始保證金率。                            |
| `margin_maint`    | `Option<Decimal>`  | `Decimal \| None`  | `0`              | 維持保證金率。                            |
| `tick_scheme`     | `Option<Ustr>`     | `str \| None`      | `None`           | 已註冊的變動 tick scheme 名稱。           |
| `info`            | `Option<Params>`   | `dict \| None`     | `None`           | adapter 詮釋資料（metadata）。                        |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `Equity` 的資產類別為 `Equity`、金融商品（instrument）類別為 `Spot`。
- 數量精度恆為零，因此委託（order）使用整股數量。
- 乘數與數量最小變動單位（size increment）為一。
- 沒有基準貨幣（base currency）、到期日、履約價（strike）、選擇權種類或反向計價旗標。
- 僅在 venue 公布價格限制時使用價格限制。

:::warning
`Equity` 將數量精度固定為零。`RiskEngine` 會拒絕任何數量精度超過金融商品（instrument）數量精度的委託（order），因此碎股數量會被拒絕。
:::

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::Equity,
    types::{Currency, Price, Quantity},
};
use ustr::Ustr;

let aapl = Equity::builder()
    .instrument_id(InstrumentId::from("AAPL.XNAS"))
    .raw_symbol(Symbol::from("AAPL"))
    .isin(Ustr::from("US0378331005"))
    .currency(Currency::from("USD"))
    .price_precision(2)
    .price_increment(Price::from("0.01"))
    .lot_size(Quantity::from("100"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from nautilus_trader.model import Currency
from nautilus_trader.model import Equity
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

aapl = Equity(
    instrument_id=InstrumentId.from_str("AAPL.XNAS"),
    raw_symbol=Symbol("AAPL"),
    currency=Currency.from_str("USD"),
    price_precision=2,
    price_increment=Price.from_str("0.01"),
    ts_event=0,
    ts_init=0,
    isin="US0378331005",
    lot_size=Quantity.from_int(100),
)
```

## Adapters

**建立或消費 `Equity` 金融商品（instrument）的 adapter 包括**：

- [Databento](../../../../docs/integrations/databento.md) — 美國上市股票與 ETF。
- [Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) — 上市股票合約。

## 相關指南

- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。
- [Value types](../../../../docs/concepts/value_types.md) — 說明 `Price`、`Quantity` 與 `Money`。

## 譯註

- 數量精度恆為零是 `Equity` 的硬性建模：台股「一張 = 1,000 股」、美股「一 round lot = 100 股」這類整股單位由 `lot_size` 承載，不是小數數量；範例中 `lot_size=Quantity.from_int(100)` 即 AAPL 的整股單位。
- `isin` 僅在 adapter 能取得時填入（如 Databento 的 US 股票參考資料）；查無時為 `None`，不影響下單。
- `maker_fee`／`taker_fee` 已自欄位表移除：費率屬手續費模型（fee model）與 venue 成交（fill），不再是金融商品（instrument）定義欄位（v2 變更，詳見 instruments 總覽頁「限制、保證金與費用」節）。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
