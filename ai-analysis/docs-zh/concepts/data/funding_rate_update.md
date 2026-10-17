# FundingRateUpdate（資金費率更新）

> 原文：[docs/concepts/data/funding_rate_update.md](../../../../docs/concepts/data/funding_rate_update.md) · 最後對齊 `55c0e82053`
> EN blob: `80bd363b64bf1677f9939f321e00b42c34338153`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的衍生性商品資料（derivatives data）頁之一——`FundingRateUpdate` 承載永續合約的資金費率（funding rate）。由 venue 端 adapter 發布、data engine 分派給訂閱者；回測中它是 `FundingSettlement` 結算鏈的輸入（見[帳戶與保證金](../../../../docs/concepts/backtesting/accounts-and-margin.md)）。與 [MarkPriceUpdate](../../../../docs/concepts/data/mark_price_update.md)、[IndexPriceUpdate](../../../../docs/concepts/data/index_price_update.md) 同屬衍生性商品參考資料家族。

## 正文

`FundingRateUpdate` 表示永續合約金融商品（instrument）的資金費率（funding rate）。當 venue（交易場所）有發布時，它還可以攜帶資金費用（funding）間隔與下一次資金費用（funding）時間戳。

> Funding rates are reference data and do not imply a payment was applied.

## 欄位

| 欄位             | Rust 型別           | Python 型別    | 必填/預設        | 說明                                   |
| ---------------- | ------------------- | -------------- | ---------------- | -------------------------------------- |
| `instrument_id`  | `InstrumentId`      | `InstrumentId` | 必填             | 此費率所屬的永續金融商品（instrument）。     |
| `rate`           | `Decimal`           | `Decimal`      | 必填             | 當前資金費率（funding rate）。              |
| `interval`       | `Option<u16>`       | `int \| None`  | `None`           | 資金費用（funding）間隔，單位為分鐘。        |
| `next_funding_ns`| `Option<UnixNanos>` | `int \| None`  | `None`           | 下一次資金費用（funding）時間戳，單位奈秒。  |
| `ts_event`       | `UnixNanos`         | `int`          | 必填             | 事件時間戳，單位奈秒。                     |
| `ts_init`        | `UnixNanos`         | `int`          | 必填             | 初始化時間戳，單位奈秒。                   |

## 行為

- 資金費率（funding rate）收到時會按金融商品（instrument）快取。
- 相等與雜湊使用金融商品（instrument）ID、費率、間隔與下一次資金費用（funding）時間。
- 資金費率（funding rate）是參考資料，不代表一筆支付已被套用。
- 只有在 venue 有發布時才使用 `interval` 與 `next_funding_ns`。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{data::FundingRateUpdate, identifiers::InstrumentId};
use rust_decimal::Decimal;

let funding = FundingRateUpdate::new(
    InstrumentId::from("BTCUSDT-PERP.BINANCE"),
    Decimal::new(1, 4),
    Some(480),
    Some(UnixNanos::from(1_000_008_000)),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from decimal import Decimal

from nautilus_trader.model import FundingRateUpdate
from nautilus_trader.model import InstrumentId

funding = FundingRateUpdate(
    instrument_id=InstrumentId.from_str("BTCUSDT-PERP.BINANCE"),
    rate=Decimal("0.0001"),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
    interval=480,
    next_funding_ns=1_000_008_000,
)
```

## 相關指南

- [MarkPriceUpdate](../../../../docs/concepts/data/mark_price_update.md) 涵蓋衍生性商品的標記價格（mark price）。
- [IndexPriceUpdate](../../../../docs/concepts/data/index_price_update.md) 涵蓋指數參考價格。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- `next_funding_ns` 的經濟意義（回測語境）：它是資金費用（funding）結算邊界——模擬交易所會在該時間戳發出一次 `FundingSettlement`；不帶邊界的更新僅作為 strategy 資料、不會產生支付（見[帳戶與保證金](../../../../docs/concepts/backtesting/accounts-and-margin.md)）。
