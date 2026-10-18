# Bar（OHLCV bar）

> 原文：[docs/concepts/data/bar.md](../../../../docs/concepts/data/bar.md) · 最後對齊 `55c0e82053` · EN blob: `c2715c6ea898d674fc2d145f5e0a0f1373989732`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的核心資料頁——`Bar` 承載特定 `BarType` 的 OHLCV 價量資料，是回測與即時交易（live trading）中最常被消費的市場資料型別。bar 可由 venue 端 adapter 外部提供，也可由 NautilusTrader 從 quote tick、trade tick 或更小的 bar 聚合而得（internal bar）；strategy 以 `on_bar` 處理器（handler）消費。與 [QuoteTick](../../../../docs/concepts/data/quote_tick.md)、[TradeTick](../../../../docs/concepts/data/trade_tick.md)（兩種聚合來源）及 [data 索引](../../../../docs/concepts/data/index.md)的 bar 聚合總覽互補。

## 正文

`Bar` 代表特定 `BarType` 的 OHLCV 價格與成交量資料。bar 可由 venue（交易場所）或資料供應商提供，也可以由 NautilusTrader 從 quote tick、trade tick 或較小的 bar 聚合而成。

> A venue or data provider can supply bars, or NautilusTrader can aggregate them from quote ticks, trade ticks, or smaller bars.

## 欄位

| 欄位       | Rust 型別   | Python 型別 | 必填/預設 | 說明                                             |
| ---------- | ----------- | ----------- | --------- | ------------------------------------------------ |
| `bar_type` | `BarType`   | `BarType`   | 必填      | 金融商品（instrument）、聚合方式、價格型別與來源。 |
| `open`     | `Price`     | `Price`     | 必填      | bar 區間的第一個價格。                           |
| `high`     | `Price`     | `Price`     | 必填      | bar 區間的最高價。                               |
| `low`      | `Price`     | `Price`     | 必填      | bar 區間的最低價。                               |
| `close`    | `Price`     | `Price`     | 必填      | bar 區間的最後一個價格。                         |
| `volume`   | `Quantity`  | `Quantity`  | 必填      | 成交量（或以 tick 數作為成交量代理）。           |
| `ts_event` | `UnixNanos` | `int`       | 必填      | bar 事件時間戳，單位奈秒。                       |
| `ts_init`  | `UnixNanos` | `int`       | 必填      | 初始化時間戳，單位奈秒。                         |

## 行為

- `high` 必須大於或等於 `open`、`low` 與 `close`。
- `low` 必須小於或等於 `open` 與 `close`。
- `bar_type` 決定 bar 是內部（internal）或外部（external）。
- 複合 bar 型別以 `@` 語法標識來源 bar 型別。

:::warning[執行模擬的 bar 時間戳]
對執行模擬而言，`ts_init` 必須代表 bar 區間的收盤，以防止完整的 bar 在其形成之前就變得可見。詳見
[bar 時間戳慣例](../../../../docs/concepts/backtesting/bar-execution.md#bar-timestamp-convention)。
:::

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::{Bar, BarType},
    types::{Price, Quantity},
};

let bar = Bar::new(
    BarType::from("AUD/USD.SIM-1-MINUTE-LAST-EXTERNAL"),
    Price::from("0.65000"),
    Price::from("0.65010"),
    Price::from("0.64990"),
    Price::from("0.65005"),
    Quantity::from("1000000"),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import Bar
from nautilus_trader.model import BarType
from nautilus_trader.model import Price
from nautilus_trader.model import Quantity

bar = Bar(
    bar_type=BarType.from_str("AUD/USD.SIM-1-MINUTE-LAST-EXTERNAL"),
    open=Price.from_str("0.65000"),
    high=Price.from_str("0.65010"),
    low=Price.from_str("0.64990"),
    close=Price.from_str("0.65005"),
    volume=Quantity.from_int(1_000_000),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [bar 與聚合](../../../../docs/concepts/data/index.md#bars-and-aggregation) 涵蓋聚合方法。
- [bar 型別](../../../../docs/concepts/data/index.md#bar-types) 說明 `BarType` 字串語法。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。
- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- 「內部／外部」bar 對應 `BarType` 字串的最後一段規格（如 `AUD/USD.SIM-1-MINUTE-LAST-EXTERNAL` 的 `EXTERNAL`）：外部 bar 由 venue 或供應商提供、內部 bar 由 NautilusTrader 自行聚合。複合 bar 型別的 `@` 語法細節見 [data 索引](../../../../docs/concepts/data/index.md#defining-bar-types-with-string-syntax)。
- `ts_event` 是資料事件發生時的 UNIX 時間戳，`ts_init` 是該值首次產生或被 Nautilus 攝入的時刻，後者可用於排序、延遲測量與管線延遲監控（源碼 `crates/model/src/data/mod.rs` 的 `HasTsInit` 文檔註解）。此組欄位語意通用於 data/ 群各頁。
