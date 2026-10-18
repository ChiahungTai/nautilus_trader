# OrderAccepted（委託已接受事件）

> 原文：[docs/concepts/events/order_accepted.md](../../../../docs/concepts/events/order_accepted.md) · 最後對齊 `55c0e82053`
> EN blob: `90cdb8276d784bae03e23990f7535fdc80945fc4`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的接受事件頁——委託（order）生命週期中，venue（交易場所）確認收到並驗證通過的節點（`SUBMITTED` -> `ACCEPTED`）。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderAccepted` 記錄交易 venue 對委託（order）「已收到且有效」的確認（acknowledgement），通常對應 FIX 的 `NEW` OrdStatus。`ExecutionEngine` 會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。

典型轉移：`SUBMITTED` -> `ACCEPTED`。處理器（handler）：`on_order_accepted`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderAccepted` 還攜帶：

| 欄位             | Python 型別    | 必填/預設 | 說明                                      |
| ---------------- | -------------- | --------- | ---------------------------------------- |
| `venue_order_id` | `VenueOrderId` | 必填      | venue 指派的委託（order）識別碼。        |
| `account_id`     | `AccountId`    | 必填      | 與此委託（order）關聯的帳戶。            |
| `reconciliation` | `bool`         | 必填      | 是否於對帳（reconciliation）期間產生。   |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_accepted(self, event: OrderAccepted) -> None:
    self.log.info(
        f"Order {event.client_order_id} accepted as {event.venue_order_id}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- 「接受」只代表 venue 已收到並驗證委託（order），不代表任何成交（fill）——成交（fill）由 `OrderFilled` 表達。
- 三種「放行／否決」各司其職：系統端（Nautilus 本地）否決見 `OrderDenied`——拒絕（denied）；venue 端最終否決見 `OrderRejected`——駁回（rejected）；本頁事件則是 venue 端的正面確認。
