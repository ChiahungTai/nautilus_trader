# InstrumentClose（金融商品收盤）

> 原文：[docs/concepts/data/instrument_close.md](../../../../docs/concepts/data/instrument_close.md) · 最後對齊 `55c0e82053` · EN blob: `1abb8cd1093763c34529a6faff146e8db5d67f48`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

data/ 群的商品狀態頁——`InstrumentClose` 承載金融商品（instrument）在 venue 的收盤價事件，區分時段結束收盤（`END_OF_SESSION`）與合約到期收盤（`CONTRACT_EXPIRED`）兩類。由 venue 端 adapter 發布、data engine 分派；收盤僅是參考資料，不代表發生過交易。與 [InstrumentStatus](../../../../docs/concepts/data/instrument_status.md)（交易狀態變更）互補。

## 正文

`InstrumentClose` 表示金融商品（instrument）在 venue（交易場所）的收盤價事件。涵蓋時段結束（end-of-session）收盤與合約到期（contract expiry）收盤兩類事件。

> The close price is reference data. It does not imply a trade occurred at that price.

## 欄位

| 欄位           | Rust 型別             | Python 型別           | 必填/預設        | 說明                                   |
| -------------- | --------------------- | --------------------- | ---------------- | -------------------------------------- |
| `instrument_id`| `InstrumentId`        | `InstrumentId`        | 必填             | 正在收盤的金融商品（instrument）。       |
| `close_price`  | `Price`               | `Price`               | 必填             | 收盤價或結算價。                        |
| `close_type`   | `InstrumentCloseType` | `InstrumentCloseType` | 必填             | `END_OF_SESSION` 或 `CONTRACT_EXPIRED`。 |
| `ts_event`     | `UnixNanos`           | `int`                 | 必填             | 事件時間戳，單位奈秒。                  |
| `ts_init`      | `UnixNanos`           | `int`                 | 必填             | 初始化時間戳，單位奈秒。                |

## 行為

- 時段結束收盤提供時段層級的收盤價。
- 合約到期收盤標記有到期日合約的到期事件。
- 收盤價是參考資料，不代表在該價位發生過交易。

## 範例

```rust tab="Rust"
use nautilus_core::UnixNanos;
use nautilus_model::{
    data::InstrumentClose,
    enums::InstrumentCloseType,
    identifiers::InstrumentId,
    types::Price,
};

let close = InstrumentClose::new(
    InstrumentId::from("ESM4.XCME"),
    Price::from("5325.25"),
    InstrumentCloseType::EndOfSession,
    UnixNanos::from(1_000_000_000),
    UnixNanos::from(1_000_000_100),
);
```

```python tab="Python"
from nautilus_trader.model import InstrumentClose
from nautilus_trader.model import InstrumentCloseType
from nautilus_trader.model import InstrumentId
from nautilus_trader.model import Price

close = InstrumentClose(
    instrument_id=InstrumentId.from_str("ESM4.XCME"),
    close_price=Price.from_str("5325.25"),
    close_type=InstrumentCloseType.END_OF_SESSION,
    ts_event=1_000_000_000,
    ts_init=1_000_000_100,
)
```

## 相關指南

- [InstrumentStatus](../../../../docs/concepts/data/instrument_status.md) 涵蓋金融商品（instrument）狀態事件。
- [Instruments](../../../../docs/concepts/instruments/) 涵蓋金融商品（instrument）定義。
- [Python API 參考](https://nautilustrader.io/docs/python-api-latest/model/data.html) 列出 Python 成員。

## 譯註

- 原文對 API 參考站的站內絕對連結（`/docs/python-api-latest/...`）在譯文中改寫為完整的 `https://nautilustrader.io/docs/...` URL，連結目標相同（站內相對前綴在譯文位置無法解析；同 execution.md／strategies.md 慣例）。

- 本頁 Python 範例用 v2 頂層 `nautilus_trader.model` import，無 v1 殘留。
- 「收盤價或結算僅是參考資料」對回測的意義：close_price 可能是結算價（settlement price）而非可成交（fill）價——到期結算（如期貨最後結算價）不應假設能在該價位撮合。
