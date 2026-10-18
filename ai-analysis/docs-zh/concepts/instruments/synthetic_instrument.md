# SyntheticInstrument（合成金融商品）

> 原文：[docs/concepts/instruments/synthetic_instrument.md](../../../../docs/concepts/instruments/synthetic_instrument.md) · 最後對齊 `55c0e82053` · EN blob: `baa7658ea22c17f45a610abe8d7e7a39861f1ff7`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

`SyntheticInstrument` 是 instruments/ 群的本地合成頁——價格由「其他金融商品（instrument）價格的公式」推導的本地金融商品（instrument），掛在固定 venue（交易場所）`SYNTH` 下：價差、籃子、比率等衍生價格因此能以金融商品（instrument）形式進入系統。欄位結構極簡（無限制／保證金／費用）。與 [Synthetics](../../../../docs/concepts/synthetics.md)（公式語法與合成 bar 總覽）互補。

## 正文

`SyntheticInstrument` 代表價格來自其他金融商品（instrument）公式的本地金融商品（instrument）。它適用於價差、籃子、比率，以及其他應該以金融商品（instrument）形式出現在系統中的衍生價格。

實例包括 `(BTC.BINANCE + LTC.BINANCE) / 2.0` 與由成分金融商品（instrument）價格構成的比率式貨幣對。

## 欄位

| 欄位              | Rust 型別           | Python 型別          | 必填/預設        | 說明                                               |
| ----------------- | ------------------- | -------------------- | ---------------- | -------------------------------------------------- |
| `symbol`          | `Symbol`            | `Symbol`             | 必填             | 與 venue `SYNTH` 搭配使用的合成代號（symbol）。    |
| `id`              | `InstrumentId`      | `InstrumentId`       | 衍生             | 由 `symbol.SYNTH` 組成的金融商品（instrument）ID。 |
| `price_precision` | `u8`                | `int`                | 必填             | 合成價格允許的小數位數。                           |
| `price_increment` | `Price`             | `Price`              | 衍生             | 由精度推導的最小價格變動單位。                     |
| `components`      | `Vec<InstrumentId>` | `list[InstrumentId]` | 必填             | 公式使用的成分金融商品（instrument）。             |
| `formula`         | `String`            | `str`                | 必填             | 對成分 ID 運算的數值運算式。                       |
| `ts_event`        | `UnixNanos`         | `int`                | 必填             | 事件時間戳，單位奈秒。                             |
| `ts_init`         | `UnixNanos`         | `int`                | 必填             | 初始化時間戳，單位奈秒。                           |

**註**：Python 由 `symbol` 與 `SYNTH` venue 組成金融商品（instrument）ID；Rust 將同一值儲存為 `id`。

## 行為

- `SyntheticInstrument` 僅存在於 Nautilus 本地，不代表可在 venue 下單的市場。
- 它永遠使用合成 venue `SYNTH`。
- 物件有效前，公式必須能對提供的成分識別碼編譯通過。
- 沒有 venue 限制、保證金、費用、order book 或 adapter 專屬詮釋資料（metadata）。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    identifiers::{InstrumentId, Symbol},
    instruments::SyntheticInstrument,
};

let synthetic = SyntheticInstrument::builder()
    .symbol(Symbol::from("BTC-LTC"))
    .price_precision(2)
    .components(vec![
        InstrumentId::from("BTC.BINANCE"),
        InstrumentId::from("LTC.BINANCE"),
    ])
    .formula("(BTC.BINANCE + LTC.BINANCE) / 2.0")
    .ts_event(UnixNanos::default())
    .ts_init(UnixNanos::default())
    .build()
    .unwrap();
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Symbol
from nautilus_trader.model import SyntheticInstrument

synthetic = SyntheticInstrument(
    symbol=Symbol("BTC-LTC"),
    price_precision=2,
    components=[
        InstrumentId.from_str("BTC.BINANCE"),
        InstrumentId.from_str("LTC.BINANCE"),
    ],
    formula="(BTC.BINANCE + LTC.BINANCE) / 2.0",
    ts_event=0,
    ts_init=0,
)
```

## Adapters

`SyntheticInstrument` 僅限本地。它的價格由成分金融商品（instrument）推導，而這些成分可能來自系統中已載入的任何 adapter。

## 相關指南

- [Synthetics](../../../../docs/concepts/synthetics.md) — 涵蓋公式推導的金融商品（instrument）與合成 bar。
- [Data](../../../../docs/concepts/data/) — 說明引用金融商品（instrument）的市場資料。

## 譯註

- 「衍生」欄（`id`、`price_increment`）指由其他欄位推導、不需（也不能）手動指定：`id` 恆為 `symbol.SYNTH`、`price_increment` 恆為由 `price_precision` 推出的 `10^-precision`。
- 公式內的成分引用以完整 `InstrumentId` 字串（含 venue）書寫，且必須與 `components` 清單一致，否則建構時編譯失敗——這是原文「公式必須編譯通過」的實際語意；公式語法細節見 [Synthetics](../../../../docs/concepts/synthetics.md)。
- 本頁範例為 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
