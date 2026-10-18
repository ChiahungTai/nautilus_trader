# InstrumentStatus（金融商品狀態）

> 原文：[docs/concepts/data/instrument_status.md](../../../../docs/concepts/data/instrument_status.md) · 最後對齊 `55c0e82053` · EN blob: `5078558d62fa432c7d7c01e9fdd3f6384c0822de`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的商品狀態頁——`InstrumentStatus` 承載金融商品（instrument）交易狀態的變更（盤前、交易中、暫停、收盤、放空限制等）。由 venue 端 adapter 發布、data engine 分派；strategy 透過 `on_instrument_status(...)` 回呼（callback）消費。與 [InstrumentClose](../../../../docs/concepts/data/instrument_close.md)（收盤價事件）互補。

## 正文

`InstrumentStatus` 表示金融商品（instrument）交易狀態的變更。它捕捉 venue（交易場所）狀態事件，例如盤前（pre-open）、交易中（trading）、暫停交易（halt）、暫停（pause）、收盤（close）與放空限制（short-selling restriction）變更。

> Optional booleans allow adapters to preserve venue-provided state without guessing.

## 欄位

| 欄位                       | Rust 型別            | Python 型別          | 必填/預設        | 說明                                     |
| --------------------------- | -------------------- | -------------------- | ---------------- | ---------------------------------------- |
| `instrument_id`             | `InstrumentId`       | `InstrumentId`       | 必填             | 狀態變更的金融商品（instrument）。         |
| `action`                    | `MarketStatusAction` | `MarketStatusAction` | 必填             | venue 狀態動作。                          |
| `ts_event`                  | `UnixNanos`          | `int`                | 必填             | 事件時間戳，單位奈秒。                    |
| `ts_init`                   | `UnixNanos`          | `int`                | 必填             | 初始化時間戳，單位奈秒。                  |
| `reason`                    | `Option<Ustr>`       | `str \| None`        | `None`           | 有提供時，狀態變更的原因。                |
| `trading_event`             | `Option<Ustr>`       | `str \| None`        | `None`           | 有提供時，venue 的事件標籤。              |
| `is_trading`                | `Option<bool>`       | `bool \| None`       | `None`           | 已知時，是否啟用交易。                    |
| `is_quoting`                | `Option<bool>`       | `bool \| None`       | `None`           | 已知時，是否啟用報價。                    |
| `is_short_sell_restricted`  | `Option<bool>`       | `bool \| None`       | `None`           | 已知時，放空限制的狀態。                  |

## 行為

- 可選布林值讓 adapter 能保存 venue 提供的狀態而無須猜測。
- 即使 venue 專屬細節也存於 `reason` 或 `trading_event`，`action` 仍提供正規化的高層狀態。
- strategy 可透過 `on_instrument_status(...)` 處理狀態更新。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::InstrumentStatus,
    enums::MarketStatusAction,
    identifiers::InstrumentId,
};
use ustr::Ustr;

let status = InstrumentStatus::new(
    InstrumentId::from("AAPL.XNAS"),
    MarketStatusAction::Trading,
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
    Some(Ustr::from("Normal trading")),
    Some(Ustr::from("MARKET_OPEN")),
    Some(true),
    Some(true),
    Some(false),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import InstrumentStatus
from nautilus_trader.model import MarketStatusAction

status = InstrumentStatus(
    instrument_id=InstrumentId.from_str("AAPL.XNAS"),
    action=MarketStatusAction.TRADING,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
    reason="Normal trading",
    trading_event="MARKET_OPEN",
    is_trading=True,
    is_quoting=True,
    is_short_sell_restricted=False,
)
```

## 相關指南

- [InstrumentClose](../../../../docs/concepts/data/instrument_close.md) 涵蓋金融商品（instrument）收盤價事件。
- [Instruments](../../../../docs/concepts/instruments/) 涵蓋金融商品（instrument）定義。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留（`MarketStatusAction` 原經 `model.enums` 深層路徑 import，EN @ `55c0e82053` 已改為頂層）。
- 三個可選布林（`is_trading`/`is_quoting`/`is_short_sell_restricted`）的 `None` 語意是「venue 未提供」而非 `False`——設計上強制 adapter 區分「未知」與「否定」，避免把闕漏資料猜成狀態結論（fail-fast 精神）。
- `reason` 與 `trading_event` 保留 venue 原始字串；跨 venue 比對請以正規化的 `action`（`MarketStatusAction`）為準。
