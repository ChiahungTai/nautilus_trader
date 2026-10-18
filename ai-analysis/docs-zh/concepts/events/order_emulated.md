# OrderEmulated（委託進入本地 emulation 事件）

> 原文：[docs/concepts/events/order_emulated.md](../../../../docs/concepts/events/order_emulated.md) · 最後對齊 `55c0e82053` · EN blob: `08ec93e75bc935e3f652de3dc5b0ce3d763dbadd`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的 emulation 事件頁——委託（order）交由 `OrderEmulator` 在本地持有與監控的節點（`INITIALIZED` -> `EMULATED`）：venue（交易場所）不原生支援的委託（order）類型，先進本地等待、暫不送出。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Emulated 委託（order）](../../../../docs/concepts/orders/emulated.md)（emulation 生命週期）互補。

## 正文

`OrderEmulated` 記錄 `OrderEmulator` 已將一張委託（order）納入本地 emulation。emulator 會將此事件套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。

典型轉移：`INITIALIZED` -> `EMULATED`。處理器（handler）：`on_order_emulated`。

## 欄位

`OrderEmulated` 僅揭露[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)。

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_emulated(self, event: OrderEmulated) -> None:
    self.log.info(f"Order {event.client_order_id} is now emulated locally")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派送與共通的委託（order）事件欄位。
- [Emulated orders](../../../../docs/concepts/orders/emulated.md) — 本地 emulation 生命週期。

## 譯註

- emulation／emulated 依 glossary A 類保留英文（`OrderEmulator` 語境）；完整生命週期（本地持有 -> 釋出（release））見已譯的 [emulated 委託（order）頁](../../../../docs/concepts/orders/emulated.md)——釋出（release）後不重經風控引擎（risk engine），路由至執行演算法（execution algorithm）或 `ExecutionEngine`；交易前風控不保證。
- 本事件只標記「納入本地 emulation」這一刻；後續出口是 `OrderReleased`（觸發條件滿足、釋出（release））或取消。
