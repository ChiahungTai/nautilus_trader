# OrderDenied（委託拒絕事件）

> 原文：[docs/concepts/events/order_denied.md](../../../../docs/concepts/events/order_denied.md) · 最後對齊 `b3fab0b184`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的拒絕（denied）事件頁——委託（order）生命週期最早的否決節點：發生在委託（order）離開 Nautilus 系統之前（`INITIALIZED` -> `DENIED`），與 venue 端的駁回（rejected）（`OrderRejected`）相對。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Execution](../../../../docs/concepts/execution/index.md)（風控檢查）互補。

## 正文

`OrderDenied` 代表委託（order）被 Nautilus 系統拒絕（denied）。`ExecutionEngine` 會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它在原本有效的委託（order）無法被提交時觸發，例如因為風控限額或不支援的功能。

典型轉移：`INITIALIZED` -> `DENIED`。處理器（handler）：`on_order_denied`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderDenied` 還攜帶：

| 欄位     | Python 型別 | 必填/預設 | 說明                          |
| -------- | ----------- | --------- | ---------------------------- |
| `reason` | `str`       | 必填      | 委託（order）被拒絕（denied）的原因。 |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_denied(self, event: OrderDenied) -> None:
    self.log.warning(f"Order {event.client_order_id} denied: {event.reason}")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Execution](../../../../docs/concepts/execution/index.md) — 風控檢查與委託（order）拒絕（denied）原因。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- denied 與 rejected 是 NT 的刻意區分：`OrderDenied` 是 Nautilus 系統**本地**否決（風控限額、不支援的功能等——委託（order）從未送達 venue）；`OrderRejected` 是 venue 端否決。glossary 分立「拒絕（denied）」「駁回（rejected）」兩詞即反映此設計。
- denied 原因碼總表見已譯的 [Execution](../../../../docs/concepts/execution/index.md) 頁（`OrderDenied` 原因碼節）。
