# AccountState（帳戶狀態事件）

> 原文：[docs/concepts/events/account_state.md](../../../../docs/concepts/events/account_state.md) · 最後對齊 `55c0e82053`
> EN blob: `741bae539637bb9f3dddfe878f6afc9f76d68620`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的帳戶事件頁——`AccountState` 承載帳戶餘額與保證金的快照，是 `Portfolio` 維持曝險（exposure）與餘額追蹤的資料來源。它不經由 strategy 的專屬處理器（handler）消費，而是由 `Portfolio` 內部訂閱；strategy 端通常透過 `self.portfolio.account(venue=...)` 查詢。

## 正文

`AccountState` 承載帳戶餘額與保證金的快照。系統在下列時機發布它：

- venue（交易場所）透過執行客戶端回報帳戶更新。
- `Portfolio` 在部位（position）更新後重算帳戶狀態，針對啟用 `calculate_account_state` 的保證金帳戶。

`Portfolio` 內部訂閱這些事件，以維持曝險（exposure）與餘額追蹤。

`is_reported` 旗標區分 venue 回報的快照與系統計算的快照。

## 欄位

| 欄位            | Python 型別            | 必填/預設        | 說明                                                                   |
| --------------- | ---------------------- | ---------------- | ----------------------------------------------------------------------- |
| `account_id`    | `AccountId`            | 必填             | 帳戶 ID（含 venue）。                                                   |
| `account_type`  | `AccountType`          | 必填             | 帳戶類型（`CASH`、`MARGIN`、`BETTING` 或 `WALLET`）。                   |
| `base_currency` | `Currency` 或 `None`   | `None`           | 帳戶基準貨幣（多幣別帳戶為 `None`）。                                   |
| `is_reported`   | `bool`                 | 必填             | 此狀態是否由交易所回報（否則為系統計算）。                              |
| `balances`      | `list[AccountBalance]` | 必填             | 帳戶餘額（可為空）。                                                    |
| `margins`       | `list[MarginBalance]`  | 必填             | 保證金餘額（可為空）。                                                  |
| `event_id`      | `UUID4`                | 必填             | 事件 ID。                                                               |
| `ts_event`      | `int`                  | 必填             | 事件發生時的 UNIX 時間戳（奈秒）。                                      |
| `ts_init`       | `int`                  | 必填             | 物件初始化時的 UNIX 時間戳（奈秒）。                                   |
| `info`          | `dict`                | `None`           | 沒有對應型別欄位的 venue 專屬帳戶資料（未設定時為空 `dict`）。          |

## 範例

帳戶狀態通常經由 `Portfolio` 消費，而非專屬處理器（handler）：

```python
from nautilus_trader.model import Venue

# Account state is tracked by the portfolio; query it by venue
account = self.portfolio.account(venue=Venue("BINANCE"))
self.log.info(f"Account state: {account}")
```

回傳結果與 `Portfolio` 是分離的。修改回傳的帳戶物件不會改變引擎持有的權威帳戶。

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類與派發。
- [Accounting](../../../../docs/concepts/accounting.md) — 帳戶類型、餘額與保證金模型。
- [Portfolio](../../../../docs/concepts/portfolio.md) — 帳戶狀態如何餵入曝險（exposure）與餘額追蹤。

## 譯註

- 「基準貨幣（base currency）」已登錄 glossary B 表（base / quote / cost currency 詞對家族）；venue 首現依 glossary 慣例括注「venue（交易場所）」一次。
- 範例 import 為 v2 風格（`nautilus_trader.model`），無 v1 殘留需註記。
