# OptionGreeks（選擇權 greeks）

> 原文：[docs/concepts/data/option_greeks.md](../../../../docs/concepts/data/option_greeks.md) · 最後對齊 `55c0e82053` · EN blob: `bb539752941aabfb05943dda9c0b72a70870e706`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的選擇權風險參數頁——`OptionGreeks` 承載 venue 提供的單一選擇權金融商品（instrument）之 greeks（delta/gamma/vega/theta/rho）與隱含波動率（implied volatility）。由 venue 端 adapter 發布、data engine 分派；作為原生 `Data` enum variant，可經資料目錄（data catalog）錄製、重放與查詢。與 [Greeks](../../../../docs/concepts/greeks.md)（概念總覽）、[Options](../../../../docs/concepts/options.md#optiongreeks-data-type)（選擇權鏈訂閱）互補。

## 正文

`OptionGreeks` 表示單一選擇權金融商品（instrument）由 venue（交易場所）提供的選擇權敏感度與隱含波動率（implied volatility）。作為原生 `Data` enum variant，它可透過資料目錄（data catalog）錄製、重放與查詢。

> Option chain subscriptions use `underlying_price` and deltas to resolve ATM and delta-based strike windows.

## 欄位

| 欄位              | Rust 型別           | Python 型別        | 必填/預設        | 說明                                       |
| ------------------ | ------------------- | ------------------ | ---------------- | ------------------------------------------ |
| `instrument_id`   | `InstrumentId`      | `InstrumentId`     | 必填             | 此 greeks 所屬的選擇權金融商品（instrument）。 |
| `convention`      | `GreeksConvention`  | `GreeksConvention` | 預設             | 這些數值的計價單位（numeraire）慣例。       |
| `greeks`          | `OptionGreekValues` | 個別 float         | 必填             | Delta、gamma、vega、theta 與 rho。         |
| `mark_iv`         | `Option<f64>`       | `float \| None`    | `None`           | 標記隱含波動率（implied volatility）。      |
| `bid_iv`          | `Option<f64>`       | `float \| None`    | `None`           | 買價隱含波動率（implied volatility）。      |
| `ask_iv`          | `Option<f64>`       | `float \| None`    | `None`           | 賣價隱含波動率（implied volatility）。      |
| `underlying_price`| `Option<f64>`       | `float \| None`    | `None`           | 計算所用的標的價格。                       |
| `open_interest`   | `Option<f64>`       | `float \| None`    | `None`           | venue 發布時的未平倉量（open interest）。   |
| `ts_event`        | `UnixNanos`         | `int`              | 必填             | 事件時間戳，單位奈秒。                     |
| `ts_init`         | `UnixNanos`         | `int`              | 必填             | 初始化時間戳，單位奈秒。                   |

## 行為

- `OptionGreeks` 在 Rust 面上提領（dereference）為其核心 `OptionGreekValues`。
- Python 建構子以個別 float 引數接受 `delta`、`gamma`、`vega`、`theta` 與可選的 `rho`。
- 選擇權鏈訂閱使用 `underlying_price` 與 delta 值來解析 ATM（價平）與以 delta 為基準的履約價（strike）窗口。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{OptionGreekValues, OptionGreeks},
    enums::GreeksConvention,
    identifiers::InstrumentId,
};

let greeks = OptionGreeks {
    instrument_id: InstrumentId::from("BTC-20240628-65000-C.DERIBIT"),
    convention: GreeksConvention::PriceAdjusted,
    greeks: OptionGreekValues {
        delta: 0.51,
        gamma: 0.0002,
        vega: 12.5,
        theta: -3.2,
        rho: 0.1,
    },
    mark_iv: Some(0.55),
    bid_iv: Some(0.54),
    ask_iv: Some(0.56),
    underlying_price: Some(65_000.0),
    open_interest: Some(120.0),
    ts_event: UnixNanos::from(1_000_000_000),
    ts_init: UnixNanos::from(1_000_000_100),
};
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import OptionGreeks

greeks = OptionGreeks(
    instrument_id=InstrumentId.from_str("BTC-20240628-65000-C.DERIBIT"),
    delta=0.51,
    gamma=0.0002,
    vega=12.5,
    theta=-3.2,
    rho=0.1,
    mark_iv=0.55,
    bid_iv=0.54,
    ask_iv=0.56,
    underlying_price=65_000.0,
    open_interest=120.0,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [Greeks](../../../../docs/concepts/greeks.md) 涵蓋 venue 提供與本地計算的 greeks。
- [Options](../../../../docs/concepts/options.md#optiongreeks-data-type) 涵蓋選擇權鏈訂閱。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- Rust 與 Python 建構面不對稱（原文明示）：Rust 端 `greeks` 是一個 `OptionGreekValues` struct，Python 端則拆成 `delta`/`gamma`/`vega`/`theta`/`rho` 五個獨立 float 引數——對應欄位表中「Separate floats」一欄。
- 「隱含波動率（implied volatility）」「未平倉量（open interest）」「計價單位（numeraire）」為本頁新引入詞，尚未登錄 glossary（建議見翻譯報告）；ATM 依微結構慣例保留英文（at-the-money）。
