# OrderCanceled（委託已取消事件）

> 原文：[docs/concepts/events/order_canceled.md](../../../../docs/concepts/events/order_canceled.md) · 最後對齊 `55c0e82053`
> EN blob: `18840224a1184efa438e7776226a789f8a6f5b8e`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的取消事件頁——委託（order）生命週期的主要終態之一：`OrderCanceled` 記錄委託（order）進入 `CANCELED` 終態；事件可能來自交易場所回報，也可能由本地取消或對帳（reconciliation）政策產生。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Orders](../../../../docs/concepts/orders/)（委託（order）狀態機）互補。

## 正文

`OrderCanceled` 記錄委託（order）進入終態 `CANCELED`。執行管線會將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它可以來自交易 venue（交易場所）、模擬撮合引擎（matching engine）、本地 `OrderEmulator`，或對帳（reconciliation）。對帳（reconciliation）可以依 venue 回報建立它，也可以依本地逾時或失蹤委託（order）政策建立。

典型轉移：`PENDING_CANCEL`／`ACCEPTED` -> `CANCELED`。外部與恢復路徑也允許 `INITIALIZED`、`EMULATED`、`RELEASED`、`SUBMITTED`、`PENDING_UPDATE`、`TRIGGERED` 或 `PARTIALLY_FILLED` -> `CANCELED`。處理器（handler）：`on_order_canceled`。

當一筆遲到的成交（fill）在委託（order）先前的取消之後抵達時，重新結案（re-close）可以在委託（order）已取消的狀態下附加另一個 `CANCELED`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderCanceled` 還攜帶：

| 欄位             | Python 型別                | 必填/預設 | 說明                                                            |
| ---------------- | -------------------------- | --------- | -------------------------------------------------------------- |
| `venue_order_id` | `VenueOrderId` 或 `None`   | `None`    | venue 指派的委託（order）識別碼（若已知）。                    |
| `account_id`     | `AccountId` 或 `None`      | `None`    | 與此委託（order）關聯的帳戶（若已知）。                        |
| `reason`         | `str` 或 `None`            | `None`    | venue 提供的取消原因。                                         |
| `reconciliation` | `bool`                     | 必填      | 事件是否由對帳（reconciliation）產生。這不代表 venue 已確認。  |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_canceled(self, event: OrderCanceled) -> None:
    self.log.info(f"Order {event.client_order_id} canceled")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）類型與狀態機。
- [執行政策](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance) — venue 證據與合成的終態政策。

## 譯註

- `venue_order_id`／`account_id` 標註「若已知」：取消可能發生在 venue 確認（acknowledgement）之前（例如本地 `OrderEmulator` 的取消），此時 venue 尚未指派委託（order）識別碼，故兩者可為 `None`。
- 取消請求本身被 venue 駁回（rejected）的情形由 `OrderCancelRejected` 頁（同群另一頁）記述，與本頁的「取消已成功確認」相對。
- 「重新結案（re-close）」為本頁起用譯法：委託（order）已取消後又收到遲到的成交（fill）時，系統附加新的 `CANCELED` 事件將它重新結案（Rust 側對應 `CancelAction::RecloseAfterFill` 路徑）。EN 文檔僅本頁使用該詞，已登錄 glossary B 表——re-close 詞對「重新結案（re-close）」（order_canceled 語境）。
- `reason` 僅承載 venue 回報的取消原因；兩條合成的對帳（reconciliation）路徑（在途（in-flight）重試耗盡、查無此單）讓它保持未設，詳見[執行政策](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)的終態對帳（reconciliation）來源表。`reconciliation` 欄位說明「這不代表 venue 已確認」與該頁「本地終態不是 venue 確認」警示同源。
