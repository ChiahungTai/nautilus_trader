# OrderExpired（委託到期事件）

> 原文：[docs/concepts/events/order_expired.md](../../../../docs/concepts/events/order_expired.md) · 最後對齊 `55c0e82053`
> EN blob: `143eb7864aebae19cd20fd0cc646da2fc7eb5a8f`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的到期事件頁——委託（order）生命週期的終態之一：到期時間到、未成交（fill）的量不再運作，委託（order）落入 `EXPIRED`（終態）。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderExpired` 記錄委託（order）已到期。執行管線會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它可以來自交易 venue（交易場所）、模擬撮合引擎（matching engine）或對帳（reconciliation），例如 GTD 委託（order）到達其到期時間時。

典型轉移：`ACCEPTED` -> `EXPIRED`。處理器（handler）：`on_order_expired`。

到期之後，成交（fill）仍會更新委託（order）與部位（position）：

- 部分成交（fill）會讓委託（order）維持 `EXPIRED`。
- 一筆補足其數量的成交（fill）會將狀態改為 `FILLED`。

若在最近一次到期之後又有成交（fill）送達，且委託（order）仍處於 `EXPIRED` 或 `FILLED`，Nautilus 會記錄並發布下一個 `OrderExpired`。此事件不會改變委託（order）的狀態或時間戳。在下一次成交（fill）到來之前，後續的到期事件都會被駁回（rejected）。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderExpired` 還攜帶：

| 欄位             | Python 型別                | 必填/預設 | 說明                                            |
| ---------------- | -------------------------- | --------- | ---------------------------------------------- |
| `venue_order_id` | `VenueOrderId` 或 `None`   | `None`    | venue 指派的委託（order）識別碼（若已知）。    |
| `account_id`     | `AccountId` 或 `None`      | `None`    | 與此委託（order）關聯的帳戶（若已知）。        |
| `reconciliation` | `bool`                     | 必填      | 是否於對帳（reconciliation）期間產生。         |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_expired(self, event: OrderExpired) -> None:
    self.log.info(f"Order {event.client_order_id} expired")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- 到期主要發生在 `GTD` 有效時間（time-in-force）搭配 `expire_time` 的委託（order）——`GTD`／`expire_time` 的語義見 [orders 索引](../../../../docs/concepts/orders/index.md)的有效時間（time-in-force）節。
- 「若已知」欄位的語境同 `OrderCanceled`（對帳（reconciliation）期間重建的歷史委託（order）可能缺 venue 端資訊）。
- 「到期後的成交（fill）」段落與已譯的 orders 索引（狀態流）同源語境一致；該頁另說明此 `OrderExpired` 事件會保留在委託（order）歷史中，並由執行引擎（execution engine）發布給 strategy 處理器（handler）。
