# OrderRejected（委託駁回事件）

> 原文：[docs/concepts/events/order_rejected.md](../../../../docs/concepts/events/order_rejected.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的駁回（rejected）事件頁——委託（order）已提交至 venue（交易場所）後被否決的終態事件。注意時序：它發生在 `SUBMITTED` 之後（提交已進入執行），與本地風控在提交前就擋下的 `OrderDenied`（拒絕（denied））是刻意區分的兩條路徑。

## 正文

`OrderRejected` 代表一個委託（order）被交易場所駁回（rejected）。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它在 venue 駁回（reject）已提交的委託（order）時觸發。

典型轉移：`SUBMITTED` -> `REJECTED`。處理器（handler）：`on_order_rejected`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderRejected` 還攜帶：

| 欄位             | Python 型別 | 必填/預設        | 說明                                                                 |
| ---------------- | ----------- | ---------------- | --------------------------------------------------------------------- |
| `account_id`     | `AccountId` | 必填             | 與該委託（order）關聯的帳戶。                                         |
| `reason`         | `str`       | 必填             | 委託（order）被駁回（rejected）的原因。                              |
| `due_post_only`  | `bool`      | `False`          | 是否因 post-only 委託（order）本會立即以 taker 身分成交（fill）而遭駁回（rejected）。 |
| `reconciliation` | `bool`      | 必填             | 是否於對帳（reconciliation）期間產生。                                |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_rejected(self, event: OrderRejected) -> None:
    self.log.warning(f"Order {event.client_order_id} rejected: {event.reason}")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。

## 譯註

- `due_post_only` 語意：只有當 venue 證據證明 post-only 委託（order）會交叉或立即撮合時才為 `true`（見 execution 頁[已證明失敗](../../../../docs/concepts/execution/index.md)的說明）；其他駁回（rejection）原因保持 `false`。
