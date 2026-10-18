# OrderPendingCancel（委託待取消事件）

> 原文：[docs/concepts/events/order_pending_cancel.md](../../../../docs/concepts/events/order_pending_cancel.md) · 最後對齊 `55c0e82053` · EN blob: `18b2b651531bf1b1ea8e95a1d40dc13de09e9b50`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的待取消事件頁——委託（order）生命週期的在途（inflight）過渡節點：取消請求已派出、等待 venue（交易場所）回應（`ACCEPTED` -> `PENDING_CANCEL`）。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderPendingCancel` 記錄系統已將一個 `CancelOrder` 請求送往交易 venue，且正在等待確認（acknowledgement）。`ExecutionEngine` 會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。

典型轉移：`ACCEPTED` -> `PENDING_CANCEL`。處理器（handler）：`on_order_pending_cancel`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderPendingCancel` 還攜帶：

| 欄位             | Python 型別                | 必填/預設 | 說明                                            |
| ---------------- | -------------------------- | --------- | ---------------------------------------------- |
| `venue_order_id` | `VenueOrderId` 或 `None`   | `None`    | venue 指派的委託（order）識別碼（若已知）。    |
| `account_id`     | `AccountId` 或 `None`      | 必填      | 與此委託（order）關聯的帳戶（若已知）。        |
| `reconciliation` | `bool`                     | 必填      | 是否於對帳（reconciliation）期間產生。         |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_pending_cancel(self, event: OrderPendingCancel) -> None:
    self.log.info(f"Cancel pending for {event.client_order_id}")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- 這是在途（inflight）過渡狀態：事件在派送取消請求、等待 venue 確認（acknowledgement）時發布；最終由 `OrderCanceled`（取消成功）或取消被駁回（rejected）收束。
- 原文表格的一致性小瑕疵：`account_id` 型別為 `AccountId or None`、說明為「若已知」，但必填欄標為必填——譯文照原文忠實呈現。
