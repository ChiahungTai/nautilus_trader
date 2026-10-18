# OrderTriggered（委託觸發事件）

> 原文：[docs/concepts/events/order_triggered.md](../../../../docs/concepts/events/order_triggered.md) · 最後對齊 `55c0e82053` · EN blob: `3f82a8affe111fa6037f8f1b93e39172ee527018`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的觸發事件頁——限價類條件單（conditional order）（`StopLimit`、`LimitIfTouched`、`TrailingStopLimit`）的觸發價被觸及後，委託（order）從 `ACCEPTED` 進入 `TRIGGERED`：條件已成立，但釋出（release）的限價委託（limit order）尚未成交（fill）。訊號可來自 venue（交易場所）、模擬撮合引擎（matching engine）或對帳（reconciliation）。

## 正文

`OrderTriggered` 記錄一張限價類條件單（conditional order）已被觸發。執行管線將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。交易場所、模擬撮合引擎（matching engine）或對帳（reconciliation）都可以回報 `StopLimit`、`LimitIfTouched` 或 `TrailingStopLimit` 委託（order）的觸發。

典型轉移：`ACCEPTED` -> `TRIGGERED`。處理器（handler）：`on_order_triggered`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderTriggered` 還攜帶：

| 欄位             | Python 型別              | 必填/預設        | 說明                                       |
| ---------------- | ------------------------ | ---------------- | ------------------------------------------- |
| `venue_order_id` | `VenueOrderId` 或 `None` | `None`           | venue 指派的委託（order）識別碼（若已知）。 |
| `account_id`     | `AccountId` 或 `None`    | `None`           | 與該委託（order）關聯的帳戶（若已知）。     |
| `reconciliation` | `bool`                   | 必填             | 是否於對帳（reconciliation）期間產生。      |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_triggered(self, event: OrderTriggered) -> None:
    self.log.info(f"Order {event.client_order_id} triggered")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。

## 譯註

- 「觸發」對應 trigger／triggered；「觸發價」為 glossary C 詞（自然化中譯，不加括注）。`TRIGGERED` 不是終態——之後還要等待釋出（release）後的限價委託（limit order）成交（fill）或駁回（rejected）。
