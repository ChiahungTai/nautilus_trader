# OrderFillVoided（成交作廢事件）

> 原文：[docs/concepts/events/order_fill_voided.md](../../../../docs/concepts/events/order_fill_voided.md) · 最後對齊 `55c0e82053`
> EN blob: `4429c91382a348cf528ecfd1c06b323f861f828c`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events 群的成交（fill）作廢（void）事件頁——v2 的成交（fill）修正（fill correction）機制：venue 事後宣告一筆已申報的成交（fill）全部或部分失效，Nautilus 以本事件記錄、絕不以反向成交（fill）沖銷。委託（order）生命週期上，它可以把已成交（fill）的委託（order）推入 `VOIDED` 終態，或在重開（reopen）時讓數量回到運作中。與 [Events 索引](../../../../docs/concepts/events/index.md)（事件總覽與共通欄位）、[Execution](../../../../docs/concepts/execution/index.md)（成交（fill）修正（fill correction）節）互補。

## 正文

`OrderFillVoided` 記錄一筆先前申報的成交（fill）全部或部分不再具有經濟效力。`ExecutionEngine` 會將每個成功的修正套用到委託（order）上。

當被引用的成交（fill）存在於本地時，引擎還會在發布修正前重建每個受影響的部位（position），並刷新 `Portfolio` 的部位（position）與損益（PnL）快取。venue（交易場所）adapter 則從其權威的帳戶端點刷新帳戶餘額。

strategy 會在修正後的快取狀態可用之後收到 `OrderFillVoided`。當被快取的部位（position）變動時，引擎會接著發布 `PositionChanged`（若它仍然開啟）或 `PositionClosed`（若它已關閉）。僅涉及委託（order）的成功修正不會產生部位（position）事件。

**修正**不是一筆反向的成交（fill）。它保留原始交易身分，使重放、對帳（reconciliation）與 strategy 稽核歷史能直接描述 venue 的動作。

處理器（handler）：`on_order_fill_voided`。

## 契約

`voided_qty` 與 `commission_voided` 對被引用的 `trade_id` 是**累計值**。數量修正不可減少。對本地已套用的成交（fill），手續費修正同樣不可減少；之後的修訂可以增加其中任一值，或在相同數量下改變 `is_reopened`。重複、過時與超量作廢（void）的修正會被駁回（rejected）。

被引用的 `OrderFilled` 是否已存在於本地委託（order）歷史，決定 Nautilus 如何解讀該修正：

| 成交（fill）在本地 | `is_reopened` | 結果                                                        |
| ------------------ | ------------- | ---------------------------------------------------------- |
| 是                 | `false`       | 套用。被修正的數量不會變為運作中。                          |
| 是                 | `true`        | 套用。被修正的數量變為運作中，受終態規則約束。              |
| 否                 | `false`       | 套用。整筆委託（order）以零剩餘量進入終態。                 |
| 否                 | `true`        | 駁回（rejected）。                                          |

一個未套用的非重開（reopen）修正，是**委託（order）層級的終態斷言**。即使 `voided_qty` 小於委託（order）數量也是如此：該值記錄的是失效的成交（fill）數量，而不是運作中的剩餘量。

對未套用的非重開（reopen）修正：

- 事件必須與委託（order）身分相符。
- `voided_qty` 不可超過委託（order）數量。
- 事件不可作廢（void）非零的手續費。
- 沒有本地成交（fill）時，Nautilus 不會反轉部位（position）或帳戶的曝險（exposure）。

### adapter 需求

