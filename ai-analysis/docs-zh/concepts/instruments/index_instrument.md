# IndexInstrument（指數）

> 原文：[docs/concepts/instruments/index_instrument.md](../../../../docs/concepts/instruments/index_instrument.md) · 最後對齊 `55c0e82053` · EN blob: `780541c71aba718683893d841a19ad779ce49dad`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`IndexInstrument` 是 instruments/ 群的參考指數頁——股票指數、波動率指數或基準價格序列等「不可直接交易」的參考物：攜帶精度與變動單位讓 Nautilus 能一致地儲存與路由指數價格（index price），但沒有限制、保證金、費用與到期日。與 [FuturesContract](../../../../docs/concepts/instruments/futures_contract.md)／[OptionContract](../../../../docs/concepts/instruments/option_contract.md)（以指數為標的的可交易衍生性商品）互補。

## 正文

`IndexInstrument` 代表參考指數，例如股票指數、波動率指數或基準價格序列。它攜帶精度與變動單位詮釋資料（metadata），讓 Nautilus 能一致地儲存與路由價格，但它不是可直接交易的合約。

實例包括 `SPX.XCBO`、`VIX.XCBO` 與各 venue（交易場所）專屬的參考指數。

## 欄位

| 欄位              | Rust 型別        | Python 型別    | 必填/預設        | 說明                                     |
| ----------------- | ---------------- | -------------- | ---------------- | ---------------------------------------- |
| `instrument_id`   | `InstrumentId`   | `InstrumentId` | 必填             | 在 Rust 中儲存為 `id`。                   |
| `raw_symbol`      | `Symbol`         | `Symbol`       | 必填             | venue 原生代號（symbol）。                |
| `currency`        | `Currency`       | `Currency`     | 必填             | 報價值的參考貨幣。                        |
| `price_precision` | `u8`             | `int`          | 必填             | 價格允許的小數位數。                      |
| `size_precision`  | `u8`             | `int`          | 必填             | 數量允許的小數位數。                      |
| `price_increment` | `Price`          | `Price`        | 必填             | 最小有效價格變動單位。                    |
| `size_increment`  | `Quantity`       | `Quantity`     | 必填             | 最小有效數量變動單位。                    |
| `ts_event`        | `UnixNanos`      | `int`          | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`         | `UnixNanos`      | `int`          | 必填             | 初始化時間戳，單位奈秒。                  |
| `tick_scheme`     | `Option<Ustr>`   | `str \| None`  | `None`           | 已註冊的變動 tick scheme 名稱。           |
| `info`            | `Option<Params>` | `dict \| None` | `None`           | adapter 詮釋資料（metadata）。                        |

**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。

## 行為

- `IndexInstrument` 的資產類別為 `Index`、金融商品（instrument）類別為 `Spot`。
- 沒有限制、保證金、費用、合約乘數、到期日或結算貨幣。
- 以指數為標的的可交易衍生性商品，請使用選擇權或期貨型別。

:::warning
`IndexInstrument` 是參考用的金融商品（instrument），不是可交易合約。請勿對它提交委託（order）；請改交易對應的期貨或選擇權金融商品（instrument）。
:::

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::IndexInstrument,
    types::{Currency, Price, Quantity},
};

let spx = IndexInstrument::builder()
    .instrument_id(InstrumentId::from("SPX.XCBO"))
    .raw_symbol(Symbol::from("SPX"))
    .currency(Currency::from("USD"))
    .price_precision(2)
    .size_precision(0)
    .price_increment(Price::from("0.01"))
    .size_increment(Quantity::from("1"))
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from nautilus_trader.model import Currency
from nautilus_trader.model import IndexInstrument
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity
from nautilus_trader.model import Symbol

spx = IndexInstrument(
    instrument_id=InstrumentId.from_str("SPX.XCBO"),
    raw_symbol=Symbol("SPX"),
    currency=Currency.from_str("USD"),
    price_precision=2,
    size_precision=0,
    price_increment=Price.from_str("0.01"),
    size_increment=Quantity.from_str("1"),
    ts_event=0,
    ts_init=0,
)
```

## Adapters

[Interactive Brokers](../../../../docs/integrations/interactive_brokers.md) adapter 會為參考指數建立 `IndexInstrument` 定義。

## 相關指南

- [Option Contract](../../../../docs/concepts/instruments/option_contract.md) — 涵蓋以指數為標的的上市選擇權。
- [Futures Contract](../../../../docs/concepts/instruments/futures_contract.md) — 涵蓋指數期貨。

## 譯註

- 本型別的消費場景是資料面：訂閱指數報價（如 IB 的 `SPX` 即時序列）或以指數作為 `SyntheticInstrument` 的成分；委託（order）應落在以該指數為標的的 `OptionContract`（如 `SPX` 選擇權）或 `FuturesContract`（如 `ES` 期貨）上。v2 將「參考用、不可提交委託（order）」從行為清單升格為 warning 區塊，並補上「改交易對應期貨或選擇權」的指引。
- 欄位表刻意保留了 `size_precision`／`size_increment`（即使指數無「數量」概念）——這是統一 `Instrument` 介面的形狀要求，數值慣例為 `0`／`1`，如範例所示。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
