# OrderModifyRejected（委託修改駁回事件）

> 原文：[docs/concepts/events/order_modify_rejected.md](../../../../docs/concepts/events/order_modify_rejected.md) · 最後對齊 `55c0e82053` · EN blob: `658321c376fb8596cb41100c2c98b0658741e9c3`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的修改駁回事件頁——`ModifyOrder` 命令被否決的節點：委託（order）從 `PENDING_UPDATE` 回到先前狀態（例如 `ACCEPTED`），修改未生效。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderModifyRejected` 記錄一個 `ModifyOrder` 命令被駁回（rejected）。`ExecutionEngine` 會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。交易 venue（交易場所）、模擬撮合引擎（matching engine）或本地風控都可以駁回（rejected）該請求。

典型轉移：`PENDING_UPDATE` -> 先前狀態（例如 `ACCEPTED`）。處理器（handler）：`on_order_modify_rejected`。

在 `SUBMITTED`、`ACCEPTED`、`TRIGGERED` 與 `PARTIALLY_FILLED` 狀態下，駁回（rejected）會保留委託（order）的狀態與條款，包括已由 `OrderUpdated` 套用過的任何修改；在 `PENDING_CANCEL` 狀態下，則保留待決的取消。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderModifyRejected` 還攜帶：

| 欄位             | Python 型別                | 必填/預設 | 說明                                            |
| ---------------- | -------------------------- | --------- | ---------------------------------------------- |
| `reason`         | `str`                      | 必填      | 委託（order）更新被駁回（rejected）的原因。    |
| `venue_order_id` | `VenueOrderId` 或 `None`   | `None`    | venue 指派的委託（order）識別碼（若已知）。    |
| `account_id`     | `AccountId` 或 `None`      | `None`    | 與此委託（order）關聯的帳戶（若已知）。        |
| `reconciliation` | `bool`                     | 必填      | 是否於對帳（reconciliation）期間產生。         |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_modify_rejected(self, event: OrderModifyRejected) -> None:
    self.log.warning(
        f"Modify rejected for {event.client_order_id}: {event.reason}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。

## 譯註

- 典型轉移是「回到先前狀態」：修改被駁回（rejected）不改變委託（order）的既有狀態（例如 `ACCEPTED`），`PENDING_UPDATE` 只是等待期間的過渡狀態。
- 與 `OrderCancelRejected`（同群另一頁，取消請求被駁回（rejected））同族——兩者分別對應 `ModifyOrder`／`CancelOrder` 命令的否決。
