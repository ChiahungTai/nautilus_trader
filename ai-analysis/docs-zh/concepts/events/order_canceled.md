# OrderCanceled（委託已取消事件）

> 原文：[docs/concepts/events/order_canceled.md](../../../../docs/concepts/events/order_canceled.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的取消事件頁——委託（order）生命週期的主要終態之一：取消被確認後，委託（order）落入 `CANCELED`（終態）。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderCanceled` 記錄一次已確認的取消。執行管線會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它可以來自交易 venue（交易場所）、模擬撮合引擎（matching engine）、本地 `OrderEmulator`，或對帳（reconciliation）。

典型轉移：`PENDING_CANCEL` / `ACCEPTED` -> `CANCELED`。處理器（handler）：`on_order_canceled`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderCanceled` 還攜帶：

| 欄位             | Python 型別                | 必填/預設 | 說明                                            |
| ---------------- | -------------------------- | --------- | ---------------------------------------------- |
| `venue_order_id` | `VenueOrderId` 或 `None`   | `None`    | venue 指派的委託（order）識別碼（若已知）。    |
| `account_id`     | `AccountId` 或 `None`      | `None`    | 與此委託（order）關聯的帳戶（若已知）。        |
| `reconciliation` | `bool`                     | 必填      | 是否於對帳（reconciliation）期間產生。         |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_canceled(self, event: OrderCanceled) -> None:
    self.log.info(f"Order {event.client_order_id} canceled")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- `venue_order_id`／`account_id` 標註「若已知」：取消可能發生在 venue 確認（acknowledgement）之前（例如本地 `OrderEmulator` 的取消），此時 venue 尚未指派委託（order）識別碼，故兩者可為 `None`。
- 取消請求本身被 venue 駁回（rejected）的情形由 `OrderCancelRejected` 頁（同群另一頁）記述，與本頁的「取消已成功確認」相對。
