# OrderSubmitted（委託提交事件）

> 原文：[docs/concepts/events/order_submitted.md](../../../../docs/concepts/events/order_submitted.md) · 最後對齊 `55c0e82053` · EN blob: `e74ed93264f31b831dcd913bb624373717b7874d`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的提交事件頁——委託（order）生命週期進入在途（inflight）階段的第一站：系統已把委託（order）送向 venue（交易場所）、正等待確認（acknowledgement），之後非 `OrderAccepted` 即 `OrderRejected`。本地風控若在提交前擋下，則連本事件都不會出現（改發 `OrderDenied`）。

## 正文

`OrderSubmitted` 記錄系統已將一張委託（order）送往交易 venue，且正在等待確認（acknowledgement）。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。

典型轉移：`INITIALIZED` / `RELEASED` -> `SUBMITTED`。處理器（handler）：`on_order_submitted`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderSubmitted` 還攜帶：

| 欄位        | Python 型別 | 必填/預設 | 說明                                  |
| ----------- | ----------- | --------- | -------------------------------------- |
| `account_id` | `AccountId` | 必填      | 與該委託（order）關聯的帳戶。         |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_submitted(self, event: OrderSubmitted) -> None:
    self.log.info(f"Order {event.client_order_id} submitted ({event.account_id})")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。

## 譯註

- 本頁是 events/ 群最短的一頁（僅 `account_id` 一個專屬欄位）；其餘語意（在途（inflight）狀態、提交後分岔）見導讀所引的 execution 與 orders 索引。
