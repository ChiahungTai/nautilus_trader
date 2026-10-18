# MarkPriceUpdate（標記價格更新）

> 原文：[docs/concepts/data/mark_price_update.md](../../../../docs/concepts/data/mark_price_update.md) · 最後對齊 `55c0e82053` · EN blob: `6c764ef28d110b6fc1f275b155d0a40338eb0b79`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的衍生性商品資料（derivatives data）頁之一——`MarkPriceUpdate` 承載金融商品（instrument）的標記價格（mark price）。由 venue 端 adapter 發布、data engine 分派並按商品快取；回測可餵入標記價格（mark price）讓保證金與損益（PnL）行為對齊真實 venue。與 [IndexPriceUpdate](../../../../docs/concepts/data/index_price_update.md)——外部指數價格（index price），常用於推導標記價格（mark price）——互補。

## 正文

`MarkPriceUpdate` 表示金融商品（instrument）的標記價格（mark price）。衍生性商品 venue（交易場所）通常以標記價格（mark price）進行保證金計算、強制平倉（liquidation）檢查與未實現損益（PnL）計算。

> Backtests can feed mark prices to align margin and PnL behavior with venues that publish reference prices separately from trades.

## 欄位

| 欄位           | Rust 型別      | Python 型別    | 必填/預設        | 說明                                   |
| -------------- | -------------- | -------------- | ---------------- | -------------------------------------- |
| `instrument_id`| `InstrumentId` | `InstrumentId` | 必填             | 此標記價格（mark price）所屬的金融商品（instrument）。 |
| `value`        | `Price`        | `Price`        | 必填             | 當前標記價格（mark price）。            |
| `ts_event`     | `UnixNanos`    | `int`          | 必填             | 事件時間戳，單位奈秒。                  |
| `ts_init`      | `UnixNanos`    | `int`          | 必填             | 初始化時間戳，單位奈秒。                |

## 行為

- 標記價格（mark price）收到時會按金融商品（instrument）快取。
- 回測可以餵入標記價格（mark price），讓保證金與損益（PnL）行為和「將參考價格與交易分開發布」的 venue 對齊。
- 資料目錄（data catalog）以金融商品（instrument）ID 與價格精度詮釋資料（metadata）儲存標記價格（mark price）。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::MarkPriceUpdate,
    identifiers::InstrumentId,
    types::Price,
};

let mark = MarkPriceUpdate::new(
    InstrumentId::from("BTCUSDT-PERP.BINANCE"),
    Price::from("65000.10"),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import MarkPriceUpdate
from nautilus_trader.model import Price

mark = MarkPriceUpdate(
    instrument_id=InstrumentId.from_str("BTCUSDT-PERP.BINANCE"),
    value=Price.from_str("65000.10"),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [IndexPriceUpdate](../../../../docs/concepts/data/index_price_update.md) 涵蓋指數參考價格。
- [FundingRateUpdate](../../../../docs/concepts/data/funding_rate_update.md) 涵蓋永續合約的資金費用（funding）詮釋資料（metadata）。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- 「強制平倉（liquidation）」沿用 [execution](../../../../docs/concepts/execution/index.md) 頁譯法（venue 主動的 ADL、強制平倉（liquidation）與結算事件家族）；「liquidation checks」指 venue 以標記價格（mark price）判斷部位（position）是否觸及維持保證金門檻。
