# OrderReleased（委託釋出事件）

> 原文：[docs/concepts/events/order_released.md](../../../../docs/concepts/events/order_released.md) · 最後對齊 `55c0e82053` · EN blob: `f9aa321d1c1afaf8b0c1dcc0979346b0f436950e`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的釋出（release）事件頁——emulated 委託（order）結束本地等待、交回正常執行路徑的節點（`EMULATED` -> `RELEASED`）：`OrderEmulator` 在觸發條件滿足後釋出（release）委託（order），路由至執行演算法（execution algorithm）或 `ExecutionEngine`，不重經風控引擎（risk engine）。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)（emulation 生命週期）互補。

## 正文

`OrderReleased` 記錄 `OrderEmulator` 在委託（order）的觸發條件滿足後，將它釋出（release）。emulator 會將此事件套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布，然後才把委託（order）繼續路由下去。

典型轉移：`EMULATED` -> `RELEASED`。處理器（handler）：`on_order_released`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderReleased` 還攜帶：

| 欄位             | Python 型別 | 必填/預設 | 說明                                       |
| ---------------- | ----------- | --------- | ----------------------------------------- |
| `released_price` | `Price`     | 必填      | 讓委託（order）從 emulator 釋出（release）的價格。 |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_released(self, event: OrderReleased) -> None:
    self.log.info(
        f"Order {event.client_order_id} released at {event.released_price}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 本地 emulation 生命週期。

## 譯註

- 「釋出（release）」指 emulator 把委託（order）交回正常執行路徑（路由至執行演算法（execution algorithm）或 `ExecutionEngine`，不重經風控引擎（risk engine）），與資源釋放的「釋放」（如 `on_dispose`）無關——corpus 先例見 emulated 委託（order）頁譯註。
- `released_price` 是讓觸發條件成立的市場價格；轉換後的 `MARKET`／`LIMIT` 委託（order）另經一個新的 `OrderInitialized` 種子事件建立（見 emulated 委託（order）頁）。
