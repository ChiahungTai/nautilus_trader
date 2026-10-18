# IndexPriceUpdate（指數價格更新）

> 原文：[docs/concepts/data/index_price_update.md](../../../../docs/concepts/data/index_price_update.md) · 最後對齊 `55c0e82053` · EN blob: `33de094e5f7d11720d4fa388247071be2a32158c`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的衍生性商品資料（derivatives data）頁之一——`IndexPriceUpdate` 承載衍生性商品市場的外部指數價格（index price）。由 venue 端 adapter 發布、data engine 分派，資料目錄（data catalog）可錄製與重放。與 [MarkPriceUpdate](../../../../docs/concepts/data/mark_price_update.md)——結算與保證金用的標記價格（mark price）——以及 [FundingRateUpdate](../../../../docs/concepts/data/funding_rate_update.md)——永續合約的資金費用（funding rate）——構成衍生性商品參考資料三件套。

## 正文

`IndexPriceUpdate` 表示衍生性商品市場所使用的外部指數價格（index price）。venue（交易場所）通常以指數價格（index price）計算標記價格（mark price）、資金費用（funding）或結算值。

> Index prices are reference data and do not imply a trade occurred.

## 欄位

| 欄位           | Rust 型別      | Python 型別    | 必填/預設        | 說明                                   |
| -------------- | -------------- | -------------- | ---------------- | -------------------------------------- |
| `instrument_id`| `InstrumentId` | `InstrumentId` | 必填             | 此指數價格（index price）所屬的金融商品（instrument）。 |
| `value`        | `Price`        | `Price`        | 必填             | 當前指數價格（index price）。           |
| `ts_event`     | `UnixNanos`    | `int`          | 必填             | 事件時間戳，單位奈秒。                  |
| `ts_init`      | `UnixNanos`    | `int`          | 必填             | 初始化時間戳，單位奈秒。                |

## 行為

- 指數價格（index price）收到時會按金融商品（instrument）快取。
- 指數價格（index price）是參考資料，不代表發生過任何交易。
- 永續合約與期貨 venue 可能同時發布標記價格（mark price）與指數價格（index price）。
- 資料目錄（data catalog）以金融商品（instrument）ID 與價格精度詮釋資料（metadata）儲存指數價格（index price）。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::IndexPriceUpdate,
    identifiers::InstrumentId,
    types::Price,
};

let index = IndexPriceUpdate::new(
    InstrumentId::from("BTCUSDT-PERP.BINANCE"),
    Price::from("64995.50"),
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import IndexPriceUpdate
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price

index = IndexPriceUpdate(
    instrument_id=InstrumentId.from_str("BTCUSDT-PERP.BINANCE"),
    value=Price.from_str("64995.50"),
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [MarkPriceUpdate](../../../../docs/concepts/data/mark_price_update.md) 涵蓋標記價格（mark price）。
- [FundingRateUpdate](../../../../docs/concepts/data/funding_rate_update.md) 涵蓋永續合約的資金費用（funding）詮釋資料（metadata）。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- 「指數」在此是價格標的意義（由多個交易所價格加權而成的參考價），與 `IndexInstrument`——指數型金融商品（instrument）——同名不同物；後者屬 instruments/ 群。