- 在重開（reopen）型修正、或任何應讓委託（order）保持可執行的部分修正之前，先發布並持久化被引用的 `OrderFilled`。重放強制與 live 處理相同的順序。
- 僅在整筆委託（order）已權威地進入終態時，才發出不帶被引用成交（fill）的修正。
- 不要依賴之後運作中的 `OrderStatusReport` 來修復事件順序。連續對帳（reconciliation）會忽略運作中回報裡缺乏明確作廢（void）證據的成交（fill）減少，`VOIDED` 不會重開（reopen），而快照對帳（reconciliation）僅從留存的成交（fill）推導修正。
- 以毛額（gross）申報 `OrderUpdated.quantity`（見 [`OrderUpdated` 契約](../../../../docs/concepts/events/order_updated.md#contract)）：包含已成交（fill）的數量與非重開（reopen）的作廢（void）數量。Nautilus 已將非重開（reopen）的作廢（void）數量從剩餘量中排除；adapter 若再把它從 `quantity` 淨額化掉，該數量會被扣減兩次。例外：將委託（order）以 `FILLED` 結案的對帳（reconciliation）更新，其 `quantity` 為有效的 `filled_qty`。

### 本地成交（fill）時的狀態行為

被修正的數量預設不會變為可執行：

- 已成交（fill）的委託（order）進入終態 `VOIDED`，即使仍存留部分有效的成交（fill）數量。
- 部分成交（fill）的委託（order）保留原本運作中的剩餘量。其狀態由存留的有效成交（fill）推導，其剩餘量不含非重開（reopen）的作廢（void）數量；此排除會在之後的 [`OrderUpdated`](../../../../docs/concepts/events/order_updated.md) 事件中持續保留。Nautilus 永遠將剩餘量推導為 `max(quantity - filled_qty - non_reopened_voided_qty, 0)`，因此之後的數量變更不會把作廢（void）的部分放回剩餘量。
- 已取消或已到期的委託（order）保持其終態。
- `is_reopened=true` 的修正還會把被修正的數量還給運作中的剩餘量。有效成交（fill）數量為零時，委託（order）推導為 `ACCEPTED`；仍有數量存留時則為 `PARTIALLY_FILLED`。

無論修正路徑為何，`VOIDED` 都是終態。之後的成交（fill）、取消、更新、修正與運作中狀態回報都不會重開（reopen）它。

:::warning[先升級消費端，再讀取修正後的資料]
schema 會附加此事件與狀態，而不改變既有記錄。較舊的 v2 讀取端不認得這些新值，因此請先升級消費端，再讓它們讀取修正過的串流或 catalog 資料。
:::

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderFillVoided` 還攜帶：

| 欄位               | Python 型別                | 必填/預設 | 說明                                             |
| ------------------ | -------------------------- | --------- | ----------------------------------------------- |
| `venue_order_id`   | `VenueOrderId`             | 必填      | venue 指派的委託（order）識別碼。               |
| `account_id`       | `AccountId`                | 必填      | 與原始成交（fill）關聯的帳戶。                  |
| `correction_id`    | `str`                      | 必填      | 此修正修訂的身分識別。                          |
| `trade_id`         | `TradeId`                  | 必填      | 原始的 venue 交易 ID。                          |
| `voided_qty`       | `Quantity`                 | 必填      | 該交易的累計失效數量。                          |
| `commission_voided` | `Money` 或 `None`          | `None`    | 該交易的累計手續費修正。                        |
| `order_side`       | `OrderSide`                | 必填      | 原始成交（fill）的委託（order）邊。             |
| `order_type`       | `OrderType`                | 必填      | 原始委託（order）的類型。                       |
| `last_px`          | `Price`                    | 必填      | 原始成交（fill）的價格。                        |
| `currency`         | `Currency`                 | 必填      | 原始成交（fill）價格的貨幣。                    |
| `liquidity_side`   | `LiquiditySide`            | 必填      | 原始成交（fill）的流動性方向（liquidity side）。 |
| `position_id`      | `PositionId` 或 `None`     | `None`    | 與原始成交（fill）關聯的部位（position）ID。    |
| `reason`           | `str` 或 `None`            | `None`    | venue 或對帳（reconciliation）給出的修正原因。  |
| `info`             | `dict[str, str]` 或 `None` | `None`    | 額外的 venue 修正詮釋資料（metadata）。         |
| `is_reopened`      | `bool`                     | `False`   | venue 是否證明該委託（order）可再次執行。       |
| `reconciliation`   | `bool`                     | 必填      | 是否於對帳（reconciliation）期間產生。          |

## 範例

```python
def on_order_fill_voided(self, event: OrderFillVoided) -> None:
    self.log.warning(
        f"Corrected {event.trade_id}: voided={event.voided_qty} reopened={event.is_reopened}",
    )
```

## 相關指南

- [Execution](../../../../docs/concepts/execution/index.md) — 修正的套用與發布順序。
- [OrderFilled](../../../../docs/concepts/events/order_filled.md) — 原始成交（fill）事件。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）狀態與狀態流。

## 譯註

- 「運作中（working）」指委託（order）仍可執行的剩餘量（leaves）；「重開（reopen）」對應 `is_reopened=true`——venue 證明被修正的數量可再次執行。兩者現均見 glossary：working／leaves 為 C 表自然化詞對、reopen 為 B 表詞對。
- 已譯的 [Execution](../../../../docs/concepts/execution/index.md) 頁「成交（fill）修正（fill correction）」節與本頁契約互相印證，並直接連結本頁的 `#contract` 錨點。
- `:::warning` 的實務含義：讀取 Parquet catalog 或串流的下游消費端（回測重放、分析 pipeline）須先升級到認得 `VOIDED` 事件的版本，否則讀取修正後的資料會失敗。
- 「毛額（gross）」為本頁起用的譯法（`OrderUpdated.quantity` 語境，相對於把作廢（void）數量淨額化後的淨值），已登錄 glossary B 表。
