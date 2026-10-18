# OrderCancelRejected（委託取消駁回事件）

> 原文：[docs/concepts/events/order_cancel_rejected.md](../../../../docs/concepts/events/order_cancel_rejected.md) · 最後對齊 `55c0e82053`
> EN blob: `6bf7ac51eb74da34a5a0d0868668fe5b08e89b5b`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的取消駁回（rejected）事件頁——venue（交易場所）端拒絕取消請求時，委託（order）自 `PENDING_CANCEL` 回退到先前狀態的訊號。與 `OrderCanceled`（取消成功）成對：一個取消請求的結局非此即彼。

## 正文

`OrderCancelRejected` 記錄交易 venue 對一個 `CancelOrder` 請求的駁回（rejection）。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。

典型轉移：`PENDING_CANCEL` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_cancel_rejected`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderCancelRejected` 還攜帶：

| 欄位             | Python 型別              | 必填/預設        | 說明                                      |
| ---------------- | ------------------------ | ---------------- | ------------------------------------------ |
| `reason`         | `str`                    | 必填             | 委託（order）取消被駁回（rejected）的原因。 |
| `venue_order_id` | `VenueOrderId` 或 `None` | `None`           | venue 指派的委託（order）識別碼（若已知）。 |
| `account_id`     | `AccountId` 或 `None`    | `None`           | 與該委託（order）關聯的帳戶（若已知）。     |
| `reconciliation` | `bool`                   | 必填             | 是否於對帳（reconciliation）期間產生。      |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_cancel_rejected(self, event: OrderCancelRejected) -> None:
    self.log.warning(
        f"Cancel rejected for {event.client_order_id}: {event.reason}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。

## 譯註

- 「駁回（rejected）」依 glossary 專指 venue 端否決（`OrderRejected`／`OrderCancelRejected` 語境），與風控本地否決的「拒絕（denied）」（`OrderDenied`）為 NT 的刻意區分，譯文嚴格對應。
- EN 本輪把對 `CancelOrder` 的指稱從「命令（command）」改為「請求（request）」——指取消請求這個動作本身；`CancelOrder` 作為命令型別的名稱不變，譯文跟隨。
